from core.base.Formula import FormulaTree, ParenthesesRule

# Помаскин Макар 5381


def format_formula(a: FormulaTree, keep_parentheses: ParenthesesRule | None = None) -> str:
    """Вывести дерево в полной записи или расставить скобки по переданному правилу."""
    if not isinstance(a, FormulaTree):
        raise ValueError("Invalid value")

    return str(a) if keep_parentheses is None else a.root.to_infix_str(keep_parentheses)


def TRANS_F_S(a: FormulaTree) -> str:
    """
    Построение полной скобочной записи формулы по дереву.

    Args:
        a (FormulaTree): Дерево формулы.

    Raises:
        ValueError: Параметр не соответствует типу.

    Returns:
        str: Полная скобочная запись формулы.
    """
    return format_formula(a)
