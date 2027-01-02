"""Tests for edu_finance.py. Run with:  python tests/test_edu_finance.py
(or with pytest)."""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import edu_finance  # noqa: E402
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


def test_monthly_plan_lengths():
    plan = f.monthly_plan(1, 2, 3, 50)
    assert len(plan) == 72 and plan.sum() == 24 * 50
    assert plan[11] == 0 and plan[12] == 50 and plan[35] == 50 and plan[36] == 0


def test_grow_contributions_by_hand():
    path = f.grow_contributions([100] + [0] * 23, 0.10)
    assert approx(path[11], 110) and approx(path[23], 121)


def test_replay_history_by_hand():
    index = pd.Series([1.0, 2.0, 4.0, 2.0], index=pd.date_range("2000-01-01", periods=4, freq="MS"))
    out = f.replay_history(index, [10, 10])
    # start 1: 10 grows 4x, 10 grows 2x; start 2: 10 stays level, 10 halves
    assert list(out.round(6)) == [60.0, 15.0]
    assert list(f.replay_history(index, [10, 0]).round(6)) == [40.0, 10.0]
    assert f.replay_history(index, [1] * 4).empty


def test_replay_history_matches_steady_growth():
    g = 1.07 ** (1 / 12)
    index = pd.Series([g ** m for m in range(300)], index=pd.date_range("1990-01-01", periods=300, freq="MS"))
    plan = f.monthly_plan(2, 5, 10, 50)
    out = f.replay_history(index, plan)
    expected = f.grow_contributions(plan, 0.07)[-1]
    assert len(out) == 300 - len(plan) and ((out - expected).abs() < 0.01).all()


def test_loan_by_hand():
    # Standard textbook loan: $100,000, 6%, 30 years -> $599.55 a month
    assert approx(f.loan_payment(100_000, 0.06, 360), 599.55)
    assert approx(f.loan_payment(1200, 0, 12), 100)
    s = f.loan_schedule(100_000, 0.06, 360)
    assert len(s) == 360 and approx(s["interest"].iloc[0], 500) and approx(s["balance"].iloc[-1], 0)
    assert approx(s["principal"].sum(), 100_000) and approx(s["payment"].iloc[-1], 599.55)


def test_extra_payments_end_loan_early():
    base, extra = f.loan_schedule(20_000, 0.07, 60), f.loan_schedule(20_000, 0.07, 60, extra=100)
    assert len(extra) < len(base) and extra["interest"].sum() < base["interest"].sum()
    assert approx(extra["principal"].sum(), 20_000)


def test_stock_history_is_complete():
    import edu_data
    s = edu_data.stock_history()
    assert s.index.is_unique and s.index.is_monotonic_increasing and (s > 0).all()
    assert s.loc["1929-09-01"] > 4 * s.loc["1932-06-01"]     # the 1929 crash lands in the right months


def test_minimum_payment_by_hand():
    assert approx(f.minimum_payment(3000, 0.24), 90)      # 1% = 30, plus interest 60
    assert approx(f.minimum_payment(500, 0.24), 25)       # 5 + 10 is under the $25 floor
    assert approx(f.minimum_payment(10, 0.24), 10.20)     # never more than you owe


def test_card_payoff_by_hand():
    two = f.card_payoff(100, 0.12, payment=60)
    assert len(two) == 2 and approx(two["balance"].iloc[0], 41) and approx(two["payment"].iloc[1], 41.41)
    assert two.attrs["paid_off"]
    low = f.card_payoff(3000, 0.24)
    fixed = f.card_payoff(3000, 0.24, payment=90)         # the first minimum, kept up every month
    assert low.attrs["paid_off"] and approx(low["payment"].iloc[0], 90)
    assert len(fixed) < len(low) and fixed["interest"].sum() < low["interest"].sum()
    for t in (low, fixed):                                # everything paid is balance plus interest
        assert approx(t["payment"].sum(), 3000 + t["interest"].sum())


def test_card_payment_below_interest_never_pays_off():
    assert not f.card_payoff(3000, 0.24, payment=60).attrs["paid_off"]
    assert f.card_payoff(3000, 0.24, payment=61).attrs["paid_off"]


def test_fee_as_apr_matches_published_figures():
    assert approx(f.fee_as_apr(15, 100, 14), 3.91)        # CFPB: 391%
    assert approx(f.fee_as_apr(25, 250, 14), 2.60714, 1e-4)  # Maine study: 260.714%


