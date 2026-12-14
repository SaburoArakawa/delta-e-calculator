"""Расчёт цветового различия CIEDE2000 (Delta E 2000)."""

from __future__ import annotations

import math
from collections.abc import Sequence

__all__ = ["delta_e_2000"]

_POW25_7 = 25**7


def delta_e_2000(
    lab1: Sequence[float],
    lab2: Sequence[float],
    kL: float = 1.0,
    kC: float = 1.0,
    kH: float = 1.0,
) -> float:
    """Цветовое различие CIEDE2000 между двумя цветами в CIELAB.

    Реализация следует формуле из статьи Sharma, Wu и Dalal (2005),
    "The CIEDE2000 Color-Difference Formula: Implementation Notes,
    Supplementary Test Data, and Mathematical Observations".

    :param lab1: первый цвет ``(L*, a*, b*)``.
    :param lab2: второй цвет ``(L*, a*, b*)``.
    :param kL: параметрический вес светлоты.
    :param kC: параметрический вес хроматичности.
    :param kH: параметрический вес тона.
    :return: значение ΔE00 (0 -- цвета совпадают).
    """
    L1, a1, b1 = lab1
    L2, a2, b2 = lab2

    C1 = math.hypot(a1, b1)
    C2 = math.hypot(a2, b2)
    C_bar = (C1 + C2) / 2
    G = 0.5 * (1 - math.sqrt(C_bar**7 / (C_bar**7 + _POW25_7)))

    a1p = (1 + G) * a1
    a2p = (1 + G) * a2
    C1p = math.hypot(a1p, b1)
    C2p = math.hypot(a2p, b2)

    h1p = math.degrees(math.atan2(b1, a1p)) % 360
    h2p = math.degrees(math.atan2(b2, a2p)) % 360

    dLp = L2 - L1
    dCp = C2p - C1p

    if C1p * C2p == 0:
        # Ахроматический цвет: тон не определён, формула задаёт h̄' = h1' + h2'
        # без приведения по модулю 360.
        dhp = 0.0
        h_bar = h1p + h2p
    else:
        dhp = h2p - h1p
        if dhp > 180:
            dhp -= 360
        elif dhp < -180:
            dhp += 360

        if abs(h1p - h2p) <= 180:
            h_bar = (h1p + h2p) / 2
        elif h1p + h2p < 360:
            h_bar = (h1p + h2p + 360) / 2
        else:
            h_bar = (h1p + h2p - 360) / 2

    dHp = 2 * math.sqrt(C1p * C2p) * math.sin(math.radians(dhp) / 2)

    L_bar = (L1 + L2) / 2
    C_barp = (C1p + C2p) / 2

    T = (
        1
        - 0.17 * math.cos(math.radians(h_bar - 30))
        + 0.24 * math.cos(math.radians(2 * h_bar))
        + 0.32 * math.cos(math.radians(3 * h_bar + 6))
        - 0.20 * math.cos(math.radians(4 * h_bar - 63))
    )

    d_theta = 30 * math.exp(-(((h_bar - 275) / 25) ** 2))
    R_C = 2 * math.sqrt(C_barp**7 / (C_barp**7 + _POW25_7))
    R_T = -math.sin(math.radians(2 * d_theta)) * R_C

    S_L = 1 + 0.015 * (L_bar - 50) ** 2 / math.sqrt(20 + (L_bar - 50) ** 2)
    S_C = 1 + 0.045 * C_barp
    S_H = 1 + 0.015 * C_barp * T

    term_L = dLp / (kL * S_L)
    term_C = dCp / (kC * S_C)
    term_H = dHp / (kH * S_H)

    return math.sqrt(term_L**2 + term_C**2 + term_H**2 + R_T * term_C * term_H)
