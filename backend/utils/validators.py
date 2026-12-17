import re
from datetime import datetime


EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
PHONE_REGEX = re.compile(r"^[+\d\s()-]{7,20}$")


def validate_required(data, fields):
    missing = [f for f in fields if data.get(f) is None or str(data.get(f)).strip() == ""]
    if missing:
        return f"Missing required fields: {', '.join(missing)}"
    return None


def is_valid_email(email):
    return bool(email and EMAIL_REGEX.match(str(email).strip()))


def is_valid_phone(phone):
    return bool(phone and PHONE_REGEX.match(str(phone).strip()))


def is_valid_password(password):
    return bool(password and len(str(password)) >= 8)


def parse_positive_float(value, field_name="amount"):
    try:
        num = float(value)
        if num <= 0:
            return None, f"{field_name} must be greater than zero."
        return round(num, 2), None
    except (TypeError, ValueError):
        return None, f"Invalid {field_name}."


def parse_date(value):
    try:
        return datetime.strptime(str(value).strip(), "%Y-%m-%d").date(), None
    except (ValueError, TypeError):
        return None, "Invalid date format. Expected YYYY-MM-DD."
