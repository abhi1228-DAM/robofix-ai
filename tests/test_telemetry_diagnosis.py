import unittest

from telemetry_diagnosis import (
    diagnose_telemetry,
    calculate_frequency_percentages,
)


def sample_assessment(status):
    return {
        "topic": "/model/vehicle_green/odometry",
        "status": status,
        "observed_rate_hz": 20.0,
        "configured_rate_hz": 50.0,
        "real_time_factor": 0.8,
        "expected_rate_hz": 40.0,
        "deviation_percent": -50.0,
        "message": "Test assessment",
    }


class TelemetryDiagnosisTests(unittest.TestCase):

    def test_normal_diagnosis_does_not_recommend_a_fix(self):
        result = diagnose_telemetry(sample_assessment("NORMAL"))
        self.assertEqual(result["status"], "NORMAL")
        self.assertFalse(result["fix_required"])

    def test_low_frequency_has_possible_causes_and_recommendations(self):
        result = diagnose_telemetry(sample_assessment("LOW"))
        self.assertEqual(result["status"], "LOW")
        self.assertTrue(result["fix_required"])
        self.assertTrue(result["possible_causes"])
        self.assertTrue(result["recommended_steps"])
        self.assertTrue(result["verification_steps"])

    def test_high_frequency_requires_review(self):
        result = diagnose_telemetry(sample_assessment("HIGH"))
        self.assertEqual(result["status"], "HIGH")
        self.assertTrue(result["needs_review"])
        self.assertFalse(result["fix_required"])

    def test_inconclusive_does_not_claim_a_confirmed_fault(self):
        result = diagnose_telemetry(
            sample_assessment("INCONCLUSIVE"),
            topic_error="No messages received",
        )
        self.assertEqual(result["status"], "INCONCLUSIVE")
        self.assertFalse(result["fix_required"])
        self.assertTrue(result["verification_steps"])

    def test_invalid_topic_is_rejected(self):
        assessment = sample_assessment("LOW")
        assessment["topic"] = "/topic; unsafe"
        with self.assertRaises(ValueError):
            diagnose_telemetry(assessment)




class FrequencyPercentageTests(unittest.TestCase):

    def test_blue_vehicle_percentages(self):
        result = calculate_frequency_percentages(
            0.814, 1.0, 0.825
        )
        self.assertEqual(
            result["observed_as_percent_of_configured_baseline"],
            81.4,
        )
        self.assertEqual(
            result["observed_as_percent_of_rtf_adjusted_expected"],
            98.67,
        )

    def test_green_vehicle_percentages(self):
        result = calculate_frequency_percentages(
            40.594, 50.0, 41.23
        )
        self.assertEqual(
            result["observed_as_percent_of_configured_baseline"],
            81.19,
        )
        self.assertEqual(
            result["observed_as_percent_of_rtf_adjusted_expected"],
            98.46,
        )

    def test_unavailable_measurements_return_none(self):
        result = calculate_frequency_percentages(
            None, 50.0, None
        )
        self.assertIsNone(
            result["observed_as_percent_of_configured_baseline"]
        )
        self.assertIsNone(
            result["observed_as_percent_of_rtf_adjusted_expected"]
        )


if __name__ == "__main__":
    unittest.main()
