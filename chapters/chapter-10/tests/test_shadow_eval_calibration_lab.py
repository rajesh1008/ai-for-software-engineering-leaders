import unittest
from shadow_eval_calibration_lab import (
    ShadowWeekRecord, CalibrationBin, ExitCriteria, expected_calibration_error, evaluate_shadow_exit, run_reference_scenario
)


class TestShadowEvalCalibrationLab(unittest.TestCase):
    def test_ece_calculation_exact(self):
        ece = expected_calibration_error([
            CalibrationBin(0.90, 0.80, 50),
            CalibrationBin(0.50, 0.50, 50),
        ])
        self.assertEqual(ece, 0.05)

    def test_empty_bins_returns_none(self):
        self.assertIsNone(expected_calibration_error([]))

    def test_clean_shadow_run_admitted(self):
        weeks = [ShadowWeekRecord(w, 100, 93, 1, 5, 1200) for w in range(1, 10)]
        bins = [CalibrationBin(0.90, 0.89, 100)]
        res = evaluate_shadow_exit(weeks, bins)
        self.assertTrue(res["admitted"])
        self.assertEqual(res["drift_weeks"], [])

    def test_late_week_drift_blocks_production_gate(self):
        out = run_reference_scenario()
        self.assertFalse(out["admitted"])
        self.assertEqual(out["drift_weeks"], [10, 11, 12])


if __name__ == "__main__":
    unittest.main()
