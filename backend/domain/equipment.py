from dataclasses import dataclass


@dataclass(frozen=True)
class Recipe:
    id: str
    cost: int
    power: int


@dataclass(frozen=True)
class Item:
    id: str
    owner: str
    recipe: str
    power: int


@dataclass(frozen=True)
class Build:
    id: str
    player: str
    energy: int
    equipment: Item | None
