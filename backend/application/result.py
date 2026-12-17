from dataclasses import dataclass


@dataclass(frozen=True)
class CommandResult:
    success: bool
    code: str
    data: object = None
