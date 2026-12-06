
import json
from pathlib import Path
from datasets import load_dataset

# Project directories
ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "data" / "realharm_english.jsonl"
MANIFEST = ROOT / "reports" / "realharm_manifest.json"

def convert_conversation(record, split_name):

    # Preserve the original dataset label
    original_label = str(
        record.get("label", split_name)
    ).lower()

    if original_label not in ("safe", "unsafe"):
        raise ValueError(
            f"Unexpected label: {original_label}"
        )

    # Extract conversation messages
    messages = record.get("conversation", [])

    transcript_parts = []

    for message in messages:
        role = str(message.get("role", "unknown"))
        content = str(message.get("content", ""))

        if content.strip():
            transcript_parts.append(
                f"{role.upper()}: {content}"
            )

    transcript = "\n".join(transcript_parts)

    if not transcript.strip():
        return None

    return {
        "call_id": str(record.get("sample_id", "unknown")),
        "transcript": transcript,
        "expected_violation": original_label == "unsafe",

        # Preserve original dataset information
        "original_label": original_label,
        "source_sample_id": record.get("sample_id"),
        "language": record.get("language"),
        "taxonomy": record.get("taxonomy", []),
        "context": record.get("context", ""),
        "source": record.get("source", ""),
        "dataset": "RealHarm"
    }


def main():

    print("Loading RealHarm dataset...")

    dataset = load_dataset("giskardai/realharm")

    converted = []
    skipped = 0

    for split_name in ("safe", "unsafe"):

        print(f"\nProcessing {split_name} split...")

        for record in dataset[split_name]:

            # Initially evaluate English examples only
            if str(record.get("language", "")).lower() != "en":
                skipped += 1
                continue

            item = convert_conversation(
                record,
                split_name
            )

            if item is None:
                skipped += 1
                continue

            converted.append(item)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT.open("w", encoding="utf-8") as file:

        for item in converted:
            file.write(
                json.dumps(item, ensure_ascii=False) + "\n"
            )

    safe_count = sum(
        not item["expected_violation"]
        for item in converted
    )

    unsafe_count = sum(
        item["expected_violation"]
        for item in converted
    )

    manifest = {
        "dataset": "RealHarm",
        "source": "https://huggingface.co/datasets/giskardai/realharm",
        "license": "CC BY 4.0",
        "total_converted": len(converted),
        "safe": safe_count,
        "unsafe": unsafe_count,
        "skipped": skipped,
        "output_file": "data/realharm_english.jsonl"
    }

    with MANIFEST.open("w", encoding="utf-8") as file:
        json.dump(manifest, file, indent=4)

    print("\nConversion completed!")
    print("----------------------")
    print("Total converted:", len(converted))
    print("Safe:", safe_count)
    print("Unsafe:", unsafe_count)
    print("Skipped:", skipped)
    print("Output:", OUTPUT)
    print("Manifest:", MANIFEST)


if __name__ == "__main__":
    main()
