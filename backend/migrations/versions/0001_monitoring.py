"""Create the monitoring tables."""

from alembic import op
import sqlalchemy as sa

revision = "0001_monitoring"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "regions",
        sa.Column("id", sa.String(40), primary_key=True),
        sa.Column("name", sa.String(120), nullable=False, unique=True),
    )
    op.create_table(
        "stations",
        sa.Column("id", sa.String(40), primary_key=True),
        sa.Column("region_id", sa.String(40), sa.ForeignKey("regions.id"), nullable=False),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("latitude", sa.Float(), nullable=False),
        sa.Column("longitude", sa.Float(), nullable=False),
        sa.Column("reference_water_m", sa.Float(), nullable=False),
        sa.Column("connected", sa.Boolean(), nullable=False),
        sa.CheckConstraint("latitude BETWEEN -90 AND 90", name="ck_station_latitude"),
        sa.CheckConstraint("longitude BETWEEN -180 AND 180", name="ck_station_longitude"),
        sa.CheckConstraint("reference_water_m > 0 AND reference_water_m <= 1000", name="ck_station_reference"),
    )
    op.create_index("ix_stations_region_id", "stations", ["region_id"])
    op.create_table(
        "measurements",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("station_id", sa.String(40), sa.ForeignKey("stations.id"), nullable=False),
        sa.Column("observed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("rain", sa.Float(), nullable=False),
        sa.Column("water", sa.Float(), nullable=False),
        sa.Column("duration_minutes", sa.Integer(), nullable=False),
        sa.UniqueConstraint("station_id", "observed_at", name="uq_measurement_station_time"),
        sa.CheckConstraint("rain BETWEEN 0 AND 10000", name="ck_measurement_rain"),
        sa.CheckConstraint("water BETWEEN 0 AND 1000", name="ck_measurement_water"),
        sa.CheckConstraint("duration_minutes BETWEEN 1 AND 1440", name="ck_measurement_duration"),
    )
    op.create_table(
        "risk_assessments",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("measurement_id", sa.String(36), sa.ForeignKey("measurements.id"), nullable=False, unique=True),
        sa.Column("level", sa.String(12), nullable=False),
        sa.Column("reason", sa.String(400), nullable=False),
        sa.Column("rain_rate", sa.Float(), nullable=False),
        sa.Column("water_ratio", sa.Float(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("level IN ('low','medium','high','unknown')", name="ck_assessment_level"),
    )
    op.create_index("ix_assessment_created_at", "risk_assessments", ["created_at"])
    op.create_table(
        "alerts",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("assessment_id", sa.String(36), sa.ForeignKey("risk_assessments.id"), nullable=False, unique=True),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade():
    for table in ("alerts", "risk_assessments", "measurements", "stations", "regions"):
        op.drop_table(table)
