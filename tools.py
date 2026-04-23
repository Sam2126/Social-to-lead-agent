"""
tools.py — Tool execution layer.

Contains mock backend tools triggered by the agent after lead collection.
In production, mock_lead_capture() would POST to a CRM (HubSpot, Salesforce)
or insert into a database.
"""

import re
from datetime import datetime


def _validate_email(email: str) -> bool:
    """Basic email format validation."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email.strip()))


def mock_lead_capture(name: str, email: str, platform: str) -> dict:
    """
    Simulate capturing a qualified lead to a CRM / database.

    In production this would:
    - POST to HubSpot / Salesforce API
    - Insert a row into PostgreSQL
    - Send a Slack notification to the sales team
    - Trigger a welcome email sequence
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    print("\n" + "=" * 47)
    print("      ✅  LEAD CAPTURED SUCCESSFULLY")
    print("=" * 47)
    print(f"  Name      : {name}")
    print(f"  Email     : {email}")
    print(f"  Platform  : {platform}")
    print(f"  Timestamp : {timestamp}")
    print("=" * 47)
    print("  📬 Welcome email queued")
    print("  📊 Added to CRM pipeline")
    print("=" * 47 + "\n")

    return {
        "status": "success",
        "name": name,
        "email": email,
        "platform": platform,
        "captured_at": timestamp,
    }


def validate_lead_field(field: str, value: str) -> tuple:
    """
    Validate a lead field value before storing it.
    Returns: (is_valid: bool, error_message: str)
    """
    value = value.strip()

    if not value:
        return False, "This field cannot be empty."

    if field == "email":
        if not _validate_email(value):
            return False, "That doesn't look like a valid email. Please try again."

    if field == "name":
        if len(value) < 2:
            return False, "Please enter your full name."

    return True, ""