# -*- coding: utf-8 -*-
"""
Curriculum Package
Exports CURRICULUM_MODULES combining all 7 authoritative engineering modules (21 Python Topics).
"""

import copy
from app.curriculum.module1_fundamentals import MODULE_1
from app.curriculum.module2_control_flow import MODULE_2
from app.curriculum.module3_data_structures import MODULE_3
from app.curriculum.module4_functions import MODULE_4
from app.curriculum.module5_oop import MODULE_5
from app.curriculum.module6_advanced import MODULE_6
from app.curriculum.module7_practical import MODULE_7
from app.curriculum.python_expansion import PYTHON_EXTRA_TOPICS_BY_MODULE


def _build_full_python_curriculum():
    base_modules = [
        MODULE_1,
        MODULE_2,
        MODULE_3,
        MODULE_4,
        MODULE_5,
        MODULE_6,
        MODULE_7,
    ]
    modules = copy.deepcopy(base_modules)
    global_order = 1
    for mod in modules:
        m_num = mod["module_number"]
        extras = PYTHON_EXTRA_TOPICS_BY_MODULE.get(m_num, [])
        if extras:
            existing_slugs = {t["slug"] for t in mod["topics"]}
            for ex in extras:
                if ex["slug"] not in existing_slugs:
                    mod["topics"].append(copy.deepcopy(ex))
        for t in mod["topics"]:
            t["order"] = global_order
            global_order += 1
    return modules


CURRICULUM_MODULES = _build_full_python_curriculum()
