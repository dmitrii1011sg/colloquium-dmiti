from core.base.Formula import FormulaNode, FormulaTree
from core.modules.FModule.COMB_LIKE_F_F import COMB_LIKE_F_F
from core.modules.FModule.SIMP_01_F_F import SIMP_01_F_F
from core.modules.FModule.TRANS_F_S import TRANS_F_S

_EXP_OPS = ("^", "**")


def _is_exp(node: FormulaNode) -> bool:
    """Является ли узел показательной функцией / степенью."""
    return node.is_op and node.value in _EXP_OPS and len(node.children) == 2


def _flatten_mul(node: FormulaNode) -> list[FormulaNode]:
    """Развернуть вложенные произведения в плоский список множителей."""
    if node.is_op and node.value == "*" and len(node.children) == 2:
        return _flatten_mul(node.children[0]) + _flatten_mul(node.children[1])
    return [node]


def _rebuild_mul(nodes: list[FormulaNode]) -> FormulaNode:
    """Собрать произведение из списка множителей."""
    result = nodes[0]
    for item in nodes[1:]:
        result = FormulaNode.op("*", result, item)
    return result


def _simplify_node(node: FormulaNode) -> FormulaNode:
    """Рекурсивно упростить произведения показательных функций в поддереве."""
    children = [_simplify_node(child) for child in node.children]
    current = FormulaNode(node.node_type, node.value, children)

    if not (current.is_op and current.value == "*" and len(current.children) == 2):
        return current

    factors = _flatten_mul(current)

    # Группируем множители по канонической записи основания: key -> (base, [exps], [raw_nodes])
    groups: dict[str, tuple[FormulaNode, list[FormulaNode], list[FormulaNode]]] = {}

    for factor in factors:
        if _is_exp(factor):
            base, exp = factor.children[0], factor.children[1]
        else:
            base, exp = factor, FormulaNode.number(1)

        key = TRANS_F_S(FormulaTree(base))
        if key not in groups:
            groups[key] = (base, [exp], [factor])
        else:
            g_base, g_exps, g_raw = groups[key]
            g_exps.append(exp)
            g_raw.append(factor)

    rebuilt_factors: list[FormulaNode] = []
    for base, exps, raw_nodes in groups.values():
        if len(raw_nodes) == 1:
            node_single = raw_nodes[0]
            if _is_exp(node_single):
                exp_single = node_single.children[1]
                if exp_single.is_zero():
                    rebuilt_factors.append(FormulaNode.number(1))
                elif exp_single.is_one():
                    rebuilt_factors.append(base)
                else:
                    rebuilt_factors.append(node_single)
            else:
                rebuilt_factors.append(node_single)
            continue

        exp_sum = exps[0]
        for exp in exps[1:]:
            exp_sum = FormulaNode.op("+", exp_sum, exp)

        exp_simplified = COMB_LIKE_F_F(FormulaTree(exp_sum)).root

        if exp_simplified.is_zero():
            rebuilt_factors.append(FormulaNode.number(1))
        elif exp_simplified.is_one():
            rebuilt_factors.append(base)
        else:
            rebuilt_factors.append(FormulaNode.op("^", base, exp_simplified))

    return _rebuild_mul(rebuilt_factors)


def SIMP_EXP_F_F(a: FormulaTree) -> FormulaTree:
    """
    Упростить произведения показательных функций с одинаковым основанием.

    Складывает показатели при одинаковых основаниях (включая неявную степень 1),
    приводит подобные слагаемые в показателе через COMB_LIKE_F_F и выполняет
    базовое упрощение через SIMP_01_F_F.

    Args:
        a (FormulaTree): Дерево формулы.

    Raises:
        ValueError: Параметр не соответствует типу FormulaTree.

    Returns:
        FormulaTree: Новое дерево с упрощёнными степенями.
    """
    if not isinstance(a, FormulaTree):
        raise ValueError("Invalid value")

    base_simplified = SIMP_01_F_F(a).root
    exp_simplified = _simplify_node(base_simplified)
    return SIMP_01_F_F(FormulaTree(exp_simplified))