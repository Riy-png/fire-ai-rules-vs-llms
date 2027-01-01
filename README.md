# Fire AI Take-Home: Rules vs. LLMs

A measurement-backed comparison of deterministic rules, statistical checks, and LLMs across two systems:
- **Project A:** Indian Income-Tax Engine (FY 2024–25 & FY 2025–26)
- **Project B:** NYC 311 (2023) Data-Quality Pipeline (12 corruption types)

## Quick Start (Reproduce Everything with One Command)
```bash
pip install -r requirements.txt
python run_all.py
Note: To run live Gemini benchmarks, set GEMINI_API_KEY in your environment and pass --llm to project_a.benchmark_a or project_b.benchmark_b.Repository StructurePathDescriptionproject_a/Tax engine (hand-coded, LLM at query time, LLM-compiled), NL parser, 200-case test suite, 50 NL prompts, and benchmarkproject_b/NYC 311 (2023) profiler, 12-type corruption injector, 3 detector families (rules, stats, LLM), and benchmarkRESULTS_A.mdProject A comparison tables, Task 5 FY 2025–26 change log, and 100k-user architectureRESULTS_B.mdProject B raw data profile, 12-type benchmark table, and 50M-row/day scale designDECISION_MATRIX.mdComponent-by-component rule vs. statistical vs. LLM vs. hybrid decisions tied to measurementsAI_USAGE.mdTools used and concrete examples where AI output was wrong and caughtrun_all.pySingle-command runner for offline Project A and Project B benchmarksKey TakeawaysProject A (Income Tax): Hand-coded rules achieved 200/200 (100.0%) rupee-exact accuracy at <0.2 ms and $0.00/1k requests. LLM-compiled rules silently dropped from 83.5% (FY 2024–25) to 57.0% (FY 2025–26) with zero runtime errors; LLM at query time stayed at 70.0% and ~3.5s latency. Use LLMs only for plain-language/Hinglish parsing and optional phrasing.Project B (Data Quality): Declarative rules and statistical checks caught 9 of 12 corruption types at 0% false-alarm rate and $0/1M rows (tens of thousands to millions of rows/sec). Reserve LLMs strictly for semantic free-text checks (j, k) and verifying regex-flagged PII (l).
<ElicitationsGroup message="Once you paste and commit it on GitHub:">
  <Elicitation label="README updated" query="I updated and committed the README on GitHub. What should I double-check before submitting?"/>
  <Elicitation label="Prep for defence interview" query="Can you help me prepare for the 60-minute Fire AI defence interview?"/>
</ElicitationsGroup>
