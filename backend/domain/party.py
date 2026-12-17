from dataclasses import InitVar, dataclass, field

from .errors import RuleViolation
from .player import Player
from .quest import Quest


@dataclass(frozen=True)
class MemberSnapshot:
    id: str
    name: str
    energy: int


@dataclass(frozen=True)
class ExpeditionReport:
    party: str
    steps: int
    members: tuple[MemberSnapshot, ...]


@dataclass
class Party:
    id: str
    quest: Quest
    members: tuple[Player, ...]
    creator: InitVar[str]
    steps: int = field(default=0, init=False)
    report: ExpeditionReport | None = field(default=None, init=False)

    def __post_init__(self, creator: str):
        self.members = tuple(self.members)
        if not self.members or len({p.id for p in self.members}) != len(self.members):
            raise RuleViolation("INVALID_MEMBERS")
        self.member(creator)
        for player in self.members:
            if player.quest_progress(self.quest).steps >= self.quest.target:
                raise RuleViolation("QUEST_COMPLETE")

    @classmethod
    def restore(cls, party_id, quest, members, steps, report):
        # Участники сохранённого отряда уже могли завершить задание.
        party = cls.__new__(cls)
        party.id = party_id
        party.quest = quest
        party.members = members
        party.steps = steps
        party.report = report
        return party

    @property
    def closed(self) -> bool:
        return self.report is not None

    def member(self, actor: str) -> Player:
        for player in self.members:
            if player.id == actor:
                return player
        raise RuleViolation("NOT_A_MEMBER")

    def march(self, actor: str, ability: str | None = None) -> None:
        if self.closed:
            raise RuleViolation("PARTY_CLOSED")
        leader = self.member(actor)
        skill = None
        if ability is not None:
            skill = leader.abilities.get(ability)
            if skill is None or not skill.remaining:
                raise RuleViolation("ABILITY_UNAVAILABLE")
        bonus = skill.definition.bonus if skill else 0

        for player in self.members:
            player.march_cost(self.quest, bonus)

        if skill:
            skill.consume()
        for player in self.members:
            player.advance(self.quest, bonus)
        self.steps += 1
        if self.steps == self.quest.target:
            snapshots = tuple(
                MemberSnapshot(p.id, p.name, p.energy) for p in self.members
            )
            self.report = ExpeditionReport(self.id, self.steps, snapshots)
