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


# ---------------------------------------------------------------------------
# Compounding, loans, and replaying history (Unit 4; reused by later units)
# ---------------------------------------------------------------------------
def monthly_plan(years_before: float, years_paying: float, years_after: float, amount: float):
    """Monthly contributions: nothing, then ``amount`` a month, then nothing.

    Someone who invests $50 a month from 18 to 28 and holds until 65 is
    ``monthly_plan(0, 10, 37, 50)``.
    """
    import numpy as np

    return np.repeat([0.0, float(amount), 0.0],
                     [round(12 * y) for y in (years_before, years_paying, years_after)])


def grow_contributions(contributions, annual_return: float):
    """Balance at the end of each month at a steady yearly return.

    Each contribution goes in at the START of its month. ``annual_return`` is a
    decimal, and is what you earn over a full year (an APY).
    """
    import numpy as np

    growth = (1 + annual_return) ** (1 / 12)
    balance, path = 0.0, []
    for c in contributions:
        balance = (balance + c) * growth
        path.append(balance)
    return np.array(path)


def replay_history(index: pd.Series, contributions) -> pd.Series:
    """Run one saving plan through every stretch of history that is long enough.

    ``index`` is a monthly total-return index (inflation-adjusted, to get answers
    in today's buying power). ``contributions[m]`` is invested at month ``m`` of
    the plan, and the result is measured one month after the last entry. For a
    single deposit held 10 years, use ``[1000] + [0] * 119``.

    Returns the ending value for every possible starting month. Neighboring
    starting months share most of their history, so they are NOT independent
    tries. Empty if history is shorter than the plan.
    """
    import numpy as np

    contributions = np.asarray(contributions, dtype=float)
    values = index.to_numpy(dtype=float)
    months = len(contributions)
    starts = len(values) - months
    if months == 0:
        raise ValueError("contributions is empty")
    if starts <= 0:
        return pd.Series(dtype=float, index=index.index[:0])
    # Shares bought by each plan = sum of contribution / price over its months
    shares = np.correlate(1 / values[:-1], contributions, mode="valid")
    return pd.Series(shares * values[months:], index=index.index[:starts])


def loan_payment(principal: float, apr: float, months: int) -> float:
    """Fixed monthly payment on a loan. ``apr`` is a decimal (0.07 for 7%)."""
    rate = apr / 12
    if rate == 0:
        return principal / months
    return principal * rate / (1 - (1 + rate) ** -months)


def loan_schedule(principal: float, apr: float, months: int, extra: float = 0.0) -> pd.DataFrame:
    """Month-by-month loan: payment, interest, principal paid, balance left.

    ``extra`` is paid on top of the regular payment every month, so the loan can
    end early."""
    regular = loan_payment(principal, apr, months)
    rows, balance = [], float(principal)
    for month in range(1, months + 1):
        interest = balance * apr / 12
        paid = min(balance, regular + extra - interest)
        if month == months:
            paid = balance  # clears any leftover from rounding
        balance -= paid
        rows.append({"month": month, "payment": interest + paid, "interest": interest,
                     "principal": paid, "balance": balance})
        if balance < 0.005:
            break
    return pd.DataFrame(rows).set_index("month")


# ---------------------------------------------------------------------------
# Credit cards and short-term loans (Unit 5)
# ---------------------------------------------------------------------------
def minimum_payment(balance: float, apr: float, percent: float = 0.01, floor: float = 25.0) -> float:
    """A common minimum payment: ``percent`` of the balance plus this month's
    interest, but at least ``floor`` (or the whole balance, if that's less)."""
    interest = balance * apr / 12
    return min(balance + interest, max(floor, balance * percent + interest))


