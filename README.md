# MiniLang: мини-интерпретатор на Python

Конвейер: `текст → [Lexer/DFA] → токены → [Parser/CFG] → AST → [Interpreter] → результат`

| Модуль | Папка | Ответственный | Тема курса |
|---|---|---|---|
| 1. Лексический анализ | `lexer/` | Участник 1 | регулярки, DFA |
| 2. Синтаксический анализ | `parsing/` | Участник 2 | CFG, парсер, AST |
| 3. Выполнение + МТ | `interpreter/`, `turing/`, `main.py` | Участник 3 | семантика, машина Тьюринга |

(Папка называется `parsing`, а не `parser`: имя `parser` конфликтует со стандартной библиотекой Python до версии 3.10.)

## Запуск
    pip install -r requirements-dev.txt
    python main.py examples/demo.ml              # проверка + выполнение
    python main.py examples/demo.ml --check      # только синтаксис
    python main.py examples/demo.ml --tokens --ast
    python main.py                               # REPL
    python main.py --turing increment --tape 1011
    pytest
    python verify.py --tests                     # самопроверка по требованиям задания
    python docs/make_diagrams.py                 # PNG-диаграммы DFA в docs/dfa/ (нужен Graphviz)

## Язык
Ключевые слова: `if else while print`. Операторы: `+ - * / %`, `= == != < > <= >=`. Комментарии: `# ...`.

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

## Контракты между модулями
    tokenize(source: str) -> list[Token]          # lexer.lexer
    Parser(tokens).parse() -> Program             # parsing.parser
    Interpreter().run(program) -> None            # interpreter.interpreter
Ошибки: `LexError`, `ParseError`, `MiniRuntimeError` (все наследуют `MiniLangError`, `errors.py`).
