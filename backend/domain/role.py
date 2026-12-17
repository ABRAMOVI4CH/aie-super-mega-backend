from enum import Enum


class Role(str, Enum):
    GUEST = "guest"
    PLAYER = "player"
    ADMIN = "admin"
