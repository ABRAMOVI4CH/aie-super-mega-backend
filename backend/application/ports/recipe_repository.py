from typing import Protocol

from backend.domain.equipment import Recipe


class RecipeRepository(Protocol):
    def get(self, recipe_id: str, /) -> Recipe | None: ...