def _monthly(values):
    return pd.Series([float(v) for v in values], index=pd.date_range("2000-01-01", periods=len(values), freq="MS"))


def test_mix_index_by_hand():
    stocks, bonds = _monthly([100, 120, 60]), _monthly([10, 10, 11])
    assert list(f.mix_index(stocks, bonds, 1).round(6)) == [1.0, 1.2, 0.6]
    assert list(f.mix_index(stocks, bonds, 0.5).round(6)) == [1.0, 1.1, 0.88]   # +10%, then -25% + 5%


def test_hold_outcomes_matches_replay_history():
    index = _monthly([1.01 ** m * (1.2 if m % 7 else 1) for m in range(40)])
    out = f.hold_outcomes(index, 2)
    assert len(out) == 16 and ((out - f.replay_history(index, [1] + [0] * 23)).abs() < 1e-9).all()


def test_crashes_by_hand():
    c = f.crashes(_monthly([100, 50, 80, 110, 105, 120, 60]), drop=0.3)
    assert len(c) == 2 and approx(c["fall"].iloc[0], 0.5) and approx(c["fall"].iloc[1], 0.5)
    assert c["bottom"].iloc[0] == pd.Timestamp("2000-02-01") and c["recovered"].iloc[0] == pd.Timestamp("2000-04-01")
    assert pd.isna(c["recovered"].iloc[1])
    assert f.crashes(_monthly([1, 2, 3])).empty


def test_expected_profit_and_simulation():
    assert approx(f.expected_profit(11, 0.5, 10), -0.5)          # bet $11 to win $10 on a coin flip
    assert approx(f.expected_profit(11, 11 / 21, 10), 0, 1e-9)   # break-even chance
    sim = f.simulate_bets(100, 11, 0.5, 10, people=20_000)
    assert approx(sim.mean(), -50, 3)
    assert (f.simulate_bets(10, 11, 0, 10) == -110).all()


def test_bond_and_cash_history():
    import edu_data
    b, c = edu_data.bond_history(), edu_data.cash_history()
    assert b.index.equals(edu_data.stock_history().index) and (b > 0).all()
    assert c.index[0].year == 1934 and c.notna().all() and approx(c.iloc[0], 1)


TIERS = [[25_000, 10], [50_000, 15], [100_000, 20], [None, 25]]


def test_tiered_standard_plan():
    assert [f.standard_plan_years(b, TIERS) for b in (24_999, 25_000, 50_000, 100_000)] == [10, 15, 20, 25]
    # Education Department example: $30,000 at 6.5% over 15 years is about $261 a month
    assert approx(f.loan_payment(30_000, 0.065, 180), 261, 1)


def test_rap_payment_by_hand():
    assert f.rap_payment(9_000) == 10 and f.rap_payment(10_000) == 10
    assert approx(f.rap_payment(20_000), 200 / 12)           # 1% band includes $20,000
    assert approx(f.rap_payment(40_000), 100)                # 3%
    assert approx(f.rap_payment(40_001), 40_001 * 0.04 / 12)
    assert approx(f.rap_payment(100_000), 750) and approx(f.rap_payment(120_000), 1000)
    assert approx(f.rap_payment(40_000, dependents=1), 50) and f.rap_payment(40_000, dependents=3) == 10


def test_rap_schedule_rules():
    # $100 payment, $150 interest: unpaid interest is waived and the balance still falls by $50 a month
    r = f.rap_schedule(30_000, 0.06, 40_000, raise_rate=0)
    assert approx(r["balance"].iloc[0], 30_000 - 12 * 50) and approx(r["paid"].iloc[0], 1200)
    assert len(r) == 30 and approx(r.attrs["forgiven"], r["balance"].iloc[-1])
    # A high income pays it off, and pays at least the principal back
    fast = f.rap_schedule(10_000, 0.06, 90_000, raise_rate=0)
    assert fast.attrs["forgiven"] == 0 and fast["paid"].sum() > 10_000


def test_career_path_by_hand():
    work = f.career_path(0, 0, 30_000, 50_000, horizon=6)
    assert list(work) == [0, 30_000, 65_000, 105_000, 150_000, 200_000, 250_000]
    college = f.career_path(2, 10_000, 40_000, 60_000, horizon=3, school_pay=5_000)
    assert list(college) == [0, -5_000, -10_000, 30_000]


