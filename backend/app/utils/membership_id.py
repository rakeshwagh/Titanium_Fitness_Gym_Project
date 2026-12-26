from datetime import datetime, timezone
from uuid import uuid4


def generate_membership_id() -> str:
    """
    Generate a unique membership ID.

    Example: GYM-20261224-A1B2C3D4
    """
    date_part = datetime.now(timezone.utc).strftime("%Y%m%d")
    unique_part = uuid4().hex[:8].upper()

    return f"GYM-{date_part}-{unique_part}"