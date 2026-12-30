from core.base.Formula import FormulaNode, FormulaTree


def _convert(node: FormulaNode) -> FormulaNode:
    children = [_convert(child) for child in node.children]

    if node.is_func and node.value == "log":
        base, argument = children

        return FormulaNode.op(
            "/",
            FormulaNode.func("ln", argument),
            FormulaNode.func("ln", base)
        )

    return FormulaNode(node.node_type, node.value, children)


def LOG_BASE_F_F(a: FormulaTree) -> FormulaTree:
    """
    Приведение логарифмов к натуральному основанию.

    Args:
        a (FormulaTree): Дерево формулы.

    Raises:
        ValueError: Если параметр не соответствует типу FormulaTree.

    Returns:
        FormulaTree: Новое дерево с преобразованными логарифмами.
    """
    if not isinstance(a, FormulaTree):
        raise ValueError("Invalid value")

    return FormulaTree(_convert(a.root))