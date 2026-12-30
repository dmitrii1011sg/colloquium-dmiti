import pytest

from core.base.Formula import FormulaTree
from core.modules.FModule.EXP_TO_E_F_F import EXP_TO_E_F_F


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("x^2", "e^(2 * ln(x))"),
        ("e^x", "e^x"),
        ("x^2 * x^3", "e^(5 * ln(x))"),
        ("e^a * e^b", "e^(a + b)"),
        ("2^x * 3^y", "e^((x * ln(2)) + (y * ln(3)))"),
        ("x^0", "e^0"),
        ("x^1", "e^ln(x)"),
        ("sin(x^2)", "sin(e^(2 * ln(x)))"),
        ("x + y", "x + y"),
    ],
)
def test_exp_to_e_f_f(expression, expected):
    tree = FormulaTree.from_str(expression)
    original = tree.copy()

    result = EXP_TO_E_F_F(tree)

    assert result == FormulaTree.from_str(expected)
    assert tree == original


def test_exp_to_e_f_f_returns_independent_tree():
    tree = FormulaTree.from_str("x^2")

    result = EXP_TO_E_F_F(tree)
    result.root.children[0].value = "y"

    assert tree == FormulaTree.from_str("x^2")


def test_exp_to_e_f_f_invalid_input():
    with pytest.raises(ValueError, match="Invalid value"):
        EXP_TO_E_F_F("x^2")