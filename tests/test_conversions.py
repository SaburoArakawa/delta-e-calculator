"""Тесты преобразований цветовых пространств."""

import unittest

from delta_e.conversions import (
    cmyk_to_rgb,
    lab_to_rgb,
    rgb_to_cmyk,
    rgb_to_hex,
    rgb_to_lab,
)

#: Известные значения CIELAB (D65, 2°) для базовых цветов sRGB.
KNOWN_LAB = {
    (255, 0, 0): (53.2408, 80.0925, 67.2032),
    (0, 255, 0): (87.7347, -86.1827, 83.1793),
    (0, 0, 255): (32.2970, 79.1875, -107.8602),
    (255, 255, 255): (100.0, 0.0, 0.0),
    (0, 0, 0): (0.0, 0.0, 0.0),
}


class RgbLabTests(unittest.TestCase):
    def test_known_lab_values(self):
        for rgb, expected in KNOWN_LAB.items():
            with self.subTest(rgb=rgb):
                actual = rgb_to_lab(rgb)
                for got, want in zip(actual, expected, strict=True):
                    self.assertAlmostEqual(got, want, delta=1e-3)

    def test_round_trip(self):
        colors = [
            (0, 0, 0),
            (255, 255, 255),
            (255, 0, 0),
            (0, 255, 0),
            (0, 0, 255),
            (128, 128, 128),
            (12, 34, 56),
            (200, 100, 50),
            (1, 254, 3),
        ]
        for rgb in colors:
            with self.subTest(rgb=rgb):
                self.assertEqual(lab_to_rgb(rgb_to_lab(rgb)), rgb)

    def test_out_of_gamut_is_clamped(self):
        for lab in ((100.0, 100.0, 100.0), (150.0, -200.0, 200.0), (-10.0, 0.0, 0.0)):
            with self.subTest(lab=lab):
                for channel in lab_to_rgb(lab):
                    self.assertGreaterEqual(channel, 0)
                    self.assertLessEqual(channel, 255)


class HexTests(unittest.TestCase):
    def test_hex(self):
        self.assertEqual(rgb_to_hex((255, 0, 0)), "#ff0000")
        self.assertEqual(rgb_to_hex((0, 0, 0)), "#000000")
        self.assertEqual(rgb_to_hex((255, 255, 255)), "#ffffff")

    def test_hex_clamps_and_rounds(self):
        self.assertEqual(rgb_to_hex((300, -10, 127.6)), "#ff0080")


class CmykTests(unittest.TestCase):
    def test_known_values(self):
        self.assertEqual(cmyk_to_rgb((0, 0, 0, 0)), (255.0, 255.0, 255.0))
        self.assertEqual(cmyk_to_rgb((0, 100, 100, 0)), (255.0, 0.0, 0.0))
        self.assertEqual(rgb_to_cmyk((255, 0, 0)), (0.0, 100.0, 100.0, 0.0))
        self.assertEqual(rgb_to_cmyk((0, 0, 0)), (0.0, 0.0, 0.0, 100.0))

    def test_round_trip(self):
        for rgb in ((255, 0, 0), (10, 200, 30), (128, 64, 32)):
            with self.subTest(rgb=rgb):
                back = cmyk_to_rgb(rgb_to_cmyk(rgb))
                for got, want in zip(back, rgb, strict=True):
                    self.assertAlmostEqual(got, want, delta=1e-6)


if __name__ == "__main__":
    unittest.main()
