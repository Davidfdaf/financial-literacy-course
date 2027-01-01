"""Generates Topics/unit_12_the_long_horizon.ipynb."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nbtools import Notebook, SETUP_CODE, colab_badge

FILE = "unit_12_the_long_horizon.ipynb"
nb = Notebook()

nb.md(rf"""
# Unit 12: Decisions that last for decades

{colab_badge(FILE)}

**In this notebook you will:**
1. Compare renting and buying a home near you
2. Estimate a Social Security benefit, and see what really happens if its savings run out
3. Find out how long people live, and why that changes the plan
4. Test how long retirement savings last
5. Build a 10-year projection for your persona

Run the **Setup** cell first, then move the sliders in ✏️ **YOUR NUMBERS**.
""")
nb.md("## Setup\nRun this cell first. You don't need to change it.")
nb.code(SETUP_CODE)
nb.md(r"""
## Where this fits: the Money Steps
This unit looks at where **step 6, invest for retirement**, leads, and at one of the biggest **step 7** goals: a home.
""")
nb.code(r"""
edu_course.show_money_steps(highlight=[6, 7])
""")
nb.md(r"""
## The question
People say, "Renting is throwing money away," and "Social Security won't be there for you." Both sound wise. Are they true?

Some key words:
* **Mortgage:** a loan to buy a home, usually paid over 30 years. If you stop paying, you can lose the home.
* **Down payment:** the part of the price you pay yourself on day one.
* **Equity:** the home's value minus what you still owe.
* **Closing costs:** fees to buy a home, on top of the down payment.
* **Social Security:** a program that pays monthly benefits to retired and disabled workers and their families. Workers and employers pay for it with each paycheck.
* **Claiming age:** the age you start your retirement benefit, from 62 to 70.
""")
nb.md(r"""
## Predict first
Double-click this cell, type your guesses, then press Shift + Enter.

1. You plan to move in 2 years. Which usually leaves you with more money, renting or buying? **My guess: \_\_\_\_**
2. Someone earns \$45,000 a year for 35 years. What share of that does Social Security replace at 67? **My guess: \_\_\_\_%**
3. If Social Security's retirement fund runs out and Congress does nothing, what share of benefits can still be paid? **My guess: \_\_\_\_%**
4. Out of 100 women who are 65, how many reach 90? **My guess: \_\_\_\_**
""")

nb.md(r"""
## Part 1: Rent or buy?
Owning and renting both have costs you never get back:

* **Renting:** the rent.
* **Owning:** mortgage **interest**, property tax, insurance, repairs, and the cost of buying and selling.

Only the part of a mortgage payment that pays down the loan builds equity. In the early years that's a small part (Unit 4).

**Make it a fair match.** The typical home for sale is usually bigger than the typical rental, so 100% and 100% tilts the result toward renting. To compare similar places, **raise the rent** (try 130%) or **lower the home price**.

### ✏️ YOUR NUMBERS
""")
nb.code(r"""
values, rents = edu_data.zillow_home_value(), edu_data.zillow_rent()
areas = [a for a in values.columns if a in rents.columns and pd.notna(values[a].iloc[-1]) and pd.notna(rents[a].iloc[-1])]
areas = ["United States"] + sorted((a for a in areas if a != "United States"), key=lambda a: (a[-2:] != "ME", a[-2:] != "NH", a))
mortgage_now = edu_data.fred("MORTGAGE30US")
HB = FACTS["home_buying"]

area = widgets.Dropdown(options=areas, value="Portland, ME", description="Area", **SLIDER)
price_pct = widgets.IntSlider(value=100, min=40, max=200, step=5, description="Home price (% of typical there)", **SLIDER)
rent_pct = widgets.IntSlider(value=100, min=40, max=200, step=5, description="Rent (% of typical there)", **SLIDER)
stay = widgets.IntSlider(value=7, min=1, max=30, description="Years you'll stay", **SLIDER)
down = widgets.IntSlider(value=10, min=3, max=100, description="Down payment (%)", **SLIDER)
rate = widgets.FloatSlider(value=round(float(mortgage_now.iloc[-1]), 2), min=2, max=12, step=0.05, description="Mortgage rate (%)", **SLIDER)
growth = widgets.FloatSlider(value=4, min=-3, max=8, step=0.5, description="Home prices grow (% a year)", **SLIDER)
invest = widgets.FloatSlider(value=7, min=0, max=10, step=0.5, description="Investments grow (% a year)", **SLIDER)
saves = widgets.IntSlider(value=100, min=0, max=100, step=10, description="Renter invests this % of savings", **SLIDER)
home_controls = dict(area=area, price_pct=price_pct, rent_pct=rent_pct, stay=stay, down=down, rate=rate, growth=growth, invest=invest, saves=saves)
display(widgets.VBox(list(home_controls.values())))

