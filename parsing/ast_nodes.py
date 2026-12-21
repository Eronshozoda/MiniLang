"""Узлы абстрактного синтаксического дерева (AST).

Это КОНТРАКТ между парсером и интерпретатором. Поле `line` нужно только
для сообщений об ошибках и не участвует в сравнении (compare=False),
поэтому в тестах можно сравнивать деревья структурно.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Union


def _pos() -> int:
    return field(default=0, compare=False, repr=False)


# ----- выражения -----
@dataclass
class Number:
    value: Union[int, float]


@dataclass
class Var:
    name: str
    line: int = _pos()


@dataclass
class UnaryOp:
    op: str
    operand: "Expr"
    line: int = _pos()


@dataclass
class BinOp:
    op: str  # + - * / %
    left: "Expr"
    right: "Expr"
    line: int = _pos()


@dataclass
class Compare:
    op: str  # == != < > <= >=
    left: "Expr"
    right: "Expr"
    line: int = _pos()


Expr = Union[Number, Var, UnaryOp, BinOp]


# ----- инструкции -----
@dataclass
class Assign:
    name: str
    value: Expr
    line: int = _pos()


@dataclass
class Print:
    value: Expr
    line: int = _pos()


@dataclass
class If:
    condition: Compare
    then_block: list["Stmt"]
    else_block: list["Stmt"] | None = None
    line: int = _pos()


@dataclass
class While:
    condition: Compare
    body: list["Stmt"]
    line: int = _pos()


Stmt = Union[Assign, Print, If, While]


@dataclass
class Program:
    statements: list[Stmt]
