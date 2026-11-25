from datetime import date, datetime, timezone

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, FiniteFloat, field_validator

from .risk import Risk


class MeasurementInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    observedAt: AwareDatetime
    rain: FiniteFloat = Field(ge=0, le=10000, strict=True)
    water: FiniteFloat = Field(ge=0, le=1000, strict=True)
    durationMinutes: int = Field(ge=1, le=1440, strict=True)

    @field_validator("observedAt", mode="before")
    @classmethod
    def require_iso_timestamp(cls, value):
        if not isinstance(value, str) or len(value) < 17 or value[10] != "T":
            raise ValueError("ISO 8601 biçiminde, saat dilimi içeren ölçüm zamanı girin.")
        return value

    @field_validator("observedAt")
    @classmethod
    def validate_observation_time(cls, value):
        if not datetime(1970, 1, 1, tzinfo=timezone.utc) <= value <= datetime.now(timezone.utc):
            raise ValueError("Ölçüm zamanı 1970-01-01 UTC ile şimdiki zaman arasında olmalıdır.")
        return value


class RegionOut(BaseModel):
    id: str
    name: str


class StationOut(BaseModel):
    id: str
    regionId: str
    region: str
    name: str
    position: tuple[float, float]
    referenceWater: float
    connected: bool
    risk: Risk


class MeasurementOut(BaseModel):
    id: str
    stationId: str
    observedAt: datetime
    date: date
    time: str
    rain: float
    water: float
    durationMinutes: int


class AssessmentOut(BaseModel):
    id: str
    measurementId: str
    stationId: str
    observedAt: datetime
    createdAt: datetime
    risk: Risk
    reason: str
    rainRate: float
    waterRatio: float


class AlertOut(BaseModel):
    id: str
    stationId: str
    assessmentId: str
    date: date
    time: str
    title: str
    risk: Risk
    active: bool


class DashboardOut(BaseModel):
    latestDate: date | None
    maxRain: float | None
    maxWater: float | None
    activeAlerts: int
    monitoredRegions: int


class OverviewOut(BaseModel):
    stations: list[StationOut]
    measurements: list[MeasurementOut]
    warnings: list[AlertOut]
    summary: DashboardOut


class CreatedOut(BaseModel):
    measurement: MeasurementOut
    assessment: AssessmentOut
    alert: AlertOut | None
