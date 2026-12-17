from copy import deepcopy


def data():
    return {
        "players": {
            "p": {"name": "Лина", "energy": 20, "ore": 6, "gold": 1, "role": "player"},
            "a": {"name": "Илья", "energy": 12, "ore": 4, "gold": 0, "role": "admin"},
        },
        "recipes": {"sword": {"cost": 3, "power": 2}},
        "quests": {"q": {"name": "Перевал", "cost": 5, "target": 2, "reward": 7}},
        "abilities": {"dash": {"charges": 1, "bonus": 1}},
    }


def team(game):
    for actor in ("p", "a"):
        assert game.execute(actor, "accept", quest="q") is True
        assert game.execute(actor, "learn", ability="dash") is True
    assert (
        game.execute("p", "party", party="отряд", members=["p", "a"], quest="q") is True
    )


def test_expedition(impl):
    game = impl.create_game(data())
    team(game)
    assert game.execute("p", "craft", recipe="sword", item="s")
    assert game.execute("p", "equip", item="s")
    assert game.report("отряд") is None
    assert game.execute("p", "march", party="отряд", ability="dash")
    state = game.view()
    assert state["players"]["p"]["energy"] == 18
    assert state["players"]["a"]["energy"] == 8
    assert state["players"]["a"]["abilities"]["dash"] == 1
    assert state["players"]["p"]["abilities"]["dash"] == 0
    assert not game.execute("p", "march", party="отряд", ability="dash")
    assert not game.execute("p", "claim", quest="q")
    assert game.execute("a", "march", party="отряд")
    assert game.view()["parties"]["отряд"]["closed"] is True
    assert not game.execute("p", "march", party="отряд")
    for actor, gold in (("p", 8), ("a", 7)):
        assert game.view()["progress"][actor]["q"]["steps"] == 2
        assert game.execute(actor, "claim", quest="q")
        assert not game.execute(actor, "claim", quest="q")
        assert game.view()["players"][actor]["gold"] == gold


def test_atomic_refusal(impl):
    source = data()
    source["players"]["a"]["energy"] = 3
    game = impl.create_game(source)
    team(game)
    before = game.view()
    assert game.execute("p", "march", party="отряд", ability="dash") is False
    after = game.view()
    assert after.pop("log") == before.pop("log") + [
        {"actor": "p", "command": "march", "ok": False}
    ]
    assert after == before


def test_snapshots(impl):
    source = data()
    original = deepcopy(source)
    game = impl.create_game(source)
    other = impl.create_game(source)
    assert game.execute("p", "craft", recipe="sword", item="s")
    assert not game.execute("a", "craft", recipe="sword", item="s")
    assert game.view()["players"]["a"]["ore"] == 4
    assert not game.execute("a", "equip", item="s")
    assert game.execute("p", "equip", item="s")
    assert game.execute("p", "save_build", build="b")
    assert game.execute("p", "craft", recipe="sword", item="t")
    assert game.execute("p", "equip", item="t")
    assert game.view()["players"]["p"]["inventory"] == ["s"]
    team(game)
    assert game.execute("p", "march", party="отряд")
    assert not game.execute("p", "save_build", build="b")
    state = game.view()
    assert state["builds"]["b"]["energy"] == 20
    assert state["builds"]["b"]["equipment"] == state["items"]["s"]
    state["players"]["p"]["inventory"].clear()
    state["log"][0]["ok"] = False
    assert game.view()["players"]["p"]["inventory"] == ["s"]
    assert game.view()["log"][0]["ok"] is True
    assert other.view()["players"]["p"]["ore"] == 6
    assert source == original


def test_roles_and_log(impl):
    game = impl.create_game(data())
    assert not game.execute("p", "rename_quest", quest="q", name="Лес")
    assert game.execute("a", "set_role", player="p", role="guest")
    assert not game.execute("p", "accept", quest="q")
    assert not game.execute("a", "missing")
    assert not game.execute("unknown", "accept", quest="q")
    assert game.view()["log"] == [
        {"actor": "p", "command": "rename_quest", "ok": False},
        {"actor": "a", "command": "set_role", "ok": True},
        {"actor": "p", "command": "accept", "ok": False},
        {"actor": "a", "command": "missing", "ok": False},
        {"actor": "unknown", "command": "accept", "ok": False},
    ]


def test_report_and_rename(impl):
    game = impl.create_game(data())
    team(game)
    assert game.execute("p", "march", party="отряд")
    assert game.execute("a", "rename_quest", quest="q", name="Лес")
    assert game.view()["progress"]["p"]["q"]["steps"] == 1
    assert game.execute("p", "march", party="отряд")
    saved = game.report("отряд")
    text = saved.decode("utf-8")
    assert all(value in text for value in ("отряд", "Лина", "Илья", "10", "2"))
    assert game.execute("a", "rename_player", player="p", name="Алёна")
    before = game.view()
    assert before["players"]["p"]["name"] == "Алёна"
    assert before["reports"]["отряд"]["members"]["p"]["name"] == "Лина"
    assert game.report("отряд") == saved
    assert game.report("missing") is None
    assert game.view() == before
