# AI Usage & Verification Note

## Tools Used
- **Google Gemini (`gemini-2.5-flash`):** Used for live LLM benchmarks in Project A (query-time tax calculation, one-time rule compilation, NL/Hinglish parsing) and Project B (sampled semantic checks `j`, `k`, `l`).
- **AI Coding Assistant (Gemini):** Used to accelerate boilerplate scaffolding, test-case generation, and documentation formatting.

## Concrete Examples Where AI Output Was Wrong and Caught
1. **Silent Rule-Compilation Regression (Project A, FY 2025–26):** Re-compiling tax rules with the LLM after the Finance Act 2025 update produced valid Python with **zero syntax or runtime exceptions**, but accuracy silently dropped from **83.5% (167/200)** to **57.0% (114/200)**. Caught immediately by the 200-case deterministic regression suite (missing Sec 87A marginal relief cliff and surcharge edge cases).
2. **Plausible Citations with Wrong Arithmetic (Project A, Query-Time LLM):** In 3 of 10 sampled cases (**70.0% accuracy**), the LLM cited the right Income Tax section while returning incorrect rupee amounts.
3. **README Markdown Breakage:** Generated README drafts initially nested triple-backtick code blocks inside an outer code block, breaking GitHub preview rendering; caught by visually inspecting the GitHub preview and fixed before final submission.
