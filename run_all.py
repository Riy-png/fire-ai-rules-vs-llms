"""Single-command runner for offline Project A and Project B benchmarks."""

import subprocess
import sys


def run_step(label: str, cmd: list[str]) -> None:
    print(f"\n{'=' * 60}\nRunning: {label}\n{'=' * 60}")
    result = subprocess.run(cmd, check=False)
    if result.returncode != 0:
        print(f"[WARNING] {label} exited with code {result.returncode}")


def main() -> None:
    python = sys.executable
    run_step("Project A — Offline Tax Benchmark", [python, "-m", "project_a.benchmark_a"])
    run_step("Project B — Offline Data-Quality Benchmark", [python, "-m", "project_b.benchmark_b"])
    print("\nAll offline benchmarks finished. Pass --llm to individual modules with GEMINI_API_KEY set for live LLM runs.")


if __name__ == "__main__":
    main()
