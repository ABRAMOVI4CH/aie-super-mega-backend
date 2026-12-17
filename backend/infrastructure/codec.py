"""Преобразование состояния гильдии в JSON и обратно без сериализации функций."""

from backend.application.queries import fields, snapshot
from backend.domain.ability import LearnedAbility
from backend.domain.equipment import Build, Item
from backend.domain.party import ExpeditionReport, MemberSnapshot, Party
from backend.domain.quest import QuestProgress
from backend.infrastructure.memory import World


def dump(world: World) -> dict:
    state = snapshot(world)
    del state["log"]
    state["recipes"] = {k: fields(r) for k, r in world.recipes.items()}
    state["abilities"] = {k: fields(a) for k, a in world.abilities.items()}
    state["build_items"] = {
        k: b.equipment.id for k, b in world.builds.items() if b.equipment
    }
    return state


def load(state: dict) -> World:
    world = World.create(state)
    for key, record in state["items"].items():
        world.items.add(Item(key, **record))
    for key, record in state["players"].items():
        player = world.players[key]
        player.inventory = {i: world.items[i] for i in record["inventory"]}
        player.equipped = world.items.get(record["equipped"])
        for skill, remaining in record["abilities"].items():
            player.abilities[skill] = LearnedAbility(world.abilities[skill], remaining)
        player.progress = {
            q: QuestProgress(**v) for q, v in state["progress"][key].items()
        }
    for key, record in state["builds"].items():
        equipment = world.items.get(state["build_items"].get(key))
        world.builds[key] = Build(key, record["player"], record["energy"], equipment)
    for key, record in state["parties"].items():
        report = None
        if record["closed"]:
            saved = state["reports"][key]
            members = tuple(MemberSnapshot(i, **m) for i, m in saved["members"].items())
            report = ExpeditionReport(key, saved["steps"], members)
        world.parties[key] = Party.restore(
            key,
            world.quests[record["quest"]],
            tuple(world.players[i] for i in record["members"]),
            record["steps"],
            report,
        )
    return world
