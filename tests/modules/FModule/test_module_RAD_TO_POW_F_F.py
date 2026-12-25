import pytest
from core.base.Formula import FormulaNode, FormulaTree
from core.modules.FModule.RAD_TO_POW_F_F import RAD_TO_POW_F_F


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("sqrt(x)", "x ^ 1/2"),
        ("sqrt(2)", "2 ^ 1/2"),
        ("sqrt(x) * sqrt(y)", "x ^ 1/2 * y ^ 1/2"),
        ("sqrt(x) / sqrt(x)", "x ^ 1/2 / x ^ 1/2"),
        ("sqrt(x + 1)", "(x + 1) ^ 1/2"),
        ("sqrt(sqrt(x))", "(x ^ 1/2) ^ 1/2"),
        ("sin(sqrt(x))", "sin(x ^ 1/2)"),
        ("log(sqrt(x), sqrt(y))", "log(x ^ 1/2, y ^ 1/2)"),
        ("1 + sqrt(x ^ 2 + 1)", "1 + (x ^ 2 + 1) ^ 1/2"),
        ("x + y * 2", "x + y * 2"),
        ("sin(x) + ln(y)", "sin(x) + ln(y)"),
    ],
)
def test_rad_to_pow_f_f(expression, expected):
    tree = FormulaTree.from_str(expression)
    original = tree.copy()

    result = RAD_TO_POW_F_F(tree)

    assert result == FormulaTree.from_str(expected)
    assert tree == original


def test_rad_to_pow_f_f_exponent_is_rational_half():
    result = RAD_TO_POW_F_F(FormulaTree.from_str("sqrt(x)"))

    assert result.root.is_op and result.root.value == "^"
    assert result.root.children[0] == FormulaNode.var("x")
    exponent = result.root.children[1]
    assert exponent.is_number
    assert exponent == FormulaNode.number("1/2")


def test_rad_to_pow_f_f_no_sqrt_returns_equal_tree():
    tree = FormulaTree.from_str("x ^ 2 + sin(y)")

    assert RAD_TO_POW_F_F(tree) == tree


def test_rad_to_pow_f_f_keeps_other_functions():
    tree = FormulaTree.from_str("exp(x) + ln(y) + tg(z)")

    assert RAD_TO_POW_F_F(tree) == tree


def test_rad_to_pow_f_f_returns_independent_tree():
    tree = FormulaTree.from_str("sqrt(x)")

    result = RAD_TO_POW_F_F(tree)
    result.root.children[0].value = "z"

    assert tree == FormulaTree.from_str("sqrt(x)")


def test_rad_to_pow_f_f_idempotent():
    tree = FormulaTree.from_str("sqrt(x) + sqrt(y + 1)")

    once = RAD_TO_POW_F_F(tree)
    twice = RAD_TO_POW_F_F(once)

    assert twice == once


@pytest.mark.parametrize("bad", ["sqrt(x)", None, 42, FormulaNode.var("x")])
def test_rad_to_pow_f_f_invalid_input(bad):
    with pytest.raises(ValueError, match="Invalid value"):
        RAD_TO_POW_F_F(bad)