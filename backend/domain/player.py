from dataclasses import dataclass, field

from .ability import Ability, LearnedAbility
from .equipment import Build, Item, Recipe
from .errors import RuleViolation
from .quest import Quest, QuestProgress
from .role import Role


@dataclass
class Player:
    id: str
    name: str
    energy: int
    ore: int
    gold: int
    role: Role
    inventory: dict[str, Item] = field(default_factory=dict)
    equipped: Item | None = None
    abilities: dict[str, LearnedAbility] = field(default_factory=dict)
    progress: dict[str, QuestProgress] = field(default_factory=dict)

    def rename(self, name: str) -> None:
        self.name = name

    def craft(self, recipe: Recipe, item_id: str) -> Item:
        if item_id in self.inventory or (self.equipped and self.equipped.id == item_id):
            raise RuleViolation("ITEM_EXISTS")
        if self.ore < recipe.cost:
            raise RuleViolation("NOT_ENOUGH_ORE")
        item = Item(item_id, self.id, recipe.id, recipe.power)
        self.ore -= recipe.cost
        self.inventory[item_id] = item
        return item

    def equip(self, item_id: str) -> None:
        item = self.inventory.get(item_id)
        if item is None or item.owner != self.id:
            raise RuleViolation("ITEM_UNAVAILABLE")
        del self.inventory[item_id]
        if self.equipped is not None:
            self.inventory[self.equipped.id] = self.equipped
        self.equipped = item

    def save_build(self, build_id: str) -> Build:
        return Build(build_id, self.id, self.energy, self.equipped)

    def learn(self, ability: Ability) -> None:
        if ability.id in self.abilities:
            raise RuleViolation("ALREADY_LEARNED")
        self.abilities[ability.id] = LearnedAbility(ability)

    def accept(self, quest: Quest) -> None:
        if quest.id in self.progress:
            raise RuleViolation("ALREADY_ACCEPTED")
        self.progress[quest.id] = QuestProgress()

    def quest_progress(self, quest: Quest) -> QuestProgress:
        if quest.id not in self.progress:
            raise RuleViolation("QUEST_NOT_ACCEPTED")
        return self.progress[quest.id]

    def claim(self, quest: Quest) -> None:
        self.gold += self.quest_progress(quest).claim(quest)

    def march_cost(self, quest: Quest, bonus: int) -> int:
        power = self.equipped.power if self.equipped else 0
        cost = max(1, quest.cost - power - bonus)
        if self.energy < cost:
            raise RuleViolation("NOT_ENOUGH_ENERGY")
        return cost

    def advance(self, quest: Quest, bonus: int) -> None:
        progress = self.quest_progress(quest)
        self.energy -= self.march_cost(quest, bonus)
        progress.advance(quest.target)
