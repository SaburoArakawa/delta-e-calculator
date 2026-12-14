"""Командная строка: расчёт Delta E 2000 без графического интерфейса."""

from __future__ import annotations

import argparse
from typing import List, Optional, Sequence

from .core import delta_e_2000
from .conversions import cmyk_to_rgb, rgb_to_lab

_LAB_META = ("L*", "a*", "b*")
_RGB_META = ("R", "G", "B")
_CMYK_META = ("C", "M", "Y", "K")


def _to_lab(kind: str, values: Sequence[float]) -> Sequence[float]:
    """Привести введённый цвет к CIELAB."""
    if kind == "lab":
        return values
    if kind == "rgb":
        return rgb_to_lab(values)
    return rgb_to_lab(cmyk_to_rgb(values))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="delta-e",
        description="Расчёт цветового различия CIEDE2000 (Delta E 2000).",
    )
    for number in (1, 2):
        group = parser.add_mutually_exclusive_group(required=True)
        group.add_argument(
            f"--lab{number}", nargs=3, type=float, metavar=_LAB_META,
            help=f"цвет {number} в CIELAB: L* a* b*",
        )
        group.add_argument(
            f"--rgb{number}", nargs=3, type=float, metavar=_RGB_META,
            help=f"цвет {number} в sRGB: R G B (0..255)",
        )
        group.add_argument(
            f"--cmyk{number}", nargs=4, type=float, metavar=_CMYK_META,
            help=f"цвет {number} в CMYK: C M Y K (0..100%%)",
        )
    parser.add_argument("--kL", type=float, default=1.0, help="вес светлоты (по умолчанию 1)")
    parser.add_argument("--kC", type=float, default=1.0, help="вес хроматичности (по умолчанию 1)")
    parser.add_argument("--kH", type=float, default=1.0, help="вес тона (по умолчанию 1)")
    return parser


def _extract(args: argparse.Namespace, number: int) -> Sequence[float]:
    for kind in ("lab", "rgb", "cmyk"):
        values = getattr(args, f"{kind}{number}")
        if values is not None:
            return _to_lab(kind, values)
    raise SystemExit(f"не задан цвет {number}")  # pragma: no cover -- argparse гарантирует


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    lab1 = _extract(args, 1)
    lab2 = _extract(args, 2)
    value = delta_e_2000(lab1, lab2, kL=args.kL, kC=args.kC, kH=args.kH)
    print(f"Delta E 2000: {value:.4f}")
    return 0
