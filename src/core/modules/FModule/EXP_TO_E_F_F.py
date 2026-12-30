from core.base.Formula import FormulaNode, FormulaTree
from core.modules.FModule.SIMP_EXP_F_F import SIMP_EXP_F_F

_EXP_OPS = ("^", "**")


def _is_exp(node: FormulaNode) -> bool:
    """Является ли узел показательной функцией / степенью."""
    return node.is_op and node.value in _EXP_OPS and len(node.children) == 2


def _is_euler_base(node: FormulaNode) -> bool:
    """Является ли узел натуральным основанием e."""
    return node.is_var and str(node.value) == "e"


def _to_natural_exp_node(node: FormulaNode) -> FormulaNode:
    """Рекурсивно перевести степени вида a^b (кроме e^b) в e^(b * ln(a))."""
    children = [_to_natural_exp_node(child) for child in node.children]
    current = FormulaNode(node.node_type, node.value, children)

    if not _is_exp(current):
        return current

    base, exp = current.children[0], current.children[1]
    if _is_euler_base(base):
        return current

    ln_base = FormulaNode.func("ln", base)
    new_exp = FormulaNode.op("*", exp, ln_base)
    return FormulaNode.op("^", FormulaNode.var("e"), new_exp)


def EXP_TO_E_F_F(a: FormulaTree) -> FormulaTree:
    """
    Упростить произведения показательных функций со сведением к натуральной экспоненте.

    Сначала упрощает произведение степеней через SIMP_EXP_F_F, затем переводит
    степени вида a^b в e^(b * ln(a)) и повторно вызывает SIMP_EXP_F_F для
    сложения показателей при одинаковом основании e.

    Args:
        a (FormulaTree): Дерево формулы.

    Raises:
        ValueError: Параметр не соответствует типу FormulaTree.

    Returns:
        FormulaTree: Новое дерево с выражениями в виде натуральной экспоненты.
    """
    if not isinstance(a, FormulaTree):
        raise ValueError("Invalid value")

    simplified = SIMP_EXP_F_F(a)
    converted = FormulaTree(_to_natural_exp_node(simplified.root))
    return SIMP_EXP_F_F(converted)