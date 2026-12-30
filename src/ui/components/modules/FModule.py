# Горшков Дмитрий 5381

import flet as ft
from core.modules.FModule.COMB_LIKE_F_F import COMB_LIKE_F_F
from core.modules.FModule.COMB_LIKE_POST_POST import COMB_LIKE_POST_POST
from core.modules.FModule.DER_F_F import DER_F_F
from core.modules.FModule.EXP_TO_E_F_F import EXP_TO_E_F_F
from core.modules.FModule.LOG_BASE_F_F import LOG_BASE_F_F
from core.modules.FModule.RAD_TO_POW_F_F import RAD_TO_POW_F_F
from core.modules.FModule.REM_ASSOC_F_S import REM_ASSOC_F_S
from core.modules.FModule.REM_PRIOR_F_S import REM_PRIOR_F_S
from core.modules.FModule.SIMP_01_F_F import SIMP_01_F_F
from core.modules.FModule.SIMP_01_POST_POST import SIMP_01_POST_POST
from core.modules.FModule.SIMP_EXP_F_F import SIMP_EXP_F_F
from core.modules.FModule.SIMP_POW_F_F import SIMP_POW_F_F
from core.modules.FModule.SORT_MUL_F_F import SORT_MUL_F_F
from core.modules.FModule.TRANS_F_POST import TRANS_F_POST
from core.modules.FModule.TRANS_F_PREF import TRANS_F_PREF
from core.modules.FModule.TRANS_F_S import TRANS_F_S
from core.modules.FModule.TRANS_POST_F import TRANS_POST_F
from core.modules.FModule.TRANS_POST_S import TRANS_POST_S
from ui.components.forms.dynamic_func_form import DynamicFuncForm


class FModule(ft.Column):
    def __init__(self):
        super().__init__()
        self.expand = True

        self.registry = {
            "TO-1: Перевод формул в префиксную запись (TRANS_F_PREF)": TRANS_F_PREF,
            "TO-2: Построение дерева формулы по постфиксной записи (TRANS_POST_F)": TRANS_POST_F,
            "TO-3: Дифференцирование функций, заданных деревом (DER_F_F)": DER_F_F,
            "TO-4: Постфиксная запись по дереву (TRANS_F_POST)": TRANS_F_POST,
            "TO-5: Скобочная запись по постфиксу (TRANS_POST_S)": TRANS_POST_S,
            "TO-6: Скобочная запись по дереву (TRANS_F_S)": TRANS_F_S,
            "TO-7: Скобки в цепочках умножения (REM_ASSOC_F_S)": REM_ASSOC_F_S,
            "TO-8: Скобки по приоритету операций (REM_PRIOR_F_S)": REM_PRIOR_F_S,
            "T-9: Упрощение нулей и единиц (SIMP_01_F_F)": SIMP_01_F_F,
            "T-10: Упрощение нулей и единиц по постфиксу (SIMP_01_POST_POST)": SIMP_01_POST_POST,
            "T-11: Приведение подобных по постфиксу (COMB_LIKE_POST_POST)": COMB_LIKE_POST_POST,
            "T-12: Приведение подобных по дереву (COMB_LIKE_F_F)": COMB_LIKE_F_F,
            "T-13: Сортировка множителей по коммутативности (SORT_MUL_F_F)": SORT_MUL_F_F,
            "T-14: Замена квадратных корней на степень 1/2 (RAD_TO_POW_F_F)": RAD_TO_POW_F_F,
            "T-15: Упрощение произведений и частных степеней (SIMP_POW_F_F)": SIMP_POW_F_F,
            "T-16: Упрощение произведений показательных (SIMP_EXP_F_F)": SIMP_EXP_F_F,
            "T-17: Сведение показательных к e^x (EXP_TO_E_F_F)": EXP_TO_E_F_F,
            "T-18: Приведение логарифмов к ln (LOG_BASE_F_F)": LOG_BASE_F_F,
        }

        self.controls = [
            ft.Text("Символьные формулы (F)", size=28, weight=ft.FontWeight.BOLD),
            ft.Container(
                content=ft.Column(
                    [
                        ft.Text(
                            "Формат ввода данных:",
                            size=16,
                            weight=ft.FontWeight.W_600,
                            color=ft.Colors.PRIMARY,
                        ),
                        ft.Text(
                            "Инфикс: sin(x^2) + 3*x - log(2, y). "
                            "Постфикс/префикс: токены через пробел (напр. x 2 ^ sin).",
                            size=14,
                            color=ft.Colors.ON_SURFACE_VARIANT,
                        ),
                    ],
                    spacing=5,
                )
            ),
            ft.Divider(height=20, color=ft.Colors.TRANSPARENT),
            DynamicFuncForm(functions_registry=self.registry, module_name="Модуль F"),
        ]
