import pytest
from core.base.Formula import FormulaNode, FormulaTree
from core.modules.FModule.SORT_MUL_F_F import SORT_MUL_F_F


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("y * x", "x * y"),
        ("c * b * a", "a * b * c"),
        ("x * 2", "2 * x"),
        ("3 * y * 2 * x", "2 * 3 * x * y"),
        ("sin(x) * x", "x * sin(x)"),
        ("sqrt(x) * x", "x * sqrt(x)"),
        ("sqrt(y) * sqrt(x)", "sqrt(x) * sqrt(y)"),
        ("x ^ 2 * sqrt(x) * x", "x * sqrt(x) * x ^ 2"),
        ("y ^ 2 * x ^ 2", "x ^ 2 * y ^ 2"),
        ("sin(x) * cos(x)", "sin(x) * cos(x)"),
        ("tg(x) * sin(x) * cos(x) * ctg(x)", "sin(x) * cos(x) * tg(x) * ctg(x)"),
        ("ln(x) * exp(x)", "exp(x) * ln(x)"),
        ("log(x, 2) * ln(x)", "ln(x) * log(x, 2)"),
        (
            "sin(x) * ln(x) * exp(x) * x ^ 2 * sqrt(x) * x * 3",
            "3 * x * sqrt(x) * x ^ 2 * exp(x) * ln(x) * sin(x)",
        ),
        ("x * (y * z)", "x * y * z"),
        ("1 * y * x", "x * y"),
        ("0 * y * x", "0"),
        ("y * x + b * a", "x * y + a * b"),
        ("sin(y * x)", "sin(x * y)"),
        ("(y * x) ^ 2", "(x * y) ^ 2"),
        ("log(y * x, b * a)", "log(x * y, a * b)"),
        ("2 * x * sin(x)", "2 * x * sin(x)"),
        ("x + y", "x + y"),
    ],
)
def test_sort_mul_f_f(expression, expected):
    tree = FormulaTree.from_str(expression)
    original = tree.copy()

    result = SORT_MUL_F_F(tree)

    assert result == FormulaTree.from_str(expected)
    assert tree == original


def test_sort_mul_f_f_left_associative_rebuild():
    result = SORT_MUL_F_F(FormulaTree.from_str("x * (y * (z * w))"))

    assert result == FormulaTree.from_str("w * x * y * z")
    assert result.root.is_op and result.root.value == "*"
    assert result.root.children[1] == FormulaNode.var("z")


def test_sort_mul_f_f_idempotent():
    tree = FormulaTree.from_str("sin(x) * 3 * y * sqrt(x) * x ^ 2")

    once = SORT_MUL_F_F(tree)
    twice = SORT_MUL_F_F(once)

    assert twice == once


def test_sort_mul_f_f_returns_independent_tree():
    tree = FormulaTree.from_str("y * x")

    result = SORT_MUL_F_F(tree)
    result.root.children[0].value = "z"

    assert tree == FormulaTree.from_str("y * x")


@pytest.mark.parametrize("bad", ["y * x", None, 42, FormulaNode.var("x")])
def test_sort_mul_f_f_invalid_input(bad):
    with pytest.raises(ValueError, match="Invalid value"):
        SORT_MUL_F_F(bad)