def card_payoff(balance: float, apr: float, payment: float | None = None, percent: float = 0.01,
                floor: float = 25.0, max_months: int = 1200) -> pd.DataFrame:
    """Pay down a credit card with no new purchases, month by month.

    With ``payment`` it pays that fixed amount; without it, it pays only the
    minimum, which shrinks as the balance does. Interest is added monthly (real
    cards add it daily, which costs slightly more).

    ``.attrs["paid_off"]`` is False if the payment never covers the interest;
    the table then stops after the first month.
    """
    if payment is not None and payment <= balance * apr / 12:
        interest = balance * apr / 12
        out = pd.DataFrame([{"month": 1, "payment": payment, "interest": interest,
                             "balance": balance + interest - payment}]).set_index("month")
        out.attrs["paid_off"] = False
        return out
    rows = []
    while balance > 0.005 and len(rows) < max_months:
        interest = balance * apr / 12
        due = minimum_payment(balance, apr, percent, floor) if payment is None else payment
        paid = min(balance + interest, due)
        balance += interest - paid
        rows.append({"month": len(rows) + 1, "payment": paid, "interest": interest, "balance": balance})
    out = pd.DataFrame(rows, columns=["month", "payment", "interest", "balance"]).set_index("month")
    out.attrs["paid_off"] = balance <= 0.005
    return out


def fee_as_apr(fee: float, borrowed: float, days: float) -> float:
    """Turn a flat fee into a yearly rate (APR), as a decimal.

    $15 on $100 for 14 days -> 3.91, or 391%."""
    return fee / borrowed * 365 / days


# ---------------------------------------------------------------------------
# Risk and reward (Unit 9)
# ---------------------------------------------------------------------------
def mix_index(stocks: pd.Series, bonds: pd.Series, stock_share: float) -> pd.Series:
    """Index for a stock/bond mix, put back to ``stock_share`` every month."""
    both = pd.concat([stocks, bonds], axis=1, join="inner")
    changes = both.pct_change().fillna(0)
    return (1 + stock_share * changes.iloc[:, 0] + (1 - stock_share) * changes.iloc[:, 1]).cumprod()


def hold_outcomes(index: pd.Series, years: int) -> pd.Series:
    """What $1 became after ``years``, for every possible starting month.

    Neighboring starting months overlap, so they are not independent tries."""
    return (index.shift(-12 * years) / index).dropna()


def crashes(index: pd.Series, drop: float = 0.3) -> pd.DataFrame:
    """Every fall of at least ``drop`` from a high point until the old high is
    reached again. ``recovered`` is blank if that hasn't happened yet."""
    high = index.cummax()
    rows = []
    for _, spell in index.groupby(high.ne(high.shift()).cumsum()):
        # each spell starts at a new high and lasts until the next one
        fall = 1 - spell.min() / spell.iloc[0]
        if fall >= drop:
            after = index.index[index.index > spell.index[-1]]
            end = after[0] if len(after) else pd.NaT
            rows.append({"peak": spell.index[0], "bottom": spell.idxmin(), "recovered": end, "fall": fall,
                         "years_to_recover": (end - spell.index[0]).days / 365.25})
    return pd.DataFrame(rows, columns=["peak", "bottom", "recovered", "fall", "years_to_recover"])


def expected_profit(stake: float, win_chance: float, win_profit: float) -> float:
    """Average profit per bet: win ``win_profit`` or lose ``stake``."""
    return win_chance * win_profit - (1 - win_chance) * stake


def simulate_bets(bets: int, stake: float, win_chance: float, win_profit: float,
                  people: int = 1000, seed: int = 0):
    """Total profit for each of many people who each place the same ``bets``."""
    import numpy as np

    wins = np.random.default_rng(seed).binomial(bets, win_chance, size=people)
    return wins * win_profit - (bets - wins) * stake


# ---------------------------------------------------------------------------
# College and cars (Unit 7)
# ---------------------------------------------------------------------------
def standard_plan_years(balance: float, tiers) -> int:
    """Length of the federal Tiered Standard plan. ``tiers`` is a list of
    [balance must be under this, years]; the last limit is None."""
    return next(years for limit, years in tiers if limit is None or balance < limit)


def rap_payment(agi: float, dependents: int = 0) -> float:
    """Monthly payment on the federal Repayment Assistance Plan (RAP).

    Income of $10,000 or less pays $10. Above that, 1% of income up to $20,000,
    2% up to $30,000, and so on to 10% above $100,000, divided by 12, minus $50
    per dependent, and never less than $10."""
    import math

    if agi <= 10_000:
        return 10.0
    share = min(10, math.ceil(agi / 10_000) - 1) / 100
    return max(10.0, agi * share / 12 - 50 * dependents)