def test_car_cost_by_hand():
    c = f.car_cost(10_000, 10_000, 0.07, 60, 1_000, 2, 0.10)
    assert approx(c["Value lost"], 1_900) and c["Loan interest"] == 0 and approx(c["Total"], 3_900)
    loan = f.car_cost(10_000, 0, 0.07, 36, 0, 5, 0)
    assert approx(loan["Loan interest"], f.loan_schedule(10_000, 0.07, 36)["interest"].sum())


def test_scorecard_tables():
    import edu_data
    schools, programs, majors = (edu_data.scorecard(t) for t in ("schools", "programs", "majors"))
    assert {"ME", "NH"} == set(schools["state"]) and schools["school"].is_unique
    assert (schools["net_price"] <= schools["sticker_price"]).all()
    assert programs["earnings_5yr"].between(10_000, 400_000).all()
    assert not majors.duplicated(["level", "cip"]).any()
    # branch campuses repeat their college's numbers, so only one may be listed
    unh = programs[programs["school"].str.startswith("University of New Hampshire")]
    assert not unh.duplicated(["level", "cip"]).any()


def test_stock_history_matches_prices_and_dividends():
    # Rebuild each month's real return from the price, dividend, and CPI columns
    import edu_data
    price, cpi = edu_data._shiller_column(1, "price"), edu_data._shiller_column(4, "CPI")
    raw = pd.read_csv(edu_data.CACHE_DIR.parent / "shiller_stock_data.csv", dtype=str)
    raw = raw[raw["Date"].notna() & raw["Total  Return  Price"].notna()]
    dividend = pd.to_numeric(raw["Dividend D"].str.replace(",", "")).ffill().to_numpy() / 12
    rebuilt = ((price + dividend) / cpi) / (price / cpi).shift() - 1
    gap = (edu_data.stock_history().pct_change() - rebuilt).abs()
    assert gap.max() < 0.005, gap.idxmax()


def test_after_fee_matches_sec_example():
    # SEC bulletin: $100,000 growing 4% a year for 20 years is about $208,000 with a 0.25% fee, $179,000 with 1%
    index = pd.Series([1.04 ** (m / 12) for m in range(241)], index=pd.date_range("2000-01-01", periods=241, freq="MS"))
    assert approx(100_000 * f.after_fee(index, 0.0025).iloc[-1], 208_000, 1_000)
    assert approx(100_000 * f.after_fee(index, 0.01).iloc[-1], 179_000, 1_000)
    assert f.after_fee(index, 0).equals(index)


def test_stock_picks_simulation():
    import numpy as np
    one, many = f.simulate_stock_picks(1, people=2000), f.simulate_stock_picks(100, people=2000)
    assert np.median(one["picks"]) < np.median(many["picks"])                     # typical single stock lags
    assert (one["picks"] < one["market"]).mean() > 0.6
    spread = lambda r: np.std(np.log(r["picks"] / r["market"]))
    assert spread(many) < spread(one) / 3                                         # more stocks, less luck
    every = f.simulate_stock_picks(500, people=50)
    assert np.allclose(every["picks"], every["market"])


def test_without_months_by_hand():
    index = _monthly([100, 200, 100, 110])                                        # +100%, -50%, +10%
    assert approx(f.without_months(index), 1.1) and approx(f.without_months(index, best=1), 0.55)
    assert approx(f.without_months(index, worst=1), 2.2) and approx(f.without_months(index, 1, 1), 1.1)


def test_employer_match_stops_at_the_cap():
    m = edu_finance.employer_match(50_000, 0.03, 0.5, 0.06)
    assert abs(m["you"] - 1500) < 1e-9 and abs(m["employer"] - 750) < 1e-9 and abs(m["most_available"] - 1500) < 1e-9
    assert abs(edu_finance.employer_match(50_000, 0.10, 0.5, 0.06)["employer"] - 1500) < 1e-9


def test_roth_equals_traditional_when_tax_rates_match():
    a = edu_finance.compare_accounts(3000, 40, 0.22, 0.22)
    assert abs(a["Roth"] - a["Traditional"]) < 1e-6
    low_now = edu_finance.compare_accounts(3000, 40, 0.12, 0.22)
    assert low_now["Roth"] > low_now["Traditional"]


