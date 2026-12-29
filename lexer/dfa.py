"""Deterministic finite automata (DFA) for lexical analysis.

An automaton is defined by a transition table (state, symbol_class) -> state.
If there is no transition the automaton "dies" (an implicit trap state).
The longest_match method implements the MAXIMAL MUNCH principle
(maximal munch): take the longest prefix that the automaton accepts.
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
    classify: Callable[[str], str]  # character -> character class (the automaton's alphabet)

    def longest_match(self, text: str, pos: int) -> int:
        """Length of the longest accepted prefix of text[pos:], or 0."""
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
        """Text transition table (for the report)."""
        lines = [f"DFA {self.name}: start={self.start}, accepting={sorted(self.accepting)}"]
        for (s, c), t in sorted(self.transitions.items()):
            lines.append(f"  δ({s}, {c!r}) = {t}")
        return "\n".join(lines)

    def to_dot(self) -> str:
        """Graphviz DOT description: `dot -Tpng` produces a diagram for the report."""
        out = [f"digraph {self.name} {{", "  rankdir=LR;", "  node [shape=circle];"]
        for s in sorted(self.accepting):
            out.append(f"  {s} [shape=doublecircle];")
        out.append(f"  start [shape=point]; start -> {self.start};")
        for (s, c), t in sorted(self.transitions.items()):
            out.append(f'  {s} -> {t} [label="{c}"];')
        out.append("}")
        return "\n".join(out)


# ---------- Identifier: [a-zA-Z_][a-zA-Z0-9_]* ----------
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


# ---------- Number: [0-9]+(\.[0-9]+)? ----------
def _classify_number(ch: str) -> str:
    if ch.isascii() and ch.isdigit():
        return "digit"
    if ch == ".":
        return "dot"
    return "other"


NUMBER_DFA = DFA(
    name="NUMBER",
    start=0,
    accepting=frozenset({1, 3}),  # 1 = integer part, 3 = fractional part
    transitions={
        (0, "digit"): 1,
        (1, "digit"): 1,
        (1, "dot"): 2,  # a digit is required after the dot
        (2, "digit"): 3,
        (3, "digit"): 3,
    },
    classify=_classify_number,
)


# ---------- Operators and delimiters: the automaton is built as a prefix tree ----------
def build_operator_dfa(operators: list[str]) -> DFA:
    """Builds a DFA that accepts exactly the strings in `operators`.

    This is how `=` and `==` are told apart at the automaton level: after the first '='
    the state is accepting, but it has a transition on a second '='.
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
