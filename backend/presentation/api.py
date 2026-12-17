from secrets import compare_digest
from unicodedata import normalize

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import PlainTextResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from backend.application.queries import fields, report, snapshot
from backend.application.result import CommandResult
from backend.domain.role import Role
from backend.presentation.schemas import (
    ChangeRole,
    Craft,
    Equip,
    Learn,
    March,
    Rename,
    SaveBuild,
    Team,
)
from backend.presentation.swagger import (
    AUTH_ERRORS,
    COMMAND_ERRORS,
    DENIED,
    REPORT_ERRORS,
    PartyId,
    PlayerId,
    QuestId,
)


def name_key(name):
    return normalize("NFC", name).casefold()


def routes(store, tokens):
    router = APIRouter(prefix="/api/v1", responses=AUTH_ERRORS)
    bearer = HTTPBearer(
        auto_error=False,
        description="Вставьте значение токена из .guild/tokens.json без префикса Bearer.",
    )

    credentials = Depends(bearer)

    def authenticate(auth: HTTPAuthorizationCredentials | None = credentials):
        if auth:
            for player, token in tokens.items():
                if compare_digest(auth.credentials.encode(), token.encode()):
                    return player
        raise HTTPException(
            401, "INVALID_TOKEN", headers={"WWW-Authenticate": "Bearer"}
        )

    current_player = Depends(authenticate)

    def execute(actor, command, **args):
        result = store.execute(actor, command, args)
        if not result.success:
            status = 409
            if result.code == "FORBIDDEN":
                status = 403
            elif result.code.startswith("UNKNOWN_"):
                status = 404
            raise HTTPException(status, result.code)
        return result

    @router.get(
        "/state",
        tags=["Гильдия"],
        summary="Посмотреть состояние гильдии",
        response_model=dict[str, object],
    )
    def state(actor=current_player):
        world = store.read()
        result = snapshot(world)
        del result["log"]
        result["actor"] = actor
        result["recipes"] = {k: fields(v) for k, v in world.recipes.items()}
        result["abilities"] = {k: fields(v) for k, v in world.abilities.items()}
        return result

    @router.get(
        "/players",
        tags=["Гильдия"],
        summary="Найти игроков по имени без учёта регистра",
        response_model=dict[str, str],
    )
    def players(name: str | None = None, actor=current_player):
        return {
            key: p.name
            for key, p in store.read().players.items()
            if name is None or name_key(name) == name_key(p.name)
        }

    @router.get(
        "/log",
        tags=["Управление"],
        summary="Посмотреть последние попытки команд",
        responses=DENIED,
        response_model=list[dict[str, str | bool]],
    )
    def log(limit: int = Query(100, ge=1, le=500), actor=current_player):
        if store.read().players[actor].role != Role.ADMIN:
            raise HTTPException(403, "FORBIDDEN")
        return store.log(limit)

    @router.get(
        "/parties/{party}/report",
        response_class=PlainTextResponse,
        tags=["Походы"],
        summary="Получить отчёт о завершённом походе в UTF-8",
        responses=REPORT_ERRORS,
    )
    def get_report(party: PartyId, actor=current_player):
        content = report(store.read(), party)
        if content is None:
            raise HTTPException(404, "REPORT_UNAVAILABLE")
        return PlainTextResponse(content)

    @router.post(
        "/craft",
        tags=["Подготовка"],
        summary="Создать предмет из руды",
        responses=COMMAND_ERRORS,
        response_model=CommandResult,
    )
    def craft(body: Craft, actor=current_player):
        return execute(actor, "craft", **body.model_dump())

    @router.post(
        "/equip",
        tags=["Подготовка"],
        summary="Надеть предмет и вернуть прежний в инвентарь",
        responses=COMMAND_ERRORS,
        response_model=CommandResult,
    )
    def equip(body: Equip, actor=current_player):
        return execute(actor, "equip", item=body.item)

    @router.post(
        "/learn",
        tags=["Подготовка"],
        summary="Изучить приём",
        responses=COMMAND_ERRORS,
        response_model=CommandResult,
    )
    def learn(body: Learn, actor=current_player):
        return execute(actor, "learn", ability=body.ability)

    @router.post(
        "/builds",
        tags=["Подготовка"],
        summary="Сохранить текущую энергию и экипировку",
        responses=COMMAND_ERRORS,
        response_model=CommandResult,
    )
    def save_build(body: SaveBuild, actor=current_player):
        return execute(actor, "save_build", build=body.build)

    @router.post(
        "/quests/{quest}/accept",
        tags=["Задания"],
        summary="Принять задание",
        responses=COMMAND_ERRORS,
        response_model=CommandResult,
    )
    def accept(quest: QuestId, actor=current_player):
        return execute(actor, "accept", quest=quest)

    @router.post(
        "/quests/{quest}/claim",
        tags=["Задания"],
        summary="Забрать награду один раз",
        responses=COMMAND_ERRORS,
        response_model=CommandResult,
    )
    def claim(quest: QuestId, actor=current_player):
        return execute(actor, "claim", quest=quest)

    @router.post(
        "/parties",
        tags=["Походы"],
        summary="Собрать отряд из игроков, принявших задание",
        responses=COMMAND_ERRORS,
        response_model=CommandResult,
    )
    def party(body: Team, actor=current_player):
        return execute(actor, "party", **body.model_dump())

    @router.post(
        "/parties/{party}/march",
        tags=["Походы"],
        summary="Пройти один этап с приёмом или без него",
        responses=COMMAND_ERRORS,
        response_model=CommandResult,
    )
    def march(party: PartyId, body: March | None = None, actor=current_player):
        return execute(
            actor, "march", party=party, ability=body.ability if body else None
        )

    @router.patch(
        "/players/{player}/name",
        tags=["Управление"],
        summary="Переименовать игрока",
        responses=COMMAND_ERRORS,
        response_model=CommandResult,
    )
    def rename_player(player: PlayerId, body: Rename, actor=current_player):
        return execute(actor, "rename_player", player=player, name=body.name)

    @router.patch(
        "/quests/{quest}/name",
        tags=["Управление"],
        summary="Переименовать задание",
        responses=COMMAND_ERRORS,
        response_model=CommandResult,
    )
    def rename_quest(quest: QuestId, body: Rename, actor=current_player):
        return execute(actor, "rename_quest", quest=quest, name=body.name)

    @router.patch(
        "/players/{player}/role",
        tags=["Управление"],
        summary="Изменить роль игрока",
        responses=COMMAND_ERRORS,
        response_model=CommandResult,
    )
    def set_role(player: PlayerId, body: ChangeRole, actor=current_player):
        return execute(actor, "set_role", player=player, role=body.role)

    return router
