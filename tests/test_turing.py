import pytest

from errors import MiniRuntimeError
from turing.examples import binary_increment, unary_addition
from turing.machine import TuringMachine


@pytest.mark.parametrize("inp,out", [("1011", "1100"), ("0", "1"), ("111", "1000"), ("1", "10")])
def test_binary_increment(inp, out):
    res = binary_increment().run(inp)
    assert res.tape == out and res.accepted


@pytest.mark.parametrize("inp,out", [("111+11", "11111"), ("1+1", "11"), ("111+", "111")])
def test_unary_addition(inp, out):
    assert unary_addition().run(inp).tape == out


def test_trace_is_recorded():
    res = binary_increment().run("1", trace=True)
    assert len(res.trace) == res.steps + 1


def test_machine_rejects_when_no_transition():
    res = binary_increment().run("2")
    assert not res.accepted


def test_step_limit():
    loop = TuringMachine({("a", "_"): ("a", "_", "R")}, "a", frozenset({"halt"}))
    with pytest.raises(MiniRuntimeError):
        loop.run("", max_steps=50)
