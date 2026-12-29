"""Nodes of the abstract syntax tree (AST).

This is the CONTRACT between the parser and the interpreter. The `line` field is only
needed for error messages and does not take part in comparison (compare=False),
so tests can compare trees structurally.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Union


def _pos() -> int:
    return field(default=0, compare=False, repr=False)


# ----- expressions -----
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


# ----- statements -----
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
