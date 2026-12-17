from typing import Protocol, TypedDict


class LogEntry(TypedDict):
    actor: str
    command: str
    ok: bool


class CommandLog(Protocol):
    def append(self, entry: LogEntry, /) -> None: ...
