
"""Generate provisional A01 AML demonstration scenario fixtures."""

import json

from data_generation.config import OUTPUT_DIR


def build_scenarios():
    """Return populated positive and negative A01 scenarios."""

    return [
        {
            "scenario_id": "A01-P01",
            "scenario_name": "Rapid onward movement - 80 percent",
            "description": (
                "An account receives INR 50,000 and transfers INR 40,000 "
                "to another account within five minutes."
            ),
            "transaction_ids": [
                "TXN-AML-A01-P01-01",
                "TXN-AML-A01-P01-02",
            ],
            "expected_alert_type": "SUSPICIOUS_TRANSACTION_PATTERN",
            "expected_risk_category": "HIGH",
            "expected_supporting_transaction_ids": [
                "TXN-AML-A01-P01-01",
                "TXN-AML-A01-P01-02",
            ],
            "expected_detection_result": True,
            "notes": (
                "Positive A01 fixture. 80 percent onward movement "
                "within five minutes. Proposed POC threshold; pending review."
            ),
        },
        {
            "scenario_id": "A01-P02",
            "scenario_name": "Rapid onward movement - cumulative 70 percent",
            "description": (
                "An account receives INR 50,000 and transfers INR 20,000 "
                "and INR 15,000 within ten minutes."
            ),
            "transaction_ids": [
                "TXN-AML-A01-P02-01",
                "TXN-AML-A01-P02-02",
                "TXN-AML-A01-P02-03",
            ],
            "expected_alert_type": "SUSPICIOUS_TRANSACTION_PATTERN",
            "expected_risk_category": "HIGH",
            "expected_supporting_transaction_ids": [
                "TXN-AML-A01-P02-01",
                "TXN-AML-A01-P02-02",
                "TXN-AML-A01-P02-03",
            ],
            "expected_detection_result": True,
            "notes": (
                "Positive A01 fixture. Cumulative onward movement is "
                "70 percent within ten minutes. Proposed POC threshold; "
                "pending review."
            ),
        },
        {
            "scenario_id": "A01-N01",
            "scenario_name": "Rapid onward movement - below threshold",
            "description": (
                "An account receives INR 50,000 and transfers only "
                "INR 25,000 within five minutes."
            ),
            "transaction_ids": [
                "TXN-AML-A01-N01-01",
                "TXN-AML-A01-N01-02",
            ],
            "expected_alert_type": "NONE",
            "expected_risk_category": "LOW",
            "expected_supporting_transaction_ids": [],
            "expected_detection_result": False,
            "notes": (
                "Negative A01 fixture. Only 50 percent is transferred "
                "within the proposed ten-minute window."
            ),
        },
        {
            "scenario_id": "A01-N02",
            "scenario_name": "Rapid onward movement - outside time window",
            "description": (
                "An account receives INR 50,000 and transfers INR 40,000 "
                "after fifteen minutes."
            ),
            "transaction_ids": [
                "TXN-AML-A01-N02-01",
                "TXN-AML-A01-N02-02",
            ],
            "expected_alert_type": "NONE",
            "expected_risk_category": "LOW",
            "expected_supporting_transaction_ids": [],
            "expected_detection_result": False,
            "notes": (
                "Negative A01 fixture. The onward transfer occurs "
                "outside the proposed ten-minute window."
            ),
        },
    ]


def save_scenarios(scenarios):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_file = OUTPUT_DIR / "scenario_fixtures.jsonl"

    with output_file.open("w", encoding="utf-8") as file:
        for scenario in scenarios:
            file.write(json.dumps(scenario) + "\n")

    print(f"AML scenarios generated: {len(scenarios)}")
    print(f"Output file: {output_file}")


def main():
    scenarios = build_scenarios()
    save_scenarios(scenarios)


if __name__ == "__main__":
    main()
