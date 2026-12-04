# =============================================================================
# HYDRA-UMC-OPS-AGENT - tests/test_finite.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""JSON allows an integer of any size: one too large for a float is not finite, it is never an overflow error."""
from __future__ import annotations

import pathlib
import unittest

from hydra_umc_ops_agent.finite import is_finite


class FiniteNumberTest(unittest.TestCase):
    def test_an_integer_that_does_not_fit_in_a_float_is_not_finite(self) -> None:
        for value in (0, -2.5, 10**300):
            self.assertTrue(is_finite(value), value)
        for value in (float("nan"), float("inf"), 10**400, -(10**400)):
            self.assertFalse(is_finite(value))

    def test_no_other_module_of_the_package_calls_isfinite_of_math(self) -> None:
        package = pathlib.Path(__file__).resolve().parents[1] / "src" / "hydra_umc_ops_agent"
        found = [p.name for p in sorted(package.rglob("*.py")) if p.name != "finite.py" and "math.isfinite(" in p.read_text(encoding="utf-8")]
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
