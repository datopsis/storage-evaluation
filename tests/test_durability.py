"""Hand calculations and boundaries for proxy and serial-repair Markov planning."""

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

    def test_markov_three_size_hand_cases(self):
        # Independent arithmetic: falling coefficients 6, 120, 240240;
        # rates = coefficient * .02**(m+1) / 365**m, then 1-exp(-groups*rate).
        cases = [
            (1, 2, 3, 3.602927377846e-10), (1, 2, 150, 1.801463673021e-8),
            (1, 2, 1500, 1.801463526984e-7), (4, 2, 6, 7.205854731028e-9),
            (4, 2, 78, 9.367610745326e-8), (4, 2, 750, 9.007314389650e-7),
            (10, 4, 14, 4.331355593468e-14), (10, 4, 70, 2.165677796734e-13),
            (10, 4, 700, 2.165677796732e-12),
        ]
        for k, m, disks, expected in cases:
            with self.subTest(k=k, m=m, disks=disks):
                result = calculate(k, m, .02, 24, disks)
                self.assertTrue(math.isclose(result["annual_loss_probability_markov_approx"],
                                             expected, rel_tol=1e-12))
                self.assertAlmostEqual(result["markov_model_nines"], -math.log10(expected))
                self.assertEqual(result["annual_loss_probability_planning"],
                                 result["annual_loss_probability_markov_approx"])
                self.assertEqual(result["planning_model_nines"], result["markov_model_nines"])
                self.assertGreater(result["annual_loss_probability_planning"],
                                   result["annual_loss_probability_proxy"])

    def test_markov_coefficient_and_factorial_difference(self):
        # 3 copies: 6 lambda^3 tau^2; 4+2: 120 lambda^3 tau^2;
        # 10+4: 240240 lambda^5 tau^4. Tiny lambda*tau exposes the m! ratio.
        for k, m, coefficient in [(1, 2, 6), (4, 2, 120), (10, 4, 240240)]:
            with self.subTest(k=k, m=m):
                result = calculate(k, m, .001, 1, k + m)
                expected_rate = coefficient * .001**(m + 1) * (1 / 8760)**m
                self.assertTrue(math.isclose(math.exp(result["log_annual_markov_intensity"]),
                                             expected_rate, rel_tol=1e-12))
                ratio = math.exp(result["log_annual_markov_intensity"]
                                 - result["log_annual_trigger_intensity"])
                self.assertTrue(math.isclose(ratio, math.factorial(m), rel_tol=2e-6))

    def test_markov_groups_and_factor_scale_rate(self):
        # Two groups and sensitivity=3: I=6*(6*.02^3/365^2).
        result = calculate(1, 2, .02, 24, 6, correlated_factor=3)
        expected = -math.expm1(-36 * .02**3 / 365**2)
        self.assertTrue(math.isclose(result["annual_loss_probability_markov_approx"],
                                     expected, rel_tol=1e-12))

    def test_markov_repair_sensitivity_hand_cases(self):
        for hours, expected in [(6, 1.125914799441e-8), (72, 1.621316005989e-6),
                                (168, 8.827133117944e-6)]:
            with self.subTest(hours=hours):
                result = calculate(1, 2, .02, hours, 1500)
                self.assertTrue(math.isclose(result["annual_loss_probability_planning"],
                                             expected, rel_tol=1e-12))

    def test_markov_and_planning_zero_limits(self):
        for afr, hours in [(0, 24), (.02, 0)]:
            result = calculate(1, 2, afr, hours, 3)
            self.assertEqual(result["annual_loss_probability_markov_approx"], 0)
            self.assertEqual(result["annual_loss_probability_planning"], 0)
            self.assertIsNone(result["planning_model_nines"])
        result = calculate(1, 0, math.log(2), 0, 2)
        self.assertAlmostEqual(result["annual_loss_probability_markov_approx"], .75)
        self.assertEqual(result["annual_loss_probability_planning"],
                         result["annual_loss_probability_proxy"])

    def test_markov_and_planning_underflow_and_saturation(self):
        result = calculate(1, 63, 1e-12, 1e-6, 64)
        self.assertTrue(result["markov_probability_underflow"])
        self.assertTrue(result["planning_probability_underflow"])
        self.assertGreater(result["planning_model_nines"], 1000)
        self.assertLess(result["planning_model_nines"], result["model_nines"])
        self.assertEqual(result["planning_model"], "serial-repair-markov-approximation")
        result = calculate(1, 0, 1, 24, 10**12, correlated_factor=10**12)
        self.assertEqual(result["annual_loss_probability_markov_approx"], 1)
        self.assertEqual(result["annual_loss_probability_planning"], 1)
        self.assertEqual(result["planning_model_nines"], 0)
        json.dumps(result, allow_nan=False)

    def test_cli_contains_both_models_and_planning(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main(["--ec", "10", "4", "--disks", "700"]), 0)
        result = json.loads(out.getvalue())
        self.assertIn("annual_loss_probability_proxy", result)
        self.assertTrue(math.isclose(result["annual_loss_probability_markov_approx"],
                                     2.165677796732e-12, rel_tol=1e-12))
        self.assertEqual(result["planning_model_nines"], result["markov_model_nines"])
        self.assertIn("Planning uses the larger", result["notice"])

    def test_cli_invalid_is_error(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as cm:
            main(["--ec", "4", "2", "--disks", "5"])
        self.assertEqual(cm.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
