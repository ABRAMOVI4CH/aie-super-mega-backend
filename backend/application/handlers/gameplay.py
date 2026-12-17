from collections.abc import Mapping, MutableMapping
from dataclasses import dataclass

from backend.domain.ability import Ability
from backend.domain.equipment import Build
from backend.domain.errors import RuleViolation
from backend.domain.party import Party
from backend.domain.player import Player
from backend.domain.quest import Quest
from backend.domain.role import Role


def require(mapping, key, error):
    if key not in mapping:
        raise RuleViolation(error)
    return mapping[key]


@dataclass
class Preparation:
    players: Mapping[str, Player]
    abilities: Mapping[str, Ability]
    builds: MutableMapping[str, Build]

    def learn(self, actor, ability):
        self.players[actor].learn(require(self.abilities, ability, "UNKNOWN_ABILITY"))

    def save_build(self, actor, build):
        if build in self.builds:
            raise RuleViolation("BUILD_EXISTS")
        self.builds[build] = self.players[actor].save_build(build)


@dataclass
class Expeditions:
    players: Mapping[str, Player]
    quests: Mapping[str, Quest]
    parties: MutableMapping[str, Party]

    def accept(self, actor, quest):
        self.players[actor].accept(require(self.quests, quest, "UNKNOWN_QUEST"))

    def claim(self, actor, quest):
        self.players[actor].claim(require(self.quests, quest, "UNKNOWN_QUEST"))

    def party(self, actor, party, members, quest):
        if party in self.parties:
            raise RuleViolation("PARTY_EXISTS")
        team = tuple(require(self.players, key, "UNKNOWN_PLAYER") for key in members)
        mission = require(self.quests, quest, "UNKNOWN_QUEST")
        self.parties[party] = Party(party, mission, team, actor)

    def march(self, actor, party, ability=None):
        require(self.parties, party, "UNKNOWN_PARTY").march(actor, ability)


@dataclass
class Administration:
    players: Mapping[str, Player]
    quests: Mapping[str, Quest]

    def rename_player(self, actor, player, name):
        require(self.players, player, "UNKNOWN_PLAYER").rename(name)

    def rename_quest(self, actor, quest, name):
        require(self.quests, quest, "UNKNOWN_QUEST").rename(name)

    def set_role(self, actor, player, role):
        target = require(self.players, player, "UNKNOWN_PLAYER")
        try:
            target.role = Role(role)
        except ValueError as exc:
            raise RuleViolation("INVALID_ROLE") from exc
