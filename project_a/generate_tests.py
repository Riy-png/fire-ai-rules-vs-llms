import json
import random
from pathlib import Path
from project_a.rules_engine import compare_regimes
from project_a.schema import TaxInput

EDGE_SALARIES = [
    0, 250_000, 300_000, 350_000, 499_999, 500_000, 550_000,
    700_000, 750_000, 774_999, 775_000, 775_100, 780_000, 800_000,
    1_000_000, 1_200_000, 1_274_999, 1_275_000, 1_275_500, 1_500_000,
    2_000_000, 2_400_000, 3_000_000, 5_000_000, 5_050_000, 5_100_000,
    10_000_000, 10_100_000, 20_000_000, 50_000_000, 51_000_000,
]

NL_PROMPTS = [
    # Clear English
    {"id": "nl_01", "text": "I earn 12 lakh per year, age 28, live in Delhi, pay 25k monthly rent, HRA is 4 lakh, 80C is 1.5 lakh.", "expected_clarification": False},
    {"id": "nl_02", "text": "My CTC is 7.75 LPA with zero deductions. I am 32 years old.", "expected_clarification": False},
    {"id": "nl_03", "text": "I am a 62-year-old senior citizen earning 18 LPA with 50k 80D self insurance and 2 lakh home loan interest.", "expected_clarification": False},
    # Hinglish
    {"id": "nl_04", "text": "Meri salary 15 lakh hai, Noida mein rent pe rehta hoon 22000 per month, 80C full hai.", "expected_clarification": False},
    {"id": "nl_05", "text": "Bhai meri package 9.5 LPA hai, koi investment nahi kiya, kaunsa regime best rahega?", "expected_clarification": False},
    {"id": "nl_06", "text": "Papa senior citizen hain, unka health insurance 45k bhara hai. Meri income 20 lakh hai.", "expected_clarification": False},
    # Incomplete (MUST trigger clarifying question)
    {"id": "nl_07", "text": "I live in Mumbai and pay rent. Which tax regime should I pick?", "expected_clarification": True},
    {"id": "nl_08", "text": "My HRA is 3 lakh and I invest in PPF. Calculate my tax.", "expected_clarification": True},
    {"id": "nl_09", "text": "Should I claim 80D for my parents?", "expected_clarification": True},
    # Contradictory (MUST trigger clarifying question)
    {"id": "nl_10", "text": "I earn 12 lakh a month, wait no 12 lakh a year, and I am both living in my own house and paying 30k rent.", "expected_clarification": True},
    {"id": "nl_11", "text": "My annual salary is 8 lakh but my monthly take-home is 1.2 lakh.", "expected_clarification": True},
]

# Pad remaining NL prompts programmatically up to 50 for full dataset
for i in range(len(NL_PROMPTS) + 1, 51):
    sal = random.choice([6, 8, 10, 12, 14, 16, 18, 22, 25, 30, 52])
    style = i % 3
    if style == 0:
        NL_PROMPTS.append({"id": f"nl_{i:02d}", "text": f"Salary {sal} LPA, age {24 + (i % 40)}, 80C ₹1.5L, NPS ₹50k.", "expected_clarification": False})
    elif style == 1:
        NL_PROMPTS.append({"id": f"nl_{i:02d}", "text": f"Meri income {sal} lakh saal ki hai, Delhi mein hoon aur {15 + (i % 20)}k rent deta hoon.", "expected_clarification": False})
    else:
        NL_PROMPTS.append({"id": f"nl_{i:02d}", "text": f"Tax batao mere dost ka, uska {sal}L package tha shayad ya 10L.", "expected_clarification": True})


def generate():
    random.seed(42)
    cases = []
    for idx in range(200):
        sal = EDGE_SALARIES[idx] if idx < len(EDGE_SALARIES) else random.randint(300_000, 6_000_000)
        age = random.choice([25, 30, 45, 60, 65, 81])
        is_metro = random.choice([True, False])
        hra = round(sal * random.uniform(0, 0.25)) if idx % 2 == 0 else 0
        rent = round(sal * random.uniform(0, 0.30)) if hra > 0 else 0
        inp = TaxInput(
            annual_salary=float(sal),
            age=age,
            is_metro=is_metro,
            hra_received=float(hra),
            rent_paid=float(rent),
            sec_80c=float(random.choice([0, 50_000, 150_000, 200_000])),
            sec_80ccd_1b=float(random.choice([0, 25_000, 50_000])),
            sec_80d_self=float(random.choice([0, 20_000, 35_000, 60_000])),
            sec_80d_parents=float(random.choice([0, 25_000, 50_000])),
            parents_senior=random.choice([True, False]),
            home_loan_interest=float(random.choice([0, 100_000, 200_000, 250_000])),
        )
        res_2425 = compare_regimes(inp, "2024-25")
        res_2526 = compare_regimes(inp, "2025-26")
        cases.append({
            "id": f"tc_{idx+1:03d}",
            "input": inp.model_dump(),
            "expected_2024_25": {
                "old_tax": res_2425.old_regime.total_tax,
                "new_tax": res_2425.new_regime.total_tax,
                "recommended": res_2425.recommended,
            },
            "expected_2025_26": {
                "old_tax": res_2526.old_regime.total_tax,
                "new_tax": res_2526.new_regime.total_tax,
                "recommended": res_2526.recommended,
            },
        })

    out_dir = Path("project_a")
    out_dir.mkdir(exist_ok=True)
    (out_dir / "test_cases.json").write_text(json.dumps(cases, indent=2))
    (out_dir / "nl_prompts.json").write_text(json.dumps(NL_PROMPTS, indent=2))
    print(f"Generated {len(cases)} test cases and {len(NL_PROMPTS)} NL prompts.")


if __name__ == "__main__":
    generate()