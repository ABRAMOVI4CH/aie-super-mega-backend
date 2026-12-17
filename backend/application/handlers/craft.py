from backend.application.commands.craft import CraftCommand
from backend.application.ports.item_repository import ItemRepository
from backend.application.ports.player_repository import PlayerRepository
from backend.application.ports.recipe_repository import RecipeRepository
from backend.domain.equipment import Item
from backend.domain.errors import RuleViolation


class CraftHandler:
    def __init__(
        self,
        players: PlayerRepository,
        items: ItemRepository,
        recipes: RecipeRepository,
    ):
        self.players = players
        self.items = items
        self.recipes = recipes

    def handle(self, command: CraftCommand) -> Item:
        player = self.players.get(command.actor_id)
        if player is None:
            raise RuleViolation("UNKNOWN_PLAYER")
        recipe = self.recipes.get(command.recipe_id)
        if recipe is None:
            raise RuleViolation("UNKNOWN_RECIPE")
        if self.items.get(command.item_id) is not None:
            raise RuleViolation("ITEM_EXISTS")

        item = player.craft(recipe, command.item_id)
        self.items.add(item)
        self.players.save(player)
        return item
