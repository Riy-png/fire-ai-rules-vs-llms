def compute_tax_compiled(data: dict) -> dict:
    gross_salary = data.get("annual_salary", 0)
    age = data.get("age", 0)
    is_metro = data.get("is_metro", False)
    basic_salary = data.get("basic_salary")
    if basic_salary is None:
        basic_salary = 0.5 * gross_salary
    
    hra_received = data.get("hra_received", 0) or 0
    rent_paid = data.get("rent_paid", 0) or 0
    sec_80c = min(data.get("sec_80c", 0) or 0, 150000)
    sec_80ccd_1b = min(data.get("sec_80ccd_1b", 0) or 0, 50000)
    
    self_limit = 50000 if age >= 60 else 25000
    sec_80d_self = min(data.get("sec_80d_self", 0) or 0, self_limit)
    
    parents_senior = data.get("parents_senior", False)
    parents_limit = 50000 if parents_senior else 25000
    sec_80d_parents = min(data.get("sec_80d_parents", 0) or 0, parents_limit)
    sec_80d = sec_80d_self + sec_80d_parents
    
    home_loan_interest = min(data.get("home_loan_interest", 0) or 0, 200000)

    # --- OLD REGIME ---
    std_ded_old = min(50000, gross_salary)
    
    # HRA Exemption calculation
    hra_exemption = 0
    if hra_received > 0 and rent_paid > 0:
        excess_rent = max(0, rent_paid - 0.10 * basic_salary)
        metro_limit = 0.50 * basic_salary if is_metro else 0.40 * basic_salary
        hra_exemption = min(hra_received, excess_rent, metro_limit)
    
    deductions_old = std_ded_old + hra_exemption + sec_80c + sec_80ccd_1b + sec_80d + home_loan_interest
    taxable_old = max(0, gross_salary - deductions_old)
    
    # Old Regime Slabs
    def calc_old_slabs(inc):
        tax = 0
        if age >= 80:
            if inc > 500000:
                tax += (inc - 500000) * 0.20
        elif age >= 60:
            if inc > 300000:
                tax += min(inc - 300000, 200000) * 0.05
            if inc > 500000:
                tax += min(inc - 500000, 500000) * 0.20
            if inc > 1000000:
                tax += (inc - 1000000) * 0.30
        else:
            if inc > 250000:
                tax += min(inc - 250000, 250000) * 0.05
            if inc > 500000:
                tax += min(inc - 500000, 500000) * 0.20
            if inc > 1000000:
                tax += (inc - 1000000) * 0.30
        return tax

    raw_tax_old = calc_old_slabs(taxable_old)
    
    # Rebate 87A Old
    rebate_limit_old = 500000
    rebate_old = 12500 if taxable_old <= rebate_limit_old else 0
    tax_after_rebate_old = max(0, raw_tax_old - rebate_old)
    
    # Surcharge & Marginal Relief Old
    surcharge_rate_old = 0.0
    if taxable_old > 50000000:
        surcharge_rate_old = 0.37
    elif taxable_old > 20000000:
        surcharge_rate_old = 0.25
    elif taxable_old > 10000000:
        surcharge_rate_old = 0.15
    elif taxable_old > 5000000:
        surcharge_rate_old = 0.10

    surcharge_old = tax_after_rebate_old * surcharge_rate_old
    
    # Marginal relief check for old regime
    thresholds_old = [(5000000, 0.10), (10000000, 0.15), (20000000, 0.25), (50000000, 0.37)]
    for limit, rate in thresholds_old:
        if taxable_old > limit:
            base_tax_limit = calc_old_slabs(limit)
            excess_income = taxable_old - limit
            max_surcharge = base_tax_limit * rate + excess_income
            if surcharge_old > max_surcharge:
                surcharge_old = max(0, max_surcharge)

    total_tax_pre_cess_old = tax_after_rebate_old + surcharge_old
    cess_old = total_tax_pre_cess_old * 0.04
    final_old_tax = int(round(total_tax_pre_cess_old + cess_old))

    # --- NEW REGIME ---
    std_ded_new = min(75000, gross_salary)
    taxable_new = max(0, gross_salary - std_ded_new)
    
    def calc_new_slabs(inc):
        tax = 0
        if inc > 300000:
            tax += min(inc - 300000, 400000) * 0.05
        if inc > 700000:
            tax += min(inc - 700000, 300000) * 0.10
        if inc > 1000000:
            tax += min(inc - 1000000, 200000) * 0.15
        if inc > 1200000:
            tax += min(inc - 1200000, 300000) * 0.20
        if inc > 1500000:
            tax += (inc - 1500000) * 0.30
        return tax

    raw_tax_new = calc_new_slabs(taxable_new)
    
    # Rebate 87A New & Marginal Relief for Rebate
    rebate_new = 0
    if taxable_new <= 700000:
        rebate_new = min(raw_tax_new, 25000)
    else:
        # Marginal relief just above 7L
        tax_at_7l = calc_new_slabs(700000)
        excess_inc = taxable_new - 700000
        tax_with_marginal = tax_at_7l + excess_inc
        if raw_tax_new > tax_with_marginal:
            raw_tax_new = tax_with_marginal

    tax_after_rebate_new = max(0, raw_tax_new - rebate_new)
    
    # Surcharge & Marginal Relief New
    surcharge_rate_new = 0.0
    if taxable_new > 20000000:
        surcharge_rate_new = 0.25
    elif taxable_new > 10000000:
        surcharge_rate_new = 0.15
    elif taxable_new > 5000000:
        surcharge_rate_new = 0.10

    surcharge_new = tax_after_rebate_new * surcharge_rate_new
    
    thresholds_new = [(5000000, 0.10), (10000000, 0.15), (20000000, 0.25)]
    for limit, rate in thresholds_new:
        if taxable_new > limit:
            base_tax_limit = calc_new_slabs(limit)
            excess_income = taxable_new - limit
            max_surcharge = base_tax_limit * rate + excess_income
            if surcharge_new > max_surcharge:
                surcharge_new = max(0, max_surcharge)

    total_tax_pre_cess_new = tax_after_rebate_new + surcharge_new
    cess_new = total_tax_pre_cess_new * 0.04
    final_new_tax = int(round(total_tax_pre_cess_new + cess_new))

    # --- RECOMMENDATION ---
    if final_old_tax < final_new_tax:
        recommended = "old"
    elif final_new_tax < final_old_tax:
        recommended = "new"
    else:
        recommended = "tie"

    return {
        "old_tax": final_old_tax,
        "new_tax": final_new_tax,
        "recommended": recommended
    }