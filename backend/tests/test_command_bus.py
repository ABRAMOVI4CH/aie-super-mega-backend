from unittest import TestCase
from unittest.mock import Mock, create_autospec

from backend.application.ports.item_repository import ItemRepository
from backend.application.ports.player_repository import PlayerRepository
from backend.bootstrap.commands import build_command_bus
from backend.domain.equipment import Recipe
from backend.domain.player import Player
from backend.domain.role import Role


class CommandBusTests(TestCase):
    def setUp(self):
        self.player = Player("p", "Лина", 10, 3, 0, Role.PLAYER)
        self.players = create_autospec(PlayerRepository, instance=True)
        self.players.get.side_effect = {"p": self.player}.get
        self.items = create_autospec(ItemRepository, instance=True)
        self.items.get.return_value = None
        self.log = []
        self.bus = build_command_bus(
            self.players, self.items, {"sword": Recipe("sword", 3, 2)}, self.log
        )

    def test_craft_equip_and_refusal(self):
        result = self.bus.execute("p", "craft", recipe="sword", item="s")
        self.assertTrue(result.success)
        self.assertTrue(self.bus.execute("p", "equip", item="s").success)
        self.assertEqual(self.player.equipped, result.data)
        failed = self.bus.execute("p", "craft", recipe="sword", item="t")
        self.assertEqual(failed.code, "NOT_ENOUGH_ORE")
        self.assertEqual(
            self.log,
            [
                {"actor": "p", "command": "craft", "ok": True},
                {"actor": "p", "command": "equip", "ok": True},
                {"actor": "p", "command": "craft", "ok": False},
            ],
        )

    def test_role_is_checked_on_every_call(self):
        handler = Mock()
        self.bus.registry.register("admin_action", handler, admin_only=True)
        for role, expected in [
            (Role.PLAYER, False),
            (Role.ADMIN, True),
            (Role.GUEST, False),
        ]:
            self.player.role = role
            self.assertEqual(self.bus.execute("p", "admin_action").success, expected)
        handler.assert_called_once_with("p")
        self.assertEqual([entry["ok"] for entry in self.log], [False, True, False])

    def test_denials_are_logged_without_calling_handler(self):
        self.player.role = Role.GUEST
        for actor, command, code in [
            ("p", "craft", "FORBIDDEN"),
            ("unknown", "craft", "UNKNOWN_PLAYER"),
            ("p", "missing", "UNKNOWN_COMMAND"),
        ]:
            result = self.bus.execute(actor, command, recipe="sword", item="s")
            self.assertEqual(result.code, code)
            self.assertEqual(
                self.log[-1], {"actor": actor, "command": command, "ok": False}
            )
        self.assertEqual(len(self.log), 3)
        self.items.add.assert_not_called()
        self.assertEqual(self.player.ore, 3)

    def test_unexpected_error_is_logged_and_propagated(self):
        self.items.get.side_effect = RuntimeError("offline")
        with self.assertRaises(RuntimeError):
            self.bus.execute("p", "craft", recipe="sword", item="s")
        self.assertEqual(self.log, [{"actor": "p", "command": "craft", "ok": False}])
