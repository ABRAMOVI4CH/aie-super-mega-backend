from functools import wraps


def log_command(execute):
    @wraps(execute)
    def wrapper(self, actor, command, **args):
        ok = False
        try:
            result = execute(self, actor, command, **args)
            ok = result.success
            return result
        finally:
            self.log.append({"actor": actor, "command": command, "ok": ok})

    return wrapper
