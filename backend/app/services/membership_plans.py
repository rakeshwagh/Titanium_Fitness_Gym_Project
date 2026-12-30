from decimal import Decimal

from app.schemas.membership import MembershipPlanResponse


# Add the gym's actual membership plans here.
# The frontend should receive these plans through the API.
MEMBERSHIP_PLANS: dict[str, MembershipPlanResponse] = {
    "personal-starter": MembershipPlanResponse(
        plan_id="personal-starter",
        plan_name="Personal Training - Starter",
        amount=Decimal("5999"),
        currency="INR",
        duration_months=1,
    ),
    "personal-popular": MembershipPlanResponse(
        plan_id="personal-popular",
        plan_name="Personal Training - Popular",
        amount=Decimal("9499"),
        currency="INR",
        duration_months=2,
    ),
    "personal-premium": MembershipPlanResponse(
        plan_id="personal-premium",
        plan_name="Personal Training - Premium",
        amount=Decimal("14999"),
        currency="INR",
        duration_months=3,
    ),
    "personal-elite": MembershipPlanResponse(
        plan_id="personal-elite",
        plan_name="Personal Training - Elite",
        amount=Decimal("18999"),
        currency="INR",
        duration_months=4,
    ),
    "day-pass": MembershipPlanResponse(
        plan_id="day-pass",
        plan_name="Day Pass",
        amount=Decimal("200"),
        currency="INR",
        duration_months=1,
    ),
    "week-pass": MembershipPlanResponse(
        plan_id="week-pass",
        plan_name="Week Pass",
        amount=Decimal("899"),
        currency="INR",
        duration_months=1,
    ),
    "cardio-1-month": MembershipPlanResponse(
        plan_id="cardio-1-month",
        plan_name="Cardio Included - Monthly",
        amount=Decimal("1999"),
        currency="INR",
        duration_months=1,
    ),
    "cardio-3-month": MembershipPlanResponse(
        plan_id="cardio-3-month",
        plan_name="Cardio Included - Quarterly",
        amount=Decimal("5499"),
        currency="INR",
        duration_months=3,
    ),
    "cardio-6-month": MembershipPlanResponse(
        plan_id="cardio-6-month",
        plan_name="Cardio Included - Half Yearly",
        amount=Decimal("8499"),
        currency="INR",
        duration_months=6,
    ),
    "cardio-12-month": MembershipPlanResponse(
        plan_id="cardio-12-month",
        plan_name="Cardio Included - Annual",
        amount=Decimal("11999"),
        currency="INR",
        duration_months=12,
    ),
    "gym-1-month": MembershipPlanResponse(
        plan_id="gym-1-month",
        plan_name="Without Cardio - Monthly",
        amount=Decimal("1499"),
        currency="INR",
        duration_months=1,
    ),
    "gym-3-month": MembershipPlanResponse(
        plan_id="gym-3-month",
        plan_name="Without Cardio - Quarterly",
        amount=Decimal("3999"),
        currency="INR",
        duration_months=3,
    ),
    "gym-6-month": MembershipPlanResponse(
        plan_id="gym-6-month",
        plan_name="Without Cardio - Half Yearly",
        amount=Decimal("6499"),
        currency="INR",
        duration_months=6,
    ),
    "gym-12-month": MembershipPlanResponse(
        plan_id="gym-12-month",
        plan_name="Without Cardio - Annual",
        amount=Decimal("9999"),
        currency="INR",
        duration_months=12,
    ),
}


def get_membership_plan(
    plan_id: str,
) -> MembershipPlanResponse | None:
    return MEMBERSHIP_PLANS.get(plan_id)


def get_all_membership_plans() -> list[MembershipPlanResponse]:
    return list(MEMBERSHIP_PLANS.values())