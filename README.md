# Fire AI Take-Home: Rules vs. LLMs

> A measurement-backed comparison of deterministic rules, statistical checks, and LLMs across two systems: **Project A (Indian Income-Tax Engine)** and **Project B (NYC 311 Data-Quality Pipeline)**.

---

## Executive Summary

| Project | Recommended Winner | Measured Accuracy / Detection | Latency / Throughput | Estimated Cost |
| :--- | :--- | :--- | :--- | :--- |
| **Project A: Income Tax** | **Hand-coded rules** (LLM only for NL/Hinglish parsing) | **200/200 (100.0%)** rupee-exact | **< 0.2 ms / req** | **$0.00 / 1k req** |
| **Project B: Data Quality** | **Rules + Stats** (LLM only for semantic free text) | **9 / 12** types at **0% FAR** | **69k – 37M rows/s** | **$0.00 / 1M rows** |

---

## Quick Start (Reproduce Everything with One Command)

```bash
pip install -r requirements.txt
python run_all.py
```

*Note: To run live Gemini benchmarks, set `GEMINI_API_KEY` in your environment and pass `--llm` to `project_a.benchmark_a` or `project_b.benchmark_b`.*

---

## Repository Structure

| Path | Description |
| :--- | :--- |
| `project_a/` | Tax engine (hand-coded, LLM at query time, LLM-compiled), NL parser, 200-case test suite, 50 NL prompts, and benchmark |
| `project_b/` | NYC 311 (2023) profiler, 12-type corruption injector, 3 detector families (rules, stats, LLM), and benchmark |
| `RESULTS_A.md` | Project A full comparison tables, Task 5 FY 2025–26 change log, and 100k-user architecture |
| `RESULTS_B.md` | Project B raw data profile, 12-type benchmark table, and 50M-row/day scale design |
| `DECISION_MATRIX.md` | Component-by-component rule vs. statistical vs. LLM vs. hybrid decisions tied to measurements |
| `AI_USAGE.md` | AI tools used and concrete examples where AI output was wrong and caught |
| `run_all.py` | Single-command runner for offline Project A and Project B benchmarks |

---

## Project A — Indian Income-Tax Engine (FY 2024–25 & FY 2025–26)

| Implementation | FY 2024–25 Accuracy | FY 2025–26 Accuracy | 10× Deterministic? | Avg Latency | Cost / 1k req | Auditability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Hand-coded rules** | **200/200 (100.0%)** | **200/200 (100.0%)** | Yes (1/1) | **0.027 – 0.190 ms** | **$0.00** | Full (per-clause trace) |
| **LLM-compiled rules** | 167/200 (83.5%) | **114/200 (57.0%)** | Yes (1/1) | 0.009 – 0.011 ms | $0.00 (1-time compile) | Code-level (needs review) |
| **LLM at query time (`n=10`)** | 7/10 (70.0%) | 7/10 (70.0%) | No / unverified | 3,130 – 3,825 ms | $0.128 – $0.214 | Partial (unverified math) |

- **Task 5 Law Change (FY 2024–25 → FY 2025–26):** Hand-coded rules updated cleanly in ~10 min (`200/200` retained). LLM-compiled rules silently dropped from **83.5% → 57.0%** with zero runtime exceptions due to missed Sec 87A marginal relief cliff and surcharge edge cases.
- **100k-User Hybrid Architecture:** Use `gemini-2.5-flash` strictly for plain-language/Hinglish parsing and optional phrasing; Pydantic for schema validation; and versioned deterministic Python rules for all tax math.

---

## Project B — NYC 311 (2023) Data-Quality Pipeline

Profiled on a 10,000-row sample of NYC 311 (2023), tested against **12 injected corruption types (`a`–`l`)** across 3 detector families (**Rules**, **Stats**, **LLM**):

| Family | Corruption Types Covered | Detection / FAR | Throughput | Cost |
| :--- | :--- | :--- | :--- | :--- |
| **Rules** | `a`–`i` (schema, types, dates, lat/lon swap, exact/near dupes, null spike, closed-before-created, zip-borough) | **9 / 9 YES (0% FAR)** | 69k – 37M rows/s | **$0 / 1M rows** |
| **Stats** | `d`, `e`, `g`, `h` (distribution/temporal anomalies) | **4 / 12 YES (0% FAR)** | Fast vectorized | **$0 / 1M rows** |
| **LLM** | `j`, `k`, `l` (complaint-descriptor mismatch, resolution contradiction, PII in free text) | Semantic review | Sampled | **~$0.19–$0.20 / 8k rows** |

- **Takeaway:** Filter all structural, schema, temporal, and geographic checks with zero-cost deterministic rules and stats first; reserve LLMs strictly for semantic free-text contradictions (`j`, `k`) and verifying regex-flagged PII (`l`).

---

## Documentation Links

- [`RESULTS_A.md`](RESULTS_A.md) — Project A benchmarks, Task 5 change log & 100k-user architecture
- [`RESULTS_B.md`](RESULTS_B.md) — Project B data profile, 12-type table & 50M-row/day scale design
- [`DECISION_MATRIX.md`](DECISION_MATRIX.md) — Unified rule vs. stats vs. LLM vs. hybrid matrix
- [`AI_USAGE.md`](AI_USAGE.md) — AI usage transparency & caught failure examples
