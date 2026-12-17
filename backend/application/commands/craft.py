from dataclasses import dataclass


@dataclass(frozen=True)
class CraftCommand:
    actor_id: str
    recipe_id: str
    item_id: str
