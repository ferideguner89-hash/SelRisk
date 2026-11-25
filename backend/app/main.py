from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.orm import Session, joinedload

from .config import Settings, get_settings
from .database import get_db
from .models import Measurement, Region, RiskAssessment, Station
from .schemas import (
    AlertOut, AssessmentOut, CreatedOut, DashboardOut, MeasurementInput, MeasurementOut,
    OverviewOut, RegionOut, StationOut,
)
from .service import (
    add_measurement, alert_out, alerts_out, assessment_out, dashboard, measurement_out,
    ordered_measurements, overview, station_states,
)

app = FastAPI(title="SelRisk API", version="1.0.0", description="Eğitim amaçlı sel riski simülasyonu ve ölçüm kayıtları.")
app.add_middleware(
    CORSMiddleware, allow_origins=get_settings().origins, allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)
api = APIRouter(prefix="/api/v1")
DB = Annotated[Session, Depends(get_db)]
Config = Annotated[Settings, Depends(get_settings)]


@app.exception_handler(OperationalError)
async def database_unavailable(_request, _error):
    return JSONResponse(status_code=503, content={"detail": "Veritabanına şu anda erişilemiyor."})


@app.exception_handler(RequestValidationError)
async def invalid_request(_request, error):
    details = [{key: item[key] for key in ("loc", "msg", "type")} for item in error.errors()]
    return JSONResponse(status_code=422, content={"detail": details})


def get_station(db: Session, station_id: str, *, lock: bool = False) -> Station:
    query = select(Station).where(Station.id == station_id)
    station = db.scalar(query.with_for_update() if lock else query)
    if station is None:
        raise HTTPException(404, "İstasyon bulunamadı.")
    return station


@api.get("/regions", response_model=list[RegionOut])
def list_regions(db: DB):
    return [RegionOut(id=row.id, name=row.name) for row in db.scalars(select(Region).order_by(Region.name))]


@api.get("/stations", response_model=list[StationOut])
def list_stations(db: DB, settings: Config):
    return station_states(db, datetime.now(timezone.utc), settings)[0]


@api.get("/stations/{station_id}/measurements", response_model=list[MeasurementOut])
def station_history(station_id: str, db: DB):
    get_station(db, station_id)
    query = ordered_measurements().where(Measurement.station_id == station_id)
    return [measurement_out(row) for row in db.scalars(query)]


@api.post("/stations/{station_id}/measurements", response_model=CreatedOut, status_code=201)
def record_measurement(station_id: str, payload: MeasurementInput, db: DB, settings: Config):
    station = get_station(db, station_id, lock=True)
    now = datetime.now(timezone.utc)
    try:
        row = add_measurement(
            db, station, observed_at=payload.observedAt, rain=payload.rain, water=payload.water,
            duration=payload.durationMinutes, now=now, settings=settings,
        )
        alert = row.assessment.alert
        active = alert is not None and row.assessment.id in station_states(db, now, settings)[1]
        result = CreatedOut(
            measurement=measurement_out(row), assessment=assessment_out(row.assessment),
            alert=alert_out(alert, active) if alert else None,
        )
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if getattr(exc.orig, "sqlstate", None) == "23505":
            raise HTTPException(409, "Bu istasyon ve zaman için bir ölçüm zaten var.") from exc
        raise
    return result


@api.get("/alerts", response_model=list[AlertOut])
def list_alerts(db: DB, settings: Config, station_id: str | None = None):
    db.execute(text("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ"))
    if station_id is not None:
        get_station(db, station_id)
    _, active = station_states(db, datetime.now(timezone.utc), settings)
    return alerts_out(db, active, station_id)


@api.get("/risk-assessments", response_model=list[AssessmentOut])
def list_assessments(db: DB, station_id: str | None = None):
    query = select(RiskAssessment).join(RiskAssessment.measurement).options(joinedload(RiskAssessment.measurement))
    if station_id is not None:
        get_station(db, station_id)
        query = query.where(Measurement.station_id == station_id)
    query = query.order_by(Measurement.observed_at.desc(), RiskAssessment.id)
    return [assessment_out(row) for row in db.scalars(query)]


@api.get("/dashboard", response_model=DashboardOut)
def dashboard_summary(db: DB, settings: Config):
    db.execute(text("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ"))
    stations, active = station_states(db, datetime.now(timezone.utc), settings)
    measurements = [measurement_out(row) for row in db.scalars(ordered_measurements())]
    return dashboard(stations, measurements, len(active))


@api.get("/overview", response_model=OverviewOut)
def monitoring_overview(db: DB, settings: Config):
    db.execute(text("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ"))
    return overview(db, datetime.now(timezone.utc), settings)


app.include_router(api)
