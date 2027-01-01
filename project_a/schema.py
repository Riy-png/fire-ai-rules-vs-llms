from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class TaxInput(BaseModel):
    annual_salary: float = Field(..., ge=0, description="Gross annual salary in INR")
    age: int = Field(30, ge=18, le=120)
    is_metro: bool = Field(False, description="True if residing in Delhi/Mumbai/Kolkata/Chennai")
    basic_salary: Optional[float] = Field(None, ge=0, description="Defaults to 50% of annual_salary if omitted")
    hra_received: float = Field(0, ge=0)
    rent_paid: float = Field(0, ge=0)
    sec_80c: float = Field(0, ge=0, description="Max ₹1,50,000 under Old Regime")
    sec_80ccd_1b: float = Field(0, ge=0, description="NPS additional deduction, max ₹50,000")
    sec_80d_self: float = Field(0, ge=0, description="Health insurance self/family")
    sec_80d_parents: float = Field(0, ge=0, description="Health insurance parents")
    parents_senior: bool = Field(False, description="True if parents are 60+")
    home_loan_interest: float = Field(0, ge=0, description="Self-occupied house, max ₹2,00,000 under Old Regime")


class ClauseStep(BaseModel):
    clause: str
    description: str
    amount: float


class RegimeResult(BaseModel):
    regime: Literal["old", "new"]
    fy: Literal["2024-25", "2025-26"]
    gross_salary: float
    total_deductions: float
    taxable_income: float
    slab_tax: float
    rebate_87a: float
    surcharge: float
    marginal_relief: float
    cess: float
    total_tax: int  # Rounded to nearest rupee per Sec 288B
    trace: List[ClauseStep]


class TaxComparison(BaseModel):
    old_regime: RegimeResult
    new_regime: RegimeResult
    recommended: Literal["old", "new", "tie"]
    savings: int