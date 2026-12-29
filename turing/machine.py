"""Simulator of a deterministic Turing machine.

TM = (states, tape alphabet, transition table, start, halting states).
The tape is infinite in both directions (stored as a dict position -> symbol).
Transition: (state, symbol) -> (new_state, symbol_to_write, move L/R/N).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from errors import MiniRuntimeError

Transition = tuple[str, str, str]


@dataclass
class TMResult:
    tape: str
    state: str
    accepted: bool
    steps: int
    trace: list[str] = field(default_factory=list)


@dataclass
class TuringMachine:
    transitions: dict[tuple[str, str], Transition]
    start_state: str
    halt_states: frozenset[str]
    blank: str = "_"

    def _render(self, tape: dict[int, str], head: int, state: str) -> str:
        cells = [p for p, s in tape.items() if s != self.blank] + [head]
        lo, hi = min(cells), max(cells)
        body = ""
        for p in range(lo, hi + 1):
            sym = tape.get(p, self.blank)
            body += f"[{sym}]" if p == head else f" {sym} "
        return f"{state:>7} | {body}"

    def run(self, tape_input: str, max_steps: int = 10_000, trace: bool = False) -> TMResult:
        tape = {i: ch for i, ch in enumerate(tape_input)}
        head, state, steps = 0, self.start_state, 0
        log: list[str] = []
        while state not in self.halt_states:
            if trace:
                log.append(self._render(tape, head, state))
            key = (state, tape.get(head, self.blank))
            if key not in self.transitions:
                break  # no transition -> the machine halts and rejects
            if steps >= max_steps:
                raise MiniRuntimeError(f"Turing machine exceeded the limit of {max_steps} steps")
            state, write, move = self.transitions[key]
            tape[head] = write
            head += {"L": -1, "R": 1, "N": 0}[move]
            steps += 1
        if trace:
            log.append(self._render(tape, head, state))
        used = sorted(p for p, s in tape.items() if s != self.blank)
        result = (
            "".join(tape.get(p, self.blank) for p in range(used[0], used[-1] + 1)) if used else ""
        )
        return TMResult(result, state, state in self.halt_states, steps, log)
