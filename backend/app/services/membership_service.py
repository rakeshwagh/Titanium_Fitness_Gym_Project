from calendar import monthrange
from datetime import date
from decimal import Decimal

from starlette.concurrency import run_in_threadpool

from app.core.config import settings
from app.core.exceptions import AppException
from app.core.logging import get_logger
from app.schemas.membership import (
    MembershipRegistrationRequest,
    MembershipRegistrationResponse,
    MembershipPlanResponse,
    PaymentStatus,
    RegistrationStatus,
)
from app.services.membership_plans import (
    get_all_membership_plans,
    get_membership_plan,
)
from app.services.google_sheets_service import google_sheets_service
from app.services.owner_notification_service import (
    OwnerNotificationError,
    owner_notification_service,
)
from app.utils.membership_id import generate_membership_id


logger = get_logger(__name__)


def _add_months(start_date: date, months: int) -> date:
    """Add calendar months while keeping the date valid."""
    month_index = start_date.month - 1 + months

    year = start_date.year + month_index // 12
    month = month_index % 12 + 1

    day = min(start_date.day, monthrange(year, month)[1])

    return date(year, month, day)


class MembershipService:

    @staticmethod
    def get_available_plans() -> list[MembershipPlanResponse]:
        return get_all_membership_plans()

    async def register_membership(
        self,
        request: MembershipRegistrationRequest,
    ) -> MembershipRegistrationResponse:

        # 1. Validate the selected plan
        plan = get_membership_plan(request.plan_id)

        if not plan:
            raise AppException(
                message="Selected membership plan is not available.",
                error_code="INVALID_MEMBERSHIP_PLAN",
                status_code=400,
            )

        if plan.amount <= Decimal("0"):
            raise AppException(
                message="Membership plan is not configured correctly.",
                error_code="INVALID_PLAN_AMOUNT",
                status_code=500,
            )

        # 2. Generate membership details
        membership_id = generate_membership_id()

        today = date.today()
        end_date = _add_months(today, plan.duration_months)

        # 3. Prepare backend-controlled data
        membership_data = {
            "membership_id": membership_id,
            "customer_name": request.name,
            "mobile_number": request.mobile_number,
            "email": str(request.email) if request.email else "",
            "membership_type": plan.plan_name,
            "membership_amount": str(plan.amount),
            "currency": plan.currency,
            "payment_status": PaymentStatus.DEMO_COMPLETED.value,
            "registration_status": RegistrationStatus.ACTIVE.value,
            "membership_start_date": today.isoformat(),
            "membership_end_date": end_date.isoformat(),
            "registration_date": today.isoformat(),
            "location_id": request.location_id,
            "batch_id": request.batch_id,
            "whatsapp_consent": request.whatsapp_consent,
        }

        # 4. Store membership in Google Sheets
        # Google Sheets client is synchronous, so run it in a thread.
        try:
            await run_in_threadpool(
                google_sheets_service.append_membership,
                membership_data,
            )
        except AppException:
            raise
        except Exception:
            logger.exception(
                "Membership storage failed. Membership ID: %s",
                membership_id,
            )
            raise AppException(
                message="Unable to save membership. Please try again.",
                error_code="MEMBERSHIP_STORAGE_FAILED",
                status_code=503,
            )

        logger.info(
            "Membership registered successfully. Membership ID: %s",
            membership_id,
        )

        try:
            notification_channel, notification_status = (
                await owner_notification_service.notify(membership_data)
            )
        except OwnerNotificationError as error:
            notification_channel = settings.OWNER_NOTIFICATION_CHANNEL
            notification_status = "failed"
            logger.error(
                "Owner notification failed | channel=%s membership_id=%s reason=%s",
                notification_channel,
                membership_id,
                error,
            )

        return MembershipRegistrationResponse(
            membership_id=membership_id,
            customer_name=request.name,
            membership_type=plan.plan_name,
            membership_amount=plan.amount,
            currency=plan.currency,
            payment_status=PaymentStatus.DEMO_COMPLETED,
            registration_status=RegistrationStatus.ACTIVE,
            message="Membership registered successfully.",
            owner_notification_channel=notification_channel,
            owner_notification_status=notification_status,
        )

membership_service = MembershipService()