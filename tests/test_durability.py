"""Hand calculations and numerical/CLI boundaries for the planning proxy."""

import contextlib
import io
import json
import math
import unittest

from tools.durability import calculate, main


class DurabilityTests(unittest.TestCase):
    def test_replication_hand_case(self):
        # lambda=ln(2), tau=1 => q=1/2. Three copies: I=3 ln(2)/4.
        result = calculate(1, 2, math.log(2), 8760, 3)
        self.assertAlmostEqual(result["annual_loss_probability_proxy"], 1 - 2**(-.75))

    def test_ec_hand_case(self):
        # 2+1: two remaining nodes, at least one failure => B=3/4.
        result = calculate(2, 1, math.log(2), 8760, 3)
        self.assertAlmostEqual(result["annual_loss_probability_proxy"], 1 - 2**(-2.25))

    def test_no_redundancy_ignores_repair(self):
        result = calculate(1, 0, math.log(2), 0, 2)
        self.assertAlmostEqual(result["annual_loss_probability_proxy"], .75)

    def test_three_size_documented_cases(self):
        # Rounded independent hand-binomial cases in DURABILITY-DR.md.
        cases = [
            (1, 2, 3, 1.801364982e-10), (1, 2, 150, 9.006824870e-9),
            (1, 2, 1500, 9.006824505e-8), (4, 2, 6, 3.602335165e-9),
            (4, 2, 78, 4.683035613e-8), (4, 2, 750, 4.502917950e-7),
            (10, 4, 14, 1.803821954e-15), (10, 4, 70, 9.019109771e-15),
            (10, 4, 700, 9.019109771e-14),
        ]
        for k, m, disks, expected in cases:
            with self.subTest(k=k, m=m, disks=disks):
                actual = calculate(k, m, .02, 24, disks)
                self.assertTrue(math.isclose(actual["annual_loss_probability_proxy"],
                                             expected, rel_tol=1e-9))
                self.assertAlmostEqual(actual["model_nines"], -math.log10(expected), places=8)

    def test_repair_sensitivity_hand_cases(self):
        for hours, expected in [(6, 5.629496896e-9), (72, 8.105250855e-7),
                                (168, 4.411883803e-6)]:
            with self.subTest(hours=hours):
                p = calculate(1, 2, .02, hours, 1500)["annual_loss_probability_proxy"]
                self.assertTrue(math.isclose(p, expected, rel_tol=1e-9))

    def test_factor_scales_intensity_not_probability(self):
        # Per-group survival=2^(-3/4); 2 groups * C=2 => survival=2^-3.
        result = calculate(1, 2, math.log(2), 8760, 6, correlated_factor=2)
        self.assertAlmostEqual(result["annual_loss_probability_proxy"], .875)

    def test_zero_afr_or_instant_repair(self):
        for afr, hours in [(0, 24), (.02, 0)]:
            result = calculate(1, 2, afr, hours, 3)
            self.assertEqual(result["annual_loss_probability_proxy"], 0)
            self.assertIsNone(result["model_nines"])
            self.assertTrue(result["zero_modeled_hazard"])

    def test_underflow_keeps_model_nines(self):
        result = calculate(1, 63, 1e-12, 1e-6, 64)
        self.assertTrue(result["probability_underflow"])
        self.assertFalse(result["zero_modeled_hazard"])
        self.assertGreater(result["model_nines"], 1000)

    def test_large_intensity_saturates(self):
        result = calculate(1, 0, 1, 24, 10**12, correlated_factor=10**12)
        self.assertEqual(result["annual_loss_probability_proxy"], 1)
        self.assertEqual(result["model_nines"], 0)

    def test_invalid_geometry(self):
        for k, m, disks, nodes in [(0, 2, 3, 3), (1, -1, 3, 3),
                                   (1, 64, 65, 65), (4, 2, 7, 7),
                                   (4, 2, 6, 5), (1, 2, 3, 4),
                                   (True, 2, 3, 3), (1, 2, 3.0, 3)]:
            with self.subTest(k=k, m=m, disks=disks, nodes=nodes):
                with self.assertRaises(ValueError):
                    calculate(k, m, .02, 24, disks, nodes)

    def test_invalid_rates_and_nonfinite(self):
        for field, values in {"afr": [-1, 1.1, 1e-20, float("nan"), float("inf"), True],
                              "repair_hours": [-1, 8761, 1e-20, float("nan")],
                              "correlated_factor": [0, .5, float("inf")]}.items():
            for value in values:
                kwargs = dict(k=1, m=2, afr=.02, repair_hours=24, disks=3)
                kwargs[field] = value
                with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                    calculate(**kwargs)

    def test_nodes_are_feasibility_only(self):
        a = calculate(1, 2, .02, 24, 6, nodes=3)
        b = calculate(1, 2, .02, 24, 6, nodes=6)
        self.assertEqual(a["annual_loss_probability_proxy"], b["annual_loss_probability_proxy"])
        self.assertIn("feasibility only", a["notice"])

    def test_cli_json_and_replication_equivalence(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main(["--replicas", "3", "--disks", "1500"]), 0)
        result = json.loads(out.getvalue())
        self.assertEqual(result["groups"], 500)
        self.assertTrue(math.isclose(result["annual_loss_probability_proxy"],
                                     9.006824505e-8, rel_tol=1e-9))
        self.assertIn("not measured durability", result["notice"])

    def test_cli_invalid_is_error(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as cm:
            main(["--ec", "4", "2", "--disks", "5"])
        self.assertEqual(cm.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
