RULES_FY_2024_25 = """
Indian Income Tax Rules for Salaried Individuals (FY 2024-25 / AY 2025-26, Finance Act 2024)

OLD REGIME:
- Standard deduction: Rs 50,000 (capped at gross salary)
- HRA Exemption (Sec 10(13A)): min(HRA received, Rent paid - 10% of basic salary, 50% of basic if metro else 40%). Basic defaults to 50% of gross salary.
- Sec 80C: capped at Rs 1,50,000
- Sec 80CCD(1B) NPS: capped at Rs 50,000
- Sec 80D: Self/family cap Rs 25,000 (Rs 50,000 if age >= 60). Parents cap Rs 25,000 (Rs 50,000 if parents_senior=true).
- Sec 24(b) Home loan interest (self-occupied): capped at Rs 2,00,000.
- Slabs (age < 60): 0-2.5L: 0%; 2.5L-5L: 5%; 5L-10L: 20%; >10L: 30%.
- Slabs (age 60-79): 0-3L: 0%; 3L-5L: 5%; 5L-10L: 20%; >10L: 30%.
- Slabs (age >= 80): 0-5L: 0%; 5L-10L: 20%; >10L: 30%.
- Rebate u/s 87A: if taxable income <= Rs 5,00,000, rebate up to Rs 12,500.
- Surcharge: >50L: 10%; >1Cr: 15%; >2Cr: 25%; >5Cr: 37% (with marginal relief).
- Health & Education Cess: 4% on (tax after rebate + surcharge).

NEW REGIME (Sec 115BAC):
- Standard deduction: Rs 75,000 (capped at gross salary). No HRA, 80C, 80CCD(1B), 80D, or 24(b).
- Slabs: 0-3L: 0%; 3L-7L: 5%; 7L-10L: 10%; 10L-12L: 15%; 12L-15L: 20%; >15L: 30%.
- Rebate u/s 87A: if taxable income <= Rs 7,00,000, rebate up to Rs 25,000. Marginal relief applies just above Rs 7,00,000.
- Surcharge: >50L: 10%; >1Cr: 15%; >2Cr: 25% (capped at 25%, with marginal relief).
- Health & Education Cess: 4%.
"""

RULES_FY_2025_26 = """
Indian Income Tax Rules for Salaried Individuals (FY 2025-26 / AY 2026-27, Finance Act 2025)

OLD REGIME:
- Unchanged from FY 2024-25.

NEW REGIME (Sec 115BAC):
- Standard deduction: Rs 75,000 (capped at gross salary). No HRA, 80C, 80CCD(1B), 80D, or 24(b).
- Slabs: 0-4L: 0%; 4L-8L: 5%; 8L-12L: 10%; 12L-16L: 15%; 16L-20L: 20%; 20L-24L: 25%; >24L: 30%.
- Rebate u/s 87A: if taxable income <= Rs 12,00,000, rebate up to Rs 60,000 (zero tax up to Rs 12.75L gross salary). Marginal relief applies just above Rs 12,00,000.
- Surcharge: >50L: 10%; >1Cr: 15%; >2Cr: 25% (with marginal relief).
- Health & Education Cess: 4%.
"""