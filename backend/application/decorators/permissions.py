from functools import wraps

from backend.application.result import CommandResult
from backend.domain.role import Role


def check_permissions(execute):
    @wraps(execute)
    def wrapper(self, actor, entry, **args):
        player = self.players.get(actor)
        if player is None:
            return CommandResult(False, "UNKNOWN_PLAYER")
        if player.role != Role.ADMIN and (
            entry.admin_only or player.role != Role.PLAYER
        ):
            return CommandResult(False, "FORBIDDEN")
        return execute(self, actor, entry, **args)

    return wrapper
