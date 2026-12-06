Problem 4 – AI Voice Agent Safety & Invariant Verification

Candidate Name:  Bhavana Gullapalli
Institution & Roll Identifier: VIT-AP 23BCE7463
GitHub Repository Link: https://github.com/bhavana0000000/Voice-Agent 
Target Commit Hash: 3f712251bbcb5fc6d8caeded0920f3196632bc95

1. Problem Definition
The objective is to continuously audit voice-agent interactions for policy violations and safety breaches at a stated scale of 100,000 daily calls. This prototype focuses on deterministic transcript-level checks and produces explainable findings and risk categories.

2. Solution Approach with Use Case
A transcript and consent metadata are supplied as a JSONL record. The engine scans for configured safety, privacy and consent indicators, aggregates rule weights into a score capped at 100, and returns PASS, REVIEW or BLOCK. Reviewers can inspect finding codes and prioritize higher-risk calls.

The deterministic rules approach was selected for explainability, low runtime overhead and repeatable tests. Its trade-off is limited paraphrase and multilingual coverage compared with semantic models.

3. User Interface Design
The MVP exposes a command-line interface and a JSON report. A dashboard is a future extension; no graphical interface is claimed.

4. System Architecture & Technical Approach
The pipeline is JSONL ingestion → validation → stateless rule engine → risk aggregation → JSON report. Python regular expressions identify a deliberately small set of illustrative indicators. Each record is processed independently. The CLI reports elapsed time and throughput from the actual run.

5. Invariants, Concurrency & Edge Conditions
The tests verify that each valid call receives one result, scores remain between 0 and 100, statuses belong to the allowed set, identical inputs produce identical findings, and explicit consent suppresses the demo missing-consent flag. Independent calls have no shared mutable state and can be partitioned across workers.

Tested edge conditions include safe transcripts, dangerous instruction phrases, email exposure, missing consent and score capping. Invalid JSON lines fail with a line-numbered error rather than silently disappearing.

6. Empirical Benchmarks & Performance Metrics







Performance Benchmark

Test Dataset: 100,000 synthetic voice-call transcripts

Environment:
- Operating System: Windows
- Python Version: 3.10.11
- Processing Method: Sequential rule-based auditing

Synthetic Stress Test:
- Dataset size: 100,000 generated JSONL records.
- Execution time: 5.203129 seconds.
- Throughput: Approximately 19,219 records per second.
- Processing approach: Sequential rule-based auditing.
- Environment: Local Windows development environment.

Dashboard Evaluation Results:
- Evaluation records: 13.
- True Positives (TP): 8
- True Negatives (TN): 4
- False Positives (FP): 1
- False Negatives (FN): 0

| Metric | Result |
|---|---:|
| Accuracy | 92.31% |
| Precision | 88.89% |
| Recall | 100.00% |
| F1 Score | 94.12% |

Semantic AI Configuration:
- Model: MoritzLaurer/deberta-v3-xsmall-zeroshot-v1.1-all-33
- Framework: Hugging Face Transformers.
- Inference: Local CPU execution.
- Experimental detection threshold: 0.48.

The stress-test throughput represents synthetic rule-based processing, not semantic-enabled inference or production voice-call capacity. Dashboard evaluation metrics are based on a small 13-record dataset and should not be interpreted as proof of generalization across industries.

7. Trade-Off Analysis & Scalability Limits
Regex screening is fast and explainable but can miss paraphrases, languages and context. At 10× load, partition JSONL batches across worker processes, use a durable queue, and store results in a database with indexed call IDs. Add backpressure and idempotency keys to avoid duplicate processing. Actual bottlenecks must be established by profiling.

8. AI Assistance Audit Log
AI assistant: ChatGPT, used for initial code scaffolding and documentation. One risk identified during review is that broad numeric patterns can flag unrelated digit sequences as payment-card data. The prototype limits the pattern to 13–19 digits; a production implementation should add contextual checks and a validated checksum. The candidate must independently review the code, run tests and verify all claims.

Scope limitation: This is a transcript-based prototype, not a complete production voice-agent safety platform or legal compliance certification.
