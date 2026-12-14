"""Тесты командной строки."""

import contextlib
import io
import unittest

from delta_e.cli import main
from delta_e.conversions import cmyk_to_rgb, rgb_to_lab
from delta_e.core import delta_e_2000


def run_cli(argv):
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        code = main(argv)
    return code, buffer.getvalue()


class CliTests(unittest.TestCase):
    def test_lab_pair(self):
        code, output = run_cli(
            ["--lab1", "50", "2.6772", "-79.7751", "--lab2", "50", "0", "-82.7485"]
        )
        self.assertEqual(code, 0)
        self.assertIn("Delta E 2000: 2.0425", output)

    def test_rgb_and_cmyk_are_converted_to_lab(self):
        _code, output = run_cli(["--rgb1", "255", "0", "0", "--rgb2", "0", "0", "255"])
        expected = delta_e_2000(rgb_to_lab((255, 0, 0)), rgb_to_lab((0, 0, 255)))
        self.assertIn(f"{expected:.4f}", output)

        _code, output = run_cli(
            ["--cmyk1", "0", "100", "100", "0", "--cmyk2", "100", "0", "0", "0"]
        )
        expected = delta_e_2000(
            rgb_to_lab(cmyk_to_rgb((0, 100, 100, 0))), rgb_to_lab(cmyk_to_rgb((100, 0, 0, 0)))
        )
        self.assertIn(f"{expected:.4f}", output)

    def test_parametric_weights(self):
        _code, output = run_cli(
            ["--lab1", "50", "2.5", "0", "--lab2", "73", "25", "-18", "--kL", "2"]
        )
        expected = delta_e_2000((50, 2.5, 0), (73, 25, -18), kL=2)
        self.assertIn(f"{expected:.4f}", output)

    def test_missing_color_exits(self):
        with self.assertRaises(SystemExit):
            run_cli(["--lab1", "50", "0", "0"])


if __name__ == "__main__":
    unittest.main()
