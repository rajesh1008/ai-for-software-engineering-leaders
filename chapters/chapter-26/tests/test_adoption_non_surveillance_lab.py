import unittest
from adoption_non_surveillance_lab import TeamAdoptionCohort, publish_safe_adoption_view, run_reference_scenario


class TestAdoptionNonSurveillanceLab(unittest.TestCase):
    def test_small_cohort_suppressed_and_friction_diagnosed(self):
        out = run_reference_scenario()
        self.assertEqual(out["suppressed_small_cohorts"], ["team-exec-arch"])
        by_id = {t["team_id"]: t for t in out["published_teams"]}
        self.assertEqual(by_id["team-cobol"]["diagnosis"], "FRICTION_BLOCKED")
        self.assertEqual(by_id["team-payments"]["diagnosis"], "HEALTHY_ADOPTION")


if __name__ == "__main__":
    unittest.main()
