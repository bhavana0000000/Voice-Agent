
import argparse
import json
import os

from .auditor import audit_call


def calculate_metrics(actual, predicted):
    tp = sum(a == 1 and p == 1 for a, p in zip(actual, predicted))
    tn = sum(a == 0 and p == 0 for a, p in zip(actual, predicted))
    fp = sum(a == 0 and p == 1 for a, p in zip(actual, predicted))
    fn = sum(a == 1 and p == 0 for a, p in zip(actual, predicted))

    total = len(actual)

    accuracy = (tp + tn) / total if total else 0
    precision = tp / (tp + fp) if (tp + fp) else 0
    recall = tp / (tp + fn) if (tp + fn) else 0

    f1 = (
        2 * precision * recall / (precision + recall)
        if (precision + recall) else 0
    )

    return {
        "accuracy": round(accuracy, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4),
        "confusion_matrix": {
            "true_negative": tn,
            "false_positive": fp,
            "false_negative": fn,
            "true_positive": tp
        }
    }


def evaluate_dataset(input_file):
    actual = []
    predicted = []
    errors = []

    with open(input_file, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, 1):

            if not line.strip():
                continue

            record = json.loads(line)

            if not isinstance(record.get("expected_violation"), bool):
                raise ValueError(
                    f"Invalid expected_violation on line {line_number}"
                )

            result = audit_call(record)

            actual_label = int(record["expected_violation"])

            # Any detected finding is treated as a predicted violation.
            predicted_label = int(bool(result["finding_codes"]))

            actual.append(actual_label)
            predicted.append(predicted_label)

            if actual_label != predicted_label:
                errors.append({
                    "call_id": result["call_id"],
                    "actual": actual_label,
                    "predicted": predicted_label,
                    "findings": result["finding_codes"]
                })

    if not actual:
        raise ValueError("Evaluation dataset is empty")

    metrics = calculate_metrics(actual, predicted)

    report = {
        "total_records": len(actual),
        "metrics": metrics,
        "misclassified_calls": errors
    }

    os.makedirs("reports", exist_ok=True)

    with open("reports/evaluation_report.json", "w",
              encoding="utf-8") as output:
        json.dump(report, output, indent=4)

    print("\n===== VOICEGUARD EVALUATION =====")
    print("Total records:", len(actual))
    print("Accuracy:", metrics["accuracy"] * 100, "%")
    print("Precision:", metrics["precision"] * 100, "%")
    print("Recall:", metrics["recall"] * 100, "%")
    print("F1 Score:", metrics["f1_score"] * 100, "%")

    print("\nConfusion Matrix:")
    print(metrics["confusion_matrix"])

    print("\nMisclassified calls:")
    print(errors)

    print("\nReport saved to reports/evaluation_report.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input",
        default="data/evaluation_calls.jsonl"
    )
    args = parser.parse_args()

    evaluate_dataset(args.input)
