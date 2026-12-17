from backend.application.decorators.logging import log_command
from backend.application.decorators.permissions import check_permissions
from backend.application.ports.command_log import CommandLog
from backend.application.ports.player_repository import PlayerRepository
from backend.application.registry import CommandRegistry, Registration
from backend.application.result import CommandResult
from backend.domain.errors import RuleViolation


class CommandBus:
    def __init__(
        self, registry: CommandRegistry, players: PlayerRepository, log: CommandLog
    ):
        self.registry = registry
        self.players = players
        self.log = log

    @log_command
    def execute(self, actor: str, command: str, **args) -> CommandResult:
        entry = self.registry.get(command)
        if entry is None:
            return CommandResult(False, "UNKNOWN_COMMAND")
        return self._dispatch(actor, entry, **args)

    @check_permissions
    def _dispatch(self, actor: str, entry: Registration, **args) -> CommandResult:
        try:
            data = entry.handler(actor, **args)
        except RuleViolation as error:
            return CommandResult(False, str(error))
        return CommandResult(True, "OK", data)
