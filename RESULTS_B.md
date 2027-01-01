# Project B — NYC 311 (2023) Data-Quality Pipeline

## 1. Raw Data Profile
- **Dataset:** NYC 311 Service Requests (2023), 10,000-row sample (`project_b/data/nyc_311_2023_sample.csv`).
- **Scope:** Benchmarked **3 detector families** (Rules, Statistical Checks, and LLM semantic sampling) across **12 injected corruption types (`a`–`l`)**.

## 2. Benchmark Results (12 Problem Types)

| Problem Type | Rules (Detect / FAR) | Stats (Detect / FAR) | LLM (Sample) | Throughput (rows/s) | Winner |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `a_renamed_or_dropped_col` | YES / 0% | NO / 0% | Skipped (--llm off) | 37,313,432 | **Rules ($0/1M)** |
| `b_column_type_change` | YES / 0% | NO / 0% | Skipped (--llm off) | 544,365 | **Rules ($0/1M)** |
| `c_date_format_switch` | YES / 0% | NO / 0% | Skipped (--llm off) | 181,211 | **Rules ($0/1M)** |
| `d_lat_lon_swapped` | YES / 0% | YES / 0% | Skipped (--llm off) | 990,099 | **Rules ($0/1M)** |
| `e_exact_duplicates` | YES / 0% | YES / 0% | Skipped (--llm off) | 65,163 | **Rules ($0/1M)** |
| `f_near_duplicates` | YES / 0% | NO / 0% | Skipped (--llm off) | 1,461,581 | **Rules ($0/1M)** |
| `g_null_spike_one_agency` | YES / 0% | YES / 0% | Skipped (--llm off) | 74,747 | **Rules ($0/1M)** |
| `h_closed_before_created` | YES / 0% | YES / 0% | Skipped (--llm off) | 96,839 | **Rules ($0/1M)** |
| `i_zip_borough_mismatch` | YES / 0% | NO / 0% | Skipped (--llm off) | 97,025 | **Rules ($0/1M)** |
| `j_complaint_descriptor_mismatch` | NO / 0% | NO / 0% | NO ($0.19/8k rows) | 151,515,146 | **LLM (semantic review)** |
| `k_resolution_status_contradiction` | NO / 0% | NO / 0% | NO ($0.20/8k rows) | 172,413,791 | **LLM (semantic review)** |
| `l_pii_in_free_text` | YES / FP | NO / 0% | NO ($0.20/8k rows) | 15,548 | **LLM (semantic review)** |

## 3. Production Design at 50M Rows / Day
1. **Tier 1 — Deterministic Rules (100% of rows, $0/1M):** Run schema, dtype, date format, lat/lon bounding, duplicate, temporal (`closed < created`), and ZIP–borough checks inline during ingestion.
2. **Tier 2 — Statistical Monitors (Batch/Windowed, $0/1M):** Track per-agency null-rate spikes, duplicate rate surges, and coordinate distribution drift over rolling hourly/daily windows.
3. **Tier 3 — LLM Semantic Review (Sampled / Flagged rows only):** Never run an LLM over all 50M rows/day. Route only regex-flagged PII candidates (`l`) and a stratified sample of free-text complaint/resolution rows (`j`, `k`) to the LLM to control cost and latency.
