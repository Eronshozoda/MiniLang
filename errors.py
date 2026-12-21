"""Иерархия ошибок MiniLang.

Каждая стадия конвейера бросает СВОЮ ошибку. Это позволяет main.py
отличить лексическую ошибку от синтаксической и от ошибки выполнения.
"""

from __future__ import annotations


class MiniLangError(Exception):
    """Базовая ошибка с позицией в исходном коде."""

    kind = "Ошибка"

    def __init__(self, message: str, line: int | None = None, col: int | None = None):
        super().__init__(message)
        self.message = message
        self.line = line
        self.col = col

    def __str__(self) -> str:
        loc = ""
        if self.line:
            loc = f" (строка {self.line}"
            loc += f", столбец {self.col})" if self.col else ")"
        return f"{self.kind}: {self.message}{loc}"


class LexError(MiniLangError):
    kind = "Лексическая ошибка"


class ParseError(MiniLangError):
    kind = "Синтаксическая ошибка"


class MiniRuntimeError(MiniLangError):
    kind = "Ошибка выполнения"
