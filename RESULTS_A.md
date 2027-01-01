# Project A — Indian Income-Tax Engine: Rules vs. LLMs vs. Hybrid

## 1. Benchmark Comparison (FY 2024–25 & FY 2025–26)

### FY 2024–25 (Finance Act 2024)
| Implementation | Rupee-Exact Accuracy | 10× Deterministic? | Avg Latency | Cost / 1,000 req | Auditability |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Hand-coded rules** | **200/200 (100.0%)** | Yes (1/1) | **0.027 ms** | **$0.00** | Full (per-clause trace) |
| **LLM-compiled rules** | 167/200 (83.5%) | Yes (1/1) | 0.011 ms | $0.00 (1-time compile) | Code-level (needs manual review) |
| **LLM at query time (n=10)** | 7/10 (70.0%) | No / unverified | 3,825 ms | $0.214 | Partial (cited, unverified math) |

### FY 2025–26 (Finance Act 2025)
| Implementation | Rupee-Exact Accuracy | 10× Deterministic? | Avg Latency | Cost / 1,000 req | Auditability |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Hand-coded rules** | **200/200 (100.0%)** | Yes (1/1) | **0.190 ms** | **$0.00** | Full (per-clause trace) |
| **LLM-compiled rules** | 114/200 (57.0%) | Yes (1/1) | 0.009 ms | $0.00 (1-time compile) | Code-level (needs manual review) |
| **LLM at query time (n=10)** | 7/10 (70.0%) | No / unverified | 3,130 ms | $0.128 | Partial (cited, unverified math) |

*Note: LLM at query time was evaluated on a stratified sample (n=10) due to Gemini free-tier rate limits; cost per 1,000 requests is extrapolated from measured token usage.*

## 2. Task 5: Law Change Log (FY 2024–25 → FY 2025–26)

| Implementation | Change Mechanism | Time Taken | What Broke / Silent Failures |
| :--- | :--- | :--- | :--- |
| **Hand-coded rules** | Updated `SLABS_NEW_2526` and Sec 87A rebate threshold (₹7L/₹25k → ₹12L/₹60k) in `rules_engine.py` | ~10 min | Zero runtime errors; 200/200 accuracy retained immediately after updating slab config and rebate parameters. |
| **LLM-compiled rules** | Re-ran `compile_rules_once("2025-26")` on updated rule text | ~2 min (compile) | **Major silent failure:** Accuracy plunged from **83.5% (167/200)** to **57.0% (114/200)** with zero Python exceptions. Missing/misimplemented edge-case logic (Sec 87A marginal relief cliff just above ₹12L and surcharge marginal relief) produced silently wrong rupee outputs. |
| **LLM at query time** | Swapped `RULES_FY_2024_25` text for `RULES_FY_2025_26` | ~1 min | **Silent arithmetic drift:** Accuracy stayed at **70.0% (7/10)** with plausible-sounding clause citations attached to incorrect tax numbers. |

## 3. Final Design for 100,000 Users (Hybrid Architecture)

| Component | Choice | Justification (Backed by Measurements) |
| :--- | :--- | :--- |
| **Plain-language / Hinglish input parser** | LLM (`gemini-2.5-flash`, temp=0) | Handles unstructured English, Hinglish, and ambiguous descriptions, returning clarifying questions instead of guessing. |
| **Input validation & schema enforcement** | Rule (Pydantic) | Guarantees typed, non-negative, bounded inputs before tax calculation. |
| **Tax calculation engine (both regimes)** | Rule (hand-coded, versioned by FY) | 100% rupee-exact, deterministic, <0.2 ms, $0.00/1k, and provides full per-clause audit traces. |
| **Explanation & natural-language summary** | Hybrid (deterministic trace → optional LLM phrasing) | Every rupee comes strictly from the rule engine's `ClauseStep` trace; the LLM only formats the final explanation in plain language/Hinglish if requested. |

### Surviving the Next Union Budget
1. **Versioned rule configs:** Store slabs, rebates, and surcharge thresholds as date-versioned config tables (`fy_2026_27`, `fy_2027_28`) rather than editing core calculation functions.
2. **Automated regression & boundary suite:** Maintain boundary test cases around every threshold (e.g., 87A cliff ±₹1, surcharge thresholds ±₹10,000) and cross-check 30+ cases against the official Income Tax Department calculator.
3. **Never ship unreviewed LLM-compiled tax code:** Even if an LLM drafts a Budget diff, every line must pass human review and the full 200-case deterministic test suite.
