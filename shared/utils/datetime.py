"""Datetime utilities for consistent timezone handling."""

from datetime import UTC, datetime

from dateutil import parser


def now_utc() -> datetime:
    """Get current UTC datetime."""
    return datetime.now(UTC)


def parse_datetime(dt_str: str) -> datetime:
    """Parse datetime string in various formats."""
    if not dt_str:
        return None
    try:
        # Try ISO format first
        if "Z" in dt_str or "+" in dt_str or dt_str.count("-") > 2:
            return datetime.fromisoformat(dt_str.replace("Z", "+00:00"))
        # Use dateutil parser for other formats
        dt = parser.parse(dt_str)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=UTC)
        return dt
    except (ValueError, parser.ParserError) as e:
        raise ValueError(f"Invalid datetime format: {dt_str}") from e


def format_datetime(dt: datetime) -> str:
    """Format datetime to ISO string."""
    if not dt:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=UTC)
    return dt.isoformat()


def to_iso_string(dt: datetime) -> str:
    """Alias for format_datetime."""
    return format_datetime(dt)


def utc_now_str() -> str:
    """Get current UTC datetime as ISO string."""
    return now_utc().isoformat()
