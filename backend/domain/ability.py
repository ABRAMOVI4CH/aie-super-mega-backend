from dataclasses import InitVar, dataclass

from .errors import RuleViolation


@dataclass(frozen=True)
class Ability:
    id: str
    charges: int
    bonus: int

    def learn(self, remaining: int | None = None):
        if remaining is None:
            remaining = self.charges

        def use(*, consume: bool = False) -> int:
            nonlocal remaining
            if consume:
                if remaining == 0:
                    raise RuleViolation("NO_CHARGES")
                remaining -= 1
            return remaining

        return use


@dataclass
class LearnedAbility:
    definition: Ability

    initial_charges: InitVar[int | None] = None

    def __post_init__(self, initial_charges):
        self._charges = self.definition.learn(initial_charges)

    def __deepcopy__(self, memo):
        # Обычный deepcopy копирует функцию по ссылке вместе с её зарядами.
        return LearnedAbility(self.definition, self.remaining)

    @property
    def remaining(self) -> int:
        return self._charges()

    def consume(self) -> None:
        self._charges(consume=True)
