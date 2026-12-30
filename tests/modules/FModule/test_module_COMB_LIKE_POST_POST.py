import pytest
from core.base.FormulaNotation import PostfixFormula
from core.modules.FModule.COMB_LIKE_POST_POST import COMB_LIKE_POST_POST


@pytest.mark.parametrize(
    "source, expected",
    [
        ("x x +", "2 x *"),
        ("2 x * 3 x * +", "5 x *"),
        ("x x -", "0"),
        ("x y * y x * +", "x y * y x * +"),
        ("x sin x sin +", "2 x sin *"),
        ("x 0 + x +", "2 x *"),
    ],
)
def test_module_COMB_LIKE_POST_POST(source, expected):
    assert str(COMB_LIKE_POST_POST(PostfixFormula.from_str(source))) == expected
