import unittest
from contextlib import ExitStack
from unittest.mock import AsyncMock, Mock, patch

from app.core.config import settings
from app.core.exceptions import AppException
from app.schemas.membership import MembershipRegistrationRequest
from app.services.google_sheets_service import GoogleSheetsService
from app.services.membership_service import MembershipService
from app.services.owner_notification_service import (
    OwnerNotificationError,
    OwnerNotificationService,
)


MEMBERSHIP = {
    "membership_id": "TF-TEST123",
    "customer_name": "Test Member",
    "mobile_number": "+919999999999",
    "email": "member@example.com",
    "membership_type": "Personal Training - Starter",
    "membership_amount": "5999",
    "currency": "INR",
    "location_id": "bannimantap",
    "batch_id": "morning-a",
}


class FakeResponse:
    def raise_for_status(self):
        return None

    @staticmethod
    def json():
        return {"messages": [{"id": "wamid.test"}]}


class FakeAsyncClient:
    def __init__(self):
        self.payload = None

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        return None

    async def post(self, url, headers, json):
        self.payload = json
        return FakeResponse()


class FakeSyncResponse:
    def raise_for_status(self):
        return None

    @staticmethod
    def json():
        return {
            "success": False,
            "error_code": "OWNER_EMAIL_NOT_CONFIGURED",
            "message": "Do not log this response message",
        }


class FakeSyncClient:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return None

    @staticmethod
    def post(url, json):
        return FakeSyncResponse()


