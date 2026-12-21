"""Готовые машины Тьюринга для демонстрации."""
from __future__ import annotations

from turing.machine import TuringMachine


def binary_increment() -> TuringMachine:
    """Прибавляет 1 к двоичному числу: 1011 -> 1100."""
    return TuringMachine(
        transitions={
            ("scan", "0"): ("scan", "0", "R"),    # идём вправо до конца числа
            ("scan", "1"): ("scan", "1", "R"),
            ("scan", "_"): ("carry", "_", "L"),   # конец: возвращаемся с переносом
            ("carry", "1"): ("carry", "0", "L"),  # 1+1 = 0, перенос дальше
            ("carry", "0"): ("halt", "1", "N"),   # 0+1 = 1, готово
            ("carry", "_"): ("halt", "1", "N"),   # число было из одних 1
        },
        start_state="scan",
        halt_states=frozenset({"halt"}),
    )


def unary_addition() -> TuringMachine:
    """Складывает числа в унарной записи: 111+11 -> 11111."""
    return TuringMachine(
        transitions={
            ("q0", "1"): ("q0", "1", "R"),
            ("q0", "+"): ("q1", "1", "R"),   # '+' заменяем на 1, склеивая числа
            ("q1", "1"): ("q1", "1", "R"),
            ("q1", "_"): ("q2", "_", "L"),   # дошли до конца
            ("q2", "1"): ("halt", "_", "N"), # стираем лишнюю единицу
        },
        start_state="q0",
        halt_states=frozenset({"halt"}),
    )


MACHINES = {
    "increment": (binary_increment, "1011"),
    "unary": (unary_addition, "111+11"),
}
