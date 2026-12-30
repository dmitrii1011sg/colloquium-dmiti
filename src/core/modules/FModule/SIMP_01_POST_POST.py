# Чугунников Валерий 5382

from core.base.FormulaLexer import Token
from core.base.FormulaNotation import PostfixFormula
from core.base.Rational import Rational
from core.modules.QModule.SUB_QQ_Q import SUB_QQ_Q


def _is_number(expr: list[Token], value: str) -> bool:
    """Проверить, что подвыражение состоит из одного числа с заданным значением."""
    return (
        len(expr) == 1
        and expr[0].kind == "NUMBER"
        and isinstance(expr[0].value, Rational)
        and SUB_QQ_Q(expr[0].value, Rational.from_str(value)).is_zero()
    )


def _apply(token: Token, args: list[list[Token]]) -> list[Token]:
    """Применить правила для 0 и 1 к операции над упрощёнными подвыражениями."""
    zero = [Token("NUMBER", Rational.from_str("0"))]

    if token.kind == "OPERATOR":
        if token.value == "u-" and _is_number(args[0], "0"):
            return zero
        if token.value != "u-":
            left, right = args
            match token.value:
                case "+":
                    if _is_number(left, "0"):
                        return right
                    if _is_number(right, "0"):
                        return left
                case "-":
                    if _is_number(right, "0"):
                        return left
                    if _is_number(left, "0"):
                        return right + [Token("OPERATOR", "u-", arity=1)]
                case "*":
                    if _is_number(left, "0") or _is_number(right, "0"):
                        return zero
                    if _is_number(left, "1"):
                        return right
                    if _is_number(right, "1"):
                        return left
                case "/":
                    if _is_number(right, "1"):
                        return left

    return [t for arg in args for t in arg] + [token]


def SIMP_01_POST_POST(a: PostfixFormula) -> PostfixFormula:
    """
    Упрощение 0-слагаемых и 1-множителей по постфиксной записи.

    Args:
        a (PostfixFormula): Формула в постфиксной записи.

    Raises:
        ValueError: Параметр не соответствует типу или запись некорректна.

    Returns:
        PostfixFormula: Новая упрощённая запись.
    """
    if not isinstance(a, PostfixFormula):
        raise ValueError("Invalid value")

    stack: list[list[Token]] = []
    for token in a.tokens:
        if token.kind in ("NUMBER", "VARIABLE"):
            stack.append([token])
            continue

        if len(stack) < token.arity or token.arity < 1:
            raise ValueError(f"Недостаточно операндов для '{token.value}'")
        args = stack[-token.arity :]
        del stack[-token.arity :]
        stack.append(_apply(token, args))

    if len(stack) != 1:
        raise ValueError("Некорректная постфиксная запись")
    return PostfixFormula(stack[0])
