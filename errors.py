"""Error hierarchy for MiniLang.

Every stage of the pipeline raises ITS OWN error. This lets main.py
tell a lexical error from a syntax error and from a runtime error.
"""

from __future__ import annotations


class MiniLangError(Exception):
    """Base error carrying a position in the source code."""

    kind = "Error"

    def __init__(self, message: str, line: int | None = None, col: int | None = None):
        super().__init__(message)
        self.message = message
        self.line = line
        self.col = col

    def __str__(self) -> str:
        loc = ""
        if self.line:
            loc = f" (line {self.line}"
            loc += f", column {self.col})" if self.col else ")"
        return f"{self.kind}: {self.message}{loc}"


class LexError(MiniLangError):
    kind = "Lexical error"


class ParseError(MiniLangError):
    kind = "Syntax error"


class MiniRuntimeError(MiniLangError):
    kind = "Runtime error"
