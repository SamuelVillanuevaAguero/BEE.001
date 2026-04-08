
from datetime import datetime

def parse_string_to_date(fecha_str: str):
    """
    Parse an ISO 8601 date string into a datetime object.

    Args:
        fecha_str (str): ISO 8601–formatted timestamp. Examples:
            - "2024-01-15T10:30:00Z"
            - "2024-01-15T10:30:00+00:00"

    Returns:
        datetime | None: A `datetime` object representing the parsed value,
        or `None` if `fecha_str` is empty or falsy.
    """
    if not fecha_str:
        return None
    return datetime.fromisoformat(fecha_str.replace("Z", "+00:00"))