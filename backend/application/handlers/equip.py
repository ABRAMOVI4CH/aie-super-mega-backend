from backend.application.commands.equip import EquipCommand
from backend.application.ports.player_repository import PlayerRepository
from backend.domain.errors import RuleViolation


class EquipHandler:
    def __init__(self, players: PlayerRepository):
        self.players = players

    def handle(self, command: EquipCommand) -> None:
        player = self.players.get(command.actor_id)
        if player is None:
            raise RuleViolation("UNKNOWN_PLAYER")
        player.equip(command.item_id)
        self.players.save(player)
