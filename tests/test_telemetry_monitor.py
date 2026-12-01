import unittest

from telemetry_monitor import (
    analyze_topic_frequency,
    median_real_time_factor,
    parse_topic_hz_output,
    parse_real_time_factor_samples,
)


RTF_SAMPLES = [
    0.6398, 0.7949, 0.8915, 0.7967,
    0.8840, 0.6250, 0.7596, 0.6730,
]


class TelemetryMonitorTests(unittest.TestCase):

    def test_median_rtf_filters_invalid_samples(self):
        result = median_real_time_factor(
            [0.8, 0.7, None, 0, -1, float("nan")]
        )
        self.assertAlmostEqual(result, 0.75)

    def test_blue_vehicle_rate_is_normal(self):
        result = analyze_topic_frequency(
            "/model/vehicle_blue/odometry",
            observed_rate_hz=0.80,
            configured_rate_hz=1,
            rtf_samples=RTF_SAMPLES,
        )
        self.assertEqual(result["status"], "NORMAL")
        self.assertAlmostEqual(result["expected_rate_hz"], 0.777, places=2)

    def test_green_vehicle_rate_is_normal(self):
        result = analyze_topic_frequency(
            "/model/vehicle_green/odometry",
            observed_rate_hz=40.07,
            configured_rate_hz=50,
            rtf_samples=RTF_SAMPLES,
        )
        self.assertEqual(result["status"], "NORMAL")

    def test_low_frequency_is_detected(self):
        result = analyze_topic_frequency(
            "/robot/odometry",
            observed_rate_hz=0.30,
            configured_rate_hz=1,
            rtf_samples=RTF_SAMPLES,
        )
        self.assertEqual(result["status"], "LOW")

    def test_high_frequency_is_detected(self):
        result = analyze_topic_frequency(
            "/robot/odometry",
            observed_rate_hz=1.20,
            configured_rate_hz=1,
            rtf_samples=RTF_SAMPLES,
        )
        self.assertEqual(result["status"], "HIGH")

    def test_missing_rtf_is_inconclusive(self):
        result = analyze_topic_frequency(
            "/robot/odometry",
            observed_rate_hz=1,
            configured_rate_hz=1,
            rtf_samples=[],
        )
        self.assertEqual(result["status"], "INCONCLUSIVE")

    def test_invalid_observation_is_inconclusive(self):
        result = analyze_topic_frequency(
            "/robot/odometry",
            observed_rate_hz=None,
            configured_rate_hz=1,
            rtf_samples=RTF_SAMPLES,
        )
        self.assertEqual(result["status"], "INCONCLUSIVE")

    def test_invalid_tolerance_is_rejected(self):
        with self.assertRaises(ValueError):
            analyze_topic_frequency(
                "/robot/odometry",
                1,
                1,
                RTF_SAMPLES,
                tolerance=1.5,
            )




class TelemetryOutputParserTests(unittest.TestCase):

    def test_topic_rate_parser_uses_latest_average(self):
        output = (
            "average rate: 0.798\\n"
            "min: 1.22s max: 1.26s\\n"
            "average rate: 0.804\\n"
        )
        self.assertAlmostEqual(
            parse_topic_hz_output(output), 0.804
        )

    def test_topic_rate_parser_handles_missing_data(self):
        self.assertIsNone(parse_topic_hz_output("No messages received"))

    def test_gazebo_rtf_parser_extracts_samples(self):
        output = (
            "real_time_factor: 0.6398\\n"
            "real_time_factor: 0.7949\\n"
            "real_time_factor: 0.8915\\n"
        )
        self.assertEqual(
            parse_real_time_factor_samples(output),
            [0.6398, 0.7949, 0.8915],
        )

    def test_gazebo_rtf_parser_handles_empty_data(self):
        self.assertEqual(
            parse_real_time_factor_samples("No statistics"),
            [],
        )


if __name__ == "__main__":
    unittest.main()