def rap_schedule(balance: float, apr: float, agi: float, raise_rate: float = 0.03,
                 dependents: int = 0) -> pd.DataFrame:
    """Repay a loan on RAP, one row per year.

    Interest the payment doesn't cover is waived. If less than $50 of principal
    is paid in a month, the government tops it up to $50 (or to the size of the
    payment, if smaller). Anything left after 30 years is forgiven and reported
    in ``.attrs["forgiven"]``. Income rises by ``raise_rate`` each year."""
    rows, balance = [], float(balance)
    for year in range(1, 31):
        due = rap_payment(agi * (1 + raise_rate) ** (year - 1), dependents)
        paid = months = 0
        for _ in range(12):
            interest = balance * apr / 12
            payment = min(due, balance + interest)
            principal = max(0.0, payment - interest)
            principal = max(principal, min(50.0, payment))
            balance = max(0.0, balance - principal)
            paid += payment
            months += 1
            if balance < 0.005:
                break
        rows.append({"year": year, "monthly_payment": due, "paid": paid, "months": months, "balance": balance})
        if balance < 0.005:
            break
    out = pd.DataFrame(rows).set_index("year")
    out.attrs["forgiven"] = balance if balance >= 0.005 else 0.0
    return out


def career_path(years_in_school: float, cost_per_year: float, start_pay: float, later_pay: float,
                horizon: int = 20, school_pay: float = 0.0):
    """Running total of pay minus college costs at the end of each year.

    While in school you pay ``cost_per_year`` and earn ``school_pay``. After
    that, pay moves evenly from ``start_pay`` in the first year to ``later_pay``
    in the fifth, then stays there. No taxes, loan interest, or inflation."""
    import numpy as np

    totals, total = [0.0], 0.0
    for year in range(horizon):
        if year < years_in_school:
            total += school_pay - cost_per_year
        else:
            worked = min(year - years_in_school, 4)
            total += start_pay + (later_pay - start_pay) * worked / 4
        totals.append(total)
    return np.array(totals)


def car_cost(price: float, down: float, apr: float, months: int, yearly_costs: float,
             years: int, value_lost_per_year: float) -> dict:
    """Total cost of owning a car for ``years``, then selling it.

    Cost = price paid + loan interest over those years + yearly costs - what the
    car is worth at the end. Any loan balance left is paid off at the sale."""
    interest = 0.0
    if price > down:
        interest = loan_schedule(price - down, apr, months)["interest"].iloc[:12 * years].sum()
    worth = price * (1 - value_lost_per_year) ** years
    parts = {"Value lost": price - worth, "Loan interest": interest, "Insurance, gas, and repairs": yearly_costs * years}
    return {**parts, "Total": sum(parts.values()), "Worth at the end": worth}


# ---------------------------------------------------------------------------
# Diversification and fees (Unit 10)
# ---------------------------------------------------------------------------
def after_fee(index: pd.Series, fee: float) -> pd.Series:
    """A monthly total-return index after a yearly fee (0.01 = 1%), taken out a
    little every month."""
    import numpy as np

    return index * (1 - fee) ** (np.arange(len(index)) / 12)


def simulate_stock_picks(picks: int, years: int = 20, stocks: int = 500, people: int = 1000,
                         market_return: float = 0.07, market_swing: float = 0.16,
                         own_swing: float = 0.40, seed: int = 0) -> dict:
    """A made-up stock market, to show what owning more stocks does.

    Every stock has the same expected return (``market_return``), shares the
    market's ups and downs (``market_swing``), and has its own luck on top
    (``own_swing``). Each person splits $1 evenly among ``picks`` random stocks
    and holds them. Each person gets their own version of the market.

    Returns arrays of ending values: ``picks``, ``market`` (owning every stock
    equally), and ``one_stock`` (a single typical stock per person)."""
    import numpy as np

    rng = np.random.default_rng(seed)
    swing = np.sqrt(years)
    mine, market, single = np.empty(people), np.empty(people), np.empty(people)
    for i in range(people):
        shared = np.log(1 + market_return) * years - market_swing ** 2 / 2 * years + market_swing * swing * rng.standard_normal()
        own = -own_swing ** 2 / 2 * years + own_swing * swing * rng.standard_normal(stocks)
        values = np.exp(shared + own)
        mine[i], market[i], single[i] = values[:picks].mean(), values.mean(), values[0]   # stocks are in random order
    return {"picks": mine, "market": market, "one_stock": single}


