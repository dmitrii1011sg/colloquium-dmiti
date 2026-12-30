import pytest
from core.base.Formula import FormulaNode, FormulaTree
from core.modules.FModule.SIMP_POW_F_F import SIMP_POW_F_F


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("x ^ 2 * x ^ 3", "x ^ 5"),
        ("x * x", "x ^ 2"),
        ("x * x * x", "x ^ 3"),
        ("x ^ 2 * x", "x ^ 3"),
        ("x ^ 5 / x ^ 2", "x ^ 3"),
        ("x / x", "1"),
        ("x ^ 3 / x ^ 3", "1"),
        ("x ^ a / x ^ a", "1"),
        ("x ^ a * x ^ b", "x ^ (a + b)"),
        ("x ^ a / x ^ b", "x ^ (a - b)"),
        ("sqrt(x) * x", "x ^ 3/2"),
        ("sqrt(x) * sqrt(x)", "x"),
        ("sqrt(x) / sqrt(x)", "1"),
        ("x ^ 2 * y ^ 3", "x ^ 2 * y ^ 3"),
        ("y * x ^ 2 * x", "y * x ^ 3"),
        ("2 * x ^ 2 * 3 * x ^ 3", "2 * 3 * x ^ 5"),
        ("2 / 3", "2 / 3"),
        ("x / 2", "x / 2"),
        ("x ^ 2 / x ^ 2 * y", "y"),
        ("sin(x) * sin(x)", "sin(x) ^ 2"),
        ("0 * x ^ 2 * x ^ 3", "0"),
        ("x ^ 2 * x ^ 3 + y", "x ^ 5 + y"),
        ("sin(x ^ 2 * x)", "sin(x ^ 3)"),
        ("x ^ 1 * y", "x * y"),
        ("x + y", "x + y"),
    ],
)
def test_simp_pow_f_f(expression, expected):
    tree = FormulaTree.from_str(expression)
    original = tree.copy()

    result = SIMP_POW_F_F(tree)

    assert result == FormulaTree.from_str(expected)
    assert tree == original


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        (
            "x ^ 2 / x ^ 5",
            FormulaTree(FormulaNode.op("^", FormulaNode.var("x"), FormulaNode.number(-3))),
        ),
        (
            "x ^ 2 / x ^ 3",
            FormulaTree(FormulaNode.op("^", FormulaNode.var("x"), FormulaNode.number(-1))),
        ),
        (
            "x / y",
            FormulaTree(
                FormulaNode.op(
                    "*",
                    FormulaNode.var("x"),
                    FormulaNode.op("^", FormulaNode.var("y"), FormulaNode.number(-1)),
                )
            ),
        ),
        (
            "2 / x",
            FormulaTree(
                FormulaNode.op(
                    "*",
                    FormulaNode.number(2),
                    FormulaNode.op("^", FormulaNode.var("x"), FormulaNode.number(-1)),
                )
            ),
        ),
        (
            "1 / x ^ a",
            FormulaTree(
                FormulaNode.op(
                    "^", FormulaNode.var("x"), FormulaNode.op("u-", FormulaNode.var("a"))
                )
            ),
        ),
    ],
)
def test_simp_pow_f_f_negative_exponents(expression, expected):
    # Отрицательный показатель - числовой узел Rational, а не u- из строки,
    # поэтому ожидаемое дерево строим вручную.
    assert SIMP_POW_F_F(FormulaTree.from_str(expression)) == expected


@pytest.mark.parametrize(
    "expression",
    [
        "x ^ 2 * x ^ 3",
        "sqrt(x) * x",
        "x / y",
        "2 * x ^ 2 * 3 * x ^ 3",
        "sin(x) * ln(x) * exp(x) * x ^ 2 * sqrt(x) * x * 3",
    ],
)
def test_simp_pow_f_f_idempotent(expression):
    once = SIMP_POW_F_F(FormulaTree.from_str(expression))
    twice = SIMP_POW_F_F(once)

    assert twice == once


def test_simp_pow_f_f_returns_independent_tree():
    tree = FormulaTree.from_str("x ^ 2 * x ^ 3")

    result = SIMP_POW_F_F(tree)
    result.root.children[0].value = "z"

    assert tree == FormulaTree.from_str("x ^ 2 * x ^ 3")


@pytest.mark.parametrize("bad", ["x ^ 2 * x ^ 3", None, 42, FormulaNode.var("x")])
def test_simp_pow_f_f_invalid_input(bad):
    with pytest.raises(ValueError, match="Invalid value"):
        SIMP_POW_F_F(bad)