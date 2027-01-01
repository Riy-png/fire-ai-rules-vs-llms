from typing import Dict, List, Literal, Tuple
from project_a.schema import ClauseStep, RegimeResult, TaxComparison, TaxInput

# Slab definitions: (upper_limit, rate)
SLABS_OLD_UNDER_60 = [(250_000, 0.0), (500_000, 0.05), (1_000_000, 0.20), (float("inf"), 0.30)]
SLABS_OLD_60_TO_79 = [(300_000, 0.0), (500_000, 0.05), (1_000_000, 0.20), (float("inf"), 0.30)]
SLABS_OLD_80_PLUS = [(500_000, 0.0), (1_000_000, 0.20), (float("inf"), 0.30)]

SLABS_NEW_2425 = [
    (300_000, 0.0),
    (700_000, 0.05),
    (1_000_000, 0.10),
    (1_200_000, 0.15),
    (1_500_000, 0.20),
    (float("inf"), 0.30),
]

SLABS_NEW_2526 = [
    (400_000, 0.0),
    (800_000, 0.05),
    (1_200_000, 0.10),
    (1_600_000, 0.15),
    (2_000_000, 0.20),
    (2_400_000, 0.25),
    (float("inf"), 0.30),
]


def _calc_slab_tax(income: float, slabs: List[Tuple[float, float]]) -> float:
    tax = 0.0
    prev = 0.0
    for limit, rate in slabs:
        if income <= prev:
            break
        taxable_in_band = min(income, limit) - prev
        tax += taxable_in_band * rate
        prev = limit
    return tax


def _calc_surcharge_with_marginal_relief(
    taxable_income: float, base_tax: float, slabs: List[Tuple[float, float]], regime: str
) -> Tuple[float, float]:
    """Returns (surcharge_after_relief, marginal_relief_amount)."""
    thresholds = [
        (5_000_000, 0.10),
        (10_000_000, 0.15),
        (20_000_000, 0.25),
    ]
    if regime == "old":
        thresholds.append((50_000_000, 0.37))

    rate = 0.0
    threshold_hit = 0.0
    prev_rate = 0.0
    for t, r in thresholds:
        if taxable_income > t:
            prev_rate = rate
            rate = r
            threshold_hit = t

    if rate == 0.0:
        return 0.0, 0.0

    raw_surcharge = base_tax * rate
    tax_at_threshold = _calc_slab_tax(threshold_hit, slabs)
    total_at_threshold = tax_at_threshold * (1.0 + prev_rate)
    excess_income = taxable_income - threshold_hit
    max_allowed_total = total_at_threshold + excess_income

    current_total = base_tax + raw_surcharge
    if current_total > max_allowed_total:
        relief = current_total - max_allowed_total
        return max(0.0, raw_surcharge - relief), relief
    return raw_surcharge, 0.0


def compute_hra_exemption(inp: TaxInput) -> float:
    if inp.hra_received <= 0 or inp.rent_paid <= 0:
        return 0.0
    basic = inp.basic_salary if inp.basic_salary is not None else inp.annual_salary * 0.5
    pct = 0.50 if inp.is_metro else 0.40
    return max(0.0, min(inp.hra_received, inp.rent_paid - 0.10 * basic, pct * basic))


