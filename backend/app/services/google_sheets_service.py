import logging
import re
from datetime import date, datetime
from decimal import Decimal
from typing import Any

import httpx

from app.core.config import settings
from app.core.exceptions import AppException


logger = logging.getLogger(__name__)

HEADERS = [
    "Membership_id",
    "Customer_name",
    "Mobile_number",
    "Email",
    "Membership_type",
    "Membership_amount",
    "Currency",
    "Payment_status",
    "Registration_status",
    "Membership_start_date",
    "Membership_end_date",
    "Registration_date",
    "Whatsapp_consent",
    "Location_id",
    "Batch_id",
]


class GoogleSheetsService:
    """Access membership rows through a Google Apps Script web app."""

    def _request(
        self,
        action: str,
        data: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        if not settings.GOOGLE_APPS_SCRIPT_URL or not settings.GOOGLE_APPS_SCRIPT_SECRET:
            raise AppException(
                message="Google Sheets is not configured",
                error_code="GOOGLE_SHEETS_NOT_CONFIGURED",
                status_code=503,
            )

        payload = {
            "secret": settings.GOOGLE_APPS_SCRIPT_SECRET,
            "action": action,
            "data": data or {},
        }

        try:
            with httpx.Client(timeout=15.0, follow_redirects=True) as client:
                response = client.post(
                    settings.GOOGLE_APPS_SCRIPT_URL,
                    json=payload,
                )
                response.raise_for_status()
                result = response.json()
        except (httpx.HTTPError, ValueError):
            logger.exception("Google Apps Script request failed | action=%s", action)
            raise AppException(
                message="Google Sheets is temporarily unavailable",
                error_code="GOOGLE_SHEETS_TEMPORARILY_UNAVAILABLE",
                status_code=503,
            ) from None

        if not isinstance(result, dict) or not result.get("success"):
            upstream_error_code = (
                result.get("error_code")
                if isinstance(result, dict)
                else None
            )
            if not isinstance(upstream_error_code, str) or not re.fullmatch(
                r"[A-Z0-9_]{1,64}",
                upstream_error_code,
            ):
                upstream_error_code = "UNSPECIFIED"
            logger.error(
                "Google Apps Script rejected request | action=%s | upstream_error_code=%s",
                action,
                upstream_error_code,
            )
            raise AppException(
                message="Google Sheets operation failed",
                error_code="GOOGLE_SHEETS_REQUEST_FAILED",
                status_code=503,
                details={"upstream_error_code": upstream_error_code},
            )

        return result

    @staticmethod
    def _serialize_value(value: Any) -> Any:
        if value is None:
            return ""
        if isinstance(value, (date, datetime)):
            return value.isoformat()
        if isinstance(value, Decimal):
            return str(value)
        if isinstance(value, bool):
            return str(value).lower()
        if hasattr(value, "value"):
            return value.value
        return str(value)

    def _serialize_membership(
        self,
        membership: dict[str, Any],
    ) -> dict[str, Any]:
        return {
            header.lower(): self._serialize_value(membership.get(header.lower()))
            for header in HEADERS
        }

    def append_membership(self, membership: dict[str, Any]) -> None:
        self._request(
            "append_membership",
            {"membership": self._serialize_membership(membership)},
        )
        logger.info("Membership record inserted successfully")

    def send_owner_email(self, subject: str, body: str) -> None:
        self._request(
            "send_owner_email",
            {"subject": subject, "body": body},
        )

    def get_all_memberships(self) -> list[dict[str, Any]]:
        result = self._request("get_memberships")
        records = result.get("memberships")
        if not isinstance(records, list):
            raise AppException(
                message="Google Sheets returned an invalid response",
                error_code="GOOGLE_SHEETS_INVALID_RESPONSE",
                status_code=503,
            )
        return records

    def get_membership_by_id(
        self,
        membership_id: str,
    ) -> dict[str, Any] | None:
        return next(
            (
                record
                for record in self.get_all_memberships()
                if record.get("membership_id") == membership_id
            ),
            None,
        )

    def update_membership(
        self,
        membership_id: str,
        updates: dict[str, Any],
    ) -> bool:
        result = self._request(
            "update_membership",
            {
                "membership_id": membership_id,
                "updates": {
                    key: self._serialize_value(value)
                    for key, value in updates.items()
                    if key in {header.lower() for header in HEADERS}
                    and key != "membership_id"
                },
            },
        )
        return bool(result.get("updated"))

    def delete_membership(self, membership_id: str) -> bool:
        result = self._request(
            "delete_membership",
            {"membership_id": membership_id},
        )
        return bool(result.get("deleted"))


google_sheets_service = GoogleSheetsService()
