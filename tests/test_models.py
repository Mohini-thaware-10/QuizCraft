import pytest

from models import Question


def test_typed_answer_ignores_spacing_and_capitalization():
    q = Question("What keyword defines a function in Python?", "def")
    assert q.check("def") is True
    assert q.check(" DEF ") is True
    assert q.check("  dEf  ") is True
    assert q.check("define") is False


def test_mcq_answer_accepts_letter_case_insensitive():
    q = Question("Which data type is 42?", "B", ["str", "int", "list", "bool"])
    assert q.check("B") is True
    assert q.check("b") is True
    assert q.check(" c ") is False
    assert q.check("E") is False
