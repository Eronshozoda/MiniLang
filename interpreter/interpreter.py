"""Интерпретатор: обход AST по паттерну Visitor.

Для каждого класса узла есть метод visit_<ИмяКласса>. Диспетчеризация —
в методе visit(). Защита от бесконечных циклов — счётчик шагов.
"""

from __future__ import annotations

import operator
from typing import Any, Callable

from errors import MiniRuntimeError
from interpreter.environment import Environment
from parsing.ast_nodes import (
    Assign,
    BinOp,
    Compare,
    If,
    Number,
    Print,
    Program,
    UnaryOp,
    Var,
    While,
)

_COMPARE: dict[str, Callable[[Any, Any], bool]] = {
    "==": operator.eq,
    "!=": operator.ne,
    "<": operator.lt,
    ">": operator.gt,
    "<=": operator.le,
    ">=": operator.ge,
}


class Interpreter:
    def __init__(
        self,
        output: Callable[[str], None] = print,
        max_steps: int = 100_000,
        env: Environment | None = None,
    ):
        self.output = output
        self.max_steps = max_steps
        self.env = env or Environment()
        self.steps = 0

    # ---------- публичный интерфейс ----------
    def run(self, program: Program) -> None:
        self.steps = 0
        self.visit(program)

    # ---------- диспетчер Visitor ----------
    def visit(self, node: Any) -> Any:
        method = getattr(self, f"visit_{type(node).__name__}", None)
        if method is None:
            raise MiniRuntimeError(f"неизвестный узел AST: {type(node).__name__}")
        return method(node)

    def _tick(self, line: int = 0) -> None:
        self.steps += 1
        if self.steps > self.max_steps:
            raise MiniRuntimeError(
                f"превышен лимит шагов ({self.max_steps}), возможен бесконечный цикл",
                line,
            )

    def _exec_block(self, stmts: list) -> None:
        for stmt in stmts:
            self.visit(stmt)

    # ---------- инструкции ----------
    def visit_Program(self, node: Program) -> None:
        self._exec_block(node.statements)

    def visit_Assign(self, node: Assign) -> None:
        self._tick(node.line)
        self.env.set(node.name, self.visit(node.value))

    def visit_Print(self, node: Print) -> None:
        self._tick(node.line)
        self.output(str(self.visit(node.value)))

    def visit_If(self, node: If) -> None:
        self._tick(node.line)
        if self.visit(node.condition):
            self._exec_block(node.then_block)
        elif node.else_block is not None:
            self._exec_block(node.else_block)

    def visit_While(self, node: While) -> None:
        while self.visit(node.condition):
            self._tick(node.line)  # тик на каждой итерации, даже при пустом теле
            self._exec_block(node.body)

    # ---------- выражения ----------
    def visit_Number(self, node: Number) -> int | float:
        return node.value

    def visit_Var(self, node: Var) -> int | float:
        return self.env.get(node.name, node.line)

    def visit_UnaryOp(self, node: UnaryOp) -> int | float:
        return -self.visit(node.operand)

    def visit_Compare(self, node: Compare) -> bool:
        return _COMPARE[node.op](self.visit(node.left), self.visit(node.right))

    def visit_BinOp(self, node: BinOp) -> int | float:
        left, right = self.visit(node.left), self.visit(node.right)
        op = node.op
        if op == "+":
            return left + right
        if op == "-":
            return left - right
        if op == "*":
            return left * right
        if op in ("/", "%") and right == 0:
            what = "деление" if op == "/" else "остаток от деления"
            raise MiniRuntimeError(f"{what} на ноль", node.line)
        if op == "/":
            # 6/3 -> 2 (int), 7/2 -> 3.5 (float)
            if isinstance(left, int) and isinstance(right, int) and left % right == 0:
                return left // right
            return left / right
        if op == "%":
            return left % right
        raise MiniRuntimeError(f"неизвестный оператор '{op}'", node.line)
