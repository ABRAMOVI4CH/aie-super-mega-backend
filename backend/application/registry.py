from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Registration:
    handler: Callable[..., object]
    admin_only: bool


class CommandRegistry:
    def __init__(self):
        self._commands: dict[str, Registration] = {}

    def register(
        self, name: str, handler: Callable[..., object], *, admin_only: bool = False
    ) -> None:
        if name in self._commands:
            raise ValueError(f"Команда уже зарегистрирована: {name}")
        self._commands[name] = Registration(handler, admin_only)

    def get(self, name: str) -> Registration | None:
        return self._commands.get(name)
