from datetime import datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

from app.config import Settings
from app.risk import current_risk, evaluate


@pytest.mark.parametrize(
    "rain,water,duration,reference,expected",
    [
        (9.99, 1.49, 60, 2, "low"),
        (10, 0, 60, 2, "medium"),
        (25, 0, 60, 2, "high"),
        (0, 1.5, 60, 2, "medium"),
        (0, 2, 60, 2, "high"),
        (12.5, 0, 30, 2, "high"),
        (12.5, 0, 120, 2, "low"),
        (0, 2, 60, 4, "low"),
    ],
)
def test_thresholds_and_normalization(rain, water, duration, reference, expected):
    assert evaluate(rain, water, duration, reference, True, Settings()).level == expected


def test_custom_settings_and_reason():
    settings = Settings(rain_medium=7, rain_high=14)
    result = evaluate(14, 0.9, 60, 2, True, settings)
    assert result.level == "high"
    assert result.rain_rate == 14
    assert result.water_ratio == 0.45
    assert "mm/saat" in result.reason


def test_unknown_and_freshness_boundary():
    settings = Settings(freshness_minutes=90)
    now = datetime.now(timezone.utc)
    assert evaluate(50, 3, 60, 2, False, settings).level == "unknown"
    assert current_risk(True, None, "high", now, settings) == "unknown"
    assert current_risk(False, now, "high", now, settings) == "unknown"
    assert current_risk(True, now - timedelta(minutes=90), "high", now, settings) == "high"
    assert current_risk(True, now - timedelta(minutes=91), "high", now, settings) == "unknown"


def test_invalid_threshold_order():
    with pytest.raises(ValidationError):
        Settings(rain_medium=25, rain_high=25)
