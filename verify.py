#!/usr/bin/env python3
"""Самопроверка проекта: сверяет реализацию с требованиями задания.

Запуск:  python verify.py            (быстрая проверка)
         python verify.py --tests    (дополнительно запустить pytest)
"""

from __future__ import annotations

import subprocess
import sys

from errors import LexError, MiniRuntimeError, ParseError
from interpreter.interpreter import Interpreter
from lexer.dfa import IDENT_DFA, NUMBER_DFA
from lexer.lexer import OPERATOR_DFA, tokenize
from lexer.tokens import KEYWORDS, OPERATORS, TokenType as T
from parsing.ast_nodes import Assign, BinOp, Number, Program
from parsing.parser import Parser
from turing.examples import binary_increment, unary_addition


def _run(source: str) -> list[str]:
    out: list[str] = []
    Interpreter(output=out.append).run(Parser(tokenize(source)).parse())
    return out


def _raises(exc: type[Exception], fn) -> bool:
    try:
        fn()
    except exc:
        return True
    return False


def check_vocabulary() -> bool:
    return len(KEYWORDS) == 4 and len(OPERATORS) >= 17


def check_dfa_lexer() -> bool:
    types = [t.type for t in tokenize("x == 3.5;")]
    dfas_ok = (
        IDENT_DFA.longest_match("abc1", 0) == 4
        and NUMBER_DFA.longest_match("3.14", 0) == 4
        and OPERATOR_DFA.longest_match("<=", 0) == 2
    )
    return dfas_ok and types == [T.ID, T.EQ, T.NUMBER, T.SEMI, T.EOF]


def check_grammar_documented() -> bool:
    return "stmt" in (Parser.__doc__ or "") or "->" in (
        sys.modules[Parser.__module__].__doc__ or ""
    )


def check_parser_validates() -> bool:
    ok = Parser(tokenize("x = 1;")).parse()
    bad = _raises(ParseError, lambda: Parser(tokenize("x = ;")).parse())
    return isinstance(ok, Program) and bad


def check_ast() -> bool:
    prog = Parser(tokenize("x = 1 + 2 * 3;")).parse()
    expected = Program([Assign("x", BinOp("+", Number(1), BinOp("*", Number(2), Number(3))))])
    return prog == expected


def check_execution() -> bool:
    arithmetic = _run("print((2 + 3) * 4);") == ["20"]
    assignment = _run("x = 5; y = x * 2; print(y);") == ["10"]
    conditional = _run("if (1 < 2) { print(1); } else { print(0); }") == ["1"]
    loop = _run("n = 5; r = 1; while (n > 1) { r = r * n; n = n - 1; } print(r);") == ["120"]
    return arithmetic and assignment and conditional and loop


def check_error_positions() -> bool:
    try:
        tokenize("x = 1;\ny = 2 @ 3;")
    except LexError as err:
        return (err.line, err.col) == (2, 7)
    return False


def check_turing() -> bool:
    inc = binary_increment().run("1011").tape == "1100"
    add = unary_addition().run("111+11").tape == "11111"
    return inc and add


def check_syntax_vs_execution() -> bool:
    source = "x = 1 / 0;"
    Parser(tokenize(source)).parse()  # синтаксис корректен
    return _raises(MiniRuntimeError, lambda: _run(source))  # но выполнение падает


def check_infinite_loop_guard() -> bool:
    prog = Parser(tokenize("while (1 < 2) { }")).parse()
    return _raises(MiniRuntimeError, lambda: Interpreter(max_steps=100).run(prog))


CHECKS = [
    ("Определены словарь и синтаксис языка", check_vocabulary),
    ("Лексический анализ на конечных автоматах (DFA)", check_dfa_lexer),
    ("Контекстно-свободная грамматика описана в парсере", check_grammar_documented),
    ("Парсер принимает корректные и отвергает неверные программы", check_parser_validates),
    ("Строится абстрактное синтаксическое дерево (AST)", check_ast),
    ("Выполнение: арифметика, присваивания, условия, циклы", check_execution),
    ("Ошибки содержат строку и столбец", check_error_positions),
    ("Машина Тьюринга: инкремент и унарное сложение", check_turing),
    ("Синтаксис верен, а выполнение падает (x = 1 / 0;)", check_syntax_vs_execution),
    ("Защита от бесконечного цикла", check_infinite_loop_guard),
]


def run_checks() -> list[tuple[str, bool]]:
    results = []
    for name, fn in CHECKS:
        try:
            ok = bool(fn())
        except Exception:  # любая неожиданная ошибка = проверка не пройдена
            ok = False
        results.append((name, ok))
    return results


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    print("Проверка требований проекта MiniLang\n" + "=" * 60)
    results = run_checks()
    for i, (name, ok) in enumerate(results, 1):
        print(f"{i:>2}. [{'OK' if ok else 'FAIL'}] {name}")
    passed = sum(ok for _, ok in results)
    print("=" * 60 + f"\nПройдено проверок: {passed} из {len(results)}")
    code = 0 if passed == len(results) else 1
    if "--tests" in argv:
        print("\nЗапуск автоматических тестов (pytest)...")
        proc = subprocess.run([sys.executable, "-m", "pytest", "-q"], check=False)
        code = code or proc.returncode
    return code


if __name__ == "__main__":
    sys.exit(main())
