from typing import Protocol

from backend.domain.equipment import Item


class ItemRepository(Protocol):
    def get(self, item_id: str) -> Item | None: ...

    def add(self, item: Item) -> None: ...
