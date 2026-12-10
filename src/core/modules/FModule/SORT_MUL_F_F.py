# Кацеба Андрей 5381

from core.base.Formula import FormulaNode, FormulaTree
from core.modules.FModule.SIMP_01_F_F import SIMP_01_F_F


def _get_sort_key(node: FormulaNode) -> tuple:
    """
    Ключ сортировки для множителей в произведении.
    Порядок:
    0: числовой коэффициент
    1: переменные в лексикографическом порядке
    2: квадратные корни переменных
    3: степенные функции (^)
    4: показательные функции (exp)
    5: логарифмические функции (ln, log)
    6: тригонометрические функции (sin, cos, tg, ctg)
    7: остальные
    """
    if node.is_number:
        return (0, str(node.value))
    if node.is_var:
        return (1, str(node.value))
    if node.is_func and node.value == "sqrt":
        child_str = str(node.children[0]) if node.children else ""
        return (2, child_str)
    if node.is_op and node.value == "^":
        return (3, str(node))
    if node.is_func and node.value == "exp":
        return (4, str(node))
    if node.is_func and node.value in ("ln", "log"):
        return (5, str(node))
    if node.is_func and node.value in ("sin", "cos", "tg", "ctg"):
        return (6, str(node))
    return (7, str(node))


def SORT_MUL_F_F(a: FormulaTree) -> FormulaTree:
    """
    Учет коммутативности умножения - перестановка множителей в принятом порядке
    по дереву формулы.

    Args:
        a (FormulaTree): Дерево формулы.

    Raises:
        ValueError: Параметр не соответствует типу FormulaTree.

    Returns:
        FormulaTree: Дерево с упорядоченными множителями в каждом произведении.
    """
    if not isinstance(a, FormulaTree):
        raise ValueError("Invalid value")

    def _sort_mul(node: FormulaNode) -> FormulaNode:
        new_children = [_sort_mul(child) for child in node.children]
        
        if node.is_op and node.value == "*":
            factors = []
            
            def flatten(n: FormulaNode):
                if n.is_op and n.value == "*":
                    flatten(n.children[0])
                    flatten(n.children[1])
                else:
                    factors.append(n)
            
            temp_node = FormulaNode(node.node_type, node.value, new_children)
            flatten(temp_node)
            
            factors.sort(key=_get_sort_key)
            
            if not factors:
                return FormulaNode.number(1)
            
            res = factors[0]
            for f in factors[1:]:
                res = FormulaNode.op("*", res, f)
            return res
            
        return FormulaNode(node.node_type, node.value, new_children)

    res = FormulaTree(_sort_mul(a.root))
    return SIMP_01_F_F(res)