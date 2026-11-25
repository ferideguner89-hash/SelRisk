from alembic import context

from app.config import get_settings
from app.database import make_engine
from app.models import Base


def run_migrations():
    config = {"target_metadata": Base.metadata, "compare_type": True}
    if context.is_offline_mode():
        context.configure(url=get_settings().database_url, literal_binds=True, **config)
        with context.begin_transaction():
            context.run_migrations()
        return

    engine = make_engine()
    try:
        with engine.connect() as connection:
            context.configure(connection=connection, **config)
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()


run_migrations()
