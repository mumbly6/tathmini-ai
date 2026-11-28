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


if __name__ == "__main__":
    unittest.main()
