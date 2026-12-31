import logging
import re
from typing import Any

import httpx
from starlette.concurrency import run_in_threadpool

from app.core.config import settings
from app.core.exceptions import AppException
from app.services.google_sheets_service import google_sheets_service


logger = logging.getLogger(__name__)


class OwnerNotificationError(Exception):
    """Raised when a configured owner notification cannot be submitted."""


class OwnerNotificationService:
    async def notify(
        self,
        membership: dict[str, Any],
    ) -> tuple[str, str]:
        channel = settings.OWNER_NOTIFICATION_CHANNEL
        if channel == "manual":
            return channel, "manual"
        if channel == "disabled":
            return channel, "disabled"

        if channel == "email":
            await self._send_email(membership)
        elif channel == "whatsapp":
            await self._send_whatsapp(membership)

        return channel, "accepted"

    @staticmethod
    async def _send_email(membership: dict[str, Any]) -> None:
        membership_id = membership["membership_id"]
        subject = f"Titanium Fitness membership enquiry - {membership_id}"
        body = "\n".join(
            [
                "A new membership enquiry was registered.",
                "",
                f"Membership ID: {membership_id}",
                f"Customer: {membership['customer_name']}",
                f"Mobile: {membership['mobile_number']}",
                f"Email: {membership['email'] or 'Not provided'}",
                f"Plan: {membership['membership_type']}",
                f"Amount: {membership['currency']} {membership['membership_amount']}",
                f"Location ID: {membership['location_id']}",
                f"Batch ID: {membership['batch_id']}",
                "Payment status: pending; no online payment was collected.",
            ]
        )

        logger.info(
            "Owner email notification submission started | membership_id=%s",
            membership_id,
        )
        try:
            await run_in_threadpool(
                google_sheets_service.send_owner_email,
                subject,
                body,
            )
        except AppException as error:
            upstream_error_code = "UNSPECIFIED"
            if isinstance(error.details, dict):
                candidate = error.details.get("upstream_error_code")
                if isinstance(candidate, str) and re.fullmatch(
                    r"[A-Z0-9_]{1,64}",
                    candidate,
                ):
                    upstream_error_code = candidate
            logger.error(
                "Owner email notification submission failed | membership_id=%s | error_code=%s | upstream_error_code=%s",
                membership_id,
                error.error_code,
                upstream_error_code,
            )
            raise OwnerNotificationError(
                "Google Apps Script could not submit the owner email."
            ) from error
        logger.info(
            "Owner email notification accepted by Apps Script | membership_id=%s",
            membership_id,
        )

    @staticmethod
    async def _send_whatsapp(membership: dict[str, Any]) -> None:
        required_settings = {
            "WHATSAPP_ACCESS_TOKEN": settings.WHATSAPP_ACCESS_TOKEN,
            "WHATSAPP_PHONE_NUMBER_ID": settings.WHATSAPP_PHONE_NUMBER_ID,
            "WHATSAPP_API_VERSION": settings.WHATSAPP_API_VERSION,
            "WHATSAPP_OWNER_RECIPIENT": settings.WHATSAPP_OWNER_RECIPIENT,
            "WHATSAPP_OWNER_TEMPLATE_NAME": settings.WHATSAPP_OWNER_TEMPLATE_NAME,
        }
        missing_settings = [
            name for name, value in required_settings.items() if not value
        ]
        if missing_settings:
            raise OwnerNotificationError(
                "Missing WhatsApp settings: " + ", ".join(missing_settings)
            )
        if not re.fullmatch(r"\d{8,15}", settings.WHATSAPP_OWNER_RECIPIENT):
            raise OwnerNotificationError(
                "WHATSAPP_OWNER_RECIPIENT must be digits in international format."
            )
        if not re.fullmatch(r"v\d+\.\d+", settings.WHATSAPP_API_VERSION):
            raise OwnerNotificationError(
                "WHATSAPP_API_VERSION must use the Meta version format, e.g. v23.0."
            )

        parameters = [
            membership["membership_id"],
            membership["customer_name"],
            membership["mobile_number"],
            membership["email"] or "Not provided",
            membership["membership_type"],
            f"{membership['currency']} {membership['membership_amount']}",
            membership["location_id"],
            membership["batch_id"],
        ]
        payload = {
            "messaging_product": "whatsapp",
            "to": settings.WHATSAPP_OWNER_RECIPIENT,
            "type": "template",
            "template": {
                "name": settings.WHATSAPP_OWNER_TEMPLATE_NAME,
                "language": {"code": settings.WHATSAPP_OWNER_TEMPLATE_LANGUAGE},
                "components": [
                    {
                        "type": "body",
                        "parameters": [
                            {"type": "text", "text": value}
                            for value in parameters
                        ],
                    }
                ],
            },
        }
        endpoint = (
            f"https://graph.facebook.com/{settings.WHATSAPP_API_VERSION}/"
            f"{settings.WHATSAPP_PHONE_NUMBER_ID}/messages"
        )

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.post(
                    endpoint,
                    headers={
                        "Authorization": f"Bearer {settings.WHATSAPP_ACCESS_TOKEN}",
                        "Content-Type": "application/json",
                    },
                    json=payload,
                )
                response.raise_for_status()
                result = response.json()
        except httpx.HTTPStatusError as error:
            logger.error(
                "WhatsApp API rejected owner notification | status=%s membership_id=%s",
                error.response.status_code,
                membership["membership_id"],
            )
            raise OwnerNotificationError(
                f"WhatsApp Cloud API returned HTTP {error.response.status_code}."
            ) from error
        except (httpx.RequestError, ValueError) as error:
            raise OwnerNotificationError(
                "WhatsApp Cloud API did not accept the owner notification."
            ) from error

        if not isinstance(result, dict) or not result.get("messages"):
            logger.error(
                "WhatsApp API returned no message receipt | membership_id=%s",
                membership["membership_id"],
            )
            raise OwnerNotificationError(
                "WhatsApp Cloud API returned an invalid send response."
            )


owner_notification_service = OwnerNotificationService()
