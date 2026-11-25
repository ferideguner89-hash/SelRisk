from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from .config import Settings
from .models import Alert, Measurement, RiskAssessment, Station
from .risk import current_risk, evaluate, utc
from .schemas import AlertOut, AssessmentOut, DashboardOut, MeasurementOut, OverviewOut, StationOut

DISPLAY_ZONE = ZoneInfo("Europe/Istanbul")


def measurement_out(row: Measurement) -> MeasurementOut:
    observed = utc(row.observed_at)
    local = observed.astimezone(DISPLAY_ZONE)
    return MeasurementOut(
        id=row.id, stationId=row.station_id, observedAt=observed,
        date=local.date(), time=local.strftime("%H:%M"),
        rain=row.rain, water=row.water, durationMinutes=row.duration_minutes,
    )


def assessment_out(row: RiskAssessment) -> AssessmentOut:
    return AssessmentOut(
        id=row.id, measurementId=row.measurement_id, stationId=row.measurement.station_id,
        observedAt=utc(row.measurement.observed_at), createdAt=utc(row.created_at),
        risk=row.level, reason=row.reason, rainRate=row.rain_rate, waterRatio=row.water_ratio,
    )


def alert_out(row: Alert, active: bool) -> AlertOut:
    local = utc(row.created_at).astimezone(DISPLAY_ZONE)
    return AlertOut(
        id=row.id, stationId=row.assessment.measurement.station_id, assessmentId=row.assessment_id,
        date=local.date(), time=local.strftime("%H:%M"), title=row.title,
        risk=row.assessment.level, active=active,
    )


def add_measurement(
    db: Session, station: Station, *, observed_at: datetime, rain: float,
    water: float, duration: int, now: datetime, settings: Settings, record_id: str | None = None,
) -> Measurement:
    result = evaluate(rain, water, duration, station.reference_water_m, station.connected, settings)
    row = Measurement(
        station=station, observed_at=observed_at, rain=rain, water=water, duration_minutes=duration,
    )
    if record_id is not None:
        row.id = record_id
    row.assessment = RiskAssessment(
        level=result.level, reason=result.reason, rain_rate=result.rain_rate,
        water_ratio=result.water_ratio, created_at=now,
    )
    if result.level in ("medium", "high"):
        label = {"medium": "Orta", "high": "Yüksek"}[result.level]
        row.assessment.alert = Alert(title=f"{station.name} · {label} risk", created_at=now)
    db.add(row)
    db.flush()
    return row


def ordered_measurements():
    return select(Measurement).order_by(Measurement.observed_at, Measurement.id)


def station_states(db: Session, now: datetime, settings: Settings):
    latest = (
        select(Measurement)
        .distinct(Measurement.station_id)
        .order_by(Measurement.station_id, Measurement.observed_at.desc())
        .subquery()
    )
    query = (
        select(Station, latest.c.observed_at, RiskAssessment.level, RiskAssessment.id)
        .options(joinedload(Station.region))
        .outerjoin(latest, latest.c.station_id == Station.id)
        .outerjoin(RiskAssessment, RiskAssessment.measurement_id == latest.c.id)
        .order_by(Station.id)
    )
    stations = []
    active_assessments = set()
    for station, observed, level, assessment_id in db.execute(query):
        risk = current_risk(station.connected, observed, level or "unknown", now, settings)
        if risk in ("medium", "high") and assessment_id:
            active_assessments.add(assessment_id)
        stations.append(StationOut(
            id=station.id, regionId=station.region_id, region=station.region.name, name=station.name,
            position=(station.latitude, station.longitude), referenceWater=station.reference_water_m,
            connected=station.connected, risk=risk,
        ))
    return stations, active_assessments


def alerts_out(db: Session, active_assessments: set[str], station_id: str | None = None):
    query = (
        select(Alert)
        .options(joinedload(Alert.assessment).joinedload(RiskAssessment.measurement))
        .order_by(Alert.created_at.desc(), Alert.id)
    )
    if station_id is not None:
        query = query.join(Alert.assessment).join(RiskAssessment.measurement).where(Measurement.station_id == station_id)
    return [alert_out(row, row.assessment_id in active_assessments) for row in db.scalars(query)]


def dashboard(stations: list[StationOut], measurements: list[MeasurementOut], active_count: int) -> DashboardOut:
    day = measurements[-1].date if measurements else None
    recent = [item for item in measurements if item.date == day]
    return DashboardOut(
        latestDate=day, maxRain=max((row.rain for row in recent), default=None),
        maxWater=max((row.water for row in recent), default=None),
        activeAlerts=active_count, monitoredRegions=len({station.regionId for station in stations}),
    )


def overview(db: Session, now: datetime, settings: Settings) -> OverviewOut:
    stations, active = station_states(db, now, settings)
    measurements = [measurement_out(row) for row in db.scalars(ordered_measurements())]
    return OverviewOut(
        stations=stations, measurements=measurements, warnings=alerts_out(db, active),
        summary=dashboard(stations, measurements, len(active)),
    )
