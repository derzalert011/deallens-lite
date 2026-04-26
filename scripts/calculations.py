"""
DealLens Lite — pure financial calculations for small-business acquisitions.

These are deterministic formulas. No LLM math. Mirror of the TypeScript
calculations in apps/web/lib/calculations/ in the full DealLens product.

Standard SBA 7(a) assumptions used for default loan math:
  - 10% down payment
  - 90% financed
  - 11.5% interest rate (variable, current as of Apr 2026 — adjust as rates move)
  - 10-year amortization

CLI usage:
  python calculations.py --asking 450000 --revenue 620000 --sde 155000
  python calculations.py --asking 450000 --revenue 620000 --sde 155000 \\
      --down-pct 20 --rate 7 --term-years 10
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass


@dataclass
class LoanTerms:
    asking_price: float
    down_pct: float = 10.0          # SBA 7(a) minimum
    interest_rate: float = 11.5     # APR percent
    term_years: int = 10            # SBA 7(a) standard for goodwill

    @property
    def down_payment(self) -> float:
        return self.asking_price * (self.down_pct / 100)

    @property
    def loan_amount(self) -> float:
        return self.asking_price - self.down_payment


def monthly_payment(loan: LoanTerms) -> float:
    """Standard amortization: P&I monthly payment."""
    p = loan.loan_amount
    r = (loan.interest_rate / 100) / 12
    n = loan.term_years * 12
    if r == 0:
        return p / n
    return p * (r * (1 + r) ** n) / ((1 + r) ** n - 1)


def sde_multiple(asking_price: float, sde: float) -> dict:
    """
    Asking price as a multiple of SDE. Typical small-business range:
      - Sub-1.5x: cheap (often a reason — investigate)
      - 1.5–3.0x: fair for most main-street businesses
      - 3.0–4.0x: premium (justified for sticky revenue, recurring contracts)
      - 4.0x+: high (reserved for SaaS, strong moats, high-growth)
    """
    if sde <= 0:
        return {"multiple": None, "status": "n/a", "note": "SDE must be positive"}
    multiple = asking_price / sde
    if multiple < 1.5:
        status = "cheap"
    elif multiple < 3.0:
        status = "fair"
    elif multiple < 4.0:
        status = "premium"
    else:
        status = "high"
    return {"multiple": round(multiple, 2), "status": status}


def dscr(sde: float, annual_debt_service: float) -> dict:
    """
    Debt Service Coverage Ratio = SDE / Annual Debt Service.
    SBA lenders typically require >= 1.15. Comfortable cushion is >= 1.25.
    """
    if annual_debt_service <= 0:
        return {"dscr": None, "meets_minimum": None, "is_comfortable": None}
    ratio = sde / annual_debt_service
    return {
        "dscr": round(ratio, 2),
        "meets_minimum": ratio >= 1.15,
        "is_comfortable": ratio >= 1.25,
    }


def cash_on_cash(sde: float, annual_debt_service: float, down_payment: float) -> dict:
    """
    Cash-on-cash return = (SDE - debt service) / down payment.
    Rule of thumb: >25% is good, >40% is excellent for owner-operated SMB.
    """
    if down_payment <= 0:
        return {"percentage": None, "status": "n/a"}
    cash_flow = sde - annual_debt_service
    pct = (cash_flow / down_payment) * 100
    if pct < 15:
        status = "weak"
    elif pct < 25:
        status = "fair"
    elif pct < 40:
        status = "good"
    else:
        status = "excellent"
    return {"percentage": round(pct, 1), "status": status}


def payback_period(asking_price: float, sde: float) -> dict:
    """
    Years to return the asking price purely from SDE (ignoring debt structure).
    Sub-3 years is fast; 3-5 years is typical; 5+ years is slow.
    """
    if sde <= 0:
        return {"years": None, "months": None, "status": "n/a"}
    total_months = (asking_price / sde) * 12
    years, months = divmod(int(round(total_months)), 12)
    if years < 3:
        status = "fast"
    elif years < 5:
        status = "typical"
    else:
        status = "slow"
    return {"years": years, "months": months, "status": status}


def run_full_screening(
    asking_price: float,
    revenue: float,
    sde: float,
    down_pct: float = 10.0,
    interest_rate: float = 11.5,
    term_years: int = 10,
) -> dict:
    """
    Full deterministic screening. Inputs are dollars and percentages.
    Returns a dict ready for serialization or rendering into a memo.
    """
    loan = LoanTerms(
        asking_price=asking_price,
        down_pct=down_pct,
        interest_rate=interest_rate,
        term_years=term_years,
    )
    monthly = monthly_payment(loan)
    annual_debt = monthly * 12

    return {
        "inputs": {
            "asking_price": asking_price,
            "revenue": revenue,
            "sde": sde,
        },
        "loan": {
            **asdict(loan),
            "monthly_payment": round(monthly, 2),
            "annual_debt_service": round(annual_debt, 2),
        },
        "metrics": {
            "sde_multiple": sde_multiple(asking_price, sde),
            "dscr": dscr(sde, annual_debt),
            "cash_on_cash": cash_on_cash(sde, annual_debt, loan.down_payment),
            "payback_period": payback_period(asking_price, sde),
            "sde_to_revenue_pct": round((sde / revenue) * 100, 1) if revenue > 0 else None,
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="DealLens Lite screening calculations")
    parser.add_argument("--asking", type=float, required=True, help="Asking price ($)")
    parser.add_argument("--revenue", type=float, required=True, help="Annual revenue ($)")
    parser.add_argument("--sde", type=float, required=True, help="Seller's Discretionary Earnings ($)")
    parser.add_argument("--down-pct", type=float, default=10.0, help="Down payment percent (default 10%% for SBA)")
    parser.add_argument("--rate", type=float, default=11.5, help="Interest rate APR percent (default 11.5%%)")
    parser.add_argument("--term-years", type=int, default=10, help="Loan term in years (default 10)")
    args = parser.parse_args()

    result = run_full_screening(
        asking_price=args.asking,
        revenue=args.revenue,
        sde=args.sde,
        down_pct=args.down_pct,
        interest_rate=args.rate,
        term_years=args.term_years,
    )
    print(json.dumps(result, indent=2))
