"""Совместимый запускатор GUI калькулятора Delta E 2000.

Оставлен для тех, кто привык запускать ``Delta_E_2000v2.py``. Вся логика
теперь в пакете :mod:`delta_e` (см. ``delta_e/gui.py``).
"""

from delta_e.gui import main

if __name__ == "__main__":
    main()
