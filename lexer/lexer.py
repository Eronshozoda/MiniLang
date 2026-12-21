"""Лексический анализатор: текст программы -> список токенов.

Алгоритм: на каждой позиции запускаем все DFA и выбираем самое длинное
совпадение (maximal munch). Пробелы и комментарии `# ...` пропускаются.
"""
from __future__ import annotations

from errors import LexError
from lexer.dfa import DFA, IDENT_DFA, NUMBER_DFA, build_operator_dfa
from lexer.tokens import KEYWORDS, OPERATORS, Token, TokenType

OPERATOR_DFA = build_operator_dfa(list(OPERATORS))
_DFAS: tuple[DFA, ...] = (NUMBER_DFA, IDENT_DFA, OPERATOR_DFA)


class Lexer:
    def __init__(self, source: str):
        self.source = source
        self.pos = 0
        self.line = 1
        self.col = 1

    # --- служебное: сдвиг позиции с учётом строк/столбцов ---
    def _advance(self, count: int = 1) -> None:
        for _ in range(count):
            if self.source[self.pos] == "\n":
                self.line += 1
                self.col = 1
            else:
                self.col += 1
            self.pos += 1

    def tokenize(self) -> list[Token]:
        tokens: list[Token] = []
        text, n = self.source, len(self.source)
        while self.pos < n:
            ch = text[self.pos]
            if ch.isspace():
                self._advance()
            elif ch == "#":  # комментарий до конца строки
                while self.pos < n and text[self.pos] != "\n":
                    self._advance()
            else:
                tokens.append(self._next_token())
        tokens.append(Token(TokenType.EOF, "", self.line, self.col))
        return tokens

    def _next_token(self) -> Token:
        best_len, best_dfa = 0, None
        for dfa in _DFAS:
            length = dfa.longest_match(self.source, self.pos)
            if length > best_len:
                best_len, best_dfa = length, dfa
        if best_dfa is None:
            raise LexError(
                f"неизвестный символ {self.source[self.pos]!r}", self.line, self.col
            )
        lexeme = self.source[self.pos : self.pos + best_len]
        if best_dfa is NUMBER_DFA:
            ttype = TokenType.NUMBER
        elif best_dfa is IDENT_DFA:
            ttype = KEYWORDS.get(lexeme, TokenType.ID)  # ключевое слово или имя
        else:
            ttype = OPERATORS[lexeme]
        token = Token(ttype, lexeme, self.line, self.col)
        self._advance(best_len)
        return token


def tokenize(source: str) -> list[Token]:
    """Публичный интерфейс модуля: tokenize(source) -> list[Token]."""
    return Lexer(source).tokenize()
