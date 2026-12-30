from datetime import date
from decimal import Decimal
from enum import Enum
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
)


class PaymentStatus(str, Enum):
    PENDING = "pending"
    DEMO_COMPLETED = "demo_completed"


class RegistrationStatus(str, Enum):
    PENDING = "pending"
    ACTIVE = "active"
    CANCELLED = "cancelled"


PlanId = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=50,
        pattern=r"^[a-z0-9_-]+$",
    ),
]

CustomerName = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=2,
        max_length=100,
    ),
]

MobileNumber = Annotated[
    str,
    StringConstraints(
        pattern=r"^\+[1-9]\d{7,14}$",
    ),
]


class MembershipRegistrationRequest(BaseModel):
    """Customer membership registration input."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    name: CustomerName

    mobile_number: MobileNumber

    email: EmailStr | None = None

    plan_id: PlanId

    location_id: PlanId

    batch_id: PlanId

    whatsapp_consent: bool = False


class MembershipRegistrationResponse(BaseModel):
    """Membership registration API response."""

    membership_id: str

    customer_name: str

    membership_type: str

    membership_amount: Decimal

    currency: str = "INR"

    payment_status: PaymentStatus

    registration_status: RegistrationStatus

    message: str

    owner_notification_channel: Literal[
        "manual",
        "disabled",
        "email",
        "whatsapp",
    ]

    owner_notification_status: Literal[
        "manual",
        "disabled",
        "accepted",
        "failed",
    ]


class MembershipPlanResponse(BaseModel):
    """Available membership plan."""

    plan_id: PlanId

    plan_name: str

    amount: Decimal

    currency: str = "INR"

    duration_months: int = Field(gt=0)


class MembershipDetailsResponse(BaseModel):
    """Membership lookup response."""

    membership_id: str

    customer_name: str

    membership_type: str

    membership_amount: Decimal

    currency: str = "INR"

    payment_status: PaymentStatus

    registration_status: RegistrationStatus

    membership_start_date: date | None = None

    membership_end_date: date | None = None
