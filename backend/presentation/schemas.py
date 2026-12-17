from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from backend.domain.role import Role

Identifier = Annotated[str, Field(pattern=r"^[\w-]{1,64}$")]


class RequestBody(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Equip(RequestBody):
    item: Identifier = Field(examples=["s1"])


class Craft(Equip):
    recipe: Identifier = Field(examples=["sword"])


class Learn(RequestBody):
    ability: Identifier = Field(examples=["dash"])


class SaveBuild(RequestBody):
    build: Identifier = Field(examples=["first"])


class Team(RequestBody):
    party: Identifier = Field(examples=["alpha"])
    members: list[Identifier] = Field(max_length=100, examples=[["lina"]])
    quest: Identifier = Field(examples=["pass"])


class March(RequestBody):
    ability: Identifier | None = Field(default=None, examples=["dash"])


class Rename(RequestBody):
    name: str = Field(examples=["Алёна"], min_length=1, max_length=100, pattern=r"\S")


class ChangeRole(RequestBody):
    role: Role = Field(examples=["player"])
