import unittest

import pandas as pd

from tests.extraction.benchmark_extractor import (
    DATASET_PATH,
    SAMPLES_PER_COMPETENCY_MASTERY,
    build_sample,
)


class BenchmarkSamplingTests(unittest.TestCase):
    def test_sample_is_balanced_over_competency_and_mastery(self):
        sample = build_sample(pd.read_csv(DATASET_PATH))
        self.assertEqual(len(sample), 7 * 4 * SAMPLES_PER_COMPETENCY_MASTERY)
        counts = sample.groupby(["competency", "mastery"]).size()
        self.assertEqual(len(counts), 28)
        self.assertEqual(set(counts), {SAMPLES_PER_COMPETENCY_MASTERY})

    def test_each_stratum_covers_resource_and_language_groups(self):
        sample = build_sample(pd.read_csv(DATASET_PATH))
        for _, group in sample.groupby(["competency", "mastery"]):
            self.assertEqual(
                group["resource_level"].value_counts().to_dict(),
                {"Low": 2, "Medium": 2, "High": 1},
            )
            self.assertEqual(
                group["has_swahili"].value_counts().to_dict(),
                {0: 3, 1: 2},
            )


if __name__ == "__main__":
    unittest.main()
