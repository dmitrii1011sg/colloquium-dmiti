from core.base.Formula import FormulaNode, FormulaTree
from core.base.Rational import Rational
from core.modules.QModule.SUB_QQ_Q import SUB_QQ_Q

# Жуков Александр 5381


def _simplify(node: FormulaNode) -> FormulaNode:
    """Упростить дочерние выражения перед применением правил к текущему узлу."""
    children = [_simplify(child) for child in node.children]
    if node.is_op and len(children) == 1 and node.value == "u-":
        if children[0].is_zero():
            return FormulaNode.number(0)

    if node.is_op and len(children) == 2:
        left, right = children
        match node.value:
            case "+":
                if left.is_zero():
                    return right
                if right.is_zero():
                    return left
            case "-":
                if right.is_zero():
                    return left
                if isinstance(left.value, Rational) and isinstance(right.value, Rational):
                    return FormulaNode.number(SUB_QQ_Q(left.value, right.value))
                if left.is_zero():
                    return FormulaNode.op("u-", right)
            case "*":
                if left.is_zero() or right.is_zero():
                    return FormulaNode.number(0)
                if left.is_one():
                    return right
                if right.is_one():
                    return left
            case "/":
                if right.is_one():
                    return left

    return FormulaNode(node.node_type, node.value, children)


def SIMP_01_F_F(a: FormulaTree) -> FormulaTree:
    """
    Упростить операции с нулём и единицей и вычислить числовые разности.

    Args:
        a (FormulaTree): Дерево формулы.

    Raises:
        ValueError: Параметр не соответствует типу FormulaTree.

    Returns:
        FormulaTree: Новое дерево с упрощёнными подвыражениями.
    """
    if not isinstance(a, FormulaTree):
        raise ValueError("Invalid value")

    return FormulaTree(_simplify(a.root))