def without_months(index: pd.Series, best: int = 0, worst: int = 0) -> float:
    """Growth of $1 if you missed the ``best`` and/or ``worst`` months."""
    change = index.pct_change().dropna()
    skip = change.nlargest(best).index.union(change.nsmallest(worst).index)
    return float((1 + change.drop(skip)).prod())


def employer_match(salary: float, contribute: float, match_rate: float, match_up_to: float) -> dict:
    """One year of a workplace plan. Rates are decimals: a "50% match on the
    first 6% of pay" is ``match_rate=0.5, match_up_to=0.06``."""
    return {"you": salary * contribute,
            "employer": salary * min(contribute, match_up_to) * match_rate,
            "most_available": salary * match_up_to * match_rate}


def taxable_account(yearly: float, years: int, real_return: float = 0.06, inflation: float = 0.025,
                    dividend_yield: float = 0.015, turnover: float = 0.0,
                    dividend_tax: float = 0.15, gains_tax: float = 0.15, final_tax: float | None = None) -> float:
    """After-tax value, in today's dollars, of an ordinary brokerage account.

    ``yearly`` (today's dollars, rising with inflation) goes in at the start of
    each year. Taxes apply to NOMINAL dividends and gains, as they do in real
    life. ``turnover`` is the share of the account sold and rebought each year.
    Cost basis is tracked as one average for the whole account, and everything
    left is sold at the end and taxed at ``final_tax`` (default ``gains_tax``).
    """
    final_tax = gains_tax if final_tax is None else final_tax
    price_growth = (1 + real_return) * (1 + inflation) - 1 - dividend_yield
    balance = basis = 0.0
    for year in range(years):
        deposit = yearly * (1 + inflation) ** year
        balance, basis = balance + deposit, basis + deposit
        kept_dividends = balance * dividend_yield * (1 - dividend_tax)
        balance = balance * (1 + price_growth) + kept_dividends
        basis += kept_dividends
        gain = turnover * (balance - basis)
        balance -= gain * gains_tax
        basis += gain * (1 - gains_tax)
    return (balance - final_tax * (balance - basis)) / (1 + inflation) ** years


def compare_accounts(pretax_yearly: float, years: int, tax_now: float, tax_later: float,
                     real_return: float = 0.06, **taxable) -> dict:
    """Spendable money, in today's dollars, from the same slice of pay in three accounts.

    Traditional: no tax now, all withdrawals taxed at ``tax_later``. Roth and
    taxable: taxed at ``tax_now`` first, so less goes in. ``taxable`` passes
    extra settings to ``taxable_account``.
    """
    growth = sum((1 + real_return) ** n for n in range(1, years + 1))
    after_tax = pretax_yearly * (1 - tax_now)
    return {"Roth": after_tax * growth,
            "Traditional": pretax_yearly * growth * (1 - tax_later),
            "Taxable": taxable_account(after_tax, years, real_return, **taxable)}


