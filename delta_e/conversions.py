"""Преобразования цветовых пространств: sRGB, CIELAB и CMYK.

Все конверсии sRGB <-> CIELAB используют наблюдателя 2° и белую точку D65
(стандарт для sRGB). CMYK поддерживается только как наивная модель без
ICC-профилей -- см. примечание в :func:`cmyk_to_rgb`.
"""

from __future__ import annotations

from collections.abc import Sequence

#: Белая точка D65 для наблюдателя 2°.
WHITE_D65: tuple[float, float, float] = (0.95047, 1.00000, 1.08883)

# Константы из стандарта CIELAB:
# epsilon = (6/29)^3, kappa = (29/3)^3.
_EPSILON = 216 / 24389  # ≈ 0.008856
_KAPPA = 24389 / 27  # ≈ 903.3

_RGB = tuple[float, float, float]
_LAB = tuple[float, float, float]


def clamp(value: float, low: float, high: float) -> float:
    """Ограничить значение диапазоном ``[low, high]``."""
    return max(low, min(high, value))


def srgb_to_linear(channel: float) -> float:
    """Дегаммирование одного канала sRGB (0..1) в линейное значение."""
    return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4


def linear_to_srgb(channel: float) -> float:
    """Гамма-коррекция линейного канала в sRGB (0..1)."""
    return channel * 12.92 if channel <= 0.0031308 else 1.055 * channel ** (1 / 2.4) - 0.055


def rgb_to_xyz(rgb: Sequence[float]) -> _RGB:
    """sRGB (0..255) -> XYZ (D65, нормализованный к Y=1 для белого)."""
    r, g, b = (srgb_to_linear(clamp(x / 255.0, 0.0, 1.0)) for x in rgb)
    x = r * 0.4124564 + g * 0.3575761 + b * 0.1804375
    y = r * 0.2126729 + g * 0.7151522 + b * 0.0721750
    z = r * 0.0193339 + g * 0.1191920 + b * 0.9503041
    return x, y, z


def xyz_to_rgb(xyz: Sequence[float]) -> tuple[int, int, int]:
    """XYZ (D65) -> sRGB (0..255), с округлением и отсечением по гамме."""
    x, y, z = xyz
    r = x * 3.2404542 + y * -1.5371385 + z * -0.4985314
    g = x * -0.9692660 + y * 1.8760108 + z * 0.0415560
    b = x * 0.0556434 + y * -0.2040259 + z * 1.0572252
    return tuple(round(clamp(linear_to_srgb(c), 0.0, 1.0) * 255) for c in (r, g, b))


def _f(t: float) -> float:
    return t ** (1 / 3) if t > _EPSILON else (_KAPPA * t + 16) / 116


def _f_inv(t: float) -> float:
    cube = t**3
    return cube if cube > _EPSILON else (116 * t - 16) / _KAPPA


def xyz_to_lab(xyz: Sequence[float], white: Sequence[float] = WHITE_D65) -> _LAB:
    """XYZ -> CIELAB для заданной белой точки (по умолчанию D65)."""
    fx, fy, fz = (_f(c / w) for c, w in zip(xyz, white, strict=True))
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def lab_to_xyz(lab: Sequence[float], white: Sequence[float] = WHITE_D65) -> _RGB:
    """CIELAB -> XYZ для заданной белой точки (по умолчанию D65)."""
    lightness, a, b = lab
    fy = (lightness + 16) / 116
    fx = fy + a / 500
    fz = fy - b / 200
    fx, fy, fz = _f_inv(fx), _f_inv(fy), _f_inv(fz)
    return fx * white[0], fy * white[1], fz * white[2]


def rgb_to_lab(rgb: Sequence[float]) -> _LAB:
    """sRGB (0..255) -> CIELAB (D65, 2°)."""
    return xyz_to_lab(rgb_to_xyz(rgb))


def lab_to_rgb(lab: Sequence[float]) -> tuple[int, int, int]:
    """CIELAB (D65, 2°) -> sRGB (0..255). Вне gamut отсекается."""
    return xyz_to_rgb(lab_to_xyz(lab))


def rgb_to_hex(rgb: Sequence[float]) -> str:
    """sRGB (0..255) -> строка ``#rrggbb`` (значения отсекаются и округляются)."""
    r, g, b = (max(0, min(255, round(x))) for x in rgb)
    return f"#{r:02x}{g:02x}{b:02x}"


def cmyk_to_rgb(cmyk: Sequence[float]) -> _RGB:
    """CMYK (0..100%) -> sRGB (0..255).

    Это наивная субтрактивная модель без ICC-профиля: результат подходит для
    экранного предпросмотра, но не совпадает с типографской печатью.
    """
    c, m, y, k = (clamp(x, 0.0, 100.0) / 100.0 for x in cmyk)
    return 255 * (1 - c) * (1 - k), 255 * (1 - m) * (1 - k), 255 * (1 - y) * (1 - k)


def rgb_to_cmyk(rgb: Sequence[float]) -> tuple[float, float, float, float]:
    """sRGB (0..255) -> CMYK (0..100%), наивная модель без ICC-профиля."""
    r, g, b = (clamp(x, 0.0, 255.0) / 255.0 for x in rgb)
    k = 1 - max(r, g, b)
    if k >= 1:
        return 0.0, 0.0, 0.0, 100.0
    c = (1 - r - k) / (1 - k)
    m = (1 - g - k) / (1 - k)
    y = (1 - b - k) / (1 - k)
    return c * 100, m * 100, y * 100, k * 100
