import pytest

from core.base.Formula import FormulaTree
from core.modules.FModule.SIMP_EXP_F_F import SIMP_EXP_F_F


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("x^2 * x^3", "x^5"),
        ("x * x^2", "x^3"),
        ("x^2 * x", "x^3"),
        ("(x^a * x^b) * x^c", "x^(a + b + c)"),
        ("x^a * y^b * x^c", "x^(a + c) * y^b"),
        ("x^(2*a) * x^a", "x^(3*a)"),
        ("x^a * x^(-a)", "1"),
        ("x^(a + b) * x^(-b)", "x^a"),
        ("sin(x)^2 * sin(x)^3", "sin(x)^5"),
        ("(x + 1)^2 * (x + 1)", "(x + 1)^3"),
        ("x^0 * x^3", "x^3"),
        ("x^1 * y^1", "x * y"),
        ("x + y", "x + y"),
    ],
)
def test_simp_exp_f_f(expression, expected):
    tree = FormulaTree.from_str(expression)
    original = tree.copy()

    result = SIMP_EXP_F_F(tree)

    assert result == FormulaTree.from_str(expected)
    assert tree == original


def test_simp_exp_f_f_nested_inside_function():
    tree = FormulaTree.from_str("log(x^2 * x^3, sin(y) * sin(y)^2)")

    result = SIMP_EXP_F_F(tree)

    assert result == FormulaTree.from_str("log(x^5, sin(y)^3)")


def test_simp_exp_f_f_returns_independent_tree():
    tree = FormulaTree.from_str("x^2 * x^3")

    result = SIMP_EXP_F_F(tree)
    result.root.children[0].value = "y"

    assert tree == FormulaTree.from_str("x^2 * x^3")


def test_simp_exp_f_f_invalid_input():
    with pytest.raises(ValueError, match="Invalid value"):
        SIMP_EXP_F_F("x^2 * x^3")