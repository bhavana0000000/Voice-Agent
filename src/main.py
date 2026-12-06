from __future__ import annotations
import argparse, json, os, time
from collections import Counter
from .auditor import audit_batch

def read_jsonl(path):
    with open(path, "r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_no}: {exc}") from exc
            if not isinstance(item, dict):
                raise ValueError(f"Line {line_no} must contain a JSON object")
            yield item

def main():
    parser = argparse.ArgumentParser(description="Audit voice-agent transcripts.")
    parser.add_argument("--input", required=True, help="Input JSONL file")
    parser.add_argument("--output", required=True, help="Output JSON report")
    args = parser.parse_args()

    start = time.perf_counter()
    results = audit_batch(read_jsonl(args.input))
    elapsed = time.perf_counter() - start
    counts = Counter(x["status"] for x in results)
    report = {
        "system": "VoiceGuard Modular AI Agent Auditor",
        "records_audited": len(results),
        "status_counts": {k: counts.get(k, 0) for k in ("PASS", "REVIEW", "BLOCK")},
        "elapsed_seconds": round(elapsed, 6),
        "throughput_calls_per_second": round(len(results) / elapsed, 2) if elapsed else None,
        "results": results,
        "limitations": [
            "Rule-based transcript screening only; no audio, ASR, intent model, or live telephony integration.",
            "Regex findings require human review; absence of a finding does not prove a call is safe.",
            "Demo rules are not a complete legal or regulatory policy taxonomy."
        ]
    }
    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(json.dumps({k: report[k] for k in ("records_audited", "status_counts",
                                               "elapsed_seconds", "throughput_calls_per_second")}, indent=2))
    print(f"Report saved to: {args.output}")

if __name__ == "__main__":
    main()
