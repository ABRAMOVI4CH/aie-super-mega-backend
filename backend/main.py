import json
import os
import secrets
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from backend.infrastructure.sqlite import GuildStore
from backend.presentation.api import routes
from backend.presentation.swagger import DESCRIPTION, TAGS


def create_app(directory=None):
    directory = Path(directory or os.getenv("GUILD_DATA_DIR", ".guild"))
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    seed = json.loads(Path(__file__).with_name("seed.json").read_text(encoding="utf-8"))
    store = GuildStore(directory / "game.sqlite3")
    tokens = {}

    @asynccontextmanager
    async def lifespan(app):
        try:
            store.initialize(seed)
            tokens.update(load_tokens(directory, store))
            yield
        finally:
            store.engine.dispose()

    app = FastAPI(
        title="Поход гильдии",
        version="1.0.0",
        description=DESCRIPTION,
        openapi_tags=TAGS,
        swagger_ui_parameters={
            "filter": True,
            "displayRequestDuration": True,
            "deepLinking": True,
        },
        lifespan=lifespan,
    )

    @app.get("/swagger", include_in_schema=False)
    def swagger():
        return RedirectResponse("/docs")

    app.include_router(routes(store, tokens))
    return app


def load_tokens(directory, store):
    tokens = {}
    keys = directory / "tokens.json"
    if not keys.exists():
        generated = {key: secrets.token_urlsafe(32) for key in store.read().players}
        with open(
            keys,
            "x",
            encoding="utf-8",
            opener=lambda path, flags: os.open(path, flags, 0o600),
        ) as f:
            json.dump(generated, f, indent=2)
    tokens.update(json.loads(keys.read_text(encoding="utf-8")))
    if (
        set(tokens) != set(store.read().players)
        or not all(isinstance(t, str) and t for t in tokens.values())
        or len(set(tokens.values())) != len(tokens)
    ):
        raise ValueError("Проверьте соответствие tokens.json игрокам гильдии")
    return tokens
