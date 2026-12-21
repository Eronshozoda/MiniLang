"""Детерминированные конечные автоматы (DFA) для лексического анализа.

Автомат задаётся таблицей переходов (состояние, класс_символа) -> состояние.
Если перехода нет — автомат «умирает» (неявное состояние-ловушка).
Метод longest_match реализует принцип МАКСИМАЛЬНОГО СОВПАДЕНИЯ
(maximal munch): берём самый длинный префикс, который автомат принимает.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

State = int


@dataclass(frozen=True)
class DFA:
    name: str
    start: State
    accepting: frozenset[State]
    transitions: dict[tuple[State, str], State]
    classify: Callable[[str], str]  # символ -> класс символа (алфавит автомата)

    def longest_match(self, text: str, pos: int) -> int:
        """Длина самого длинного принимаемого префикса text[pos:], либо 0."""
        state = self.start
        last_accept = 0
        for i in range(pos, len(text)):
            nxt = self.transitions.get((state, self.classify(text[i])))
            if nxt is None:
                break
            state = nxt
            if state in self.accepting:
                last_accept = i - pos + 1
        return last_accept

    def to_table(self) -> str:
        """Текстовая таблица переходов (для отчёта)."""
        lines = [f"DFA {self.name}: старт={self.start}, принимающие={sorted(self.accepting)}"]
        for (s, c), t in sorted(self.transitions.items()):
            lines.append(f"  δ({s}, {c!r}) = {t}")
        return "\n".join(lines)

    def to_dot(self) -> str:
        """Описание в формате Graphviz DOT: `dot -Tpng` даёт диаграмму для отчёта."""
        out = [f"digraph {self.name} {{", "  rankdir=LR;", "  node [shape=circle];"]
        for s in sorted(self.accepting):
            out.append(f"  {s} [shape=doublecircle];")
        out.append(f"  start [shape=point]; start -> {self.start};")
        for (s, c), t in sorted(self.transitions.items()):
            out.append(f'  {s} -> {t} [label="{c}"];')
        out.append("}")
        return "\n".join(out)


# ---------- Идентификатор: [a-zA-Z_][a-zA-Z0-9_]* ----------
def _classify_ident(ch: str) -> str:
    if ch.isascii() and (ch.isalpha() or ch == "_"):
        return "letter"
    if ch.isascii() and ch.isdigit():
        return "digit"
    return "other"


IDENT_DFA = DFA(
    name="IDENT",
    start=0,
    accepting=frozenset({1}),
    transitions={(0, "letter"): 1, (1, "letter"): 1, (1, "digit"): 1},
    classify=_classify_ident,
)


# ---------- Число: [0-9]+(\.[0-9]+)? ----------
def _classify_number(ch: str) -> str:
    if ch.isascii() and ch.isdigit():
        return "digit"
    if ch == ".":
        return "dot"
    return "other"


NUMBER_DFA = DFA(
    name="NUMBER",
    start=0,
    accepting=frozenset({1, 3}),  # 1 = целая часть, 3 = дробная часть
    transitions={
        (0, "digit"): 1,
        (1, "digit"): 1,
        (1, "dot"): 2,    # после точки обязательна цифра
        (2, "digit"): 3,
        (3, "digit"): 3,
    },
    classify=_classify_number,
)


# ---------- Операторы и разделители: автомат строится как префиксное дерево ----------
def build_operator_dfa(operators: list[str]) -> DFA:
    """Строит DFA, принимающий ровно строки из `operators`.

    Так `=` и `==` различаются на уровне автомата: после первого '='
    состояние принимающее, но из него есть переход по второму '='.
    """
    transitions: dict[tuple[State, str], State] = {}
    accepting: set[State] = set()
    next_state = 1
    for op in operators:
        s = 0
        for ch in op:
            key = (s, ch)
            if key not in transitions:
                transitions[key] = next_state
                next_state += 1
            s = transitions[key]
        accepting.add(s)
    return DFA("OPERATOR", 0, frozenset(accepting), transitions, classify=lambda ch: ch)
