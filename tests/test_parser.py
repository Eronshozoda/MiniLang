import pytest

from errors import ParseError
from lexer.lexer import tokenize
from parsing.ast_nodes import (
    Assign,
    BinOp,
    Compare,
    If,
    Number,
    Print,
    Program,
    UnaryOp,
    Var,
    While,
)
from parsing.parser import Parser
from parsing.tree_printer import format_ast


def parse(src):
    return Parser(tokenize(src)).parse()


def test_assignment():
    assert parse("x = 1;") == Program([Assign("x", Number(1))])


def test_operator_precedence():
    assert parse("x = 1 + 2 * 3;").statements[0].value == BinOp(
        "+", Number(1), BinOp("*", Number(2), Number(3))
    )


def test_left_associativity():
    assert parse("x = 10 - 3 - 2;").statements[0].value == BinOp(
        "-", BinOp("-", Number(10), Number(3)), Number(2)
    )


def test_parentheses_override_precedence():
    assert parse("x = (1 + 2) * 3;").statements[0].value == BinOp(
        "*", BinOp("+", Number(1), Number(2)), Number(3)
    )


def test_unary_minus():
    assert parse("x = -y;").statements[0].value == UnaryOp("-", Var("y"))


def test_print():
    assert parse("print(1);") == Program([Print(Number(1))])


def test_if_without_else():
    node = parse("if (x > 1) { y = 2; }").statements[0]
    assert node == If(Compare(">", Var("x"), Number(1)), [Assign("y", Number(2))], None)


def test_if_else():
    node = parse("if (x == 1) { a = 1; } else { a = 2; }").statements[0]
    assert node.else_block == [Assign("a", Number(2))]


def test_while_with_nested_if():
    node = parse("while (i < 3) { if (i == 1) { print(i); } i = i + 1; }").statements[0]
    assert isinstance(node, While) and isinstance(node.body[0], If)


def test_float_literal():
    assert parse("x = 2.5;").statements[0].value == Number(2.5)


def test_missing_semicolon():
    with pytest.raises(ParseError, match="ожидалось ';'"):
        parse("x = 1 y = 2;")


def test_missing_expression():
    with pytest.raises(ParseError, match="ожидалось выражение"):
        parse("x = ;")


def test_unclosed_block():
    with pytest.raises(ParseError, match="конец файла"):
        parse("while (1 < 2) { x = 1;")


def test_missing_closing_paren():
    with pytest.raises(ParseError, match="ожидалось '\\)'"):
        parse("x = (1 + 2;")


def test_condition_needs_comparison():
    with pytest.raises(ParseError, match="оператор сравнения"):
        parse("if (x) { y = 1; }")


def test_statement_cannot_start_with_number():
    with pytest.raises(ParseError, match="ожидалась инструкция"):
        parse("5 = x;")


def test_error_has_position():
    with pytest.raises(ParseError) as exc:
        parse("x = 1;\ny = ;")
    assert exc.value.line == 2


def test_tree_printer_contains_nodes():
    out = format_ast(parse("x = 1 + 2;"))
    assert "Program" in out and "Assign" in out and "BinOp" in out


def test_empty_program():
    assert parse("") == Program([])


def test_nested_parentheses():
    assert parse("x = ((1));").statements[0].value == Number(1)


def test_double_unary_minus():
    assert parse("x = --1;").statements[0].value == UnaryOp("-", UnaryOp("-", Number(1)))


def test_modulo_has_term_precedence():
    assert parse("x = 1 + 5 % 2;").statements[0].value == BinOp(
        "+", Number(1), BinOp("%", Number(5), Number(2))
    )


def test_multiple_statements_order():
    prog = parse("a = 1; b = 2; print(a);")
    assert [type(s).__name__ for s in prog.statements] == ["Assign", "Assign", "Print"]


def test_else_without_if_is_error():
    with pytest.raises(ParseError):
        parse("else { x = 1; }")


def test_missing_block_braces():
    with pytest.raises(ParseError, match="ожидалось '\\{'"):
        parse("while (1 < 2) x = 1;")


def test_print_requires_parentheses():
    with pytest.raises(ParseError):
        parse("print 1;")


def test_assignment_requires_equals():
    with pytest.raises(ParseError, match="ожидалось '='"):
        parse("x 1;")


def test_empty_block_allowed():
    assert parse("while (1 < 2) { }").statements[0].body == []
