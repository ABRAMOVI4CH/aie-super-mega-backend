from dataclasses import dataclass

from .errors import RuleViolation


@dataclass
class Quest:
    id: str
    name: str
    target: int
    reward: int
    cost: int

    def rename(self, name: str) -> None:
        self.name = name


@dataclass
class QuestProgress:
    steps: int = 0
    rewarded: bool = False

    def advance(self, target: int) -> None:
        self.steps = min(self.steps + 1, target)

    def claim(self, quest: Quest) -> int:
        if self.steps < quest.target:
            raise RuleViolation("QUEST_INCOMPLETE")
        if self.rewarded:
            raise RuleViolation("ALREADY_REWARDED")
        self.rewarded = True
        return quest.reward
