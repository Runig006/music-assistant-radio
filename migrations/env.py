from alembic import context
from sqlalchemy import Engine, create_engine

from music_assistant_radio.settings import get_settings

# The same database and the same environment variables the app uses
# Synchronous, so it uses pymysql: the app itself uses asyncmy
engine: Engine = create_engine(get_settings().get_database_url("mysql+pymysql"))

with engine.connect() as connection:
    context.configure(connection=connection)
    with context.begin_transaction():
        context.run_migrations()
