import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("sqlalchemy")
pytest.importorskip("alembic")
pytest.importorskip("httpx")
from fastapi.testclient import TestClient

from backend.main import create_app

API = "/api/v1"


def headers(directory, actor="lina"):
    keys = json.loads((directory / "tokens.json").read_text())
    return {"Authorization": f"Bearer {keys[actor]}"}


def test_persistent_scenario(tmp_path, impl):
    data = json.loads(Path("backend/seed.json").read_text())
    lab = impl.create_game(data)
    with TestClient(create_app(tmp_path)) as client:
        client.headers.update(headers(tmp_path))
        for route, command, args in [
            ("/craft", "craft", {"recipe": "sword", "item": "s"}),
            ("/equip", "equip", {"item": "s"}),
            ("/builds", "save_build", {"build": "b"}),
            ("/learn", "learn", {"ability": "dash"}),
        ]:
            assert client.post(API + route, json=args).status_code == 200
            assert lab.execute("lina", command, **args)
        for actor in ("lina", "boris"):
            assert client.post(
                API + "/quests/pass/accept", headers=headers(tmp_path, actor)
            ).is_success
            assert lab.execute(actor, "accept", quest="pass")
        team = {"party": "team", "quest": "pass", "members": ["boris", "lina"]}
        assert client.post(API + "/parties", json=team).is_success
        assert lab.execute("lina", "party", **team)
        assert client.post(
            API + "/parties/team/march", json={"ability": "dash"}
        ).is_success
        assert lab.execute("lina", "march", party="team", ability="dash")
        assert client.get(API + "/parties/team/report").status_code == 404

    with TestClient(create_app(tmp_path)) as client:
        client.headers.update(headers(tmp_path))
        assert client.post(API + "/parties/team/march").is_success
        assert lab.execute("lina", "march", party="team")
        with ThreadPoolExecutor(2) as pool:
            codes = list(
                pool.map(
                    lambda _: client.post(API + "/quests/pass/claim").status_code,
                    range(2),
                )
            )
        assert sorted(codes) == [200, 409]
        assert lab.execute("lina", "claim", quest="pass")
        assert client.patch(
            API + "/players/lina/name",
            headers=headers(tmp_path, "admin"),
            json={"name": "Алёна"},
        ).is_success
        assert lab.execute("admin", "rename_player", player="lina", name="Алёна")

    with TestClient(create_app(tmp_path)) as client:
        client.headers.update(headers(tmp_path))
        assert client.get(API + "/parties/team/report").content == lab.report("team")
        state = client.get(API + "/state").json()
        for key, value in lab.view().items():
            if key != "log":
                assert state[key] == value
        assert client.get(API + "/players", params={"name": "АЛЁНА"}).json() == {
            "lina": "Алёна"
        }


def test_web_permissions(tmp_path):
    with TestClient(create_app(tmp_path)) as client:
        assert client.get(API + "/state").status_code == 401
        client.headers.update(headers(tmp_path))
        assert (
            client.post(
                API + "/equip", json={"actor": "admin", "item": "x"}
            ).status_code
            == 422
        )
        role = API + "/players/lina/role"
        assert client.patch(role, json={"role": "admin"}).status_code == 403
        assert client.get(API + "/log").status_code == 403
        admin = headers(tmp_path, "admin")
        assert client.patch(
            API + "/quests/pass/name", json={"name": "Лес"}, headers=admin
        ).is_success
        assert client.patch(role, json={"role": "guest"}, headers=admin).is_success
        assert client.post(API + "/quests/pass/accept").status_code == 403
        log = client.get(API + "/log", headers=admin).json()
        assert [row["ok"] for row in log] == [False, True, True, False]


def test_swagger(tmp_path):
    with TestClient(create_app(tmp_path)) as client:
        page = client.get("/swagger")
        assert page.url.path == "/docs"
        assert "SwaggerUIBundle" in page.text
        schema = client.get("/openapi.json").json()
        assert len(schema["paths"]) == 15
        for path in schema["paths"].values():
            for operation in path.values():
                assert operation["security"] == [{"HTTPBearer": []}]
                assert operation["tags"]
                assert "401" in operation["responses"]
        craft = schema["components"]["schemas"]["Craft"]
        assert craft["properties"]["recipe"]["examples"] == ["sword"]
