#!/usr/bin/env python3
"""CLI и REPL для MiniLang.

Примеры:
    python main.py examples/factorial.ml            # проверить и выполнить
    python main.py examples/factorial.ml --check    # только синтаксис
    python main.py examples/factorial.ml --tokens   # показать токены
    python main.py examples/factorial.ml --ast      # показать AST
    python main.py                                  # REPL
    python main.py --turing increment --tape 1011   # демо машины Тьюринга
"""

from __future__ import annotations

import argparse
import sys

from errors import MiniLangError
from interpreter.interpreter import Interpreter
from lexer.lexer import tokenize
from parsing.parser import Parser
from parsing.tree_printer import format_ast
from turing.examples import MACHINES


def compile_source(source: str):
    """Фазы анализа (без выполнения): текст -> токены -> AST."""
    tokens = tokenize(source)  # модуль 1
    program = Parser(tokens).parse()  # модуль 2
    return tokens, program


def repl(max_steps: int) -> int:
    interp = Interpreter(max_steps=max_steps)  # одно окружение на всю сессию
    print("MiniLang REPL. Для выхода: exit")
    buffer = ""
    while True:
        try:
            line = input("... " if buffer else ">>> ")
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not buffer and line.strip() in {"exit", "quit"}:
            return 0
        buffer += line + "\n"
        if buffer.count("{") > buffer.count("}"):
            continue  # блок ещё не закрыт — ждём продолжения
        if buffer.strip():
            try:
                interp.run(Parser(tokenize(buffer)).parse())
            except MiniLangError as err:
                print(err)
        buffer = ""


def run_turing(name: str, tape: str | None) -> int:
    factory, default_tape = MACHINES[name]
    tape = tape or default_tape
    result = factory().run(tape, trace=True)
    print("\n".join(result.trace))
    print(f"\nВход: {tape}  ->  Выход: {result.tape}  (шагов: {result.steps})")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="minilang", description="Интерпретатор MiniLang")
    ap.add_argument("file", nargs="?", help="файл программы (.ml); без него — REPL")
    ap.add_argument("--tokens", action="store_true", help="показать токены")
    ap.add_argument("--ast", action="store_true", help="показать AST")
    ap.add_argument(
        "--check",
        action="store_true",
        help="только проверка синтаксиса, без выполнения",
    )
    ap.add_argument("--max-steps", type=int, default=100_000, help="лимит шагов выполнения")
    ap.add_argument("--turing", choices=sorted(MACHINES), help="демо машины Тьюринга")
    ap.add_argument("--tape", help="входная лента для --turing")
    args = ap.parse_args(argv)

    if args.turing:
        return run_turing(args.turing, args.tape)
    if not args.file:
        return repl(args.max_steps)

    try:
        with open(args.file, encoding="utf-8") as fh:
            source = fh.read()
    except OSError as err:
        print(f"Не удалось открыть файл: {err}", file=sys.stderr)
        return 2

    try:
        tokens, program = compile_source(source)
        if args.tokens:
            for t in tokens:
                print(f"{t.line}:{t.col}\t{t.type.name}\t{t.value!r}")
        if args.ast:
            print(format_ast(program))
        if args.check:
            print(
                f"Синтаксис корректен (инструкций верхнего уровня: {len(program.statements)}). "
                "Программа НЕ выполнялась."
            )
            return 0
        Interpreter(max_steps=args.max_steps).run(program)  # модуль 3
    except MiniLangError as err:
        print(err, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