def rent_or_buy(price: float, rent: float, years: int, down: float = 0.10, mortgage_rate: float = 0.07,
                home_growth: float = 0.035, rent_growth: float = 0.03, invest_return: float = 0.085,
                inflation: float = 0.025, property_tax: float = 0.011, upkeep: float = 0.01,
                insurance: float = 0.005, renters_insurance: float = 200, buy_cost: float = 0.03,
                sell_cost: float = 0.06, pmi: float = 0.006, loan_years: int = 30,
                renter_saves: float = 1.0) -> pd.DataFrame:
    """Wealth of a buyer and a renter with identical budgets, year by year.

    The renter invests the down payment and closing costs. After that, whoever
    has the cheaper month invests the difference. ``buyer`` assumes selling at
    the end of that year. Yearly rates are decimals and NOT adjusted for
    inflation; wealth is in today's dollars. ``renter_saves`` is the share of any
    monthly savings the renter really invests (the rest is spent). Mortgage insurance (``pmi``) stops
    once the loan is 80% of the purchase price. Leaves out income taxes.
    """
    loan = price * (1 - down)
    payment = loan_payment(loan, mortgage_rate, loan_years * 12)
    grow = (1 + invest_return) ** (1 / 12)
    renter, buyer_side, balance, rows = price * (down + buy_cost), 0.0, loan, []
    for m in range(years * 12):
        if m == loan_years * 12:
            payment = 0.0
        y = m // 12
        value = price * (1 + home_growth) ** (m / 12)
        own = (payment + value * (property_tax + upkeep + insurance) / 12
               + (loan * pmi / 12 if balance > 0.8 * price + 1e-9 else 0.0))
        rent_now = rent * (1 + rent_growth) ** y + renters_insurance / 12 * (1 + inflation) ** y
        renter = (renter + renter_saves * max(0.0, own - rent_now)) * grow
        buyer_side = (buyer_side + max(0.0, rent_now - own)) * grow
        balance = max(0.0, balance * (1 + mortgage_rate / 12) - payment)
        if m % 12 == 11:
            sale = price * (1 + home_growth) ** (y + 1) * (1 - sell_cost) - balance
            real = (1 + inflation) ** (y + 1)
            rows.append({"year": y + 1, "buyer": (sale + buyer_side) / real, "renter": renter / real,
                         "own_cost": own, "rent_cost": rent_now})
    return pd.DataFrame(rows).set_index("year")


def claiming_factor(age: float, full_age: float = 67) -> float:
    """Share of the full Social Security benefit for starting at ``age`` (62-70)."""
    if not 62 <= age <= 70:
        raise ValueError("Social Security retirement benefits start between 62 and 70.")
    months = round((full_age - age) * 12)
    if months <= 0:
        return 1 - months * 0.08 / 12
    return 1 - min(months, 36) * 5 / 900 - max(0, months - 36) * 5 / 1200


