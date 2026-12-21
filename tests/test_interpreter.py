import pytest

from errors import MiniRuntimeError
from interpreter.interpreter import Interpreter
from lexer.lexer import tokenize
from parsing.parser import Parser


def run(src, **kw):
    out: list[str] = []
    interp = Interpreter(output=out.append, **kw)
    interp.run(Parser(tokenize(src)).parse())
    return out


def test_arithmetic_and_precedence():
    assert run("print(2 + 3 * 4);") == ["14"]
    assert run("print((2 + 3) * 4);") == ["20"]


def test_variables():
    assert run("x = 5; y = x * 2; print(y);") == ["10"]


def test_reassignment():
    assert run("x = 1; x = x + 1; print(x);") == ["2"]


def test_division_int_and_float():
    assert run("print(6 / 3);") == ["2"]
    assert run("print(7 / 2);") == ["3.5"]


def test_modulo_and_unary_minus():
    assert run("print(10 % 3);") == ["1"]
    assert run("print(-5 + 2);") == ["-3"]


def test_if_branches():
    assert run("if (1 < 2) { print(1); } else { print(0); }") == ["1"]
    assert run("if (1 > 2) { print(1); } else { print(0); }") == ["0"]
    assert run("if (1 > 2) { print(1); }") == []


@pytest.mark.parametrize("cond,expected", [
    ("1 == 1", True), ("1 != 1", False), ("1 < 2", True),
    ("2 > 3", False), ("2 <= 2", True), ("3 >= 4", False),
])
def test_all_comparisons(cond, expected):
    assert run(f"if ({cond}) {{ print(1); }} else {{ print(0); }}") == (["1"] if expected else ["0"])


def test_while_loop_sum():
    assert run("i = 1; s = 0; while (i <= 4) { s = s + i; i = i + 1; } print(s);") == ["10"]


def test_factorial():
    src = "n = 5; r = 1; while (n > 1) { r = r * n; n = n - 1; } print(r);"
    assert run(src) == ["120"]


def test_division_by_zero():
    with pytest.raises(MiniRuntimeError, match="деление на ноль"):
        run("x = 1 / 0;")


def test_modulo_by_zero():
    with pytest.raises(MiniRuntimeError, match="на ноль"):
        run("x = 1 % 0;")


def test_undefined_variable_has_line():
    with pytest.raises(MiniRuntimeError) as exc:
        run("x = 1;\nprint(y);")
    assert "'y'" in str(exc.value) and exc.value.line == 2


def test_infinite_loop_is_stopped():
    with pytest.raises(MiniRuntimeError, match="лимит шагов"):
        run("while (1 < 2) { }", max_steps=1000)


def test_environment_persists_between_runs():
    out: list[str] = []
    interp = Interpreter(output=out.append)
    interp.run(Parser(tokenize("x = 7;")).parse())
    interp.run(Parser(tokenize("print(x);")).parse())
    assert out == ["7"]
