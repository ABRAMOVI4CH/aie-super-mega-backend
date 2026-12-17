from typing import Protocol

from backend.domain.player import Player


class PlayerRepository(Protocol):
    def get(self, player_id: str) -> Player | None: ...

    def save(self, player: Player) -> None: ...
