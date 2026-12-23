import pytest

from core.base.Formula import FormulaTree
from core.modules.FModule.LOG_BASE_F_F import LOG_BASE_F_F


@pytest.mark.parametrize(
    ("expr", "expected"),
    [
        ("log(2, x)", "(ln(x) / ln(2))"),
        ("log(3, y)", "(ln(y) / ln(3))"),
        ("log(10, x)", "(ln(x) / ln(10))"),
        ("log(2, 8)", "(ln(8) / ln(2))"),
        ("log(5, x + 1)", "(ln((x + 1)) / ln(5))"),
        ("log(2, x) + log(3, y)", "((ln(x) / ln(2)) + (ln(y) / ln(3)))"),
        ("log(2, x) * log(3, y)", "((ln(x) / ln(2)) * (ln(y) / ln(3)))"),
        ("sin(log(2, x))", "sin((ln(x) / ln(2)))"),
        ("log(2, log(3, x))", "(ln((ln(x) / ln(3))) / ln(2))"),
        ("x + log(2, y)", "(x + (ln(y) / ln(2)))"),
        ("ln(x)", "ln(x)"),
        ("x + y", "(x + y)"),
        ("5", "5"),
    ],
)
def test_log_base_f_f(expr, expected):
    tree = FormulaTree.from_str(expr)
    result = LOG_BASE_F_F(tree)

    assert isinstance(result, FormulaTree)
    assert str(result) == expected


def test_log_base_f_f_structural_equality():
    tree = FormulaTree.from_str("log(2, x)")
    expected = FormulaTree.from_str("ln(x) / ln(2)")

    assert LOG_BASE_F_F(tree) == expected


def test_log_base_f_f_multiple_logs():
    tree = FormulaTree.from_str("log(2, x) + log(5, y)")
    result = LOG_BASE_F_F(tree)

    assert str(result) == "((ln(x) / ln(2)) + (ln(y) / ln(5)))"


def test_log_base_f_f_nested():
    tree = FormulaTree.from_str("log(2, log(3, x))")
    result = LOG_BASE_F_F(tree)

    assert str(result) == "(ln((ln(x) / ln(3))) / ln(2))"


def test_log_base_f_f_original_unchanged():
    tree = FormulaTree.from_str("log(2, x)")
    original = str(tree)

    LOG_BASE_F_F(tree)

    assert str(tree) == original


def test_log_base_f_f_invalid_input():
    with pytest.raises(ValueError, match="Invalid value"):
        LOG_BASE_F_F("log(2, x)")  # type: ignore