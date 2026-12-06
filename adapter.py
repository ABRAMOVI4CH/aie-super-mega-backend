"""Граница автопроверки: INTERFACE.md. Игровой код разместите в своих модулях.

GameAdapter показывает сигнатуры; класс можно заменить своим адаптером.
"""

class GameAdapter:
    def execute(self, actor, command, **args):
        """Вызвать команду, вернуть bool и записать результат в журнал."""
        raise NotImplementedError

    def view(self):
        """Вернуть независимый снимок состояния."""
        raise NotImplementedError

    def report(self, party):
        """Вернуть UTF-8 bytes завершённого отчёта либо None."""
        raise NotImplementedError


def create_game(data):
    """Создать независимую игру из контрольных данных; вернуть объект execute/view/report."""
    raise NotImplementedError