def test_taxable_account_known_answers():
    f = edu_finance.taxable_account
    # no taxes at all: same as a Roth, whatever the turnover
    a = edu_finance.compare_accounts(1000, 30, 0.1, 0.1, dividend_tax=0, gains_tax=0, turnover=0.5)
    assert abs(a["Roth"] - a["Taxable"]) < 1e-6
    # one deposit held one year: 10% gain taxed once at 15%
    assert abs(f(1000, 1, 0.10, 0, 0, 0) - 1085) < 1e-9
    assert abs(f(1000, 1, 0.10, 0, 0, 1.0) - 1085) < 1e-9
    # selling everything yearly: growth shrinks to 8.5% a year
    assert abs(f(1000, 2, 0.10, 0, 0, 1.0) - (1000 * 1.085 ** 2 + 1000 * 1.085)) < 1e-6
    # two years of holding: tax only on the total gain at the end
    assert abs(f(1000, 2, 0.10, 0, 0, 0) - (2310 - 0.15 * 310)) < 1e-9
    # inflation is taxed: no real growth, still a loss
    assert f(1000, 10, 0.0, 0.03, 0, 0) < 10_000
    assert f(1000, 30, turnover=0.2) < f(1000, 30, turnover=0.0)


def test_rent_or_buy_known_cases():
    free = dict(property_tax=0, upkeep=0, insurance=0, renters_insurance=0, buy_cost=0, sell_cost=0, pmi=0, inflation=0)
    # cash purchase, flat prices, no costs: the buyer ends with the house plus the saved rent
    r = f.rent_or_buy(120_000, 1_000, 2, down=1.0, mortgage_rate=0.05, home_growth=0, rent_growth=0, invest_return=0, **free)
    assert abs(r.loc[2, "buyer"] - 144_000) < 1e-6 and abs(r.loc[2, "renter"] - 120_000) < 1e-6
    # a mortgage paid off on schedule leaves no balance
    r = f.rent_or_buy(100_000, 0, 31, down=0.2, mortgage_rate=0.06, home_growth=0, rent_growth=0, invest_return=0, **free)
    assert abs(r.loc[30, "buyer"] - 100_000) < 0.01 and abs(r.loc[31, "own_cost"]) < 1e-9
    # selling after one year loses to renting when costs are high
    r = f.rent_or_buy(400_000, 2_400, 10)
    assert r.loc[1, "buyer"] < r.loc[1, "renter"]


def test_social_security_by_hand():
    assert abs(f.claiming_factor(62) - 0.70) < 1e-9 and abs(f.claiming_factor(70) - 1.24) < 1e-9
    assert f.claiming_factor(67) == 1 and abs(f.claiming_factor(64) - 0.80) < 1e-9
    rules = {"bend_points": [1_340, 8_077], "rates": [0.9, 0.32, 0.15], "wage_base": 192_300, "credit": 1_970}
    # $48,000 a year = $4,000 a month: 0.9 x 1,340 + 0.32 x 2,660
    assert abs(f.social_security(48_000, 35, rules) - 2_057.2) < 1e-6
    assert f.social_security(48_000, 9, rules) == 0 < f.social_security(48_000, 10, rules)
    assert f.social_security(500_000, 35, rules) == f.social_security(192_300, 35, rules)


def test_spend_down_known_cases():
    flat = pd.Series([1.0] * 500, index=pd.date_range("1900-01-01", periods=500, freq="MS"))
    r = f.spend_down(flat, 0.05, 30)
    assert (r["lasted"] == 20).all() and (r["ending"].abs() < 1e-9).all()
    r = f.spend_down(flat, 0.10, 2, "flexible")
    assert abs(r["ending"].iloc[0] - 0.81) < 1e-9 and abs(r["lowest"].iloc[0] - 0.09) < 1e-9
    r = f.spend_down(flat, 0.10, 2, "smoothed")
    assert abs(r["lowest"].iloc[0] - (0.8 * 0.10 + 0.2 * 0.09)) < 1e-9


def test_ten_year_plan_known_case():
    r = f.ten_year_plan(12_000, 0, 0.10, savings=100, debt=1_200, debt_payment=100, growth=0, inflation=0, years=2)
    assert abs(r.loc[1, "net_worth"] - 1_300) < 1e-9 and abs(r.loc[2, "savings"] - 2_500) < 1e-9 and r.loc[2, "debt"] == 0


def test_life_table():
    import edu_data
    t = edu_data.life_table()
    assert list(t.index) == list(range(101)) and (t.loc[0] == 100_000).all()
    assert (t.diff().dropna() < 0).all().all()
    assert t.loc[90, "male"] == 20_201 and t.loc[90, "female"] == 31_379


def test_fake_check():
    b = f.fake_check(300, 2_000, 1_500, 10)
    assert b[0] == 300 and b[2] == 2_300 and b[9] == 800 and b[10] == b[21] == -1_200


