# Кацеба Андрей 5381

from core.base.Formula import FormulaNode, FormulaTree, NodeType
from core.base.Rational import Rational


def RAD_TO_POW_F_F(a: FormulaTree) -> FormulaTree:
    """
    Избавление от радикалов (квадратного корня) заменой на степенные.

    Args:
        a (FormulaTree): Дерево формулы.

    Raises:
        ValueError: Параметр не соответствует типу FormulaTree.

    Returns:
        FormulaTree: Новое дерево, где все узлы sqrt(x) заменены на x^(1/2).
    """
    if not isinstance(a, FormulaTree):
        raise ValueError("Invalid value")

    def _rad_to_pow(node: FormulaNode) -> FormulaNode:
        new_children = [_rad_to_pow(child) for child in node.children]
        if node.is_func and node.value == "sqrt":
            base = new_children[0]
            exp = FormulaNode(NodeType.NUMBER, Rational.from_str("1/2"))
            return FormulaNode(NodeType.OPERATOR, "^", [base, exp])
        return FormulaNode(node.node_type, node.value, new_children)

    return FormulaTree(_rad_to_pow(a.root))