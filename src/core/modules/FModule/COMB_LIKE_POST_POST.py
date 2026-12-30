# Чугунников Валерий 5382

from core.base.FormulaLexer import Token
from core.base.FormulaNotation import PostfixFormula
from core.base.Rational import Rational
from core.modules.FModule.SIMP_01_POST_POST import SIMP_01_POST_POST
from core.modules.QModule.ADD_QQ_Q import ADD_QQ_Q
from core.modules.QModule.MUL_QQ_Q import MUL_QQ_Q
from core.modules.QModule.SUB_QQ_Q import SUB_QQ_Q
from core.modules.ZModule.POZ_Z_D import POZ_Z_D

Terms = dict[tuple[str, ...], tuple[Rational, list[list[Token]]]]

_ONE = Rational.from_str("1")
_MINUS_ONE = Rational.from_str("-1")


def _is_eq(a: Rational, b: Rational) -> bool:
    return SUB_QQ_Q(a, b).is_zero()


def _is_neg(a: Rational) -> bool:
    return POZ_Z_D(a.numer) == 1


def _term(coef: Rational, factors: list[list[Token]]) -> Terms:
    """Создать набор из одного слагаемого."""
    key = tuple(" ".join(str(t) for t in factor) for factor in factors)
    return {} if coef.is_zero() else {key: (coef, factors)}


def _merge(left: Terms, right: Terms, sign: Rational) -> Terms:
    """Добавить слагаемые right, умноженные на sign, к слагаемым left."""
    for key, (coef, factors) in right.items():
        coef = MUL_QQ_Q(sign, coef)
        if key in left:
            coef = ADD_QQ_Q(left[key][0], coef)
        if coef.is_zero():
            left.pop(key, None)
        else:
            left[key] = (coef, factors)
    return left


def _product(coef: Rational, factors: list[list[Token]]) -> list[Token]:
    """Записать одно слагаемое в постфиксной форме."""
    parts = list(factors)
    if not parts or not (_is_eq(coef, _ONE) or _is_eq(coef, _MINUS_ONE)):
        parts.insert(0, [Token("NUMBER", coef)])
    result = list(parts[0])
    for part in parts[1:]:
        result += part + [Token("OPERATOR", "*", arity=2)]
    if factors and _is_eq(coef, _MINUS_ONE):
        result.append(Token("OPERATOR", "u-", arity=1))
    return result


def _render(terms: Terms) -> list[Token]:
    """Собрать сумму слагаемых."""
    result: list[Token] = []
    for coef, factors in terms.values():
        if not result:
            result = _product(coef, factors)
            continue
        operator = "+"
        if _is_neg(coef):
            operator = "-"
            coef = MUL_QQ_Q(Rational.from_str("-1"), coef)
        result += _product(coef, factors) + [Token("OPERATOR", operator, arity=2)]
    return result or [Token("NUMBER", Rational.from_str("0"))]


def _as_factor(terms: Terms) -> tuple[Rational, list[list[Token]]]:
    """Представить подвыражение как коэффициент и список множителей."""
    if not terms:
        return Rational.from_str("0"), []
    if len(terms) == 1:
        return next(iter(terms.values()))
    return Rational.from_str("1"), [_render(terms)]


def COMB_LIKE_POST_POST(a: PostfixFormula) -> PostfixFormula:
    """
    Приведение подобных слагаемых по постфиксной записи формулы.

    Запись обрабатывается одним проходом со стеком, дерево не строится.

    Args:
        a (PostfixFormula): Формула в постфиксной записи.

    Raises:
        ValueError: Параметр не соответствует типу или запись некорректна.

    Returns:
        PostfixFormula: Новая запись с приведёнными слагаемыми.
    """
    if not isinstance(a, PostfixFormula):
        raise ValueError("Invalid value")

    one = Rational.from_str("1")
    minus_one = Rational.from_str("-1")
    stack: list[Terms] = []

    for token in SIMP_01_POST_POST(a).tokens:
        if token.kind == "NUMBER":
            stack.append(_term(token.value, []))
            continue
        if token.kind == "VARIABLE":
            stack.append(_term(one, [[token]]))
            continue

        args = stack[-token.arity :]
        del stack[-token.arity :]
        is_operator = token.kind == "OPERATOR"

        if is_operator and token.value in ("+", "-"):
            sign = minus_one if token.value == "-" else one
            stack.append(_merge(args[0], args[1], sign))
        elif is_operator and token.value == "u-":
            stack.append(_merge({}, args[0], minus_one))
        elif is_operator and token.value == "*":
            left_coef, left = _as_factor(args[0])
            right_coef, right = _as_factor(args[1])
            stack.append(_term(MUL_QQ_Q(left_coef, right_coef), left + right))
        else:
            factor = [t for arg in args for t in _render(arg)] + [token]
            factor = SIMP_01_POST_POST(PostfixFormula(factor)).tokens
            stack.append(_term(one, [factor]))

    return SIMP_01_POST_POST(PostfixFormula(_render(stack[0])))
