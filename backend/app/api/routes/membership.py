from fastapi import APIRouter, status

from app.schemas.common import APIResponse
from app.schemas.membership import (
    MembershipPlanResponse,
    MembershipRegistrationRequest,
    MembershipRegistrationResponse,
)
from app.services.membership_service import membership_service


router = APIRouter(
    prefix="/memberships",
    tags=["Memberships"],
)


@router.get(
    "/plans",
    response_model=APIResponse[list[MembershipPlanResponse]],
)
async def get_membership_plans():
    plans = membership_service.get_available_plans()

    return APIResponse(
        message="Membership plans retrieved successfully.",
        data=plans,
    )


@router.post(
    "/register",
    response_model=APIResponse[MembershipRegistrationResponse],
    status_code=status.HTTP_201_CREATED,
)
async def register_membership(
    request: MembershipRegistrationRequest,
):
    result = await membership_service.register_membership(request)

    return APIResponse(
        message="Membership registered successfully.",
        data=result,
    )