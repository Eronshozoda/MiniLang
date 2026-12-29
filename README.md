# MiniLang: a mini interpreter in Python

Pipeline: `text -> [Lexer/DFA] -> tokens -> [Parser/CFG] -> AST -> [Interpreter] -> result`

| Module | Folder | Owner | Course topic |
|---|---|---|---|
| 1. Lexical analysis | `lexer/` | Participant 1 | regular expressions, DFA |
| 2. Syntax analysis | `parsing/` | Participant 2 | CFG, parser, AST |
| 3. Execution + Turing machine | `interpreter/`, `turing/`, `main.py` | Participant 3 | semantics, Turing machine |

(The folder is called `parsing`, not `parser`: the name `parser` clashes with the Python standard library before version 3.10.)

## Running
    pip install -r requirements-dev.txt
    python main.py examples/demo.ml              # check + execute
    python main.py examples/demo.ml --check      # syntax only
    python main.py examples/demo.ml --tokens --ast
    python main.py                               # REPL
    python main.py --turing increment --tape 1011
    pytest
    python verify.py --tests                     # self-check against the assignment requirements
    python docs/make_diagrams.py                 # PNG diagrams of the DFAs in docs/dfa/ (needs Graphviz)

## The language
Keywords: `if else while print`. Operators: `+ - * / %`, `= == != < > <= >=`. Comments: `# ...`.

    program    -> stmt*
    stmt       -> assign | print_stmt | if_stmt | while_stmt
    assign     -> ID '=' expr ';'
    print_stmt -> 'print' '(' expr ')' ';'
    if_stmt    -> 'if' '(' cond ')' block ('else' block)?
    while_stmt -> 'while' '(' cond ')' block
    block      -> '{' stmt* '}'
    cond       -> expr RELOP expr
    expr       -> term (('+' | '-') term)*
    term       -> factor (('*' | '/' | '%') factor)*
    factor     -> NUMBER | ID | '(' expr ')' | '-' factor

## Contracts between modules
    tokenize(source: str) -> list[Token]          # lexer.lexer
    Parser(tokens).parse() -> Program             # parsing.parser
    Interpreter().run(program) -> None            # interpreter.interpreter
Errors: `LexError`, `ParseError`, `MiniRuntimeError` (all inherit from `MiniLangError`, see `errors.py`).
