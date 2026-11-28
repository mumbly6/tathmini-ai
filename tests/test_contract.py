import unittest

from contracts.tathmini_contract import validate_and_sanitize_extraction


BASE = {
    "national_learner_id": "KE-0001",
    "student_name": "Amina Hassan",
    "grade": "Grade 5",
    "school_tier": "Primary",
    "resource_level": "Low",
    "learning_area": "Integrated Science",
    "kicd_core_competency": "Communication and Collaboration",
    "cba_mastery_level": 2,
    "engagement_score": 3,
    "identified_gap": "Needs support sharing findings",
    "observed_strength": "Organized group roles",
}


class ExtractionContractTests(unittest.TestCase):
    def test_valid_payload_and_known_alias(self):
        payload = {**BASE, "kicd_core_competency": "communication"}
        valid, sanitized, error = validate_and_sanitize_extraction(payload)
        self.assertTrue(valid, error)
        self.assertEqual(
            sanitized["kicd_core_competency"],
            "Communication and Collaboration",
        )

    def test_rejects_out_of_schema_competency(self):
        payload = {**BASE, "kicd_core_competency": "Exceeding Expectations"}
        valid, _, _ = validate_and_sanitize_extraction(payload)
        self.assertFalse(valid)

    def test_rejects_non_integer_or_out_of_range_scores(self):
        for score in (True, 2.0, "2", 0, 5):
            with self.subTest(score=score):
                payload = {**BASE, "cba_mastery_level": score}
                valid, _, _ = validate_and_sanitize_extraction(payload)
                self.assertFalse(valid)

    def test_rejects_extra_or_missing_fields(self):
        valid, _, _ = validate_and_sanitize_extraction({**BASE, "at_risk": True})
        self.assertFalse(valid)
        payload = dict(BASE)
        del payload["grade"]
        valid, _, _ = validate_and_sanitize_extraction(payload)
        self.assertFalse(valid)


if __name__ == "__main__":
    unittest.main()
