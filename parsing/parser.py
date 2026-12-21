"""Рекурсивный нисходящий парсер (LL(1)).

Для КАЖДОГО правила грамматики — ровно один метод. Так код один-в-один
соответствует грамматике из отчёта:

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
"""
from __future__ import annotations

from errors import ParseError
from lexer.tokens import RELOPS, Token, TokenType as T
from parsing.ast_nodes import (
    Assign, BinOp, Compare, Expr, If, Number, Print, Program, Stmt, UnaryOp, Var, While,
)


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

    # ---------- вспомогательные методы ----------
    def _peek(self) -> Token:
        return self.tokens[self.pos]

    def _check(self, *types: T) -> bool:
        return self._peek().type in types

    def _advance(self) -> Token:
        tok = self.tokens[self.pos]
        if tok.type != T.EOF:
            self.pos += 1
        return tok

    @staticmethod
    def _describe(tok: Token) -> str:
        return "конец файла" if tok.type == T.EOF else repr(tok.value)

    def _expect(self, ttype: T, what: str) -> Token:
        tok = self._peek()
        if tok.type != ttype:
            raise ParseError(
                f"ожидалось {what}, найдено {self._describe(tok)}", tok.line, tok.col
            )
        return self._advance()

    # ---------- правила грамматики ----------
    def parse(self) -> Program:
        statements: list[Stmt] = []
        while not self._check(T.EOF):
            statements.append(self._statement())
        return Program(statements)

    def _statement(self) -> Stmt:
        tok = self._peek()
        if tok.type == T.ID:
            return self._assign()
        if tok.type == T.PRINT:
            return self._print()
        if tok.type == T.IF:
            return self._if()
        if tok.type == T.WHILE:
            return self._while()
        raise ParseError(
            f"ожидалась инструкция, найдено {self._describe(tok)}", tok.line, tok.col
        )

    def _assign(self) -> Assign:
        name = self._advance()
        self._expect(T.ASSIGN, "'='")
        value = self._expr()
        self._expect(T.SEMI, "';'")
        return Assign(name.value, value, name.line)

    def _print(self) -> Print:
        kw = self._advance()
        self._expect(T.LPAREN, "'('")
        value = self._expr()
        self._expect(T.RPAREN, "')'")
        self._expect(T.SEMI, "';'")
        return Print(value, kw.line)

    def _if(self) -> If:
        kw = self._advance()
        self._expect(T.LPAREN, "'('")
        cond = self._cond()
        self._expect(T.RPAREN, "')'")
        then_block = self._block()
        else_block = None
        if self._check(T.ELSE):
            self._advance()
            else_block = self._block()
        return If(cond, then_block, else_block, kw.line)

    def _while(self) -> While:
        kw = self._advance()
        self._expect(T.LPAREN, "'('")
        cond = self._cond()
        self._expect(T.RPAREN, "')'")
        return While(cond, self._block(), kw.line)

    def _block(self) -> list[Stmt]:
        self._expect(T.LBRACE, "'{'")
        stmts: list[Stmt] = []
        while not self._check(T.RBRACE):
            if self._check(T.EOF):
                tok = self._peek()
                raise ParseError("ожидалось '}', найден конец файла", tok.line, tok.col)
            stmts.append(self._statement())
        self._advance()  # '}'
        return stmts

    def _cond(self) -> Compare:
        left = self._expr()
        tok = self._peek()
        if tok.type not in RELOPS:
            raise ParseError(
                f"ожидался оператор сравнения, найдено {self._describe(tok)}",
                tok.line, tok.col,
            )
        self._advance()
        right = self._expr()
        return Compare(tok.value, left, right, tok.line)

    def _expr(self) -> Expr:
        node = self._term()
        while self._check(T.PLUS, T.MINUS):
            op = self._advance()
            node = BinOp(op.value, node, self._term(), op.line)  # левая ассоциативность
        return node

    def _term(self) -> Expr:
        node = self._factor()
        while self._check(T.STAR, T.SLASH, T.PERCENT):
            op = self._advance()
            node = BinOp(op.value, node, self._factor(), op.line)
        return node

    def _factor(self) -> Expr:
        tok = self._peek()
        if tok.type == T.NUMBER:
            self._advance()
            return Number(float(tok.value) if "." in tok.value else int(tok.value))
        if tok.type == T.ID:
            self._advance()
            return Var(tok.value, tok.line)
        if tok.type == T.LPAREN:
            self._advance()
            node = self._expr()
            self._expect(T.RPAREN, "')'")
            return node
        if tok.type == T.MINUS:
            self._advance()
            return UnaryOp("-", self._factor(), tok.line)
        raise ParseError(
            f"ожидалось выражение, найдено {self._describe(tok)}", tok.line, tok.col
        )
