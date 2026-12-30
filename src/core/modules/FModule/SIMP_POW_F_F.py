# Кацеба Андрей 5381

from core.base.Formula import FormulaNode, FormulaTree
from core.base.Rational import Rational
from core.modules.FModule.RAD_TO_POW_F_F import RAD_TO_POW_F_F
from core.modules.FModule.SIMP_01_F_F import SIMP_01_F_F
from core.modules.FModule.SORT_MUL_F_F import SORT_MUL_F_F, _get_sort_key
from core.modules.QModule.ADD_QQ_Q import ADD_QQ_Q
from core.modules.QModule.SUB_QQ_Q import SUB_QQ_Q


def _get_base_exp(node: FormulaNode) -> tuple[FormulaNode, FormulaNode]:
    """Основание и показатель узла (для не-степени показатель равен 1)."""
    if node.is_op and node.value == "^":
        return node.children[0], node.children[1]
    return node, FormulaNode.number(1)


def _neg_exp(exp: FormulaNode) -> FormulaNode:
    """Смена знака показателя: числа сворачиваем, символьные - через унарный минус."""
    if isinstance(exp.value, Rational):
        return FormulaNode.number(SUB_QQ_Q(Rational.from_str("0"), exp.value))
    if exp.is_op and exp.value == "u-":
        return exp.children[0]
    return FormulaNode.op("u-", exp)


def _is_neg_of(a: FormulaNode, b: FormulaNode) -> bool:
    """Проверка, что a == -b (структурно, через u-)."""
    if a.is_op and a.value == "u-" and a.children[0] == b:
        return True
    return b.is_op and b.value == "u-" and b.children[0] == a


def _make_exp(symbol: str, left: FormulaNode, right: FormulaNode) -> FormulaNode:
    """Сумма/разность показателей со сверткой чисел и нейтральных элементов."""
    if isinstance(left.value, Rational) and isinstance(right.value, Rational):
        op = ADD_QQ_Q if symbol == "+" else SUB_QQ_Q
        return FormulaNode.number(op(left.value, right.value))
    if symbol == "+":
        if left.is_zero():
            return right
        if right.is_zero():
            return left
        if _is_neg_of(left, right):
            return FormulaNode.number(0)
    else:
        if right.is_zero():
            return left
        if left == right:
            return FormulaNode.number(0)
        if left.is_zero():
            return _neg_exp(right)
    return FormulaNode.op(symbol, left, right)


def _flatten_expr(node: FormulaNode) -> list[tuple[FormulaNode, FormulaNode, int]]:
    """Развернуть цепочку * и / в список (основание, показатель, знак числителя/знаменателя)."""
    if node.is_op and node.value in ("*", "/"):
        sign = 1 if node.value == "*" else -1
        left = _flatten_expr(node.children[0])
        right = _flatten_expr(node.children[1])
        return left + [(b, e, s * sign) for b, e, s in right]
    base, exp = _get_base_exp(node)
    return [(base, exp, 1)]


def _product(nodes: list[FormulaNode]) -> FormulaNode:
    """Левостороннее произведение списка множителей."""
    res = nodes[0]
    for n in nodes[1:]:
        res = FormulaNode.op("*", res, n)
    return res


def _combine_and_rebuild(terms: list[tuple[FormulaNode, FormulaNode, int]]) -> FormulaNode:
    """Объединить степени с одинаковым основанием и перестроить дерево."""
    coeffs: list[tuple[FormulaNode, int]] = []
    combined: list[tuple[FormulaNode, FormulaNode]] = []

    for base, exp, sign in terms:
        if base.is_number and exp.is_one():
            coeffs.append((base, sign))
            continue
        found = False
        for i, (c_base, c_exp) in enumerate(combined):
            if c_base == base:
                symbol = "+" if sign == 1 else "-"
                combined[i] = (c_base, _make_exp(symbol, c_exp, exp))
                found = True
                break
        if not found:
            combined.append((base, exp if sign == 1 else _neg_exp(exp)))

    powers: list[FormulaNode] = []
    for base, exp in combined:
        if exp.is_zero():
            continue
        powers.append(base if exp.is_one() else FormulaNode.op("^", base, exp))

    num = [c for c, s in coeffs if s == 1] + powers
    den = [c for c, s in coeffs if s == -1]

    if not num and not den:
        return FormulaNode.number(1)
    num.sort(key=_get_sort_key)
    numerator = _product(num) if num else FormulaNode.number(1)
    if not den:
        return numerator
    return FormulaNode.op("/", numerator, _product(den))


def SIMP_POW_F_F(a: FormulaTree) -> FormulaTree:
    """
    Упрощение произведений и частных степенных функций
    (замена на уникальные переменные в некоторой степени).

    Args:
        a (FormulaTree): Дерево формулы.

    Raises:
        ValueError: Параметр не соответствует типу FormulaTree.

    Returns:
        FormulaTree: Упрощенное дерево формулы.
    """
    if not isinstance(a, FormulaTree):
        raise ValueError("Invalid value")

    tree = SORT_MUL_F_F(RAD_TO_POW_F_F(a))

    def _simp(node: FormulaNode) -> FormulaNode:
        new_children = [_simp(child) for child in node.children]
        if node.is_op and node.value in ("*", "/"):
            temp = FormulaNode(node.node_type, node.value, new_children)
            return _combine_and_rebuild(_flatten_expr(temp))
        return FormulaNode(node.node_type, node.value, new_children)

    return SIMP_01_F_F(FormulaTree(_simp(tree.root)))
