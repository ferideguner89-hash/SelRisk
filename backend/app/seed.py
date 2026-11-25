from datetime import datetime, timedelta, timezone
from uuid import NAMESPACE_URL, uuid5

from sqlalchemy import select, text

from .config import Settings, get_settings
from .database import SessionLocal
from .models import Measurement, Region, Station
from .service import add_measurement

SAMPLES = [
    ("ardesen", "Ardeşen", "Fırtına Deresi", 41.18, 41.02, 2.4, True, 31.0),
    ("pazar", "Pazar", "Hemşin Deresi", 41.17, 40.88, 2.5, True, 19.0),
    ("cayeli", "Çayeli", "Büyükdere", 41.08, 40.73, 2.4, True, 14.0),
    ("rize-merkez", "Rize Merkez", "Taşlıdere", 41.02, 40.58, 2.8, True, 6.0),
    ("iyidere", "İyidere", "İyidere Çayı", 41.01, 40.36, 2.5, False, 8.0),
]


def seed(db, settings: Settings, now: datetime) -> int:
    db.execute(text("SELECT pg_advisory_xact_lock(173201)"))
    anchor = now.replace(second=0, microsecond=0) - timedelta(minutes=5)
    first_id = str(uuid5(NAMESPACE_URL, "selrisk:demo:SR-01:0"))
    first = db.get(Measurement, first_id)
    if first:
        anchor = first.observed_at.astimezone(timezone.utc)
    created = 0
    for number, (region_id, name, station_name, lat, lon, reference, connected, typical_rain) in enumerate(SAMPLES, 1):
        region = db.get(Region, region_id)
        if region is None:
            region = Region(id=region_id, name=name)
            db.add(region)
        station_id = f"SR-{number:02}"
        station = db.scalar(select(Station).where(Station.id == station_id).with_for_update())
        if station is None:
            station = Station(
                id=station_id, region=region, name=station_name, latitude=lat,
                longitude=lon, reference_water_m=reference, connected=connected,
            )
            db.add(station)
            db.flush()
        occupied = set(db.scalars(select(Measurement.observed_at).where(Measurement.station_id == station_id)))
        for age in range(13, -1, -1):
            if age == 0 and not connected:
                continue
            observed_at = anchor - timedelta(days=age)
            identifier = str(uuid5(NAMESPACE_URL, f"selrisk:demo:{station_id}:{age}"))
            if observed_at in occupied or db.get(Measurement, identifier):
                continue
            rain = max(0, typical_rain + (age * 7) % 19 - (12 if age else 0))
            water = round(reference * (0.48 + rain / 70), 2)
            add_measurement(
                db, station, observed_at=observed_at, rain=rain, water=water,
                duration=60, now=observed_at, settings=settings, record_id=identifier,
            )
            created += 1
    return created


def main():
    with SessionLocal.begin() as db:
        created = seed(db, get_settings(), datetime.now(timezone.utc))
    print(f"{created} yeni örnek ölçüm kaydedildi.")


if __name__ == "__main__":
    main()
