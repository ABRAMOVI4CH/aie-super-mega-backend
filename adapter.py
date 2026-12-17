"""Интерфейс автопроверки лабораторной № 8."""

from backend.application.queries import report, snapshot
from backend.bootstrap.commands import build_game_bus
from backend.infrastructure.memory import World


class GameAdapter:
    def __init__(self, world):
        self._world = world
        self._bus = build_game_bus(world)

    def execute(self, actor, command, **args):
        return self._bus.execute(actor, command, **args).success

    def view(self):
        return snapshot(self._world)

    def report(self, party):
        return report(self._world, party)


def create_game(data):
    return GameAdapter(World.create(data))
