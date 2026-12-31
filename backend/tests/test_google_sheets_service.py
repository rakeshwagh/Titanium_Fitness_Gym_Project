import unittest
from datetime import date
from decimal import Decimal

from app.services.google_sheets_service import HEADERS, GoogleSheetsService


class GoogleSheetsServiceTests(unittest.TestCase):
    def test_membership_payload_uses_lowercase_keys_for_title_case_sheet_headers(self):
        membership = {
            "membership_id": "TF-123",
            "customer_name": "Member Name",
            "mobile_number": "+919999999999",
            "email": "member@example.com",
            "membership_amount": Decimal("5999"),
            "payment_status": "pending",
            "registration_date": date(2026, 12, 31),
            "whatsapp_consent": False,
        }

        payload = GoogleSheetsService()._serialize_membership(membership)

        self.assertEqual(set(payload), {header.lower() for header in HEADERS})
        self.assertEqual(payload["membership_id"], "TF-123")
        self.assertEqual(payload["customer_name"], "Member Name")
        self.assertEqual(payload["membership_amount"], "5999")
        self.assertEqual(payload["registration_date"], "2026-12-31")
        self.assertEqual(payload["whatsapp_consent"], "false")


if __name__ == "__main__":
    unittest.main()
