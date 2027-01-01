"""Tests for edu_tax.py. Run with:  python -m pytest tests
(or without pytest:  python tests/test_edu_tax.py)

Two kinds of tests:
* "golden" tests use amounts worked by hand from the 2026 figures. They load
  tax_params_2026.json explicitly, so they never need updating (keep that file).
* rule tests (take-home never falls, the $400 threshold, ...) run against
  EVERY tax_params file, including the newest one, so a typo in next year's
  figures shows up here.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import edu_tax  # noqa: E402

P = edu_tax.load_tax_params(2026)          # golden tests: 2026 figures, worked by hand
ALL_YEARS = sorted({2026, edu_tax.latest_tax_year()})


def close(a, b, tol=0.01):
    return math.isclose(a, b, abs_tol=tol)


def test_federal_brackets_by_hand():
    # 10% of 12,400 + 12% of (50,400 - 12,400)
    assert close(edu_tax.bracket_tax(50_400, P.brackets), 1_240 + 4_560)
    assert close(edu_tax.bracket_tax(0, P.brackets), 0)


def test_full_time_20_an_hour_in_maine():
    r = edu_tax.tax_return(w2_wages=41_600, state="ME", p=P)
    # federal taxable 41,600 - 16,100 = 25,500 -> 1,240 + 12% of 13,100
    assert close(r["federal_income_tax"], 1_240 + 1_572)
    assert close(r["social_security"], 41_600 * 0.062)
    assert close(r["medicare"], 41_600 * 0.0145)
    # Maine taxable 41,600 - 15,700 - 5,300 = 20,600 at 5.8%
    assert close(r["state_income_tax"], 20_600 * 0.058)


def test_new_hampshire_has_no_income_tax():
    for year in ALL_YEARS:
        P = edu_tax.load_tax_params(year)
        assert edu_tax.tax_return(w2_wages=60_000, state="NH", p=P)["state_income_tax"] == 0


def test_social_security_stops_at_wage_base():
    r = edu_tax.tax_return(w2_wages=250_000, p=P)
    assert close(r["social_security"], 11_439.00)  # SSA: max 2026 employee OASDI tax


def test_401k_lowers_income_tax_but_not_fica():
    for year in ALL_YEARS:
        P = edu_tax.load_tax_params(year)
        a = edu_tax.tax_return(w2_wages=50_000, p=P)
        b = edu_tax.tax_return(w2_wages=50_000, pretax_401k=5_000, p=P)
        assert b["federal_income_tax"] < a["federal_income_tax"]
        assert close(b["social_security"], a["social_security"])


def test_health_premium_lowers_fica_too():
    for year in ALL_YEARS:
        P = edu_tax.load_tax_params(year)
        a = edu_tax.tax_return(w2_wages=50_000, p=P)
        b = edu_tax.tax_return(w2_wages=50_000, pretax_health=2_000, p=P)
        assert close(a["social_security"] - b["social_security"], 2_000 * P.ss_rate)


def test_self_employment_tax_by_hand():
    se = edu_tax.self_employment_tax(50_000, P)
    base = 50_000 * 0.9235
    assert close(se["total"], base * 0.153)
    assert close(se["deductible_half"], base * 0.153 / 2)


def test_self_employment_tax_400_threshold():
    for year in ALL_YEARS:
        P = edu_tax.load_tax_params(year)
        assert edu_tax.self_employment_tax(430, P)["total"] == 0      # 430 * 0.9235 < 400
        assert edu_tax.self_employment_tax(440, P)["total"] > 0       # 440 * 0.9235 >= 400


def test_wage_base_shared_between_w2_and_self_employment():
    se = edu_tax.self_employment_tax(50_000, P, w2_wages=184_500)
    assert se["social_security"] == 0
    assert se["medicare"] > 0


def test_qbi_capped_at_20_percent_of_taxable_income():
    assert close(edu_tax.qbi_deduction(50_000, 10_000, P), 2_000)
    assert close(edu_tax.qbi_deduction(10_000, 50_000, P), 2_000)


def test_teen_summer_job_owes_no_income_tax():
    r = edu_tax.tax_return(w2_wages=4_000, dependent=True, state="ME", p=P)
    assert r["federal_income_tax"] == 0
    assert r["state_income_tax"] == 0
    assert close(r["social_security"] + r["medicare"], 4_000 * 0.0765)


def test_teen_babysitter_owes_se_tax_but_no_income_tax():
    r = edu_tax.tax_return(se_profit=3_000, dependent=True, p=P)
    assert r["federal_income_tax"] == 0
    assert close(r["self_employment_tax"], 3_000 * 0.9235 * 0.153)


def test_raise_never_lowers_take_home():
    for year in ALL_YEARS:
        P = edu_tax.load_tax_params(year)
        for state in ("ME", "NH"):
            previous = -1.0
            for wages in range(0, 400_001, 250):
                take_home = edu_tax.tax_return(w2_wages=wages, state=state, p=P)["take_home"]
                assert take_home >= previous, (state, wages)
                previous = take_home


def test_more_profit_never_lowers_take_home():
    for year in ALL_YEARS:
        P = edu_tax.load_tax_params(year)
        previous = -1.0
        for profit in range(0, 300_001, 250):
            take_home = edu_tax.tax_return(se_profit=profit, p=P)["take_home"]
            assert take_home >= previous, profit
            previous = take_home


def test_paycheck_adds_up():
    for year in ALL_YEARS:
        P = edu_tax.load_tax_params(year)
        s = edu_tax.paycheck(41_600, periods=26, pretax_401k_pct=0.05, health_per_paycheck=50, p=P)
        assert close(s.drop("Take-home pay").sum(), s["Take-home pay"])
        full = edu_tax.tax_return(w2_wages=41_600, pretax_401k=2_080, pretax_health=1_300, p=P)
        assert close(s["Take-home pay"] * 26, full["take_home"])


def test_summer_job_withholding_exceeds_tax_owed():
    wh = edu_tax.withholding_per_paycheck(800, periods=26, p=P)  # annualizes to $20,800
    assert wh["federal_income_tax"] > 0


def test_estimated_taxes_first_year_and_small_balances():
    for year in ALL_YEARS:
        P = edu_tax.load_tax_params(year)
        assert edu_tax.estimated_tax_schedule(5_000, prior_year_tax=0, p=P)["payment"].sum() == 0
        assert edu_tax.estimated_tax_schedule(900, p=P)["payment"].sum() == 0
        sched = edu_tax.estimated_tax_schedule(10_000, prior_year_tax=8_000, prior_year_agi=60_000, p=P)
        assert close(sched["payment"].sum(), 8_000)          # 100% of last year < 90% of this year
        assert len(sched) == 4


def test_breakeven_rate_beats_salary_hourly():
    for year in ALL_YEARS:
        P = edu_tax.load_tax_params(year)
        rate = edu_tax.breakeven_hourly_rate(50_000, benefits_value=8_000, billable_hours=1_000, p=P)
        assert rate > 50_000 / 2_080
        # check it actually matches
        target = edu_tax.tax_return(w2_wages=50_000, p=P)["take_home"] + 8_000
        got = edu_tax.tax_return(se_profit=rate * 1_000, p=P)["take_home"]
        assert close(got, target, tol=1.0)


def test_tax_file_matches_its_year():
    # Catches a copied file whose "year" or due dates weren't updated
    for year in ALL_YEARS:
        P = edu_tax.load_tax_params(year)
        assert P.year == year
        dates = P.estimated["due_dates"]
        assert [d[:4] for d in dates] == [str(year)] * 3 + [str(year + 1)], dates
        assert all(P.brackets[i][0] < P.brackets[i + 1][0] for i in range(len(P.brackets) - 1))


def test_interest_tax_rates_by_hand():
    # $41,600 wages: federal taxable 25,500 is in the 12% bracket; Maine taxable 20,600 is in the 5.8% bracket
    r = edu_tax.interest_tax_rates(41_600, "ME", p=P)
    assert close(r["federal"], 0.12, 1e-9) and close(r["state"], 0.058, 1e-9)
    assert edu_tax.interest_tax_rates(41_600, "NH", p=P)["state"] == 0


def test_tax_on_sale():
    p = edu_tax.load_tax_params(2026)
    # long-term gain that stays inside the 0% bracket
    assert edu_tax.tax_on_sale(40_000, 5_000, True, p) == 0
    # unused standard deduction covers a short-term gain
    assert edu_tax.tax_on_sale(0, 16_100, False, p) == 0
    # $30,000 wages: taxable 13,900, so a short-term gain is taxed at 12%
    assert abs(edu_tax.tax_on_sale(30_000, 1_000, False, p) - 120) < 1e-9
    # long-term gain straddling the top of the 0% bracket (wages leave 1,000 of room)
    assert abs(edu_tax.tax_on_sale(16_100 + 48_450, 3_000, True, p) - 0.15 * 2_000) < 1e-9


def test_deduction_and_credit():
    p = edu_tax.load_tax_params(2026)
    r = edu_tax.deduction_and_credit_value(100_000, 1_000, p)
    assert abs(r["deduction"] - 220) < 1e-9 and r["credit"] == 1_000
    low = edu_tax.deduction_and_credit_value(20_000, 1_000, p)
    assert abs(low["credit"] - 390) < 1e-9 and abs(low["deduction"] - 100) < 1e-9


if __name__ == "__main__":
    tests = [(n, f) for n, f in globals().items() if n.startswith("test_")]
    for name, fn in tests:
        fn()
        print("ok  ", name)
    print(f"{len(tests)} tests passed")
