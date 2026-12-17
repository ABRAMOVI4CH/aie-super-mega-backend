from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import JSON, Column, Integer, MetaData, Table, create_engine, select
from sqlalchemy.engine import URL

from backend.bootstrap.commands import build_game_bus
from backend.infrastructure.codec import dump, load
from backend.infrastructure.memory import World

metadata = MetaData()
guild = Table(
    "guild", metadata, Column("id", Integer, primary_key=True), Column("state", JSON)
)
journal = Table(
    "command_log",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("entry", JSON),
)


class GuildStore:
    def __init__(self, path: Path):
        self.engine = create_engine(
            URL.create("sqlite", database=str(path)), connect_args={"timeout": 10}
        )

    def initialize(self, data):
        config = Config()
        config.set_main_option(
            "script_location", str(Path(__file__).parents[1] / "migrations")
        )
        with self.engine.begin() as conn:
            conn.exec_driver_sql("BEGIN IMMEDIATE")
            config.attributes["connection"] = conn
            command.upgrade(config, "head")
            if conn.scalar(select(guild.c.id)) is None:
                conn.execute(
                    guild.insert().values(id=1, state=dump(World.create(data)))
                )

    def read(self):
        with self.engine.connect() as conn:
            return load(conn.scalar(select(guild.c.state)))

    def log(self, limit):
        with self.engine.connect() as conn:
            rows = conn.scalars(
                select(journal.c.entry).order_by(journal.c.id.desc()).limit(limit)
            )
            return list(reversed(rows.all()))

    def execute(self, actor, name, args):
        with self.engine.begin() as conn:
            # Захватываем запись до чтения, чтобы два запроса не выдали одну награду.
            conn.exec_driver_sql("BEGIN IMMEDIATE")
            world = load(conn.scalar(select(guild.c.state)))
            result = build_game_bus(world).execute(actor, name, **args)
            if result.success:
                conn.execute(
                    guild.update().where(guild.c.id == 1).values(state=dump(world))
                )
            conn.execute(journal.insert().values(entry=world.log[-1]))
            return result
