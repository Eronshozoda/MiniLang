"""Таблица символов: имя переменной -> значение."""

from __future__ import annotations

from errors import MiniRuntimeError


class Environment:
    def __init__(self) -> None:
        self._vars: dict[str, int | float] = {}

    def set(self, name: str, value: int | float) -> None:
        self._vars[name] = value

    def get(self, name: str, line: int = 0) -> int | float:
        if name not in self._vars:
            raise MiniRuntimeError(f"необъявленная переменная '{name}'", line)
        return self._vars[name]

    def snapshot(self) -> dict[str, int | float]:
        return dict(self._vars)
