#!/usr/bin/env python3
"""Command-line interface and REPL for MiniLang.

Examples:
    python main.py examples/factorial.ml            # check and run
    python main.py examples/factorial.ml --check    # syntax only
    python main.py examples/factorial.ml --tokens   # show tokens
    python main.py examples/factorial.ml --ast      # show the AST
    python main.py                                  # REPL
    python main.py --turing increment --tape 1011   # Turing machine demo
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
    """Analysis phases (no execution): text -> tokens -> AST."""
    tokens = tokenize(source)  # module 1
    program = Parser(tokens).parse()  # module 2
    return tokens, program


def repl(max_steps: int) -> int:
    interp = Interpreter(max_steps=max_steps)  # one environment for the whole session
    print("MiniLang REPL. Type exit to quit")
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
            continue  # block not closed yet: wait for more input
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
    print(f"\nInput: {tape}  ->  Output: {result.tape}  (steps: {result.steps})")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="minilang", description="MiniLang interpreter")
    ap.add_argument("file", nargs="?", help="program file (.ml); without it the REPL starts")
    ap.add_argument("--tokens", action="store_true", help="show tokens")
    ap.add_argument("--ast", action="store_true", help="show the AST")
    ap.add_argument(
        "--check",
        action="store_true",
        help="check syntax only, do not execute",
    )
    ap.add_argument("--max-steps", type=int, default=100_000, help="execution step limit")
    ap.add_argument("--turing", choices=sorted(MACHINES), help="Turing machine demo")
    ap.add_argument("--tape", help="input tape for --turing")
    args = ap.parse_args(argv)

    if args.turing:
        return run_turing(args.turing, args.tape)
    if not args.file:
        return repl(args.max_steps)

    try:
        with open(args.file, encoding="utf-8") as fh:
            source = fh.read()
    except OSError as err:
        print(f"Could not open file: {err}", file=sys.stderr)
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
                f"Syntax is correct (top-level statements: {len(program.statements)}). "
                "The program was NOT executed."
            )
            return 0
        Interpreter(max_steps=args.max_steps).run(program)  # module 3
    except MiniLangError as err:
        print(err, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
