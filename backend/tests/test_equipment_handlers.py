from unittest import TestCase
from unittest.mock import create_autospec

from backend.application.commands.craft import CraftCommand
from backend.application.commands.equip import EquipCommand
from backend.application.handlers.craft import CraftHandler
from backend.application.handlers.equip import EquipHandler
from backend.application.ports.item_repository import ItemRepository
from backend.application.ports.player_repository import PlayerRepository
from backend.domain.equipment import Item, Recipe
from backend.domain.errors import RuleViolation
from backend.domain.player import Player
from backend.domain.role import Role


class EquipmentHandlerTests(TestCase):
    def setUp(self):
        self.player = Player("p", "Лина", 10, 5, 0, Role.PLAYER)
        self.players = create_autospec(PlayerRepository, instance=True)
        self.players.get.return_value = self.player
        self.items = create_autospec(ItemRepository, instance=True)
        self.items.get.return_value = None
        recipes = {"sword": Recipe("sword", 3, 2)}
        self.craft = CraftHandler(self.players, self.items, recipes)
        self.equip = EquipHandler(self.players)

    def test_craft_then_equip(self):
        item = self.craft.handle(CraftCommand("p", "sword", "s"))
        self.items.add.assert_called_once_with(item)
        self.players.save.assert_called_once_with(self.player)
        self.assertEqual(self.player.ore, 2)
        self.equip.handle(EquipCommand("p", "s"))
        self.assertEqual(self.player.equipped, item)
        self.assertFalse(self.player.inventory)
        self.assertEqual(self.players.save.call_count, 2)

    def test_item_id_taken_by_another_player(self):
        self.items.get.return_value = Item("s", "other", "sword", 2)
        with self.assertRaisesRegex(RuleViolation, "ITEM_EXISTS"):
            self.craft.handle(CraftCommand("p", "sword", "s"))
        self.assertEqual(self.player.ore, 5)
        self.assertFalse(self.player.inventory)
        self.items.add.assert_not_called()
        self.players.save.assert_not_called()

    def test_unknown_recipe(self):
        with self.assertRaisesRegex(RuleViolation, "UNKNOWN_RECIPE"):
            self.craft.handle(CraftCommand("p", "missing", "s"))
        self.assertEqual(self.player.ore, 5)
        self.items.add.assert_not_called()
        self.players.save.assert_not_called()

    def test_missing_item(self):
        with self.assertRaisesRegex(RuleViolation, "ITEM_UNAVAILABLE"):
            self.equip.handle(EquipCommand("p", "missing"))
        self.players.save.assert_not_called()
