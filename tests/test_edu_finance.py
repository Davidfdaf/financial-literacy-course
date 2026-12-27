"""Tests for edu_finance.py. Run with:  python tests/test_edu_finance.py
(or with pytest)."""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import edu_finance as f  # noqa: E402


def approx(a, b, tol=0.01):
    return abs(a - b) <= tol


def test_inflation_adjust_and_rate():
    cpi = pd.Series({2000: 100.0, 2010: 150.0})
    assert approx(f.inflation_adjust(10, 2000, 2010, cpi), 15)
    assert approx(f.average_annual_rate(100, 200, 10), 2 ** 0.1 - 1, 1e-9)


def test_no_surprises_means_no_interest():
    r = f.simulate_surprises(chance_per_month=0, n_years=50)
    assert (r["interest"] == 0).all() and not r["ever_used_card"].any()


def test_big_fund_never_touches_card():
    r = f.simulate_surprises(chance_per_month=1, starter_fund=100_000, n_years=20)
    funded = r[r["person"] == "With a starter fund"]
    assert (funded["interest"] == 0).all()


def test_single_surprise_interest_by_hand():
    # One $600 surprise in month 1 on a card at 12%/yr, paying $100 a month, no fund
    r = f.simulate_surprises(months=12, chance_per_month=1, starter_fund=0, monthly_saving=100,
                             card_apr=0.12, surprises={"x": 600}, n_years=1)
    # every month has a surprise here, so instead check month 1 of the example path
    ex = r.attrs["example"]
    first = ex[(ex.person == "No emergency fund") & (ex.month == 1)].iloc[0]
    assert approx(first["interest_so_far"], 6.00)       # 600 * 1%
    assert approx(first["card"], 506.00)                # 600 + 6 - 100


def test_same_surprises_for_both_people():
    r = f.simulate_surprises(n_years=30, seed=3)
    a, b = (r[r.person == p].set_index("year") for p in ["With a starter fund", "No emergency fund"])
    assert (a["surprise_cost"] == b["surprise_cost"]).all()
    assert (a["interest"] <= b["interest"] + 1e-9).all()  # a fund never makes things worse


def test_simulation_is_reproducible():
    a = f.simulate_surprises(n_years=10, seed=7)
    b = f.simulate_surprises(n_years=10, seed=7)
    assert a.equals(b)


def test_lifestyle_creep():
    t = f.lifestyle_creep(1000, raise_rate=0.10, years=1, save_share_of_raise=0.5, return_rate=0)
    assert approx(t.loc[1, "take_home"], 1100)
    assert approx(t.loc[1, "saves_half"], 1050)
    assert approx(t.loc[1, "savings"], 50)


def test_smooth_irregular_income():
    t = f.smooth_irregular_income([3000, 1000, 2000], salary=2000, starting_buffer=0)
    assert list(t["balance"]) == [1000, 0, 0]


def test_grow_savings_mattress_and_interest():
    months = pd.date_range("2020-01-01", periods=13, freq="MS")
    cpi = pd.Series([100.0] * 12 + [110.0], index=months)
    out = f.grow_savings(1000, {"Mattress": 0.0, "Bank": 12.0}, cpi)
    nominal = out.attrs["nominal"]
    assert approx(nominal["Mattress"].iloc[-1], 1000)
    assert approx(nominal["Bank"].iloc[1], 1010)                    # 1% after the first month
    assert approx(nominal["Bank"].iloc[-1], 1000 * 1.01 ** 12)
    assert approx(out["Mattress"].iloc[-1], 1000 / 1.1)             # prices up 10% -> buys 10% less
    assert approx(out["Mattress"].iloc[0], 1000)


def test_grow_savings_accepts_changing_rates():
    months = pd.date_range("2020-01-01", periods=3, freq="MS")
    cpi = pd.Series(100.0, index=months)
    rates = pd.Series([12.0, 24.0, 0.0], index=months)
    out = f.grow_savings(100, {"Changing": rates}, cpi).attrs["nominal"]["Changing"]
    assert approx(out.iloc[1], 101) and approx(out.iloc[2], 101 * 1.02)


def test_after_tax_yield_treasury_skips_state_tax():
    assert approx(f.after_tax_yield(4.0, 0.12, 0.0675), 4.0 * (1 - 0.1875), 1e-9)
    assert approx(f.after_tax_yield(4.0, 0.12, 0.0675, treasury=True), 4.0 * 0.88, 1e-9)
    assert approx(f.yearly_fee_cost(30, 4), 120)


if __name__ == "__main__":
    tests = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for t in tests:
        t()
    print(f"{len(tests)} tests passed")
