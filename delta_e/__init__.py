"""Delta E 2000 -- калькулятор цветовых различий CIEDE2000.

Пакет содержит чистое ядро (:mod:`delta_e.core`), преобразования цветовых
пространств (:mod:`delta_e.conversions`), CLI (:mod:`delta_e.cli`) и
графический интерфейс на Tkinter (:mod:`delta_e.gui`).
"""

from .core import delta_e_2000
from .conversions import rgb_to_lab, lab_to_rgb, rgb_to_hex

__version__ = "2.1.0"

__all__ = ["__version__", "delta_e_2000", "rgb_to_lab", "lab_to_rgb", "rgb_to_hex"]
