from copy import deepcopy
from unittest import TestCase

from backend.domain.ability import Ability
from backend.domain.equipment import Recipe
from backend.domain.errors import RuleViolation
from backend.domain.party import Party
from backend.domain.player import Player
from backend.domain.quest import Quest
from backend.domain.role import Role


class DomainTests(TestCase):
    def setUp(self):
        self.lina = Player("p", "Лина", 12, 6, 0, Role.PLAYER)
        self.boris = Player("b", "Борис", 3, 0, 0, Role.PLAYER)
        self.quest = Quest("q", "Перевал", 1, 7, 5)
        dash = Ability("dash", 1, 2)
        for player in (self.lina, self.boris):
            player.accept(self.quest)
            player.learn(dash)
        self.party = Party("team", self.quest, (self.lina, self.boris), "p")

    def test_completed_expedition(self):
        sword = self.lina.craft(Recipe("sword", 3, 4), "s")
        self.lina.equip("s")
        build = self.lina.save_build("first")
        self.party.march("p", "dash")
        self.assertEqual((self.lina.energy, self.boris.energy), (11, 0))
        self.assertEqual(self.lina.abilities["dash"].remaining, 0)
        self.assertEqual(self.boris.abilities["dash"].remaining, 1)
        self.lina.rename("Лилия")
        self.quest.rename("Гора")
        self.assertEqual(self.party.report.members[0].name, "Лина")
        self.lina.craft(Recipe("axe", 3, 1), "a")
        self.lina.equip("a")
        self.assertEqual(list(self.lina.inventory), ["s"])
        self.assertEqual((build.energy, build.equipment), (12, sword))
        self.lina.claim(self.quest)
        with self.assertRaisesRegex(RuleViolation, "ALREADY_REWARDED"):
            self.lina.claim(self.quest)
        self.assertEqual(self.lina.gold, 7)
        with self.assertRaisesRegex(RuleViolation, "PARTY_CLOSED"):
            self.party.march("p")

    def test_failed_march_preserves_resources(self):
        self.boris.energy = 2
        with self.assertRaisesRegex(RuleViolation, "NOT_ENOUGH_ENERGY"):
            self.party.march("p", "dash")
        self.assertEqual((self.lina.energy, self.boris.energy), (12, 2))
        self.assertEqual(self.lina.abilities["dash"].remaining, 1)
        self.assertEqual(self.party.steps, 0)
        self.assertIsNone(self.party.report)
        for player in self.party.members:
            self.assertEqual(player.progress["q"].steps, 0)

    def test_copy_has_independent_charges(self):
        deepcopy(self.party).march("p", "dash")
        self.assertEqual(self.lina.abilities["dash"].remaining, 1)

    def test_invalid_party(self):
        for members in ((), (self.lina, self.lina), (self.boris,)):
            with self.assertRaises(RuleViolation):
                Party("bad", self.quest, members, "p")

    def test_failed_craft(self):
        with self.assertRaisesRegex(RuleViolation, "NOT_ENOUGH_ORE"):
            self.lina.craft(Recipe("sword", 7, 4), "s")
        self.assertEqual(self.lina.ore, 6)
        self.assertFalse(self.lina.inventory)
