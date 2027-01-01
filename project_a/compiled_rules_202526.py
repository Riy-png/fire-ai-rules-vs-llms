def compute_tax_compiled(data: dict) -> dict:
    salary = float(data.get("annual_salary", 0.0))
    age = int(data.get("age", 30))
    is_metro = bool(data.get("is_metro", False))
    basic = data.get("basic_salary")
    basic = float(basic) if basic is not None else 0.5 * salary
    hra_rec = float(data.get("hra_received", 0.0))
    rent_paid = float(data.get("rent_paid", 0.0))
    sec_80c = min(float(data.get("sec_80c", 0.0)), 150000.0)
    sec_80ccd_1b = min(float(data.get("sec_80ccd_1b", 0.0)), 50000.0)
    sec_80d_self = float(data.get("sec_80d_self", 0.0))
    sec_80d_parents = float(data.get("sec_80d_parents", 0.0))
    parents_senior = bool(data.get("parents_senior", False))
    home_loan_interest = min(float(data.get("home_loan_interest", 0.0)), 200000.0)

    # Old Regime Deductions
    std_ded_old = 50000.0
    
    # HRA Exemption Calculation
    # 1. Actual HRA received
    # 2. Rent paid minus 10% of basic
    # 3. 50% of basic if metro, else 40%
    hra_exemption = 0.0
    if rent_paid > 0 and hra_rec > 0:
        excess_rent = rent_paid - (0.10 * basic)
        metro_limit = 0.50 * basic if is_metro else 0.40 * basic
        hra_exemption = max(0.0, min(hra_rec, excess_rent, metro_limit))

    # 80D limits
    limit_self = 50000.0 if age >= 60 else 25000.0
    limit_parents = 50000.0 if parents_senior else 25000.0
    ded_80d = min(sec_80d_self, limit_self) + min(sec_80d_parents, limit_parents)

    total_deductions_old = std_ded_old + min(hra_rec, hra_exemption) + sec_80c + sec_80ccd_1b + ded_80d + home_loan_interest
    taxable_old = max(0.0, salary - total_deductions_old)

    # Old Regime Slabs & Tax
    def get_old_basic_tax(inc):
        if inc <= 250000:
            return 0.0
        elif inc <= 500000:
            return (inc - 250000) * 0.05
        elif inc <= 1000000:
            return 12500.0 + (inc - 500000) * 0.20
        else:
            return 112500.0 + (inc - 1000000) * 0.30

    basic_old_tax = get_old_basic_tax(taxable_old)
    
    # Old Regime Rebate 87A (Income <= 5L, max 12500)
    limit_87a_old = 500000.0
    rebate_old = 12500.0 if taxable_old <= limit_87a_old else 0.0
    tax_after_rebate_old = max(0.0, basic_old_tax - rebate_old)

    # Old Regime Surcharge & Marginal Relief
    surcharge_old = 0.0
    if taxable_old > 5000000 and taxable_old <= 10000000:
        surcharge_old = tax_after_rebate_old * 0.10
        # Marginal relief check for 50L
        tax_at_50l = get_old_basic_tax(5000000)
        surcharge_at_50l = 0.0
        excess_inc = taxable_old - 5000000
        total_without_mr = tax_after_rebate_old + surcharge_old
        total_at_50l_plus_excess = tax_at_50l + surcharge_at_50l + excess_inc
        if total_without_mr > total_at_50l_plus_excess:
            surcharge_old = max(0.0, total_at_50l_plus_excess - tax_after_rebate_old)
    elif taxable_old > 10000000 and taxable_old <= 20000000:
        surcharge_old = tax_after_rebate_old * 0.15
    elif taxable_old > 20000000 and taxable_old <= 50000000:
        surcharge_old = tax_after_rebate_old * 0.25
    elif taxable_old > 50000000:
        surcharge_old = tax_after_rebate_old * 0.37

    total_tax_before_cess_old = tax_after_rebate_old + surcharge_old
    final_old_tax = total_tax_before_cess_old * 1.04

    # NEW REGIME (Sec 115BAC) FY 2025-26
    std_ded_new = min(75000.0, salary)
    taxable_new = max(0.0, salary - std_ded_new)

    def get_new_basic_tax(inc):
        if inc <= 400000:
            return 0.0
        elif inc <= 800000:
            return (inc - 400000) * 0.05
        elif inc <= 1200000:
            return 20000.0 + (inc - 800000) * 0.10
        elif inc <= 1600000:
            return 60000.0 + (inc - 1200000) * 0.15
        elif inc <= 2000000:
            return 120000.0 + (inc - 1600000) * 0.20
        elif inc <= 2400000:
            return 200000.0 + (inc - 2000000) * 0.25
        else:
            return 300000.0 + (inc - 2400000) * 0.30

    basic_new_tax = get_new_basic_tax(taxable_new)

    # Rebate u/s 87A for New Regime (taxable income <= 12,00,000, max rebate 60,000)
    rebate_new = 0.0
    if taxable_new <= 1200000:
        rebate_new = min(basic_new_tax, 60000.0)

    tax_after_rebate_new = max(0.0, basic_new_tax - rebate_new)

    # Marginal Relief for New Regime at 12 Lakhs
    if taxable_new > 1200000 and taxable_new <= 1275000:
        # Tax without marginal relief
        tax_normal = tax_after_rebate_new
        # Excess income over 12 Lakhs
        excess_income = taxable_new - 1200000
        if tax_normal > excess_income:
            tax_after_rebate_new = excess_income

    # Surcharge for New Regime
    surcharge_new = 0.0
    if taxable_new > 5000000 and taxable_new <= 10000000:
        surcharge_new = tax_after_rebate_new * 0.10
        tax_at_50l = get_new_basic_tax(5000000)
        excess_inc = taxable_new - 5000000
        total_without_mr = tax_after_rebate_new + surcharge_new
        if total_without_mr > (tax_at_50l + excess_inc):
            surcharge_new = max(0.0, (tax_at_50l + excess_inc) - tax_after_rebate_new)
    elif taxable_new > 10000000 and taxable_new <= 20000000:
        surcharge_new = tax_after_rebate_new * 0.15
        tax_at_1cr = get_new_basic_tax(10000000) * 1.10 # includes 10% surcharge
        excess_inc = taxable_new - 10000000
        total_without_mr = tax_after_rebate_new + surcharge_new
        # Standard marginal relief formula for 1Cr
        # Tax(1Cr) + Surcharge(10%) + Excess over 1Cr
        base_tax_1cr = get_new_basic_tax(10000000)
        surch_1cr = base_tax_1cr * 0.10
        if total_without_mr > (base_tax_1cr + surch_1cr + excess_inc):
            surcharge_new = max(0.0, (base_tax_1cr + surch_1cr + excess_inc) - tax_after_rebate_new)
    elif taxable_new > 20000000:
        surcharge_new = tax_after_rebate_new * 0.25
        base_tax_2cr = get_new_basic_tax(20000000)
        surch_2cr = base_tax_2cr * 0.15
        excess_inc = taxable_new - 20000000
        total_without_mr = tax_after_rebate_new + surcharge_new
        if total_without_mr > (base_tax_2cr + surch_2cr + excess_inc):
            surcharge_new = max(0.0, (base_tax_2cr + surch_2cr + excess_inc) - tax_after_rebate_new)

    total_tax_before_cess_new = tax_after_rebate_new + surcharge_new
    final_new_tax = total_tax_before_cess_new * 1.04

    old_tax_rounded = round(final_old_tax)
    new_tax_rounded = round(final_new_tax)

    if old_tax_rounded < new_tax_rounded:
        recommended = "old"
    elif new_tax_rounded < old_tax_rounded:
        recommended = "new"
    else:
        recommended = "tie"

    return {
        "old_tax": int(old_tax_rounded),
        "new_tax": int(new_tax_rounded),
        "recommended": recommended
    }