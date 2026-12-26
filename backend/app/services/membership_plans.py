from decimal import Decimal

from app.schemas.membership import MembershipPlanResponse


# Add the gym's actual membership plans here.
# The frontend should receive these plans through the API.
MEMBERSHIP_PLANS: dict[str, MembershipPlanResponse] = {
    "3-month": MembershipPlanResponse(
        plan_id="3-month",
        plan_name="Quarterly",
        amount=Decimal("4500"),
        currency="INR",
        duration_months=3,
    ),
    "6-month": MembershipPlanResponse(
        plan_id="6-month",
        plan_name="Half Yearly",
        amount=Decimal("8000"),
        currency="INR",
        duration_months=6,
    ),
}


def get_membership_plan(
    plan_id: str,
) -> MembershipPlanResponse | None:
    return MEMBERSHIP_PLANS.get(plan_id)


def get_all_membership_plans() -> list[MembershipPlanResponse]:
    return list(MEMBERSHIP_PLANS.values())