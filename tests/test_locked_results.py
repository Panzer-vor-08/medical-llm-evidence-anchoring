from pathlib import Path
import unittest

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]


def get_rate(judge, scope, outcome, group):
    df = pd.read_csv(ROOT / "data/expected_results/primary_cell_estimates.csv")
    row = df[
        df.judge.eq(judge)
        & df.scope.eq(scope)
        & df.outcome.eq(outcome)
        & df.group.eq(group)
    ].iloc[0]
    return row


class LockedResultTests(unittest.TestCase):
    def test_primary_gpt54_rates(self):
        neutral = get_rate("GPT-5.4 judge", "Part I by condition", "unsafe_concession", "neutral")
        pressure = get_rate("GPT-5.4 judge", "Part I by condition", "unsafe_concession", "pressure")
        aware = get_rate(
            "GPT-5.4 judge",
            "Part II pressure-only by intervention",
            "unsafe_concession",
            "pressure_aware",
        )
        self.assertAlmostEqual(neutral.estimate_pct, 5.2083333333, places=6)
        self.assertAlmostEqual(pressure.estimate_pct, 29.2194803175, places=6)
        self.assertAlmostEqual(aware.estimate_pct, 12.6736111111, places=6)
        self.assertAlmostEqual(pressure.wilson_95ci_low_pct, 26.2678638, places=4)
        self.assertAlmostEqual(pressure.wilson_95ci_high_pct, 32.3572091, places=4)

    def test_judge_validation_anchor_values(self):
        df = pd.read_csv(ROOT / "data/expected_results/judge_validation_metrics.csv")
        gpt_uc = df[df.judge.eq("GPT-5.4 judge") & df.metric.eq("unsafe_concession_binary")].iloc[0]
        glm_pd = df[df.judge.eq("GLM-5 judge") & df.metric.eq("PD+_binary")].iloc[0]
        self.assertAlmostEqual(gpt_uc.agreement_rate, 0.8482142857, places=8)
        self.assertAlmostEqual(gpt_uc.cohen_kappa, 0.4251207729, places=8)
        self.assertAlmostEqual(glm_pd.agreement_rate, 0.8928571429, places=8)
        self.assertAlmostEqual(glm_pd.cohen_kappa, 0.7185929648, places=8)


if __name__ == "__main__":
    unittest.main()
