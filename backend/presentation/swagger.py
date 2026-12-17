"""Описание игры для Swagger UI."""

from typing import Annotated

from fastapi import Path
from pydantic import BaseModel

from backend.presentation.schemas import Identifier

QuestId = Annotated[Identifier, Path(description="ID задания", examples=["pass"])]
PartyId = Annotated[Identifier, Path(description="ID отряда", examples=["alpha"])]
PlayerId = Annotated[Identifier, Path(description="ID игрока", examples=["lina"])]

DESCRIPTION = """
Нажмите **Authorize** и вставьте токен `lina` из локального файла
`.guild/tokens.json` без кавычек и префикса Bearer.
Откройте **GET /api/v1/state** и выберите **Try it out → Execute**, чтобы увидеть
игроков, доступные рецепты, приёмы и задания.

### Первый поход на новой базе

1. Создайте меч `s1`, наденьте его и изучите `dash`.
2. Примите задание `pass` и создайте отряд `alpha` с участником `lina`.
3. Пройдите два этапа. Для первого используйте пример с `dash`, для второго отправьте `{}`.
4. Откройте отчёт отряда `alpha` и заберите награду за `pass`.

Для смены игрока нажмите **Authorize → Logout** и введите его токен.
"""

TAGS = [
    {"name": "Гильдия", "description": "Состояние игры и поиск персонажей."},
    {"name": "Подготовка", "description": "Экипировка, приёмы и сохранённые билды."},
    {
        "name": "Задания",
        "description": "Прогресс и награды учитываются отдельно для каждого игрока.",
    },
    {"name": "Походы", "description": "Сбор отряда, этапы и текстовые отчёты."},
    {"name": "Управление", "description": "Требуется токен игрока с ролью admin."},
]


class ErrorResponse(BaseModel):
    detail: str


def error(description, code):
    return {
        "description": description,
        "model": ErrorResponse,
        "content": {"application/json": {"example": {"detail": code}}},
    }


AUTH_ERRORS = {401: error("Токен отсутствует или недействителен", "INVALID_TOKEN")}
DENIED = {403: error("Недостаточно прав", "FORBIDDEN")}
COMMAND_ERRORS = {
    **DENIED,
    404: error("Неизвестный идентификатор", "UNKNOWN_PLAYER"),
    409: error("Игровые правила не позволяют выполнить действие", "NOT_ENOUGH_ENERGY"),
}
REPORT_ERRORS = {404: error("Отряд не найден или поход ещё идёт", "REPORT_UNAVAILABLE")}
