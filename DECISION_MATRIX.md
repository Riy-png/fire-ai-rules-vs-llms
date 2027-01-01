# Unified Decision Matrix: Rules vs. Stats vs. LLM vs. Hybrid

| System | Component / Problem | Chosen Family | Key Evidence from Benchmarks |
| :--- | :--- | :--- | :--- |
| **Project A (Tax)** | Plain-language / Hinglish input parsing | **LLM** (`gemini-2.5-flash`) | Handles unstructured phrasing and asks clarifying questions on ambiguous inputs. |
| **Project A (Tax)** | Input validation & bounds | **Rule** (Pydantic) | Deterministic schema enforcement at near-zero latency before calculation. |
| **Project A (Tax)** | Tax slab, rebate, surcharge & cess math | **Rule** (versioned Python) | **200/200 (100.0%)** rupee-exact, <0.2 ms, $0.00/1k req vs. LLM-compiled dropping to **57.0%** and query-time LLM at **70.0%**. |
| **Project A (Tax)** | Natural-language explanation | **Hybrid** (Rule trace → LLM phrasing) | Every rupee is locked to the deterministic `ClauseStep` trace; LLM only improves readability. |
| **Project B (DQ)** | Schema, dtype, dates, coords, dupes, temporal, ZIP (`a`–`i`) | **Rules** | **9/9 detected** at **0% FAR**, **65k–37M rows/s**, and **$0/1M rows**. |
| **Project B (DQ)** | Per-agency null spikes & distribution drift (`d`, `e`, `g`, `h`) | **Stats** | Vectorized monitoring catches anomalies at **0% FAR** and **$0/1M rows**. |
| **Project B (DQ)** | Semantic free-text contradictions (`j`, `k`) | **LLM** (sampled) | Rules/Stats miss semantic mismatches (`NO / 0%`); LLM adds semantic coverage (~$0.19–$0.20/8k rows). |
| **Project B (DQ)** | PII detection in free text (`l`) | **Hybrid** (Regex → LLM verify) | Regex catches PII (`YES`) with false positives (`FP`); LLM reviews only flagged candidates. |
