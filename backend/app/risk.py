from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Literal

from .config import Settings

Risk = Literal["low", "medium", "high", "unknown"]


@dataclass(frozen=True)
class RiskResult:
    level: Risk
    reason: str
    rain_rate: float
    water_ratio: float


def evaluate(rain: float, water: float, duration: int, reference: float, connected: bool, settings: Settings) -> RiskResult:
    rate = rain * 60 / duration
    ratio = water / reference
    if not connected:
        return RiskResult("unknown", "İstasyon ölçüm kaydı sırasında çevrimdışı.", rate, ratio)

    if rate >= settings.rain_high or ratio >= settings.water_high:
        level = "high"
        rain_threshold, water_threshold = settings.rain_high, settings.water_high
    elif rate >= settings.rain_medium or ratio >= settings.water_medium:
        level = "medium"
        rain_threshold, water_threshold = settings.rain_medium, settings.water_medium
    else:
        return RiskResult("low", "Yağış hızı ve su seviyesi oranı orta risk eşiklerinin altında.", rate, ratio)

    causes = []
    if rate >= rain_threshold:
        causes.append(f"Yağış hızı {rate:.2f} mm/saat ≥ {rain_threshold:g} mm/saat")
    if ratio >= water_threshold:
        causes.append(f"Su seviyesi/referans oranı {ratio:.3f} ≥ {water_threshold:g}")
    return RiskResult(level, "; ".join(causes), rate, ratio)


def utc(value: datetime) -> datetime:
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


def current_risk(connected: bool, observed_at: datetime | None, level: Risk, now: datetime, settings: Settings) -> Risk:
    if not connected or observed_at is None:
        return "unknown"
    age = now - utc(observed_at)
    if not timedelta(0) <= age <= timedelta(minutes=settings.freshness_minutes):
        return "unknown"
    return level