def rent_or_buy(area, price_pct, rent_pct, stay, down, rate, growth, invest, saves):
    price, rent = values[area].iloc[-1] * price_pct / 100, rents[area].iloc[-1] * rent_pct / 100
    tax = HB["property_tax"].get(area[-2:], 0.011)
    table = edu_finance.rent_or_buy(price, rent, 30, down=down / 100, mortgage_rate=rate / 100, home_growth=growth / 100, rent_growth=0.035,
                                    invest_return=invest / 100, property_tax=tax, renter_saves=saves / 100)
    return price, rent, table

def part1_home(**k):
    price, rent, t = rent_or_buy(**k)
    stay, down = k["stay"], k["down"]
    fig, (ax, bars) = plt.subplots(1, 2, figsize=(13, 4.8), gridspec_kw={"width_ratios": [1.5, 1]})
    ax.plot(t.index, t["buyer"], color=SERIES[0], linewidth=2.5, label="Buyer, if they sell that year")
    ax.plot(t.index, t["renter"], color=SERIES[1], linewidth=2.5, label="Renter")
    ax.axvline(stay, color="#191919", linestyle="--", linewidth=1.2)
    ax.axhline(0, color="gray", linewidth=0.8)
    ax.yaxis.set_major_formatter(kdollars)
    ax.set_xlim(1, 30)
    ax.set_xlabel(f"Years (dashed line = your {stay} year{'s' if stay > 1 else ''})")
    ax.legend(frameon=False, loc="upper left")
    ax.set_title("What each person ends up with", loc="left", fontweight="bold", fontsize=11)
    cost = [t["own_cost"].iloc[0], t["rent_cost"].iloc[0]]
    bars.bar(["Own", "Rent"], cost, color=[SERIES[0], SERIES[1]], width=0.55)
    for i, v in enumerate(cost):
        bars.text(i, v, money(v), ha="center", va="bottom", fontweight="bold")
    bars.set_ylim(0, max(cost) * 1.15)
    bars.yaxis.set_major_formatter(dollars)
    bars.grid(axis="x", visible=False)
    bars.set_title("Monthly cost in year 1, everything included", loc="left", fontweight="bold", fontsize=11)
    fig.text(0.01, -0.03, "Today's dollars. Both start with the same money and the same budget. Typical homes for sale are often bigger than typical rentals.", fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()
    b, r = t.loc[stay, "buyer"], t.loc[stay, "renter"]
    wins = t.index[t["buyer"] > t["renter"]]
    when = f"Buying first pulls ahead in **year {wins[0]}**." if len(wins) else "With these numbers, buying **doesn't pull ahead within 30 years**."
    display(Markdown(
        f"A typical home here at {k['price_pct']}% costs about **{money(price)}**, and rent at {k['rent_pct']}% is about **{money(rent)}** a month. "
        f"Buying takes **{money(price * (down / 100 + 0.03))}** up front (down payment plus about 3% closing costs).\n\n"
        f"After {stay} year{'s' if stay > 1 else ''}, the **{'buyer' if b > r else 'renter'}** is ahead by **{money(abs(b - r))}**. {when}"))

display(widgets.interactive_output(part1_home, home_controls))
""")
nb.code(r"""
prices, cpi, rent_index = (edu_data.fred(s) for s in ("CSUSHPINSA", "CPIAUCNS", "CUSR0000SEHA"))
def yearly(s, since="1987"):
    s = s.loc[since:].dropna()
    return (s.iloc[-1] / s.iloc[0]) ** (365.25 / (s.index[-1] - s.index[0]).days) - 1
real = (prices / cpi.reindex(prices.index)).dropna()
slump = real.loc["2006":"2012"]
display(Markdown(f'''
**How to pick your growth numbers.** Since {prices.index[0].year}, U.S. home prices rose about **{yearly(prices):.1%}** a year, rents **{yearly(rent_index):.1%}**, and all prices together **{yearly(cpi):.1%}**. So homes mostly grew a little faster than inflation, not like stocks. And they can fall: after inflation, U.S. home prices dropped **{1 - slump.min() / real.loc["2006"].max():.0%}** from 2006 to 2012.

**What the chart teaches**
* **Short stay? Renting usually wins.** Buying and selling can cost about 9% of the home's price.
* **Long stay?** It depends on prices, rents and mortgage rates where you live. Neither choice is always right.
* **The renter only wins if they really invest the savings.** Set that slider to 0% and look again. A mortgage forces you to save.
* **Renting isn't throwing money away.** You're buying a place to live, and the freedom to move. Owners also pay costs they never get back.
* **Some reasons aren't about money:** staying put, making changes to your home, or not wanting to fix a furnace in January.

**Before buying, know that:** closing costs are usually {HB["closing_low"]:.0%}–{HB["closing_high"]:.0%} of the price, and with less than {HB["no_pmi_down"]:.0%} down you'll often pay **mortgage insurance**, which protects the lender, not you ([CFPB]({HB["url"]})). First-time buyer programs can help. In Maine, start with [MaineHousing](https://www.mainehousing.org).
'''))
""")

nb.md(r"""
## Part 2: Will Social Security be there?
You earn a benefit by working. The formula looks at your **best 35 years** of pay. Years with no reported pay count as zero.
""")
nb.code(r"""
SS, TF = FACTS["social_security"], FACTS["trust_fund"]
pay = widgets.IntSlider(value=45_000, min=5_000, max=250_000, step=1_000, description="Yearly pay, in today's dollars ($)", **SLIDER)
work_years = widgets.IntSlider(value=35, min=1, max=45, description="Years worked", **SLIDER)
hidden = widgets.IntSlider(value=0, min=0, max=100, step=5, description="Share of pay NOT reported (%)", **SLIDER)
ss_controls = dict(pay=pay, work_years=work_years, hidden=hidden)
display(widgets.VBox(list(ss_controls.values())))

def benefit(pay, work_years, hidden=0, claim_age=67):
    return edu_finance.social_security(pay * (1 - hidden / 100), work_years, SS, claim_age)

def part2_benefit(pay, work_years, hidden):
    mine = benefit(pay, work_years, hidden)
    if mine == 0:
        display(Markdown(f"**No retirement benefit yet.** You need 40 credits, which takes at least 10 years of reported work. In {SS['year']}, every {money(SS['credit'])} of reported pay earns one credit, up to 4 a year."))
        return
    levels = [20_000, 45_000, 80_000, 130_000, 190_000]
    share = [benefit(p, 35) * 12 / p for p in levels]
    fig, (ax, bars) = plt.subplots(1, 2, figsize=(13, 4.3), gridspec_kw={"width_ratios": [1, 1.2]})
    amounts = [pay / 12, mine, mine * TF["retirement_payable"]]
    ax.bar(["Your pay\nbefore tax", "Your benefit\nat 67", "If Congress\ndoes nothing"], amounts, color=["#b5b5b5", SERIES[0], SERIES[1]], width=0.6)
    for i, v in enumerate(amounts):
        ax.text(i, v, money(v), ha="center", va="bottom", fontweight="bold")
    ax.set_ylim(0, max(amounts) * 1.15)
    ax.yaxis.set_major_formatter(dollars)
    ax.grid(axis="x", visible=False)
    ax.set_title("Each month, in today's dollars", loc="left", fontweight="bold", fontsize=11)
    bars.bar([money(p) for p in levels], share, color=SERIES[2], width=0.6)
    for i, v in enumerate(share):
        bars.text(i, v, f"{v:.0%}", ha="center", va="bottom", fontweight="bold")
    bars.yaxis.set_major_formatter(percent)
    bars.set_ylim(0, max(share) * 1.15)
    bars.grid(axis="x", visible=False)
    bars.set_xlabel("Yearly pay for 35 years")
    bars.set_title("Share of pay that Social Security replaces at 67", loc="left", fontweight="bold", fontsize=11)
    plt.tight_layout()
    plt.show()
    text = f"Your estimated benefit is **{money(mine)}** a month at 67, or **{mine * 12 / pay:.0%}** of your pay."
    if hidden:
        full = benefit(pay, work_years)
        text += f" Reporting all of it would give **{money(full)}**, so hiding income costs you **{money((full - mine) * 12)} a year** for life once you retire."
    if work_years < 35:
        text += f" The formula counted **{35 - work_years} year{'s' if work_years < 34 else ''} of zero pay**."
    display(Markdown(text))

display(widgets.interactive_output(part2_benefit, ss_controls))
display(Markdown(f'''
**What does "running out" mean?** Most of Social Security is paid by today's workers, from today's paychecks. It also has savings, called a **trust fund**, that are being used up.
* The {TF["report_year"]} official report projects that the retirement fund's savings run out in late **{TF["retirement_fund_year"]}**. Counting the disability fund too, it's {TF["combined_year"]}.
* After that, money still comes in from paychecks. If Congress does nothing, it could pay about **{TF["retirement_payable"]:.0%}** of retirement benefits ([SSA]({TF["url"]})), and that share would slowly shrink over later decades.
* So "it won't exist" is wrong, and so is "nothing will change." Fixes include higher taxes, lower benefits, a later retirement age, or a mix. People disagree about which is fairest.

**Good to know**
* It replaces a **bigger share for people who earned less**. It was never meant to be your only income.
* It also pays if you become **disabled**, and it can pay your children if you die. That protection matters long before retirement.
* **Paid in cash?** Income you don't report earns no credits. That can mean no disability benefits when you need them, besides being illegal.
* You can see your own record for free at [ssa.gov/myaccount](https://www.ssa.gov/myaccount/).
'''))
""")

nb.md(r"""
## Part 3: How long will the money need to last?
Nobody knows how long they'll live. That makes planning harder than saving for a car.
""")
nb.code(r"""
life = edu_data.life_table()
def reach(age, start, group="all"):
    return life.loc[age, group] / life.loc[start, group]

def part3_life():
    ages = list(range(65, 101))
    men, women = ([reach(a, 65, g) for a in ages] for g in ("male", "female"))
    either = [1 - (1 - m) * (1 - w) for m, w in zip(men, women)]
    fig, ax = plt.subplots(figsize=(11, 4.5))
    for line, color, label in [(either, SERIES[2], "At least one of a man and a woman"), (women, SERIES[0], "Women"), (men, SERIES[1], "Men")]:
        ax.plot(ages, line, color=color, linewidth=2.5, label=label)
        ax.text(90.3, line[25] + 0.015, f"{line[25]:.0%}", color=color, fontweight="bold")
    ax.axvline(90, color="#191919", linestyle="--", linewidth=1)
    ax.yaxis.set_major_formatter(percent)
    ax.set_ylim(0, 1.02)
    ax.set_xlim(65, 100)
    ax.set_xlabel("Age")
    ax.legend(frameon=False, loc="lower left")
    ax.set_title("Chance that someone who is 65 reaches each age", loc="left", fontweight="bold")
    plt.tight_layout()
    plt.show()

part3_life()
display(Markdown(f'''
* About **{reach(90, 65, "female"):.0%}** of 65-year-old women and **{reach(90, 65, "male"):.0%}** of men reach 90. For a couple, the chance that **at least one** does is about **{1 - (1 - reach(90, 65, "female")) * (1 - reach(90, 65, "male")):.0%}**.
* These use {FACTS["life_table"]["year"]} death rates. If medicine keeps improving, your generation may live longer. Health, income and where you live also matter a lot.
* **Average isn't a plan.** If you save only enough to reach the average age, you have a big chance of running out.
'''))
""")
nb.md(r"""
### When should you start Social Security?
Starting at 62 gives you smaller checks for more years. Waiting until 70 gives you bigger checks for fewer years.
""")
nb.code(r"""
live_to = widgets.IntSlider(value=85, min=63, max=100, description="Suppose you live to age", **SLIDER)
display(live_to)

def part3_claim(pay, work_years, hidden, live_to):
    if benefit(pay, work_years, hidden) == 0:
        display(Markdown("With the numbers in Part 2, there's no benefit yet. Raise the years worked or the pay."))
        return
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ages, totals, checks = list(range(62, 101)), {}, {}
    for start, color in [(62, SERIES[1]), (67, SERIES[0]), (70, SERIES[2])]:
        checks[start] = benefit(pay, work_years, hidden, start)
        ax.plot(ages, [max(0, a - start) * 12 * checks[start] for a in ages], color=color, linewidth=2.4, label=f"Start at {start}: {money(checks[start])} a month")
        totals[start] = max(0, live_to - start) * 12 * checks[start]
    ax.axvline(live_to, color="#191919", linestyle="--", linewidth=1.2)
    ax.yaxis.set_major_formatter(kdollars)
    ax.set_xlim(62, 100)
    ax.set_ylim(0)
    ax.set_xlabel("Age")
    ax.legend(frameon=False, loc="upper left")
    ax.set_title("Total received by each age, in today's dollars", loc="left", fontweight="bold")
    plt.tight_layout()
    plt.show()
    best = max(totals, key=totals.get)
    display(Markdown(f"If you live to {live_to}, starting at **{best}** pays the most in total: **{money(totals[best])}**."))

display(widgets.interactive_output(part3_claim, dict(**ss_controls, live_to=live_to)))
early, full = edu_finance.claiming_factor(62), edu_finance.claiming_factor(70)
even = (70 * full - 67) / (full - 1)
display(Markdown(f'''
* Starting at 62 cuts your check to **{early:.0%}** of the full amount, **for life**. Waiting until 70 raises it to **{full:.0%}**.
* Waiting from 67 to 70 pays off if you live past about **{even:.0f}**. It works like insurance against living a long time.
* Many people start early because they must: poor health, a layoff, or a job that's hard on the body. That isn't a mistake.
'''))
""")

nb.md(r"""
## Part 4: How much can you spend in retirement?
You've saved for 40 years. Now you turn it around and live on it. Take out too much and you run out. Take out too little and you gave up things you could have enjoyed.

A famous starting point is the **4% rule**: take out 4% of your savings in the first year, then raise that amount with inflation.
""")
nb.code(r"""
stocks, bonds = edu_data.stock_history(), edu_data.bond_history()
WR = FACTS["withdrawal_rate"]
nest = widgets.IntSlider(value=500_000, min=50_000, max=3_000_000, step=50_000, description="Savings at retirement ($)", **SLIDER)
spend = widgets.FloatSlider(value=4, min=1, max=10, step=0.25, description="First-year spending (% of savings)", **SLIDER)
stock_share = widgets.IntSlider(value=60, min=0, max=100, step=10, description="Share in stocks (%)", **SLIDER)
retired = widgets.IntSlider(value=30, min=5, max=45, description="Years in retirement", **SLIDER)
draw_controls = dict(nest=nest, spend=spend, stock_share=stock_share, retired=retired)
display(widgets.VBox(list(draw_controls.values())))

def part4_spend(nest, spend, stock_share, retired):
    mix = edu_finance.mix_index(stocks, bonds, stock_share / 100)
    rates = sorted({2, 3, 4, 5, 6, 7, 8, spend})
    results = {r: edu_finance.spend_down(mix, r / 100, retired) for r in rates}
    worked = [(results[r]["lasted"] >= retired).mean() for r in rates]
    fig, ax = plt.subplots(figsize=(11, 4.2))
    ax.bar(range(len(rates)), worked, color=[SERIES[0] if r == spend else "#b9cfe6" for r in rates], width=0.65)
    for i, v in enumerate(worked):
        ax.text(i, v, f"{v:.0%}" if v in (0, 1) else f"{min(max(v, 0.01), 0.99):.0%}", ha="center", va="bottom", fontweight="bold" if rates[i] == spend else "normal")
    ax.set_xticks(range(len(rates)), [f"{r:g}%" for r in rates])
    ax.yaxis.set_major_formatter(percent)
    ax.set_ylim(0, 1.1)
    ax.grid(axis="x", visible=False)
    ax.set_xlabel("First-year spending, as a share of savings")
    ax.set_title(f"How often the money lasted {retired} years, with {stock_share}% in stocks", loc="left", fontweight="bold")
    fig.text(0.01, -0.03, f"Every U.S. starting month since {stocks.index[0]:%Y}. Starting months overlap. No fees or taxes. The rest is in 10-year bonds.", fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()
    mine = results[spend]
    bad = mine["lasted"].min()
    worst = (f"In the worst case, it covered only **{bad:.0f} years**." if bad < retired else "It lasted in every case.")
    display(Markdown(f"{spend:g}% of {money(nest)} is **{money(nest * spend / 100)}** a year, or **{money(nest * spend / 1200)}** a month, before tax. {worst} In the middle case, **{money(nest * mine['ending'].median())}** was left at the end, in today's dollars."))

display(widgets.interactive_output(part4_spend, draw_controls))
display(Markdown(f'''
* **Order matters.** A crash in the **first** few years does the most damage, because you're selling when prices are low.
* **It's a starting point, not a law.** The rule came from a {WR["bengen_year"]} study of U.S. history. One well-known research firm's figure for {WR["morningstar_year"]} was {WR["morningstar"]:.1%} ([Morningstar]({WR["url"]})). Fees and taxes lower it. Spending less in bad years raises it.
* **Turn it around to get a goal.** At 4%, you need about **25 times** what you want to spend each year, after Social Security.
'''))
""")

nb.md(r"""
## Part 5: Your persona's next 10 years
Retirement is far away. Ten years isn't. Put your persona's numbers here.
""")
nb.code(r"""
plan_pay = widgets.IntSlider(value=42_000, min=10_000, max=150_000, step=1_000, description="Starting pay ($)", **SLIDER)
plan_raise = widgets.FloatSlider(value=3.5, min=0, max=8, step=0.5, description="Yearly raise (%)", **SLIDER)
plan_save = widgets.IntSlider(value=8, min=0, max=40, description="You save (% of pay)", **SLIDER)
plan_match = widgets.IntSlider(value=3, min=0, max=10, description="Employer adds (% of pay)", **SLIDER)
plan_start = widgets.IntSlider(value=1_000, min=0, max=50_000, step=500, description="Savings today ($)", **SLIDER)
plan_debt = widgets.IntSlider(value=15_000, min=0, max=100_000, step=500, description="Debt today ($)", **SLIDER)
plan_rate = widgets.FloatSlider(value=6.5, min=0, max=30, step=0.5, description="Debt interest rate (%)", **SLIDER)
plan_payment = widgets.IntSlider(value=170, min=0, max=2_000, step=10, description="Debt payment each month ($)", **SLIDER)
plan_controls = dict(plan_pay=plan_pay, plan_raise=plan_raise, plan_save=plan_save, plan_match=plan_match, plan_start=plan_start,
                     plan_debt=plan_debt, plan_rate=plan_rate, plan_payment=plan_payment)
display(widgets.VBox(list(plan_controls.values())))

def ten_years(growth, plan_pay, plan_raise, plan_save, plan_match, plan_start, plan_debt, plan_rate, plan_payment):
    return edu_finance.ten_year_plan(plan_pay, plan_raise / 100, plan_save / 100, plan_match / 100, plan_start, plan_debt, plan_rate / 100, plan_payment, growth=growth)

def part5_plan(**k):
    low, mid, high = (ten_years(g, **k) for g in (0.02, 0.06, 0.10))
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.fill_between(mid.index, low["net_worth"], high["net_worth"], color=SERIES[0], alpha=0.2, label="Savings grow 2% to 10% a year")
    ax.plot(mid.index, mid["net_worth"], color=SERIES[0], linewidth=2.6, label="Net worth, savings grow 6%")
    ax.plot(mid.index, mid["debt"], color=SERIES[1], linewidth=2.2, label="Debt left")
    ax.axhline(0, color="gray", linewidth=0.8)
    ax.yaxis.set_major_formatter(dollars)
    ax.set_xlim(0, 10)
    ax.set_xlabel("Years from now")
    ax.legend(frameon=False, loc="upper left")
    ax.set_title("Net worth = savings minus debt, in today's dollars", loc="left", fontweight="bold")
    plt.tight_layout()
    plt.show()
    text = f"After 10 years: net worth of about **{money(mid['net_worth'].iloc[-1])}**, and somewhere between {money(low['net_worth'].iloc[-1])} and {money(high['net_worth'].iloc[-1])} if growth is low or high."
    if k["plan_debt"] and k["plan_payment"] <= k["plan_debt"] * k["plan_rate"] / 1200:
        text += "\n\n⚠️ The payment doesn't cover the interest, so **this debt never goes away**."
    display(Markdown(text))

display(widgets.interactive_output(part5_plan, plan_controls))
""")
nb.md("""
This is a sketch, not a forecast. Jobs change, cars break, families grow. The point is to see **which of your choices move the line the most**, and to redo it every year.
""")

nb.md("## What did we find?\nThe cell below writes a summary from **your** numbers.")
nb.code(r"""
def summary(pay, work_years, hidden, nest, spend, stock_share, retired, **k):
    homes = {n: k.pop(n) for n in home_controls}
    _, _, t = rent_or_buy(**homes)
    b, r = t.loc[homes["stay"], "buyer"], t.loc[homes["stay"], "renter"]
    s = benefit(pay, work_years, hidden)
    worked = (edu_finance.spend_down(edu_finance.mix_index(stocks, bonds, stock_share / 100), spend / 100, retired)["lasted"] >= retired).mean()
    plan = ten_years(0.06, **k)
    display(Markdown(
        f"* In {homes['area']}, staying {homes['stay']} year{'s' if homes['stay'] > 1 else ''}, the **{'buyer' if b > r else 'renter'}** comes out ahead by **{money(abs(b - r))}**.\n"
        + (f"* Social Security would pay about **{money(s)}** a month at 67, or **{money(s * TF['retirement_payable'])}** if Congress does nothing.\n" if s else "* There's no Social Security benefit yet with your numbers.\n")
        + f"* Spending {spend:g}% a year lasted {retired} years in **{worked:.0%}** of U.S. history.\n"
        f"* Your persona's net worth in 10 years is about **{money(plan['net_worth'].iloc[-1])}**."))

display(widgets.interactive_output(summary, dict(**home_controls, **ss_controls, **draw_controls, **plan_controls)))
""")
nb.md(r"""
**Big ideas**
* **Buying a home isn't always better, and renting isn't wasted money.** How long you'll stay matters a lot.
* **Social Security will probably be there, but maybe smaller.** Plan on some of it, not all of it.
* **Report your income.** It builds your retirement and disability protection.
* **Plan for a long life.** Many people live past the average.
* **In retirement, flexibility helps.** Spending a little less in bad years makes savings last.

Look back at your predictions. How close were you?
""")
nb.md(r"""
## Try this
1. In Part 1, set the stay to 2 years, then 15. Who wins each time? Now try another area.
2. In Part 1, set "Renter invests" to 0%. What does this tell you about people who rent and spend the difference?
3. In Part 2, a landscaper earns \$50,000 but reports only half. How much smaller is the yearly benefit?
4. In Part 4, find the highest spending rate that lasted 30 years at least 95% of the time.
5. In Part 5, which changes net worth more: saving 2% more of your pay, or getting a 2% bigger raise every year?

**For your plan:** add your persona's 10-year projection. Name the one choice that mattered most. Say whether they'll rent or buy in the next 10 years, and why.

**Exit ticket:** a friend says, *"I'm not counting on Social Security. It'll be gone."* Reply using one number from this notebook.
""")
nb.md(r"""
## Go deeper (optional)
### Three ways to spend savings
Each starts with the same savings and mix as Part 4, and takes out 5% in the first year.

* **Fixed:** the same buying power every year, no matter what markets do.
* **Flexible:** 5% of whatever is left.
* **Smoothed:** mostly last year's amount, nudged toward 5% of what's left. Some colleges, such as Yale, use rules like this for their savings.
""")
nb.code(r"""
def part6_rules(nest, spend, stock_share, retired):
    mix = edu_finance.mix_index(stocks, bonds, stock_share / 100)
    table = {}
    for rule in ("fixed", "flexible", "smoothed"):
        r = edu_finance.spend_down(mix, 0.05, retired, rule)
        table[rule.capitalize()] = {"Ran out of money": f"{(r['lasted'] < retired).mean():.0%}", "Typical yearly spending": f"${nest * r['average'].median():,.0f}",
                                    "Lowest year, middle case": f"${nest * r['lowest'].median():,.0f}", "Lowest year, unlucky 1 in 10": f"${nest * r['lowest'].quantile(0.1):,.0f}",
                                    "Left at the end, middle case": f"${nest * r['ending'].median():,.0f}"}
    display(pd.DataFrame(table))

display(widgets.interactive_output(part6_rules, draw_controls))
""")
nb.md(r"""
**Investigate:** the flexible rule can never run out. What does it cost you instead? Which would you choose if Social Security covered your basic bills? What if it didn't?

### Borrowing against a home
A **home equity loan** lets owners borrow against what they've paid off. The rate is usually lower than a credit card's, because the **home** backs the loan. If you can't pay, you can lose it. Using one to pay off cards only helps if the cards stay paid off.

### Change the code (Tier 2)
Compare careers, then add your own.
""")
nb.code(r"""
# name: (yearly pay in today's dollars, years worked)
CAREERS = {"Full career": (50_000, 35), "10 years at home with kids": (50_000, 25), "High earner": (180_000, 35), "Started late": (50_000, 15)}
CLAIM_AGE = 67

for name, (earn, years_in) in CAREERS.items():
    monthly = edu_finance.social_security(earn, years_in, SS, CLAIM_AGE)
    print(f"{name:28} ${monthly:>6,.0f} a month   {monthly * 12 / earn:.0%} of pay")
""")
nb.md("*A parent who stayed home may also qualify for a benefit based on a spouse's record, which this estimate leaves out.*")
nb.code(r"""
# Notes and sources: written from the data files, so they update when the data does
LT = FACTS["life_table"]
lines = [
    "---",
    "**Notes and sources**",
    f"* **Home values and rents:** Zillow typical home value and typical asking rent, {values.index[-1]:%B %Y}. **Mortgage rate:** Freddie Mac via FRED, {mortgage_now.index[-1]:%B %Y}. "
    f"**History:** S&P Case-Shiller home price index and BLS prices via FRED, through {prices.index[-1]:%B %Y}.",
    f"* **Rent or buy model:** rents rise 3.5% a year and prices in general 2.5%. Owners pay 1% a year for repairs, 0.5% for insurance, and mortgage insurance of 0.6% of the loan until they owe 80% of the price; selling costs 6%. These are round estimates. "
    f"Property tax is {HB['property_tax']['ME']:.2%} in Maine and {HB['property_tax']['NH']:.2%} in New Hampshire ([{HB['tax_source']}]({HB['tax_url']})), and 1.1% elsewhere; your town may be very different. Leaves out income taxes and refinancing.",
    f"* **Social Security:** {SS['year']} [{SS['source']}]({SS['url']}), [credits]({SS['credit_url']}), and [claiming ages]({SS['claim_url']}). A simplified estimate: it assumes the same pay, adjusted for wage growth, every year. Benefits are raised for inflation each year. "
    f"**Outlook:** [{TF['source']}]({TF['url']}).",
    f"* **Life spans:** [{LT['source']}]({LT['url']}). The couple's chance assumes the two lives are unrelated.",
    f"* **Spending in retirement:** Robert Shiller, [Yale online data](http://www.econ.yale.edu/~shiller/data.htm), {stocks.index[0]:%Y}–{stocks.index[-1]:%Y}, after inflation. U.S. history was unusually good, so other countries' savers did worse (Unit 10).",
]
display(Markdown("\n".join(lines)))
""")
nb.write(sys.argv[1])
