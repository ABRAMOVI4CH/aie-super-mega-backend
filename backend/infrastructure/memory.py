from dataclasses import dataclass, field

from backend.domain.ability import Ability
from backend.domain.equipment import Build, Item, Recipe
from backend.domain.party import Party
from backend.domain.player import Player
from backend.domain.quest import Quest
from backend.domain.role import Role


class Players(dict[str, Player]):
    def save(self, player: Player) -> None:
        self[player.id] = player


class Items(dict[str, Item]):
    def add(self, item: Item) -> None:
        self[item.id] = item


@dataclass
class World:
    players: Players
    quests: dict[str, Quest]
    abilities: dict[str, Ability]
    recipes: dict[str, Recipe]
    items: Items = field(default_factory=Items)
    parties: dict[str, Party] = field(default_factory=dict)
    builds: dict[str, Build] = field(default_factory=dict)
    log: list = field(default_factory=list)

    @classmethod
    def create(cls, data):
        players = Players()
        for key, fields in data["players"].items():
            players[key] = Player(
                key,
                fields["name"],
                fields["energy"],
                fields["ore"],
                fields["gold"],
                Role(fields["role"]),
            )
        return cls(
            players,
            {key: Quest(key, **q) for key, q in data["quests"].items()},
            {key: Ability(key, **a) for key, a in data["abilities"].items()},
            {key: Recipe(key, **r) for key, r in data["recipes"].items()},
        )
