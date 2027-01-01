"""Shared tax engine for the course notebooks (single filers only).

Employees (W-2 wages) and self-employed people (net profit from a business)
both go through ``tax_return()``, so every notebook uses the same, tested math.
Tax figures live in ``Datasets/tax_params_<year>.json`` with their sources.

Simplifications (also stated in the notebooks):
* single filer, standard deduction, no tax credits
* no local income taxes; state phase-outs and modifications are not modeled
* withholding is estimated with the IRS percentage method idea: annualize the
  paycheck, tax it, divide by the number of paychecks
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import pandas as pd

PARAMS_DIR = Path(__file__).resolve().parent / "Datasets"


def latest_tax_year() -> int:
    """Newest year with a Datasets/tax_params_<year>.json file.

    Adding next year's file is all it takes for every notebook to switch.
    """
    years = [int(f.stem.rsplit("_", 1)[1]) for f in PARAMS_DIR.glob("tax_params_*.json")]
    if not years:
        raise FileNotFoundError(f"No tax_params_<year>.json files in {PARAMS_DIR}")
    return max(years)


@dataclass(frozen=True)
class StateParams:
    code: str
    name: str
    brackets: tuple
    standard_deduction: float
    personal_exemption: float
    dependent_gets_personal_exemption: bool
    schedule_url: str = ""
    phase_out_start: float | None = None
    status: str = ""


@dataclass(frozen=True)
class TaxParams:
    year: int
    brackets: tuple
    standard_deduction: float
    dependent_min: float
    dependent_addon: float
    ss_rate: float
    ss_wage_base: float
    medicare_rate: float
    addl_medicare_rate: float
    addl_medicare_threshold: float
    se_factor: float
    se_ss_rate: float
    se_medicare_rate: float
    se_minimum: float
    qbi_rate: float
    estimated: dict
    states: dict
    form_1099_nec_threshold: float
    form_1099_k_threshold: float
    form_1099_k_transactions: int
    temporary_deductions: dict
    references: dict
    capital_gains: tuple = ()
    kiddie_threshold: float = 0.0


@lru_cache(maxsize=None)
def load_tax_params(year: int | None = None) -> TaxParams:
    """Read Datasets/tax_params_<year>.json (the newest year if none is given)."""
    year = year or latest_tax_year()
    raw = json.loads((PARAMS_DIR / f"tax_params_{year}.json").read_text())
    fed, fica, se = raw["federal"], raw["fica"], raw["self_employment"]
    states = {
        code: StateParams(
            code=code,
            name=s["name"],
            brackets=tuple(tuple(b) for b in s["brackets_single"]),
            standard_deduction=s["standard_deduction_single"],
            personal_exemption=s["personal_exemption"],
            dependent_gets_personal_exemption=s["dependent_gets_personal_exemption"],
            schedule_url=s.get("schedule_url", ""),
            phase_out_start=s.get("phase_out_start_single"),
            status=s.get("status", ""),
        )
        for code, s in raw["states"].items()
    }
    return TaxParams(
        year=raw["year"],
        brackets=tuple(tuple(b) for b in fed["brackets_single"]),
        standard_deduction=fed["standard_deduction_single"],
        dependent_min=fed["dependent_standard_deduction_min"],
        dependent_addon=fed["dependent_standard_deduction_earned_addon"],
        ss_rate=fica["social_security_rate_employee"],
        ss_wage_base=fica["social_security_wage_base"],
        medicare_rate=fica["medicare_rate_employee"],
        addl_medicare_rate=fica["additional_medicare_rate"],
        addl_medicare_threshold=fica["additional_medicare_threshold_single"],
        se_factor=se["net_earnings_factor"],
        se_ss_rate=se["social_security_rate"],
        se_medicare_rate=se["medicare_rate"],
        se_minimum=se["minimum_net_earnings"],
        qbi_rate=se["qbi_rate"],
        estimated=raw["estimated_tax"],
        states=states,
        form_1099_nec_threshold=se["form_1099_nec_threshold"],
        form_1099_k_threshold=se["form_1099_k_threshold"],
        form_1099_k_transactions=se["form_1099_k_transactions"],
        temporary_deductions=raw.get("temporary_deductions", {}),
        references=raw.get("references", {}),
        capital_gains=tuple(tuple(b) for b in fed.get("capital_gains_single", ())),
        kiddie_threshold=fed.get("kiddie_tax_unearned_threshold", 0.0),
    )


# --------------------------------------------------------------------------
# Building blocks
# --------------------------------------------------------------------------

def bracket_tax(taxable_income: float, brackets) -> float:
    """Tax on taxable income for a list of (bracket start, rate) rows."""
    tax = 0.0
    for i, (start, rate) in enumerate(brackets):
        end = brackets[i + 1][0] if i + 1 < len(brackets) else float("inf")
        if taxable_income > start:
            tax += (min(taxable_income, end) - start) * rate
    return tax


def bracket_breakdown(taxable_income: float, brackets) -> pd.DataFrame:
    """How much income falls in each bracket and the tax on it (the 'buckets')."""
    rows = []
    for i, (start, rate) in enumerate(brackets):
        end = brackets[i + 1][0] if i + 1 < len(brackets) else float("inf")
        amount = max(0.0, min(taxable_income, end) - start)
        rows.append({"rate": rate, "start": start, "end": end,
                     "income_in_bracket": amount, "tax": amount * rate})
    return pd.DataFrame(rows)


def standard_deduction(p: TaxParams, dependent: bool = False, earned_income: float = 0.0) -> float:
    """Federal standard deduction; limited for someone claimed as a dependent."""
    if not dependent:
        return p.standard_deduction
    return min(p.standard_deduction, max(p.dependent_min, earned_income + p.dependent_addon))


def fica_employee(fica_wages: float, p: TaxParams) -> dict:
    """Employee share of Social Security and Medicare on wages."""
    ss = min(fica_wages, p.ss_wage_base) * p.ss_rate
    medicare = fica_wages * p.medicare_rate
    addl = max(0.0, fica_wages - p.addl_medicare_threshold) * p.addl_medicare_rate
    return {"social_security": ss, "medicare": medicare + addl, "total": ss + medicare + addl}


def self_employment_tax(net_profit: float, p: TaxParams, w2_wages: float = 0.0) -> dict:
    """Self-employment tax (Schedule SE). Both halves of Social Security and Medicare.

    The Social Security part only applies up to the wage base, which is shared
    with any W-2 wages. No SE tax if net earnings are under $400.
    """
    base = max(0.0, net_profit) * p.se_factor
    if base < p.se_minimum:
        return {"base": base, "social_security": 0.0, "medicare": 0.0, "total": 0.0, "deductible_half": 0.0}
    ss_room = max(0.0, p.ss_wage_base - w2_wages)
    ss = min(base, ss_room) * p.se_ss_rate
    medicare = base * p.se_medicare_rate
    addl = max(0.0, base + w2_wages - max(p.addl_medicare_threshold, w2_wages)) * p.addl_medicare_rate
    total = ss + medicare + addl
    return {"base": base, "social_security": ss, "medicare": medicare + addl, "total": total,
            "deductible_half": (ss + medicare) / 2}


def qbi_deduction(qbi: float, taxable_before_qbi: float, p: TaxParams) -> float:
    """20% qualified business income deduction, capped at 20% of taxable income."""
    return max(0.0, min(p.qbi_rate * max(0.0, qbi), p.qbi_rate * max(0.0, taxable_before_qbi)))


def state_income_tax(state_agi: float, state: str, p: TaxParams,
                     dependent: bool = False, earned_income: float = 0.0) -> float:
    s = p.states[state]
    if not s.brackets:
        return 0.0
    deduction = s.standard_deduction
    if dependent:
        deduction = min(deduction, max(p.dependent_min, earned_income + p.dependent_addon))
    exemption = s.personal_exemption if (s.dependent_gets_personal_exemption or not dependent) else 0.0
    return bracket_tax(max(0.0, state_agi - deduction - exemption), s.brackets)


# --------------------------------------------------------------------------
# The full calculation
# --------------------------------------------------------------------------

def tax_return(w2_wages: float = 0.0, se_profit: float = 0.0, pretax_401k: float = 0.0,
               pretax_health: float = 0.0, state: str = "ME", dependent: bool = False,
               p: TaxParams | None = None) -> dict:
    """Every tax a single filer owes for a year, plus take-home pay.

    w2_wages      gross wages before any deductions
    se_profit     self-employment net profit (receipts minus business expenses)
    pretax_401k   traditional 401k contributions (no income tax, still FICA)
    pretax_health health premiums through an employer plan (no income tax, no FICA)
    """
    p = p or load_tax_params()
    income_tax_wages = max(0.0, w2_wages - pretax_401k - pretax_health)
    fica_wages = max(0.0, w2_wages - pretax_health)

    fica = fica_employee(fica_wages, p)
    se = self_employment_tax(se_profit, p, w2_wages=fica_wages)

    agi = income_tax_wages + se_profit - se["deductible_half"]
    earned = income_tax_wages + max(0.0, se_profit - se["deductible_half"])
    deduction = standard_deduction(p, dependent, earned)
    taxable_before_qbi = max(0.0, agi - deduction)
    qbi = qbi_deduction(se_profit - se["deductible_half"], taxable_before_qbi, p)
    taxable = taxable_before_qbi - qbi
    federal = bracket_tax(taxable, p.brackets)
    state_tax = state_income_tax(agi, state, p, dependent, earned)

    total_tax = federal + state_tax + fica["total"] + se["total"]
    gross = w2_wages + se_profit
    take_home = gross - total_tax - pretax_401k - pretax_health
    return {
        "gross_income": gross, "agi": agi, "standard_deduction": deduction,
        "qbi_deduction": qbi, "federal_taxable_income": taxable,
        "federal_income_tax": federal, "state_income_tax": state_tax,
        "social_security": fica["social_security"], "medicare": fica["medicare"],
        "self_employment_tax": se["total"], "total_tax": total_tax,
        "take_home": take_home,
        "average_rate": total_tax / gross if gross > 0 else 0.0,
    }


def interest_tax_rates(w2_wages: float = 0.0, state: str = "ME", dependent: bool = False,
                       p: TaxParams | None = None) -> dict:
    """Tax rates on the next dollar of INTEREST for someone earning ``w2_wages``.

    Interest is income-taxed but not subject to Social Security or Medicare.
    Returns {"federal": rate, "state": rate}. Bank interest pays both; Treasury
    interest (T-bills, I bonds) pays only the federal rate.
    """
    p = p or load_tax_params()
    r = tax_return(w2_wages=w2_wages, state=state, dependent=dependent, p=p)
    step = 100.0
    taxable = r["federal_taxable_income"]
    federal = (bracket_tax(taxable + step, p.brackets) - bracket_tax(taxable, p.brackets)) / step
    earned = w2_wages
    state_rate = (state_income_tax(r["agi"] + step, state, p, dependent, earned)
                  - state_income_tax(r["agi"], state, p, dependent, earned)) / step
    return {"federal": federal, "state": state_rate}


def tax_on_sale(wages: float, gain: float, long_term: bool = True, p: TaxParams | None = None) -> float:
    """Extra FEDERAL tax a single filer owes for selling investments at a gain.

    Short-term gains (held one year or less) are taxed like wages. Long-term
    gains sit on top of other income and use the 0/15/20% rates. Any standard
    deduction not used by wages covers part of the gain. Leaves out state tax,
    the kiddie tax, and the 3.8% tax on investment income at high incomes.
    """
    p = p or load_tax_params()
    ordinary = max(0.0, wages - p.standard_deduction)
    total = max(0.0, wages + max(0.0, gain) - p.standard_deduction)
    rates = p.capital_gains if long_term else p.brackets
    return bracket_tax(total, rates) - bracket_tax(ordinary, rates)


def deduction_and_credit_value(wages: float, amount: float = 1000.0, p: TaxParams | None = None) -> dict:
    """Federal income tax saved by a deduction and by a nonrefundable credit of
    the same size, for a single filer taking the standard deduction."""
    p = p or load_tax_params()
    taxable = max(0.0, wages - p.standard_deduction)
    tax = bracket_tax(taxable, p.brackets)
    return {"tax": tax, "deduction": tax - bracket_tax(max(0.0, taxable - amount), p.brackets),
            "credit": min(amount, tax)}


def marginal_rate(step: float = 100.0, income: str = "w2_wages", **kwargs) -> float:
    """Share of the next dollars that goes to tax, measured by adding `step` dollars."""
    base = tax_return(**kwargs)
    bumped = dict(kwargs)
    bumped[income] = bumped.get(income, 0.0) + step
    return (tax_return(**bumped)["total_tax"] - base["total_tax"]) / step


# --------------------------------------------------------------------------
# Employees: paychecks and withholding
# --------------------------------------------------------------------------

PAY_PERIODS = {"Weekly": 52, "Every 2 weeks": 26, "Twice a month": 24, "Monthly": 12}


def paycheck(annual_wages: float, periods: int = 26, pretax_401k_pct: float = 0.0,
             health_per_paycheck: float = 0.0, state: str = "ME",
             p: TaxParams | None = None) -> pd.Series:
    """One paycheck for someone who works the whole year at the same pay.

    For a full-year worker the yearly tax spread over the paychecks equals the
    IRS percentage-method withholding (before small table rounding).
    """
    p = p or load_tax_params()
    pretax_401k = annual_wages * pretax_401k_pct
    pretax_health = health_per_paycheck * periods
    r = tax_return(w2_wages=annual_wages, pretax_401k=pretax_401k,
                   pretax_health=pretax_health, state=state, p=p)
    lines = {
        "Gross pay": annual_wages,
        "401k (pre-tax)": -pretax_401k,
        "Health insurance (pre-tax)": -pretax_health,
        "Federal income tax": -r["federal_income_tax"],
        "Social Security": -r["social_security"],
        "Medicare": -r["medicare"],
        f"{p.states[state].name} income tax": -r["state_income_tax"],
    }
    s = pd.Series(lines) / periods
    s["Take-home pay"] = s.sum()
    return s


def withholding_per_paycheck(gross_per_paycheck: float, periods: int, state: str = "ME",
                             p: TaxParams | None = None) -> dict:
    """Estimated withholding from ONE paycheck: the employer pretends you earn
    this much every pay period all year (that's why summer jobs over-withhold)."""
    p = p or load_tax_params()
    annualized = gross_per_paycheck * periods
    federal = bracket_tax(max(0.0, annualized - p.standard_deduction), p.brackets) / periods
    s = p.states[state]
    state_wh = (bracket_tax(max(0.0, annualized - s.standard_deduction - s.personal_exemption), s.brackets)
                / periods) if s.brackets else 0.0
    fica = fica_employee(gross_per_paycheck, p)
    return {"federal_income_tax": federal, "state_income_tax": state_wh,
            "social_security": fica["social_security"], "medicare": fica["medicare"]}


# --------------------------------------------------------------------------
# Self-employed: set-asides, estimated taxes, pricing
# --------------------------------------------------------------------------

def set_aside_rate(gross_receipts: float, expenses: float, w2_wages: float = 0.0,
                   state: str = "ME", dependent: bool = False, p: TaxParams | None = None) -> dict:
    """Share of every payment received to set aside for taxes.

    Extra tax caused by the business divided by gross receipts (what actually
    lands in your account). 'marginal' is the share of the NEXT $100 received.
    """
    p = p or load_tax_params()
    kw = dict(w2_wages=w2_wages, state=state, dependent=dependent, p=p)
    without = tax_return(**kw)["total_tax"]
    profit = gross_receipts - expenses
    extra = tax_return(se_profit=profit, **kw)["total_tax"] - without
    next_100 = tax_return(se_profit=profit + 100, **kw)["total_tax"] - without - extra
    return {"tax_from_business": extra,
            "average": extra / gross_receipts if gross_receipts > 0 else 0.0,
            "marginal": next_100 / 100}


def estimated_tax_schedule(tax_owed: float, withheld: float = 0.0, prior_year_tax: float | None = None,
                           prior_year_agi: float = 0.0, p: TaxParams | None = None) -> pd.DataFrame:
    """Quarterly estimated payments needed to avoid an underpayment penalty.

    prior_year_tax=0 means you owed nothing last year (e.g. your first year
    working): then no estimated payments are required.
    """
    p = p or load_tax_params()
    e = p.estimated
    still_owed = max(0.0, tax_owed - withheld)
    if still_owed < e["no_penalty_if_owed_under"] or prior_year_tax == 0:
        required = 0.0
    else:
        required = e["safe_harbor_current_year_share"] * tax_owed
        if prior_year_tax is not None:
            share = (e["safe_harbor_prior_year_share_high_agi"] if prior_year_agi > e["high_agi_threshold"]
                     else e["safe_harbor_prior_year_share"])
            required = min(required, share * prior_year_tax)
        required = max(0.0, required - withheld)
    return pd.DataFrame({"due_date": pd.to_datetime(e["due_dates"]),
                         "payment": [required / 4] * 4})


def breakeven_hourly_rate(target_salary: float, benefits_value: float, billable_hours: float,
                          expenses: float = 0.0, state: str = "ME", p: TaxParams | None = None) -> float:
    """Hourly rate a self-employed person must charge to match a salaried job.

    Matches the employee's take-home pay plus the value of employer benefits
    (health insurance, 401k match), which the self-employed person must buy
    from after-tax money.
    """
    p = p or load_tax_params()
    target = tax_return(w2_wages=target_salary, state=state, p=p)["take_home"] + benefits_value

    def take_home(receipts):  # profit already has expenses taken out
        return tax_return(se_profit=receipts - expenses, state=state, p=p)["take_home"]

    lo, hi = 0.0, 10 * (target + expenses) + 1
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if take_home(mid) < target else (lo, mid)
    return hi / billable_hours
