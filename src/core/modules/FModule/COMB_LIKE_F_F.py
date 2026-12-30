# Чугунников Валерий 5382

from core.base.Formula import FormulaNode, FormulaTree
from core.base.Rational import Rational
from core.modules.FModule.SIMP_01_F_F import SIMP_01_F_F
from core.modules.FModule.TRANS_F_S import TRANS_F_S
from core.modules.QModule.ADD_QQ_Q import ADD_QQ_Q
from core.modules.QModule.MUL_QQ_Q import MUL_QQ_Q
from core.modules.QModule.SUB_QQ_Q import SUB_QQ_Q
from core.modules.ZModule.POZ_Z_D import POZ_Z_D

_ONE = Rational.from_str("1")
_MINUS_ONE = Rational.from_str("-1")


def _is_eq(a: Rational, b: Rational) -> bool:
    return SUB_QQ_Q(a, b).is_zero()


def _is_neg(a: Rational) -> bool:
    return POZ_Z_D(a.numer) == 1


def _is_sum(node: FormulaNode) -> bool:
    """Является ли узел сложением или вычитанием."""
    return node.is_op and node.value in ("+", "-")


def _addends(node: FormulaNode, negative: bool = False):
    """Обойти сумму сверху вниз и выдать её слагаемые со знаками."""
    if _is_sum(node):
        yield from _addends(node.children[0], negative)
        yield from _addends(node.children[1], negative != (node.value == "-"))
    elif node.is_op and node.value == "u-":
        yield from _addends(node.children[0], not negative)
    else:
        yield node, negative


def _split(node: FormulaNode) -> tuple[Rational, list[FormulaNode]]:
    """Разделить слагаемое на коэффициент и остальные множители."""
    if node.is_number:
        return node.value, []
    if node.is_op and node.value == "u-" and not _is_sum(node.children[0]):
        coef, factors = _split(node.children[0])
        return MUL_QQ_Q(Rational.from_str("-1"), coef), factors
    if node.is_op and node.value == "*":
        left_coef, left = _split(node.children[0])
        right_coef, right = _split(node.children[1])
        return MUL_QQ_Q(left_coef, right_coef), left + right

    one = Rational.from_str("1")
    if _is_sum(node) or (node.is_op and node.value == "u-"):
        reduced = _combine(node)
        return (one, [reduced]) if _is_sum(reduced) else _split(reduced)
    children = [_combine(child) for child in node.children]
    atom = FormulaTree(FormulaNode(node.node_type, node.value, children))
    return one, [SIMP_01_F_F(atom).root]


def _product(coef: Rational, factors: list[FormulaNode]) -> FormulaNode:
    """Собрать слагаемое из коэффициента и множителей."""
    parts = list(factors)
    if not parts or not (_is_eq(coef, _ONE) or _is_eq(coef, _MINUS_ONE)):
        parts.insert(0, FormulaNode.number(coef))
    result = parts[0]
    for part in parts[1:]:
        result = FormulaNode.op("*", result, part)
    if factors and _is_eq(coef, _MINUS_ONE):
        return FormulaNode.op("u-", result)
    return result


def _combine(node: FormulaNode) -> FormulaNode:
    """Привести подобные слагаемые в поддереве."""
    groups: dict[tuple[str, ...], tuple[Rational, list[FormulaNode]]] = {}

    for addend, negative in _addends(node):
        coef, factors = _split(addend)
        if negative:
            coef = MUL_QQ_Q(Rational.from_str("-1"), coef)
        key = tuple(TRANS_F_S(FormulaTree(factor)) for factor in factors)
        if key in groups:
            coef = ADD_QQ_Q(groups[key][0], coef)
        if coef.is_zero():
            groups.pop(key, None)
        else:
            groups[key] = (coef, factors)

    result = None
    for coef, factors in groups.values():
        if result is None:
            result = _product(coef, factors)
        elif _is_neg(coef):
            positive = MUL_QQ_Q(Rational.from_str("-1"), coef)
            result = FormulaNode.op("-", result, _product(positive, factors))
        else:
            result = FormulaNode.op("+", result, _product(coef, factors))

    return result if result is not None else FormulaNode.number(0)


def COMB_LIKE_F_F(a: FormulaTree) -> FormulaTree:
    """
    Приведение подобных слагаемых по дереву формулы.

    Дерево обходится рекурсивно, слагаемые сравниваются по скобочной записи.

    Args:
        a (FormulaTree): Дерево формулы.

    Raises:
        ValueError: Параметр не соответствует типу FormulaTree.

    Returns:
        FormulaTree: Новое дерево с приведёнными слагаемыми.
    """
    if not isinstance(a, FormulaTree):
        raise ValueError("Invalid value")

    return SIMP_01_F_F(FormulaTree(_combine(SIMP_01_F_F(a).root)))
