"""Shared finance math for the course notebooks.

Kept out of the notebooks so students see the ideas, not the plumbing.
"""

from __future__ import annotations

import pandas as pd


def inflation_adjust(amount: float, from_year: int, to_year: int, cpi: pd.Series) -> float:
    """Convert dollars from one year into another year's dollars.

    ``cpi`` is an annual price index indexed by year, for example
    ``edu_data.annual_average(edu_data.fred("CPIAUCNS"))``.

    Example: $2.50 in 1975 -> about $15 in 2025 dollars.
    """
    for year in (from_year, to_year):
        if year not in cpi.index:
            raise ValueError(
                f"No price data for {year}. Pick a year from "
                f"{cpi.index.min()} to {cpi.index.max()}."
            )
    return amount * cpi[to_year] / cpi[from_year]


def average_annual_rate(start_value: float, end_value: float, years: float) -> float:
    """The steady yearly growth rate that turns start_value into end_value.

    Also called the compound annual growth rate (CAGR). Returns a decimal,
    e.g. 0.035 for 3.5% a year.
    """
    if years <= 0:
        raise ValueError("years must be greater than 0")
    return (end_value / start_value) ** (1 / years) - 1


# ---------------------------------------------------------------------------
# Budgeting (Unit 2)
# ---------------------------------------------------------------------------
# Example surprise expenses for the emergency-fund simulation. These are
# illustrative round numbers chosen for teaching, not data.
SURPRISES = {
    "Car repair": 600,
    "Cracked phone screen": 250,
    "Doctor or urgent care bill": 400,
    "New tires": 500,
    "Vet bill": 350,
    "Laptop repair": 300,
}


def simulate_surprises(months: int = 12, chance_per_month: float = 0.25, starter_fund: float = 1000,
                       monthly_saving: float = 100, card_apr: float = 0.22,
                       surprises: dict | None = None, n_years: int = 1, seed: int = 0) -> pd.DataFrame:
    """Simulate surprise expenses with and without a starter emergency fund.

    Each month a surprise happens with probability ``chance_per_month``; its
    cost is picked at random from ``surprises``. The emergency fund pays first,
    and anything it can't cover goes on a credit card charging ``card_apr``.
    Every month ``monthly_saving`` goes first to paying down the card, then to
    refilling the fund up to ``starter_fund``.

    Both people see the SAME surprises; one starts with ``starter_fund``
    saved and the other starts with nothing (but saves the same amount each
    month). Returns one row per simulated year per person. Month-end paths
    are in ``.attrs["paths"]`` (every year) and ``.attrs["example"]`` (year 0).
    """
    import numpy as np

    surprises = surprises or SURPRISES
    costs = np.array(list(surprises.values()), dtype=float)
    rng = np.random.default_rng(seed)
    hits = rng.random((n_years, months)) < chance_per_month
    picks = costs[rng.integers(0, len(costs), size=(n_years, months))]
    shocks = np.where(hits, picks, 0.0)

    rows, example = [], []
    for label, start in [("With a starter fund", starter_fund), ("No emergency fund", 0.0)]:
        for y in range(n_years):
            fund, card, interest, ever_card = start, 0.0, 0.0, False
            for m in range(months):
                cost = shocks[y, m]
                from_fund = min(fund, cost)
                fund -= from_fund
                card += cost - from_fund
                ever_card |= card > 0
                charge = card * card_apr / 12
                card += charge
                interest += charge
                pay = min(card, monthly_saving)
                card -= pay
                fund += monthly_saving - pay
                example.append({"person": label, "year": y, "month": m + 1, "surprise": cost,
                                "fund": fund, "card": card, "interest_so_far": interest})
            rows.append({"person": label, "year": y, "surprises": int(hits[y].sum()),
                         "surprise_cost": shocks[y].sum(), "interest": interest,
                         "card_at_end": card, "ever_used_card": ever_card, "fund_at_end": fund})
    out = pd.DataFrame(rows)
    paths = pd.DataFrame(example)
    out.attrs["paths"] = paths
    out.attrs["example"] = paths[paths["year"] == 0].reset_index(drop=True)
    return out


def lifestyle_creep(take_home: float, raise_rate: float = 0.03, years: int = 10,
                    save_share_of_raise: float = 0.5, return_rate: float = 0.04) -> pd.DataFrame:
    """Two people get the same yearly raises. One spends every raise; the other
    saves ``save_share_of_raise`` of each raise (compared with year-0 pay) and
    earns ``return_rate`` a year on savings. Returns one row per year."""
    rows, saved = [], 0.0
    for year in range(years + 1):
        pay = take_home * (1 + raise_rate) ** year
        extra = pay - take_home
        saved = saved * (1 + return_rate) + extra * save_share_of_raise
        rows.append({"year": year, "take_home": pay, "spends_it_all": pay,
                     "saves_half": pay - extra * save_share_of_raise, "savings": saved})
    return pd.DataFrame(rows).set_index("year")


def smooth_irregular_income(monthly_income, salary: float, starting_buffer: float = 0.0) -> pd.DataFrame:
    """Pay yourself a steady ``salary`` from a business account that receives
    uneven ``monthly_income``. Returns the account balance after each month;
    a negative balance means the salary was set too high."""
    rows, balance = [], starting_buffer
    for month, income in enumerate(monthly_income, start=1):
        balance += income - salary
        rows.append({"month": month, "income": income, "salary": salary, "balance": balance})
    return pd.DataFrame(rows).set_index("month")


# ---------------------------------------------------------------------------
# Saving (Unit 3)
# ---------------------------------------------------------------------------
def grow_savings(amount: float, rates: dict, cpi: pd.Series) -> pd.DataFrame:
    """Grow ``amount`` month by month at each account's interest rate, and
    measure its buying power in starting-month dollars.

    ``rates`` maps an account name to either a fixed yearly rate in percent
    (e.g. 0.01) or a monthly Series of yearly rates in percent. Interest is
    added monthly. ``cpi`` is a monthly price index covering the same months;
    the first month of ``cpi`` is the start. Returns one column per account
    (buying power) plus ``.attrs["nominal"]`` with the dollar balances.
    """
    months = cpi.index
    nominal, real = {}, {}
    for name, rate in rates.items():
        r = (pd.Series(float(rate), index=months) if not isinstance(rate, pd.Series)
             else rate.reindex(months).ffill().bfill())
        growth = (1 + r / 100 / 12).shift(1, fill_value=1.0)  # no interest before the first month ends
        balance = amount * growth.cumprod()
        nominal[name] = balance
        real[name] = balance * cpi.iloc[0] / cpi
    out = pd.DataFrame(real)
    out.attrs["nominal"] = pd.DataFrame(nominal)
    return out


def after_tax_yield(rate: float, federal_rate: float, state_rate: float, treasury: bool = False) -> float:
    """Interest rate left after income tax. Treasury interest (T-bills, I bonds)
    is taxed federally but NOT by states; bank interest is taxed by both."""
    return rate * (1 - federal_rate - (0 if treasury else state_rate))


def yearly_fee_cost(per_event: float, events_per_year: float) -> float:
    """What a repeated fee costs in a year (e.g. overdrafts or check cashing)."""
    return per_event * events_per_year
