import pytest

from errors import LexError
from lexer.dfa import IDENT_DFA, NUMBER_DFA
from lexer.lexer import tokenize
from lexer.tokens import TokenType as T


def types(src):
    return [t.type for t in tokenize(src)]


def test_empty_source_gives_only_eof():
    assert types("") == [T.EOF]


def test_assignment():
    assert types("x = 10;") == [T.ID, T.ASSIGN, T.NUMBER, T.SEMI, T.EOF]


def test_keywords_vs_identifiers():
    assert types("if else while print") == [T.IF, T.ELSE, T.WHILE, T.PRINT, T.EOF]
    assert types("iffy printx") == [T.ID, T.ID, T.EOF]


def test_two_char_operators_use_maximal_munch():
    assert types("== != <= >=") == [T.EQ, T.NEQ, T.LE, T.GE, T.EOF]
    assert types("= < >") == [T.ASSIGN, T.LT, T.GT, T.EOF]
    assert types("a<=b") == [T.ID, T.LE, T.ID, T.EOF]


def test_float_and_int_numbers():
    toks = tokenize("3 3.14")
    assert [t.value for t in toks[:2]] == ["3", "3.14"]


def test_comments_and_whitespace_skipped():
    assert types("x = 1; # комментарий\n  y = 2;") == [
        T.ID,
        T.ASSIGN,
        T.NUMBER,
        T.SEMI,
        T.ID,
        T.ASSIGN,
        T.NUMBER,
        T.SEMI,
        T.EOF,
    ]


def test_positions():
    toks = tokenize("x = 1;\n  y = 2;")
    y = next(t for t in toks if t.value == "y")
    assert (y.line, y.col) == (2, 3)


def test_unknown_character_reports_position():
    with pytest.raises(LexError) as exc:
        tokenize("x = 5;\ny = 3 @ 4;")
    assert exc.value.line == 2 and exc.value.col == 7
    assert "'@'" in str(exc.value)


def test_lone_bang_is_error():
    with pytest.raises(LexError):
        tokenize("x = !1;")


def test_trailing_dot_is_error():
    with pytest.raises(LexError):
        tokenize("x = 1.;")


def test_dfa_longest_match_ident():
    assert IDENT_DFA.longest_match("abc1 x", 0) == 4
    assert IDENT_DFA.longest_match("1abc", 0) == 0


def test_dfa_longest_match_number():
    assert NUMBER_DFA.longest_match("3.14.5", 0) == 4
    assert NUMBER_DFA.longest_match("3.", 0) == 1


def test_dfa_exports_for_report():
    assert "digraph" in IDENT_DFA.to_dot()
    assert "δ(" in NUMBER_DFA.to_table()


def test_multiline_positions():
    toks = tokenize("a\n\nb")
    assert (toks[1].line, toks[1].col) == (3, 1)


def test_all_delimiters():
    assert types("( ) { } ;") == [T.LPAREN, T.RPAREN, T.LBRACE, T.RBRACE, T.SEMI, T.EOF]


def test_arithmetic_operators():
    assert types("+ - * / %") == [T.PLUS, T.MINUS, T.STAR, T.SLASH, T.PERCENT, T.EOF]


def test_identifier_with_underscore_and_digits():
    tok = tokenize("_tmp1")[0]
    assert tok.type == T.ID and tok.value == "_tmp1"


def test_no_spaces_needed():
    assert types("x=1+2;") == [
        T.ID,
        T.ASSIGN,
        T.NUMBER,
        T.PLUS,
        T.NUMBER,
        T.SEMI,
        T.EOF,
    ]


def test_comment_at_end_without_newline():
    assert types("x = 1; # конец") == [T.ID, T.ASSIGN, T.NUMBER, T.SEMI, T.EOF]


def test_non_ascii_letter_is_error():
    with pytest.raises(LexError):
        tokenize("ж = 1;")


def test_eof_position():
    eof = tokenize("x\n")[-1]
    assert eof.type == T.EOF and eof.line == 2
