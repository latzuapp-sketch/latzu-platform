"""
Unit tests for datetime utilities.
"""

from datetime import UTC, datetime

import pytest

from packages.shared.utils.datetime import now_utc, parse_datetime, to_iso_string


@pytest.mark.unit
class TestDateTimeUtils:
    """Tests for datetime utilities."""

    def test_now_utc(self):
        """Test UTC now returns timezone-aware datetime."""
        now = now_utc()

        assert isinstance(now, datetime)
        assert now.tzinfo is not None
        assert now.tzinfo == UTC

    def test_parse_datetime_iso_format(self):
        """Test parsing ISO format datetime strings."""
        dt_str = "2024-10-02T10:30:00Z"
        dt = parse_datetime(dt_str)

        assert isinstance(dt, datetime)
        assert dt.year == 2024
        assert dt.month == 10
        assert dt.day == 2
        assert dt.hour == 10
        assert dt.minute == 30

    def test_parse_datetime_various_formats(self):
        """Test parsing various datetime formats."""
        test_cases = [
            "2024-10-02",
            "2024-10-02 10:30:00",
            "Oct 2, 2024",
            "2024/10/02",
        ]

        for dt_str in test_cases:
            dt = parse_datetime(dt_str)
            assert isinstance(dt, datetime)
            assert dt.tzinfo is not None  # Should be timezone-aware

    def test_parse_datetime_invalid_format(self):
        """Test parsing invalid datetime formats."""
        with pytest.raises(ValueError, match="Invalid datetime format"):
            parse_datetime("not-a-date")

    def test_to_iso_string(self):
        """Test converting datetime to ISO string."""
        dt = datetime(2024, 10, 2, 10, 30, 0, tzinfo=UTC)
        iso_str = to_iso_string(dt)

        assert isinstance(iso_str, str)
        assert "2024-10-02" in iso_str
        assert "10:30:00" in iso_str

    def test_round_trip_conversion(self):
        """Test datetime -> string -> datetime conversion."""
        original = now_utc()
        iso_str = to_iso_string(original)
        parsed = parse_datetime(iso_str)

        # Should be very close (microseconds might differ)
        assert abs((original - parsed).total_seconds()) < 1
