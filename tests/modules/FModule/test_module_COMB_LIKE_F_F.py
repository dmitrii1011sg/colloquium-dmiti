import pytest
from core.base.Formula import FormulaTree
from core.modules.FModule.COMB_LIKE_F_F import COMB_LIKE_F_F


@pytest.mark.parametrize(
    "source, expected",
    [
        ("2*x + 3*x", "(5 * x)"),
        ("x - 3*x", "(-2 * x)"),
        ("a + 2 + a + 3", "((2 * a) + 5)"),
        ("sin(x + x)", "sin((2 * x))"),
        ("x*y + y*x", "((x * y) + (y * x))"),
        ("x*2*y + 3*x*y", "((5 * x) * y)"),
        ("x + 1 - (x + 1)", "0"),
    ],
)
def test_module_COMB_LIKE_F_F(source, expected):
    assert str(COMB_LIKE_F_F(FormulaTree.from_str(source))) == expected