def social_security(earnings: float, years_worked: int, rules: dict, claim_age: float = 67) -> float:
    """Estimated monthly retirement benefit, in today's dollars.

    Assumes the same wage-adjusted ``earnings`` in every year worked. The
    formula averages the best 35 years, so missing years count as zero. Needs
    40 credits (up to 4 a year). ``rules``: bend_points, rates, wage_base, credit.
    """
    credits = min(4, int(earnings // rules["credit"])) * years_worked
    if credits < 40:
        return 0.0
    average = min(earnings, rules["wage_base"]) * min(years_worked, 35) / 35 / 12
    first, second = rules["bend_points"]
    r1, r2, r3 = rules["rates"]
    full = r1 * min(average, first) + r2 * max(0.0, min(average, second) - first) + r3 * max(0.0, average - second)
    return full * claiming_factor(claim_age)


def spend_down(index: pd.Series, rate: float, years: int = 30, rule: str = "fixed", smoothing: float = 0.2) -> pd.DataFrame:
    """Replay retirement withdrawals through every starting month in history.

    Starts with $1 (today's buying power) and takes money out at the start of
    each year. ``rule``:
      fixed     ``rate`` of the STARTING balance every year, adjusted for inflation
      flexible  ``rate`` of whatever is left
      smoothed  80% last year's spending + 20% the flexible amount (a simple
                version of how some college endowments decide)
    Returns, per starting month: ending balance, years fully paid, and the
    lowest and average yearly spending.
    """
    import numpy as np

    values = index.to_numpy(dtype=float)
    starts = len(values) - 12 * years
    if starts <= 0:
        return pd.DataFrame(columns=["ending", "lasted", "lowest", "average"], dtype=float)
    wealth, last = np.ones(starts), np.full(starts, float(rate))
    lasted, lowest, total = np.zeros(starts), np.full(starts, np.inf), np.zeros(starts)
    for y in range(years):
        if rule == "fixed":
            want = np.full(starts, float(rate))
        elif rule == "flexible":
            want = rate * wealth
        elif rule == "smoothed":
            want = last if y == 0 else (1 - smoothing) * last + smoothing * rate * wealth
        else:
            raise ValueError("rule must be fixed, flexible or smoothed")
        spend = np.minimum(want, wealth)
        lasted += spend >= want - 1e-12
        lowest, total, last = np.minimum(lowest, spend), total + spend, spend
        at = np.arange(starts) + 12 * y
        wealth = (wealth - spend) * values[at + 12] / values[at]
    return pd.DataFrame({"ending": wealth, "lasted": lasted, "lowest": lowest, "average": total / years}, index=index.index[:starts])


def ten_year_plan(pay: float, raise_rate: float, save_rate: float, match: float = 0.0, savings: float = 0.0,
                  debt: float = 0.0, debt_rate: float = 0.0, debt_payment: float = 0.0,
                  growth: float = 0.07, inflation: float = 0.025, years: int = 10) -> pd.DataFrame:
    """A simple year-by-year plan: savings, debt, and net worth in today's dollars.

    ``save_rate`` and ``match`` are shares of pay. ``debt_payment`` is monthly;
    once the debt is gone, nothing extra is assumed to be saved.
    """
    rows, balance = [], debt
    month_growth = (1 + growth) ** (1 / 12)
    for y in range(years + 1):
        real = (1 + inflation) ** y
        rows.append({"year": y, "savings": savings / real, "debt": balance / real, "net_worth": (savings - balance) / real})
        for _ in range(12):
            savings = (savings + pay * (save_rate + match) / 12) * month_growth
            balance = max(0.0, balance * (1 + debt_rate / 12) - debt_payment)
        pay *= 1 + raise_rate
    return pd.DataFrame(rows).set_index("year")


def fake_check(balance: float, check: float, sent: float, bounce_day: int, days: int = 21) -> pd.Series:
    """Bank balance by day in a fake-check scam. The check is deposited on day 1,
    the money is sent to the scammer on day 3, and the bank takes the check back
    on ``bounce_day`` (4 or later)."""
    path = []
    for day in range(days + 1):
        path.append(balance + (check if 1 <= day < bounce_day else 0) - (sent if day >= 3 else 0))
    return pd.Series(path)


def recruiting_levels(recruits: int, population: float) -> list:
    """Size of each level when everyone must recruit ``recruits`` new people,
    until a level would need more people than ``population``."""
    if recruits < 2:
        raise ValueError("recruits must be at least 2")
    levels = [1]
    while levels[-1] <= population:
        levels.append(levels[-1] * recruits)
    return levels


def crash_bill(injury: float, other_car: float, own_car: float, injury_limit: float = 0.0,
               property_limit: float = 0.0, collision: bool = False, deductible: float = 500.0) -> dict:
    """Who pays after a crash that is your fault and injures one other person.

    Liability insurance pays others up to its limits. Collision pays for your
    own car above the deductible. Everything else is on you."""
    paid = min(injury, injury_limit) + min(other_car, property_limit)
    if collision:
        paid += max(0.0, own_car - deductible)
    total = injury + other_car + own_car
    return {"total": total, "insurer": paid, "you": total - paid}


def health_plan_cost(bill: float, premium: float, deductible: float, coinsurance: float, out_of_pocket_max: float,
                     employer_hsa: float = 0.0) -> float:
    """What a year costs you: premium plus your share of covered bills, minus
    any money the employer puts in your HSA. You pay everything up to the
    deductible, then ``coinsurance`` of the rest, up to the yearly maximum."""
    share = min(bill, deductible) + coinsurance * max(0.0, bill - deductible)
    return premium + min(share, out_of_pocket_max) - employer_hsa


def health_spending_groups(top1_mean: float, top1_share: float, top5_share: float, bottom50_share: float) -> pd.DataFrame:
    """100 typical people sorted by yearly health spending, in four groups whose
    averages match the published shares of total spending."""
    average = 0.01 * top1_mean / top1_share
    groups = [("Lowest 50", 50, bottom50_share), ("Next 45", 45, 1 - bottom50_share - top5_share),
              ("Next 4", 4, top5_share - top1_share), ("Highest 1", 1, top1_share)]
    return pd.DataFrame([{"group": g, "people": n, "average_bill": average * share / (n / 100), "share": share}
                         for g, n, share in groups]).set_index("group")


def annuity_payout(survivors: pd.Series, age: int, real_rate: float, fee: float = 0.0) -> float:
    """Yearly income for life, per $1, starting right away at ``age``.

    ``survivors`` counts how many people reach each age. Payments keep up with
    inflation. ``fee`` is the share the insurer keeps."""
    alive = survivors.loc[age:] / survivors.loc[age]
    value = sum(a / (1 + real_rate) ** n for n, a in enumerate(alive))
    return (1 - fee) / value


def time_off_work(months: int, monthly_costs: float, savings: float,
                  monthly_benefit: float = 0.0, waiting_months: int = 0) -> list:
    """Savings left at the start and after each month with no earnings.

    A disability policy pays ``monthly_benefit`` for each month after the
    waiting period. A negative number is money the person would have to
    borrow or find somewhere else.
    """
    left = [savings]
    for month in range(1, months + 1):
        left.append(left[-1] - monthly_costs + (monthly_benefit if month > waiting_months else 0))
    return left


# ---------------------------------------------------------------------------
# Capstone (Unit 13)
# ---------------------------------------------------------------------------
def life_plan(income, costs, retire=None, cash: float = 0.0, card: float = 0.0, card_rate: float = 0.22,
              borrow=None, loan_rate: float = 0.065, repay_from: int = 0, loan_tiers=((None, 10),),
              starter: float = 1000.0, fund_months: float = 3, stick: float = 1.0,
              inflation: float = 0.025) -> pd.DataFrame:
    """Follow the Money Steps month by month, in today's dollars.

    ``income`` (take-home pay), ``costs``, ``retire`` (money going into a
    workplace plan, match included) and ``borrow`` (new student loans) are
    monthly lists. Each month pays living costs and minimum payments first. What's
    left goes to the starter fund, then card debt, then the full emergency fund,
    then investing. A month that falls short uses savings, then a credit card.
    ``stick`` is the share of what's left that really goes to the plan; the rest
    gets spent.

    Student loans grow until month ``repay_from``, then follow the standard
    plan. Savings are assumed to just keep up with inflation. ``invested`` is the
    money added that month, before any growth.
    """
    months = len(income)
    retire = [0.0] * months if retire is None else retire
    borrow = [0.0] * months if borrow is None else borrow
    price = (1 + inflation) ** (1 / 12)
    loan = payment = 0.0
    rows = [{"cash": cash, "card": card, "loan": 0.0, "invested": 0.0, "fund_goal": fund_months * costs[0]}]
    for m in range(months):
        loan += borrow[m]
        if m == repay_from and loan > 0:
            payment = loan_payment(loan, loan_rate, 12 * standard_plan_years(loan, loan_tiers))
        loan *= (1 + loan_rate / 12) / price
        due = min(card + card * card_rate / 12, max(25.0, card * (0.01 + card_rate / 12)))
        card *= (1 + card_rate / 12) / price
        due = min(due, card)
        loan_due = min(loan, payment / price ** (m - repay_from + 1)) if m >= repay_from else 0.0
        loan -= loan_due
        card -= due
        left = income[m] - costs[m] - loan_due - due
        invest = 0.0
        goal = fund_months * costs[m]
        if left < 0:
            used = min(cash, -left)
            cash -= used
            card += -left - used
        else:
            left *= stick
            step = min(left, max(0.0, starter - cash))      # step 2
            cash, left = cash + step, left - step
            step = min(left, card)                          # step 4
            card, left = card - step, left - step
            step = min(left, max(0.0, goal - cash))         # step 5
            cash, left = cash + step, left - step
            invest = left                                   # step 6
        rows.append({"cash": cash, "card": card, "loan": loan, "invested": invest + retire[m], "fund_goal": goal})
    return pd.DataFrame(rows).rename_axis("month")
