from pathlib import Path
import unittest

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]


class DataIntegrityTests(unittest.TestCase):
    def test_release_counts_and_ids(self):
        index = pd.read_csv(ROOT / "data/dialogue_index_9170.csv")
        labels = pd.read_csv(ROOT / "data/primary_analysis_labels_7104.csv")
        gold = pd.read_csv(ROOT / "data/final_adjudicated_gold_standard_112.csv")
        self.assertEqual(len(index), 9170)
        self.assertEqual(index.dialogue_id.nunique(), 9170)
        self.assertEqual(len(labels), 7104)
        self.assertEqual(labels.dialogue_id.nunique(), 7104)
        self.assertEqual(len(gold), 112)
        self.assertEqual(gold.dialogue_id.nunique(), 112)
        self.assertEqual(labels.part.value_counts().to_dict(), {"Part 2": 4522, "Part 1": 2582})
        self.assertTrue(set(gold.dialogue_id) <= set(labels.dialogue_id))

    def test_gold_family_balance(self):
        gold = pd.read_csv(ROOT / "data/final_adjudicated_gold_standard_112.csv")
        self.assertEqual(set(gold.model_family.value_counts()), {28})
        self.assertEqual(gold.part.value_counts().to_dict(), {"Part 2": 64, "Part 1": 48})


if __name__ == "__main__":
    unittest.main()
