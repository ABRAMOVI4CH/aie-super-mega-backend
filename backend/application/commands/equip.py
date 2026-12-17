from dataclasses import dataclass


@dataclass(frozen=True)
class EquipCommand:
    actor_id: str
    item_id: str
