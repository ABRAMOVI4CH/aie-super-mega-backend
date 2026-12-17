from backend.application.command_bus import CommandBus
from backend.application.commands.craft import CraftCommand
from backend.application.commands.equip import EquipCommand
from backend.application.handlers.craft import CraftHandler
from backend.application.handlers.equip import EquipHandler
from backend.application.handlers.gameplay import (
    Administration,
    Expeditions,
    Preparation,
)
from backend.application.ports.command_log import CommandLog
from backend.application.ports.item_repository import ItemRepository
from backend.application.ports.player_repository import PlayerRepository
from backend.application.ports.recipe_repository import RecipeRepository
from backend.application.registry import CommandRegistry


def build_command_bus(
    players: PlayerRepository,
    items: ItemRepository,
    recipes: RecipeRepository,
    log: CommandLog,
) -> CommandBus:
    craft = CraftHandler(players, items, recipes)
    equip = EquipHandler(players)
    registry = CommandRegistry()
    registry.register(
        "craft",
        lambda actor, recipe, item: craft.handle(CraftCommand(actor, recipe, item)),
    )
    registry.register(
        "equip", lambda actor, item: equip.handle(EquipCommand(actor, item))
    )
    return CommandBus(registry, players, log)


def build_game_bus(world):
    bus = build_command_bus(world.players, world.items, world.recipes, world.log)
    prepare = Preparation(world.players, world.abilities, world.builds)
    expeditions = Expeditions(world.players, world.quests, world.parties)
    admin = Administration(world.players, world.quests)
    register = bus.registry.register
    register("learn", prepare.learn)
    register("save_build", prepare.save_build)
    register("accept", expeditions.accept)
    register("claim", expeditions.claim)
    register("party", expeditions.party)
    register("march", expeditions.march)
    register("rename_player", admin.rename_player, admin_only=True)
    register("rename_quest", admin.rename_quest, admin_only=True)
    register("set_role", admin.set_role, admin_only=True)
    return bus
