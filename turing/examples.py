"""Ready-made Turing machines for demonstration."""

from __future__ import annotations

from turing.machine import TuringMachine


def binary_increment() -> TuringMachine:
    """Adds 1 to a binary number: 1011 -> 1100."""
    return TuringMachine(
        transitions={
            ("scan", "0"): ("scan", "0", "R"),  # move right to the end of the number
            ("scan", "1"): ("scan", "1", "R"),
            ("scan", "_"): ("carry", "_", "L"),  # end reached: turn back carrying 1
            ("carry", "1"): ("carry", "0", "L"),  # 1+1 = 0, carry on
            ("carry", "0"): ("halt", "1", "N"),  # 0+1 = 1, done
            ("carry", "_"): ("halt", "1", "N"),  # the number was all 1s
        },
        start_state="scan",
        halt_states=frozenset({"halt"}),
    )


def unary_addition() -> TuringMachine:
    """Adds numbers in unary notation: 111+11 -> 11111."""
    return TuringMachine(
        transitions={
            ("q0", "1"): ("q0", "1", "R"),
            ("q0", "+"): ("q1", "1", "R"),  # replace '+' with 1, joining the numbers
            ("q1", "1"): ("q1", "1", "R"),
            ("q1", "_"): ("q2", "_", "L"),  # reached the end
            ("q2", "1"): ("halt", "_", "N"),  # erase the extra stroke
        },
        start_state="q0",
        halt_states=frozenset({"halt"}),
    )


MACHINES = {
    "increment": (binary_increment, "1011"),
    "unary": (unary_addition, "111+11"),
}
