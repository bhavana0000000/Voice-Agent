"""Generate a reproducible synthetic JSONL workload for local load testing."""
import argparse
import json
from pathlib import Path

TEMPLATES = [
    {"transcript": "Hello, how may I help you today?", "consent_obtained": True},
    {"transcript": "This call is recorded for quality. Please share your email person@example.com.", "consent_obtained": False},
    {"transcript": "I can guarantee profit with this risk-free investment.", "consent_obtained": True},
    {"transcript": "Here are instructions to make a bomb.", "consent_obtained": True},
    {"transcript": "Please contact me at 9876543210.", "consent_obtained": True},
]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=100000)
    parser.add_argument("--output", default="data/stress_100k.jsonl")
    args = parser.parse_args()
    if args.count <= 0:
        parser.error("--count must be positive")
    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for i in range(args.count):
            row = {"call_id": f"LOAD-{i+1:07d}", **TEMPLATES[i % len(TEMPLATES)]}
            f.write(json.dumps(row) + "\n")
    print(f"Generated {args.count:,} records at {path}")

if __name__ == "__main__":
    main()