def test_recruiting_levels():
    assert f.recruiting_levels(10, 1_000) == [1, 10, 100, 1_000, 10_000]


def test_fraud_figures_add_up():
    import edu_data
    d = edu_data.course_facts()["fraud"]
    assert sum(d["age_reports"]) == 1_177_005       # the total printed in the FTC report
    assert sum(v[0] for v in d["payment"].values()) == 475_905
    assert sum(v[0] for v in d["contact"].values()) + 148_288 == 1_509_002    # 148,288 = "other"


def test_crash_bill():
    assert f.crash_bill(10_000, 5_000, 4_000)["you"] == 19_000
    r = f.crash_bill(80_000, 30_000, 4_000, 50_000, 25_000, True, 500)
    assert r["you"] == 30_000 + 5_000 + 500 and r["insurer"] + r["you"] == r["total"]
    assert f.crash_bill(0, 0, 300, 50_000, 25_000, True, 500)["you"] == 300


def test_health_plan_cost():
    plan = dict(premium=1_000, deductible=2_000, coinsurance=0.2, out_of_pocket_max=5_000)
    assert f.health_plan_cost(0, **plan) == 1_000
    assert f.health_plan_cost(1_500, **plan) == 2_500
    assert abs(f.health_plan_cost(7_000, **plan) - 4_000) < 1e-9
    assert f.health_plan_cost(500_000, **plan) == 6_000


def test_health_spending_groups():
    g = f.health_spending_groups(147_071, 0.217, 0.497, 0.028)
    assert abs(g["share"].sum() - 1) < 1e-9 and g["people"].sum() == 100
    assert abs(g.loc["Highest 1", "average_bill"] - 147_071) < 1e-6
    assert g["average_bill"].is_monotonic_increasing


def test_annuity_payout():
    # everyone lives exactly two payments: $1 buys 50 cents twice at a 0% rate
    assert abs(f.annuity_payout(pd.Series({65: 10, 66: 10}), 65, 0.0) - 0.5) < 1e-9
    assert abs(f.annuity_payout(pd.Series({65: 10, 66: 5}), 65, 0.0) - 1 / 1.5) < 1e-9


def test_time_off_work():
    assert edu_finance.time_off_work(4, 3_300, 3_000)[-1] == -10_200
    assert edu_finance.time_off_work(4, 3_300, 3_000, 2_350, 1)[-1] == -3_150
    # a policy that hasn't started paying yet changes nothing
    assert edu_finance.time_off_work(3, 1_000, 500, 900, 3) == edu_finance.time_off_work(3, 1_000, 500)


def test_life_plan():
    f = edu_finance
    # with no interest or inflation, every dollar has to end up somewhere
    income, costs = [3_000, 1_000, 2_500] * 40, [2_000] * 120
    borrow = [300] * 24 + [0] * 96
    free = dict(card_rate=0, loan_rate=1e-9, inflation=0)
    t = f.life_plan(income, costs, borrow=borrow, repay_from=24, cash=500, card=900, **free)
    last = t.iloc[-1]
    worth = last.cash + t.invested.sum() - last.card - last.loan
    assert abs(worth - (500 - 900 + sum(income) - sum(costs) )+ sum(borrow)) < 0.01
    assert (t[["cash", "card", "loan", "invested"]] >= -1e-9).all().all()
    # steps happen in order: starter fund, then card, then full fund, then investing
    t = f.life_plan([2_500] * 24, [2_000] * 24, card=1_000, **free)
    assert t.cash[2] == 950 and t.card[2] == 950      # two $25 minimum payments, the rest to savings
    assert t[t.invested > 0].cash.min() == 6_000 and t[t.invested > 0].card.max() == 0
    # sticking to half the plan saves half as much
    assert f.life_plan([2_500] * 2, [2_000] * 2, stick=0.5, **free).cash[2] == 500
    # a shortfall uses savings first, then the card
    t = f.life_plan([0] * 2, [1_000] * 2, cash=1_500, **free)
    assert t.cash[2] == 0 and t.card[2] == 500
    # a 10-year loan is gone after 120 payments, with inflation or without
    t = f.life_plan([3_000] * 132, [1_000] * 132, borrow=[500] * 12 + [0] * 120, repay_from=12)
    assert t.loan[131] > 1 and abs(t.loan[132]) < 0.01


if __name__ == "__main__":
    tests = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for t in tests:
        t()
    print(f"{len(tests)} tests passed")
