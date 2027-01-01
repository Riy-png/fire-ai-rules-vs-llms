import importlib.util
import json
import os
import time
from pathlib import Path
from project_a.llm_approaches import calculate_tax_llm_query_time, compile_rules_once
from project_a.rules_engine import compare_regimes
from project_a.schema import TaxInput

# Gemini 2.5 Flash indicative paid pricing (for cost/1,000 extrapolation)
PRICE_PER_1M_IN = 0.15
PRICE_PER_1M_OUT = 0.60


def load_compiled_fn(path: Path):
    spec = importlib.util.spec_from_file_location("compiled_mod", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.compute_tax_compiled


def run_benchmark(fy: str = "2024-25", llm_sample_size: int = 10, run_llm: bool = False):
    cases = json.loads(Path("project_a/test_cases.json").read_text())
    exp_key = f"expected_{fy.replace('-', '_')}"

    # 1. Hand-coded rules (all 200 cases + 10x determinism)
    t0 = time.perf_counter()
    hc_exact = 0
    for c in cases:
        inp = TaxInput(**c["input"])
        res = compare_regimes(inp, fy)
        exp = c[exp_key]
        if res.old_regime.total_tax == exp["old_tax"] and res.new_regime.total_tax == exp["new_tax"]:
            hc_exact += 1
    hc_ms = ((time.perf_counter() - t0) * 1000) / len(cases)

    det_inp = TaxInput(**cases[5]["input"])
    det_outs = {compare_regimes(det_inp, fy).new_regime.total_tax for _ in range(10)}
    hc_det = "Yes (1/1)" if len(det_outs) == 1 else f"No ({len(det_outs)} unique)"

    rows = [
        ("Hand-coded rules", f"{hc_exact}/{len(cases)} ({hc_exact/len(cases)*100:.1f}%)", hc_det, f"{hc_ms:.3f} ms", "$0.00", "Full (per-clause trace)"),
    ]

    # 2. LLM-compiled rules (compile once, run 200 cases with 0 LLM calls)
    compiled_path = Path(f"project_a/compiled_rules_{fy.replace('-', '')}.py")
    if run_llm and not compiled_path.exists() and os.getenv("GEMINI_API_KEY"):
        compile_rules_once(fy)

    if compiled_path.exists():
        fn = load_compiled_fn(compiled_path)
        t0 = time.perf_counter()
        comp_exact = 0
        for c in cases:
            out = fn(c["input"])
            exp = c[exp_key]
            if out["old_tax"] == exp["old_tax"] and out["new_tax"] == exp["new_tax"]:
                comp_exact += 1
        comp_ms = ((time.perf_counter() - t0) * 1000) / len(cases)
        comp_det_outs = {fn(cases[5]["input"])["new_tax"] for _ in range(10)}
        comp_det = "Yes (1/1)" if len(comp_det_outs) == 1 else f"No ({len(comp_det_outs)} unique)"
        rows.append((
            "LLM-compiled rules",
            f"{comp_exact}/{len(cases)} ({comp_exact/len(cases)*100:.1f}%)",
            comp_det,
            f"{comp_ms:.3f} ms",
            "$0.00 (1-time compile)",
            "Code-level (needs manual review)",
        ))
    else:
        rows.append(("LLM-compiled rules", "Not compiled yet", "-", "-", "-", "-"))

    # 3. LLM at query time (stratified sample to respect free-tier rate limits)
    if run_llm and os.getenv("GEMINI_API_KEY"):
        sample = cases[:llm_sample_size]
        t0 = time.perf_counter()
        llm_exact, tot_in, tot_out = 0, 0, 0
        for c in sample:
            res, i_tok, o_tok = calculate_tax_llm_query_time(TaxInput(**c["input"]), fy)
            tot_in += i_tok
            tot_out += o_tok
            exp = c[exp_key]
            if res.old_tax == exp["old_tax"] and res.new_tax == exp["new_tax"]:
                llm_exact += 1
        llm_ms = ((time.perf_counter() - t0) * 1000) / len(sample)
        cost_per_1k = ((tot_in / len(sample)) * PRICE_PER_1M_IN + (tot_out / len(sample)) * PRICE_PER_1M_OUT) * 1000 / 1_000_000
        rows.append((
            f"LLM at query time (n={llm_sample_size})",
            f"{llm_exact}/{len(sample)} ({llm_exact/len(sample)*100:.1f}%)",
            "Run --det separately",
            f"{llm_ms:.0f} ms",
            f"${cost_per_1k:.3f}",
            "Partial (cited, unverified math)",
        ))
    else:
        rows.append(("LLM at query time", "Skipped (--llm off)", "-", "-", "-", "Partial"))

    print(f"\n### Project A Benchmark — FY {fy}\n")
    print("| Implementation | Rupee-Exact Accuracy | 10x Deterministic? | Avg Latency | Cost / 1,000 req | Auditability |")
    print("| :--- | :--- | :--- | :--- | :--- | :--- |")
    for r in rows:
        print(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} |")


if __name__ == "__main__":
    import sys
    run_llm = "--llm" in sys.argv
    run_benchmark("2024-25", run_llm=run_llm)
    run_benchmark("2025-26", run_llm=run_llm)