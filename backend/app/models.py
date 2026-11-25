from datetime import datetime
from uuid import uuid4

from sqlalchemy import Boolean, CheckConstraint, DateTime, Float, ForeignKey, Index, String, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def record_id() -> str:
    return str(uuid4())


class Base(DeclarativeBase):
    pass


class Region(Base):
    __tablename__ = "regions"

    id: Mapped[str] = mapped_column(String(40), primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True)

    stations: Mapped[list["Station"]] = relationship(back_populates="region")


class Station(Base):
    __tablename__ = "stations"
    __table_args__ = (
        CheckConstraint("latitude BETWEEN -90 AND 90", name="ck_station_latitude"),
        CheckConstraint("longitude BETWEEN -180 AND 180", name="ck_station_longitude"),
        CheckConstraint("reference_water_m > 0 AND reference_water_m <= 1000", name="ck_station_reference"),
    )

    id: Mapped[str] = mapped_column(String(40), primary_key=True)
    region_id: Mapped[str] = mapped_column(ForeignKey("regions.id"), index=True)
    name: Mapped[str] = mapped_column(String(120))
    latitude: Mapped[float]
    longitude: Mapped[float]
    reference_water_m: Mapped[float]
    connected: Mapped[bool] = mapped_column(Boolean)

    region: Mapped[Region] = relationship(back_populates="stations")
    measurements: Mapped[list["Measurement"]] = relationship(back_populates="station")


class Measurement(Base):
    __tablename__ = "measurements"
    __table_args__ = (
        UniqueConstraint("station_id", "observed_at", name="uq_measurement_station_time"),
        CheckConstraint("rain BETWEEN 0 AND 10000", name="ck_measurement_rain"),
        CheckConstraint("water BETWEEN 0 AND 1000", name="ck_measurement_water"),
        CheckConstraint("duration_minutes BETWEEN 1 AND 1440", name="ck_measurement_duration"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=record_id)
    station_id: Mapped[str] = mapped_column(ForeignKey("stations.id"))
    observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    rain: Mapped[float] = mapped_column(Float)
    water: Mapped[float] = mapped_column(Float)
    duration_minutes: Mapped[int]

    station: Mapped[Station] = relationship(back_populates="measurements")
    assessment: Mapped["RiskAssessment"] = relationship(back_populates="measurement")


class RiskAssessment(Base):
    __tablename__ = "risk_assessments"
    __table_args__ = (
        CheckConstraint("level IN ('low','medium','high','unknown')", name="ck_assessment_level"),
        Index("ix_assessment_created_at", "created_at"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=record_id)
    measurement_id: Mapped[str] = mapped_column(ForeignKey("measurements.id"), unique=True)
    level: Mapped[str] = mapped_column(String(12))
    reason: Mapped[str] = mapped_column(String(400))
    rain_rate: Mapped[float]
    water_ratio: Mapped[float]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    measurement: Mapped[Measurement] = relationship(back_populates="assessment")
    alert: Mapped["Alert | None"] = relationship(back_populates="assessment")


class Alert(Base):
    __tablename__ = "alerts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=record_id)
    assessment_id: Mapped[str] = mapped_column(ForeignKey("risk_assessments.id"), unique=True)
    title: Mapped[str] = mapped_column(String(200))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    assessment: Mapped[RiskAssessment] = relationship(back_populates="alert")