class OwnerNotificationServiceTests(unittest.IsolatedAsyncioTestCase):
    async def test_manual_channel_does_not_send_and_returns_manual_status(self):
        service = OwnerNotificationService()

        with patch.object(settings, "OWNER_NOTIFICATION_CHANNEL", "manual"):
            result = await service.notify(MEMBERSHIP)

        self.assertEqual(result, ("manual", "manual"))

    async def test_email_channel_submits_email_through_apps_script(self):
        service = OwnerNotificationService()

        with self.assertLogs(
            "app.services.owner_notification_service",
            level="INFO",
        ) as captured_logs:
            with (
                patch.object(settings, "OWNER_NOTIFICATION_CHANNEL", "email"),
                patch(
                    "app.services.owner_notification_service.run_in_threadpool",
                    new_callable=AsyncMock,
                ) as send_email,
            ):
                result = await service.notify(MEMBERSHIP)

        self.assertEqual(result, ("email", "accepted"))
        args = send_email.await_args.args
        self.assertIn("TF-TEST123", args[1])
        self.assertIn("INR 5999", args[2])
        log_output = "\n".join(captured_logs.output)
        self.assertIn("submission started", log_output)
        self.assertIn("accepted by Apps Script", log_output)
        self.assertNotIn(MEMBERSHIP["email"], log_output)

    async def test_email_failure_logs_apps_script_error_code(self):
        service = OwnerNotificationService()
        upstream_error = AppException(
            "Apps Script rejected email",
            error_code="GOOGLE_SHEETS_REQUEST_FAILED",
            details={"upstream_error_code": "OWNER_EMAIL_NOT_CONFIGURED"},
        )

        with self.assertLogs(
            "app.services.owner_notification_service",
            level="ERROR",
        ) as captured_logs:
            with (
                patch.object(settings, "OWNER_NOTIFICATION_CHANNEL", "email"),
                patch(
                    "app.services.owner_notification_service.run_in_threadpool",
                    new_callable=AsyncMock,
                    side_effect=upstream_error,
                ),
            ):
                with self.assertRaises(OwnerNotificationError):
                    await service.notify(MEMBERSHIP)

        log_output = "\n".join(captured_logs.output)
        self.assertIn("OWNER_EMAIL_NOT_CONFIGURED", log_output)
        self.assertNotIn(MEMBERSHIP["email"], log_output)

    def test_google_apps_script_error_code_is_propagated_safely(self):
        service = GoogleSheetsService()

        with (
            patch.object(settings, "GOOGLE_APPS_SCRIPT_URL", "https://script.test/exec"),
            patch.object(settings, "GOOGLE_APPS_SCRIPT_SECRET", "test-secret"),
            patch(
                "app.services.google_sheets_service.httpx.Client",
                return_value=FakeSyncClient(),
            ),
            self.assertLogs(
                "app.services.google_sheets_service",
                level="ERROR",
            ) as captured_logs,
        ):
            with self.assertRaises(AppException) as raised:
                service._request("send_owner_email")

        self.assertEqual(
            raised.exception.details["upstream_error_code"],
            "OWNER_EMAIL_NOT_CONFIGURED",
        )
        self.assertIn("OWNER_EMAIL_NOT_CONFIGURED", captured_logs.output[0])
        self.assertNotIn("Do not log this response message", captured_logs.output[0])

    async def test_whatsapp_template_uses_plan_amount_from_membership(self):
        service = OwnerNotificationService()
        client = FakeAsyncClient()
        settings_to_set = {
            "OWNER_NOTIFICATION_CHANNEL": "whatsapp",
            "WHATSAPP_ACCESS_TOKEN": "test-token",
            "WHATSAPP_PHONE_NUMBER_ID": "123456789",
            "WHATSAPP_API_VERSION": "v99.0",
            "WHATSAPP_OWNER_RECIPIENT": "919999999999",
            "WHATSAPP_OWNER_TEMPLATE_NAME": "owner_notice",
            "WHATSAPP_OWNER_TEMPLATE_LANGUAGE": "en",
        }

        with ExitStack() as stack:
            for name, value in settings_to_set.items():
                stack.enter_context(patch.object(settings, name, value))
            stack.enter_context(
                patch(
                    "app.services.owner_notification_service.httpx.AsyncClient",
                    return_value=client,
                )
            )
            result = await service.notify(MEMBERSHIP)

        self.assertEqual(result, ("whatsapp", "accepted"))
        body_parameters = client.payload["template"]["components"][0][
            "parameters"
        ]
        self.assertEqual(body_parameters[5]["text"], "INR 5999")

    async def test_whatsapp_missing_configuration_is_reported(self):
        service = OwnerNotificationService()

        with (
            patch.object(settings, "OWNER_NOTIFICATION_CHANNEL", "whatsapp"),
            patch.object(settings, "WHATSAPP_ACCESS_TOKEN", ""),
        ):
            with self.assertRaisesRegex(
                OwnerNotificationError,
                "WHATSAPP_ACCESS_TOKEN",
            ):
                await service.notify(MEMBERSHIP)

    async def test_registration_is_saved_when_owner_notification_fails(self):
        request = MembershipRegistrationRequest(
            name="Test Member",
            mobile_number="+919999999999",
            email="member@example.com",
            plan_id="personal-starter",
            location_id="bannimantap",
            batch_id="morning-a",
            whatsapp_consent=False,
        )
        save_membership = Mock()

        with (
            patch.object(settings, "OWNER_NOTIFICATION_CHANNEL", "whatsapp"),
            patch(
                "app.services.membership_service.google_sheets_service.append_membership",
                save_membership,
            ),
            patch(
                "app.services.membership_service.owner_notification_service.notify",
                new_callable=AsyncMock,
                side_effect=OwnerNotificationError("provider unavailable"),
            ),
            patch(
                "app.services.membership_service.generate_membership_id",
                return_value="TF-TEST123",
            ),
        ):
            result = await MembershipService().register_membership(request)

        self.assertEqual(result.owner_notification_status, "failed")
        self.assertEqual(result.owner_notification_channel, "whatsapp")
        save_membership.assert_called_once()
        self.assertEqual(save_membership.call_args.args[0]["membership_amount"], "5999")


if __name__ == "__main__":
    unittest.main()