def calculate_tax(
    inp: TaxInput,
    regime: Literal["old", "new"],
    fy: Literal["2024-25", "2025-26"] = "2024-25",
) -> RegimeResult:
    trace: List[ClauseStep] = []
    gross = inp.annual_salary
    deductions = 0.0

    if regime == "old":
        std_ded = min(50_000.0, gross)
        deductions += std_ded
        trace.append(ClauseStep(clause="Sec 16(ia)", description="Standard deduction (Old)", amount=-std_ded))

        hra = compute_hra_exemption(inp)
        if hra > 0:
            deductions += hra
            trace.append(ClauseStep(clause="Sec 10(13A)", description="HRA exemption", amount=-hra))

        d80c = min(150_000.0, inp.sec_80c)
        if d80c > 0:
            deductions += d80c
            trace.append(ClauseStep(clause="Sec 80C", description="80C investments (cap ₹1.5L)", amount=-d80c))

        d80ccd = min(50_000.0, inp.sec_80ccd_1b)
        if d80ccd > 0:
            deductions += d80ccd
            trace.append(ClauseStep(clause="Sec 80CCD(1B)", description="NPS contribution (cap ₹50k)", amount=-d80ccd))

        self_cap = 50_000.0 if inp.age >= 60 else 25_000.0
        par_cap = 50_000.0 if inp.parents_senior else 25_000.0
        d80d = min(self_cap, inp.sec_80d_self) + min(par_cap, inp.sec_80d_parents)
        if d80d > 0:
            deductions += d80d
            trace.append(ClauseStep(clause="Sec 80D", description="Health insurance deduction", amount=-d80d))

        hl = min(200_000.0, inp.home_loan_interest)
        if hl > 0:
            deductions += hl
            trace.append(ClauseStep(clause="Sec 24(b)", description="Self-occupied home loan interest", amount=-hl))

        slabs = (
            SLABS_OLD_80_PLUS if inp.age >= 80
            else (SLABS_OLD_60_TO_79 if inp.age >= 60 else SLABS_OLD_UNDER_60)
        )
    else:
        std_ded = min(75_000.0, gross)
        deductions += std_ded
        trace.append(ClauseStep(clause="Sec 16(ia) [115BAC]", description="Standard deduction (New)", amount=-std_ded))
        slabs = SLABS_NEW_2425 if fy == "2024-25" else SLABS_NEW_2526

    taxable = max(0.0, gross - deductions)
    slab_tax = _calc_slab_tax(taxable, slabs)
    trace.append(ClauseStep(clause="Sec 115BAC / First Schedule" if regime == "new" else "First Schedule", description="Slab tax before rebate", amount=slab_tax))

    # Section 87A Rebate (+ marginal relief under New Regime)
    rebate = 0.0
    if regime == "old":
        if taxable <= 500_000:
            rebate = min(slab_tax, 12_500.0)
    else:
        rebate_limit = 700_000.0 if fy == "2024-25" else 1_200_000.0
        max_rebate = 25_000.0 if fy == "2024-25" else 60_000.0
        if taxable <= rebate_limit:
            rebate = min(slab_tax, max_rebate)
        else:
            # Marginal relief on 87A cliff
            excess = taxable - rebate_limit
            if slab_tax > excess:
                rebate = slab_tax - excess

    if rebate > 0:
        trace.append(ClauseStep(clause="Sec 87A", description="Tax rebate / marginal relief", amount=-rebate))

    tax_after_rebate = max(0.0, slab_tax - rebate)

    surcharge, marginal_relief = _calc_surcharge_with_marginal_relief(taxable, tax_after_rebate, slabs, regime)
    if surcharge > 0 or marginal_relief > 0:
        trace.append(ClauseStep(clause="Surcharge + Marginal Relief", description=f"Relief applied: ₹{marginal_relief:,.0f}", amount=surcharge))

    cess = (tax_after_rebate + surcharge) * 0.04
    trace.append(ClauseStep(clause="Health & Education Cess", description="4% cess", amount=cess))

    total_tax = round(tax_after_rebate + surcharge + cess)

    return RegimeResult(
        regime=regime,
        fy=fy,
        gross_salary=gross,
        total_deductions=deductions,
        taxable_income=taxable,
        slab_tax=round(slab_tax, 2),
        rebate_87a=round(rebate, 2),
        surcharge=round(surcharge, 2),
        marginal_relief=round(marginal_relief, 2),
        cess=round(cess, 2),
        total_tax=total_tax,
        trace=trace,
    )


def compare_regimes(inp: TaxInput, fy: Literal["2024-25", "2025-26"] = "2024-25") -> TaxComparison:
    old_res = calculate_tax(inp, "old", fy)
    new_res = calculate_tax(inp, "new", fy)
    if old_res.total_tax < new_res.total_tax:
        rec, savings = "old", new_res.total_tax - old_res.total_tax
    elif new_res.total_tax < old_res.total_tax:
        rec, savings = "new", old_res.total_tax - new_res.total_tax
    else:
        rec, savings = "tie", 0
    return TaxComparison(old_regime=old_res, new_regime=new_res, recommended=rec, savings=savings)