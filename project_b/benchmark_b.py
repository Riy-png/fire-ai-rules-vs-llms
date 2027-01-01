import sys
import time
import pandas as pd
from project_b.detectors import run_llm_detector, run_rule_detector, run_stats_detector
from project_b.injector import PROBLEM_TYPES, inject_corruption
from project_b.profile_raw import COLS_OF_INTEREST, download_sample

# Indicative Gemini 2.5 Flash paid pricing for cost/1M rows extrapolation
PRICE_IN = 0.15 / 1_000_000
PRICE_OUT = 0.60 / 1_000_000


def main():
    use_llm = "--llm" in sys.argv
    path = download_sample()
    raw = pd.read_csv(path, low_memory=False)
    keep = [c for c in COLS_OF_INTEREST if c in raw.columns]
    # Small clean batch of 500 rows for fast laptop benchmarking
    clean_batch = raw[keep].dropna(subset=["created_date", "latitude", "longitude", "agency", "borough"]).head(500).copy()

    print("\n### Project B Benchmark — 3 Detector Families across 12 Problem Types\n")
    print("| Problem Type | Rules (Detect / FAR) | Stats (Detect / FAR) | LLM (Sample) | Throughput (rows/s) | Winner |")
    print("| :--- | :--- | :--- | :--- | :--- | :--- |")

    for p in PROBLEM_TYPES:
        corrupted, _ = inject_corruption(clean_batch, p, rate=0.05)

        t0 = time.perf_counter()
        r_det = run_rule_detector(corrupted, p)
        r_far = run_rule_detector(clean_batch, p)
        dt = max(time.perf_counter() - t0, 1e-6)
        tps = int(len(corrupted) / dt)

        s_det = run_stats_detector(corrupted, p)
        s_far = run_stats_detector(clean_batch, p)

        if use_llm and p in ("j_complaint_descriptor_mismatch", "k_resolution_status_contradiction", "l_pii_in_free_text"):
            l_det, i_tok, o_tok = run_llm_detector(corrupted.tail(8), p, sample_rows=8)
            llm_str = f"{'YES' if l_det else 'NO'} (${(i_tok*PRICE_IN + o_tok*PRICE_OUT)*1000:.2f}/8k rows)"
        else:
            llm_str = "Skipped (--llm off)"

        if r_det and not r_far:
            winner = "Rules ($0/1M)"
        elif s_det and not s_far:
            winner = "Stats ($0/1M)"
        else:
            winner = "LLM (semantic review)"

        print(f"| `{p}` | {'YES' if r_det else 'NO'} / {'FP' if r_far else '0%'} | {'YES' if s_det else 'NO'} / {'FP' if s_far else '0%'} | {llm_str} | {tps:,} | **{winner}** |")


if __name__ == "__main__":
    main()