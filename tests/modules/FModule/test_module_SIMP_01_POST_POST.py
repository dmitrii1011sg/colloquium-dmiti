import pytest
from core.base.FormulaNotation import PostfixFormula
from core.modules.FModule.SIMP_01_POST_POST import SIMP_01_POST_POST


@pytest.mark.parametrize(
    "source, expected",
    [
        ("x 0 +", "x"),
        ("0 x -", "x u-"),
        ("x 1 *", "x"),
        ("x 0 * y +", "y"),
        ("x 1 /", "x"),
        ("x 0 1 * + sin", "x sin"),
    ],
)
def test_module_SIMP_01_POST_POST(source, expected):
    assert str(SIMP_01_POST_POST(PostfixFormula.from_str(source))) == expected


@pytest.mark.parametrize("source", ["x +", "x y"])
def test_module_SIMP_01_POST_POST_invalid(source):
    with pytest.raises(ValueError):
        SIMP_01_POST_POST(PostfixFormula.from_str(source))
