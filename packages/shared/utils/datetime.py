"""DateTime utilities."""

from datetime import UTC, datetime

from dateutil import parser


def now_utc() -> datetime:
    """
    Get current UTC datetime with timezone info.

    Returns:
        datetime: Current UTC datetime
    """
    return datetime.now(UTC)


def parse_datetime(dt_str: str) -> datetime:
    """
    Parse datetime string to datetime object.

    Args:
        dt_str: DateTime string in various formats

    Returns:
        datetime: Parsed datetime with timezone

    Raises:
        ValueError: If datetime string cannot be parsed
    """
    try:
        dt = parser.parse(dt_str)
        # Ensure timezone awareness
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=UTC)
        return dt
    except Exception as e:
        raise ValueError(f"Invalid datetime format: {dt_str}") from e


def to_iso_string(dt: datetime) -> str:
    """
    Convert datetime to ISO 8601 string.

    Args:
        dt: Datetime object

    Returns:
        str: ISO 8601 formatted string
    """
    return dt.isoformat()
