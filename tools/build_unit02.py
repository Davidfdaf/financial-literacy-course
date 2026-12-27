"""Generates Topics/unit_02_where_does_the_money_go.ipynb."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nbtools import Notebook, SETUP_CODE, colab_badge

FILE = "unit_02_where_does_the_money_go.ipynb"
nb = Notebook()

nb.md(rf"""
# Unit 2: Where does the money go?

{colab_badge(FILE)}

**In this notebook you will:**
1. Build a monthly budget from your take-home pay
2. Compare it with what real households spend
3. Test why a small emergency fund matters
4. Price out a first apartment in Maine

Run the **Setup** cell first, then move the sliders in ✏️ **YOUR NUMBERS**. Every chart updates.
""")

nb.md("## Setup\nRun this cell first. You don't need to change it.")
nb.code(SETUP_CODE)

nb.md(r"""
## Where this fits: the Money Steps
This unit covers the first two steps:
* **Step 1, budget and cover essentials:** know where your money goes, and make sure the must-pays are covered first.
* **Step 2, starter emergency fund:** \$500–1,000 set aside, so a surprise doesn't turn into debt.
""")
nb.code(r"""
edu_course.show_money_steps(highlight=[1, 2])
""")

nb.md(r"""
## The question
> You just started a full-time job at \$20 an hour. In Unit 1A you found that about **\$2,870 a month** lands in your bank account.
>
> **Where should it go?**

A common belief: *"A budget means I can't spend money on fun."* **Wrong.** A budget is a plan for your money, and fun is part of the plan. The point is to decide ahead of time, instead of wondering at the end of the month where it all went.

Some key words:
* **Fixed expenses** are the same every month (rent, phone plan). **Variable expenses** change (groceries, gas, eating out).
* **Needs** are things you must pay to live and work. **Wants** are everything else.
* **50/30/20** is a starting guideline: about 50% of take-home pay for needs, 30% for wants, 20% for savings. It's a starting point, not a rule.
* **Pay yourself first:** move savings out on payday, *before* you spend, ideally automatically.
* **Give every dollar a job:** plan until your budget adds up to exactly your take-home pay.
""")

nb.md(r"""
## Predict first
Double-click this cell, type your guesses, then press Shift + Enter.

1. Households headed by someone under 25: what share of their spending goes to housing and utilities? **My guess: \_\_\_\_%**
2. Someone with **no** savings has a year of normal surprise expenses (a car repair, a phone screen). What's the chance some of it ends up on a credit card? **My guess: \_\_\_\_%**
""")

nb.md(r"""
## ✏️ YOUR NUMBERS
Pick a starting example, then move any slider. Your take-home pay comes from the same tax calculator as Unit 1A.
* **Full-time job:** \$20/hour, 40 hours a week, sharing an apartment with a roommate.
* **Teen, part-time job:** \$16/hour, 12 hours a week, living at home.

Every budget line is **per month**.
""")

nb.code(r"""
EXAMPLES = {
    "Full-time job, apartment with a roommate": dict(
        wage=20, hours=40, rent=1000, utilities=120, groceries=350, transportation=350, phone=60,
        helping_family=100, fun=300, shopping=140, subscriptions=40, savings=400),
    "Teen, part-time job, living at home": dict(
        wage=16, hours=12, rent=0, utilities=0, groceries=0, transportation=80, phone=40,
        helping_family=0, fun=175, shopping=100, subscriptions=20, savings=350),
}
start = EXAMPLES["Full-time job, apartment with a roommate"]

example = widgets.Dropdown(options=list(EXAMPLES), description="Start from", **SLIDER)
wage = widgets.FloatSlider(value=start["wage"], min=10, max=60, step=0.25, description="Hourly wage ($)", readout_format=".2f", **SLIDER)
hours = widgets.IntSlider(value=start["hours"], min=5, max=60, description="Hours per week", **SLIDER)
state = widgets.Dropdown(options=[("Maine", "ME"), ("New Hampshire (no income tax)", "NH")], value="ME", description="State", **SLIDER)

def money_slider(name, label, top, step=10):
    return widgets.IntSlider(value=start[name], min=0, max=top, step=step, description=label, **SLIDER)

rent = money_slider("rent", "Rent, your share ($)", 2500, 25)
utilities = money_slider("utilities", "Utilities: heat, power, internet ($)", 400)
groceries = money_slider("groceries", "Groceries ($)", 1000)
transportation = money_slider("transportation", "Car, insurance, gas, bus ($)", 1000)
phone = money_slider("phone", "Phone plan ($)", 200, 5)
helping_family = money_slider("helping_family", "Helping family ($)", 1000)
fun = money_slider("fun", "Eating out & fun ($)", 1000)
shopping = money_slider("shopping", "Clothes & shopping ($)", 800)
subscriptions = money_slider("subscriptions", "Streaming & subscriptions ($)", 200, 5)
savings = money_slider("savings", "Savings ($)", 2000)

def load_example(change):
    for name, value in EXAMPLES[change["new"]].items():
        globals()[name].value = value
example.observe(load_example, names="value")

controls = dict(wage=wage, hours=hours, state=state, rent=rent, utilities=utilities, groceries=groceries,
                transportation=transportation, phone=phone, helping_family=helping_family, fun=fun,
                shopping=shopping, subscriptions=subscriptions, savings=savings)
heading = lambda text: widgets.HTML(f"<b>{text}</b>")
display(widgets.VBox([example, heading("Your job"), wage, hours, state,
                      heading("Needs"), rent, utilities, groceries, transportation, phone, helping_family,
                      heading("Wants"), fun, shopping, subscriptions,
                      heading("Savings"), savings]))

# Which budget lines count as needs, wants and savings
GROUPS = {
    "Needs": {"rent": "Rent", "utilities": "Utilities", "groceries": "Groceries", "transportation": "Transportation",
              "phone": "Phone", "helping_family": "Helping family"},
    "Wants": {"fun": "Eating out & fun", "shopping": "Shopping", "subscriptions": "Subscriptions"},
    "Savings": {"savings": "Savings"},
}
GROUP_COLOR = {"Needs": SERIES[0], "Wants": SERIES[1], "Savings": SERIES[2]}
GUIDE = {"Needs": 0.50, "Wants": 0.30, "Savings": 0.20}

def monthly_take_home(wage, hours, state):
    # Same paycheck math as Unit 1A, turned into a monthly amount
    stub = edu_tax.paycheck(wage * hours * 52, 26, 0, 0, state, P)
    return stub["Take-home pay"] * 26 / 12
""")

nb.md(r"""
## Part 1: Your budget
""")

nb.code(r"""
def part1_budget(wage, hours, state, **lines):
    take_home = monthly_take_home(wage, hours, state)
    totals = {g: sum(lines[k] for k in items) for g, items in GROUPS.items()}
    planned = sum(totals.values())
    left = take_home - planned

    fig, ax = plt.subplots(figsize=(11, 4.2))
    # Your plan: one segment per budget line, colored by group, with a 2px white gap between segments
    x = 0
    for g, items in GROUPS.items():
        for key, label in items.items():
            amount = lines[key]
            if amount <= 0:
                continue
            ax.barh(1, amount, left=x, color=GROUP_COLOR[g], edgecolor="white", linewidth=2, height=0.6)
            if amount >= take_home * 0.09:
                ax.text(x + amount / 2, 1, f"{label}\n{money(amount)}", ha="center", va="center", fontsize=8.5, color="#191919")
            x += amount
    if left > 0.5:
        ax.barh(1, left, left=x, color="#dddddd", edgecolor="white", linewidth=2, height=0.6)
        if left >= take_home * 0.09:
            ax.text(x + left / 2, 1, f"No job yet\n{money(left)}", ha="center", va="center", fontsize=8.5, color="#191919")
    # The 50/30/20 guideline for the same take-home pay
    x = 0
    for g, share in GUIDE.items():
        ax.barh(0, take_home * share, left=x, color=GROUP_COLOR[g], edgecolor="white", linewidth=2, height=0.6, alpha=0.55)
        ax.text(x + take_home * share / 2, 0, f"{g} {share:.0%}\n{money(take_home * share)}", ha="center", va="center", fontsize=9, color="#191919")
        x += take_home * share
    ax.axvline(take_home, color="#191919", linestyle="--", linewidth=1.2)
    ax.text(take_home, 1.42, f"Take-home pay {money(take_home)}/month ", fontsize=9, va="bottom", ha="right")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=c, label=g) for g, c in GROUP_COLOR.items()] + [Patch(color="#dddddd", label="No job yet")],
              loc="upper left", ncol=4, fontsize=9, frameon=False, bbox_to_anchor=(0, 1.0))
    ax.set_yticks([0, 1], ["50/30/20\nguideline", "Your plan"])
    ax.xaxis.set_major_formatter(dollars)
    ax.set_xlim(0, max(take_home, planned) * 1.02)
    ax.set_ylim(-0.5, 1.9)
    ax.grid(axis="y", visible=False)
    if left < -0.5:
        title = f"Over budget by {money(-left)} a month: something has to give"
    elif left > 0.5:
        title = f"{money(left)} a month has no job yet: give it one"
    else:
        title = "Every dollar has a job"
    ax.set_title(title, loc="left", fontweight="bold")
    plt.tight_layout()
    plt.show()

    shares = {g: totals[g] / take_home for g in GROUPS}
    table = pd.DataFrame({
        "Your plan": [money(totals[g]).replace("\\", "") for g in GROUPS],
        "Your share": [f"{shares[g]:.0%}" for g in GROUPS],
        "50/30/20 guideline": [f"{GUIDE[g]:.0%}" for g in GROUPS],
    }, index=list(GROUPS))
    display(table)

display(widgets.interactive_output(part1_budget, controls))
""")

nb.md(r"""
**Reading your budget**
* **Needs over 50%?** That's common for a first apartment, especially with a car. The usual fixes are the big ones: a roommate, a cheaper place, or a cheaper way to get to work. Cutting \$5 coffees matters less than one big decision.
* **Savings first.** Set up an automatic transfer on payday, so saving happens before you can spend it. People who automate saving don't need willpower every month.
* **"Helping family" counts as a need here.** For many people it's a real, regular commitment. Budget for it like one.
* **Try it:** switch to the teen example. Living at home changes everything: most of the paycheck can go to wants and savings.
""")

nb.md(r"""
## Part 2: What do households actually spend on?
Every year the Bureau of Labor Statistics asks thousands of households what they spend. Here's how spending splits up for households headed by someone **under 25** and for **all households**.

These are averages. They describe what people *do* spend, not what anyone *should* spend. Every family's situation is different.
""")

nb.code(r"""
ce_young = edu_data.consumer_expenditures("0402")
ce_all = edu_data.consumer_expenditures("0101")
CE_YEAR = ce_young.attrs["year"]
QUINTILES = ["0102", "0103", "0104", "0105", "0106"]
ce_quint = pd.DataFrame({edu_data.CE_GROUPS[g]: edu_data.consumer_expenditures(g, CE_YEAR) for g in QUINTILES})

def part2_households(wage, hours, state, **lines):
    shares = pd.DataFrame({"Under 25": ce_young / ce_young.sum(), "All households": ce_all / ce_all.sum()})
    shares = shares.sort_values("Under 25")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.2), gridspec_kw={"width_ratios": [1.25, 1]})

    y = range(len(shares))
    h = 0.38
    ax1.barh([i + h / 2 for i in y], shares["Under 25"], height=h, color=SERIES[0], label="Under 25", edgecolor="white", linewidth=2)
    ax1.barh([i - h / 2 for i in y], shares["All households"], height=h, color=SERIES[1], label="All households", edgecolor="white", linewidth=2)
    for i, (cat, row) in enumerate(shares.iterrows()):
        ax1.text(row["Under 25"] + 0.004, i + h / 2, f"{row['Under 25']:.0%}", va="center", fontsize=8.5)
        ax1.text(row["All households"] + 0.004, i - h / 2, f"{row['All households']:.0%}", va="center", fontsize=8.5, color="#666666")
    ax1.set_yticks(list(y), shares.index)
    ax1.xaxis.set_major_formatter(percent)
    ax1.set_xlim(0, shares.values.max() * 1.15)
    ax1.legend(loc="lower right", fontsize=9)
    ax1.grid(axis="y", visible=False)
    ax1.set_title(f"Share of spending by category ({CE_YEAR})", loc="left", fontweight="bold", fontsize=11)

    take_home = monthly_take_home(wage, hours, state)
    housing = (lines["rent"] + lines["utilities"]) / take_home if take_home else 0
    hq = ce_quint.loc["Housing & utilities"] / ce_quint.sum()
    labels = ["Lowest\n20%", "Second\n20%", "Middle\n20%", "Fourth\n20%", "Highest\n20%"]
    ax2.bar(labels, hq.values, color=SERIES[0], edgecolor="white", linewidth=2, width=0.7)
    for i, (share, dollars_spent) in enumerate(zip(hq.values, ce_quint.loc["Housing & utilities"].values)):
        ax2.text(i, 0.015, f"{share:.0%}\n{money(dollars_spent / 12)}\n/month", ha="center", va="bottom",
                 fontsize=8.5, color="white", fontweight="bold")
    ax2.axhline(housing, color="#191919", linestyle="--", linewidth=1.2, label=f"Your plan: {housing:.0%} of take-home pay")
    ax2.legend(loc="upper right", fontsize=9)
    ax2.yaxis.set_major_formatter(percent)
    ax2.set_ylim(0, max(hq.max(), housing) * 1.3)
    ax2.set_xlabel("Households grouped by income, lowest to highest")
    ax2.grid(axis="x", visible=False)
    ax2.set_title("Housing takes a bigger share of a smaller income", loc="left", fontweight="bold", fontsize=11)
    fig.text(0.01, -0.03, f"Source: BLS Consumer Expenditure Survey {CE_YEAR}, via FRED. Shares leave out Social Security tax and "
             "retirement savings, which come out of a paycheck before it can be spent. Your plan's housing share is of take-home pay.",
             fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()

display(widgets.interactive_output(part2_households, controls))
""")

nb.code(r"""
young_housing = ce_young["Housing & utilities"] / ce_young.sum()
young_transport = ce_young["Transportation"] / ce_young.sum()
display(Markdown(
    f"**What the data shows:** households under 25 spend about **{young_housing:.0%}** on housing and utilities "
    f"and **{young_transport:.0%}** on transportation. Those two together are most of the budget, which is why "
    "the biggest money decisions at your age are **where you live** and **how you get around**. "
    "Look back at your first prediction. How close were you?"))
""")

nb.md(r"""
## Part 3: Why a starter emergency fund?
""")

nb.code(r"""
fact = FACTS["cover_400_with_cash_share"]
display(Markdown(
    f"In the Federal Reserve's survey of {fact['year']}, **{fact['value']:.0%} of adults** said they could cover a surprise "
    f"\\$400 expense with cash or its equivalent. That means about **{1 - fact['value']:.0%}** would have to borrow, "
    f"sell something, or couldn't pay it at all. ([source]({fact['url']}))"))

card_rate = edu_data.fred("TERMCBCCINTNS")
CARD_APR = card_rate.iloc[-1] / 100
CARD_DATE = card_rate.index[-1].strftime("%B %Y")
display(Markdown(
    f"**An experiment.** Two people have the same job and the same surprises: a car repair, a cracked phone, a doctor's bill. "
    f"One starts the year with a starter emergency fund. The other starts with nothing. Whatever savings can't cover goes on "
    f"a credit card at **{CARD_APR:.1%}**, the average rate on cards that charge interest ({CARD_DATE}). "
    "Each month, both put the same amount toward the card first, then toward rebuilding savings."))

fund = widgets.IntSlider(value=1000, min=0, max=3000, step=100, description="Starter fund ($)", **SLIDER)
monthly = widgets.IntSlider(value=100, min=25, max=500, step=25, description="Saved each month ($)", **SLIDER)
per_year = widgets.IntSlider(value=3, min=0, max=8, description="Surprises per year (average)", **SLIDER)
display(widgets.VBox([fund, monthly, per_year]))
efund_controls = dict(fund=fund, monthly=monthly, per_year=per_year)
""")

nb.code(r"""
def part3_emergency(fund, monthly, per_year):
    sims = edu_finance.simulate_surprises(chance_per_month=per_year / 12, starter_fund=fund, monthly_saving=monthly,
                                          card_apr=CARD_APR, n_years=1000, seed=2)
    # Show a typical rough year: the no-fund person's interest at the 75th percentile
    no_fund_years = sims[sims.person == "No emergency fund"].set_index("year")["interest"]
    pick = (no_fund_years - no_fund_years.quantile(0.75)).abs().idxmin()
    paths = sims.attrs["paths"]
    ex = paths[paths.year == pick]
    people = {"With a starter fund": SERIES[0], "No emergency fund": SERIES[1]}

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5), gridspec_kw={"width_ratios": [1.3, 1]})
    for person, color in people.items():
        path = ex[ex.person == person]
        ax1.plot(path.month, path.card, color=color, linewidth=2, marker="o", markersize=5, label=person)
    ax1.set_ylim(0, max(ex.card.max() * 1.25, 100))
    month_shocks = ex[ex.person == "No emergency fund"].set_index("month")["surprise"]
    for month, cost in month_shocks.items():
        if cost > 0:
            ax1.axvline(month, color="#cccccc", linewidth=1, zorder=0)
    ax1.set_xticks(range(1, 13), [f"{m}\n{money(c)}" if c > 0 else str(m) for m, c in month_shocks.items()], fontsize=9)
    ax1.set_xlabel("Month (gray line and amount = a surprise expense)")
    ax1.yaxis.set_major_formatter(dollars)
    ax1.legend(loc="upper left", fontsize=9)
    ax1.set_title("A rough year: credit card balance", loc="left", fontweight="bold", fontsize=11)

    summary = sims.groupby("person").agg(ever=("ever_used_card", "mean"), interest=("interest", "mean"),
                                         debt=("card_at_end", "mean")).loc[list(people)]
    bars = ax2.bar(range(2), summary["ever"], color=list(people.values()), edgecolor="white", linewidth=2, width=0.6)
    for i, (person, row) in enumerate(summary.iterrows()):
        ax2.text(i, row["ever"] + 0.02, f"{row['ever']:.0%} of years\n{money(row['interest'])} interest (avg)",
                 ha="center", va="bottom", fontsize=9)
    ax2.set_xticks(range(2), list(people))
    ax2.yaxis.set_major_formatter(percent)
    ax2.set_ylim(0, 1.18)
    ax2.set_yticks([0, 0.25, 0.5, 0.75, 1])
    ax2.grid(axis="x", visible=False)
    ax2.set_title("1,000 simulated years: how often surprises\nend up on the credit card", loc="left", fontweight="bold", fontsize=11)
    fig.text(0.01, -0.03, "Simulated, not real data. Surprise costs are example amounts ($250–600); how often they happen is your slider. "
             "Left: a worse-than-usual simulated year (worse than 3 in 4). "
             f"Card rate: Federal Reserve, average rate on accounts assessed interest, {CARD_DATE}.", fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()

    no_fund, with_fund = summary.loc["No emergency fund"], summary.loc["With a starter fund"]
    display(Markdown(
        f"**Result:** without savings, surprises ended up on the card in **{no_fund['ever']:.0%}** of simulated years, "
        f"compared with **{with_fund['ever']:.0%}** with a {money(fund)} starter fund. "
        f"Average interest for the year: **{money(no_fund['interest'])}** vs **{money(with_fund['interest'])}**."))

display(widgets.interactive_output(part3_emergency, efund_controls))
""")

nb.md(r"""
**What this shows (and what it doesn't)**
* **The interest in one year is often small.** The bigger difference is that the person without savings **goes into debt at all**, most years. Real life adds costs this simulation leaves out: late fees, a lower credit score (Unit 5), and the stress of owing money.
* **Debt piles up when surprises come faster than you can pay them off.** Move "surprises per year" up to 6, or "saved each month" down to \$25, and watch the no-fund line climb.
* **That's why step 2 comes before step 4.** A starter fund stops new debt from forming while you pay off old debt.
* **Where to keep it:** a savings account at a bank or credit union, separate from checking, so it's there but not too easy to spend. Unit 3 covers high-yield savings.
""")

nb.md(r"""
## Part 4: Your first apartment in Maine
How much does rent cost around Maine? These are **typical asking rents** from Zillow: what landlords are asking for apartments and houses for rent, across all sizes. A studio or one-bedroom usually costs less than these figures; a bigger place costs more.

A common guideline from the federal government (HUD): if housing costs more than **30% of your income** before taxes, you're "cost-burdened," meaning rent squeezes out everything else.
""")

nb.code(r"""
AREAS = ["Portland, ME", "Lewiston, ME", "Bangor, ME", "Augusta, ME", "Manchester, NH", "United States"]
rents = edu_data.zillow_rent(AREAS)
latest = rents.dropna(how="all").iloc[-1]
RENT_DATE = rents.dropna(how="all").index[-1].strftime("%B %Y")
BURDEN = FACTS["rent_burden_threshold"]["value"]

roommates = widgets.IntSlider(value=1, min=0, max=3, description="Roommates", **SLIDER)
display(roommates)
apt_controls = dict(controls, roommates=roommates)

def part4_apartment(wage, hours, state, roommates, **lines):
    gross_month = wage * hours * 52 / 12
    per_person = latest / (roommates + 1)
    limit = gross_month * BURDEN

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5), gridspec_kw={"width_ratios": [1, 1.2]})
    order = per_person.sort_values()
    colors = [SERIES[0] if v <= limit else SERIES[1] for v in order.values]
    ax1.barh(order.index, order.values, color=colors, edgecolor="white", linewidth=2, height=0.6)
    for i, v in enumerate(order.values):
        ax1.text(v + 15, i, f"{money(v)}  ({v / gross_month:.0%} of your pay)", va="center", fontsize=9)
    ax1.axvline(limit, color="#191919", linestyle="--", linewidth=1.2)
    ax1.text(limit, len(order) - 0.4, f" 30% of your pay: {money(limit)}", fontsize=9, va="bottom")
    ax1.xaxis.set_major_formatter(dollars)
    ax1.xaxis.set_major_locator(plt.MaxNLocator(5))
    ax1.set_xlim(0, max(order.max(), limit) * 1.55)
    ax1.set_ylim(-0.6, len(order))
    ax1.grid(axis="y", visible=False)
    who = "on your own" if roommates == 0 else f"split {roommates + 1} ways"
    ax1.set_title(f"Typical rent per person, {who} ({RENT_DATE})\nBlue = under 30% of your pay, orange = over",
                  loc="left", fontweight="bold", fontsize=11)

    for i, area in enumerate(AREAS):
        s = rents[area].dropna()
        ax2.plot(s.index, s.values, color=SERIES[i % len(SERIES)], linewidth=2)
        ax2.text(s.index[-1], s.values[-1], f" {area}", fontsize=8.5, va="center", color="#191919")
    ax2.yaxis.set_major_formatter(dollars)
    ax2.set_xlim(rents.index[0], rents.index[-1] + pd.Timedelta(days=900))
    years = range(rents.index[0].year + 1, rents.index[-1].year + 1, 2)
    ax2.set_xticks([pd.Timestamp(f"{y}-01-01") for y in years], [str(y) for y in years])
    ax2.set_title("Typical rent for the whole place, since 2015", loc="left", fontweight="bold", fontsize=11)
    fig.text(0.01, -0.03, "Source: Zillow Observed Rent Index (ZORI), all home types, smoothed. Metro areas. "
             "Some areas start later because Zillow has less data there.", fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()

display(widgets.interactive_output(part4_apartment, apt_controls))
""")

nb.code(r"""
deposit = FACTS["maine_security_deposit_max_months"]
display(Markdown(f'''
**Cash you need before you move in**

| Upfront cost | Typical amount |
|---|---|
| First month's rent | one month |
| Security deposit | often one month. In Maine it can't be more than **{deposit["value"]} months' rent** ([law]({deposit["url"]})). You get it back when you move out if there's no damage beyond normal wear. |
| Utility deposits and setup | varies; call the power company before you sign |
| Moving and basics (bed, dishes, cleaning supplies) | a few hundred dollars, even buying used |

So moving into a \\$1,000 place can easily take **\\$2,500 or more in cash up front**. That's another reason to have savings before you sign a lease.

**Before you sign a lease, check:**
* How long it lasts, and what happens if you leave early
* Which utilities you pay, and roughly how much they run in winter (ask the landlord or the last tenant; heating oil in Maine can be a big bill)
* Rules on guests, pets, and subletting
* **Renters insurance:** usually costs a few hundred dollars a year and covers your stuff if there's a fire or theft. Some landlords require it. Unit 8 covers insurance.
'''))
""")

nb.md(r"""
## What did we find?
The cell below writes a summary from **your** numbers.
""")

nb.code(r"""
import math

def summary(wage, hours, state, **lines):
    take_home = monthly_take_home(wage, hours, state)
    totals = {g: sum(lines[k] for k in items) for g, items in GROUPS.items()}
    left = take_home - sum(totals.values())
    status = ("every dollar has a job" if abs(left) <= 0.5 else
              f"{money(left)} a month still needs a job" if left > 0 else f"you're over budget by {money(-left)} a month")
    display(Markdown(
        f"* On \\${wage:,.2f} an hour for {hours} hours a week, about **{money(take_home)}** a month reaches your account.\n"
        f"* Your plan puts **{totals['Needs'] / take_home:.0%}** toward needs, **{totals['Wants'] / take_home:.0%}** toward wants, "
        f"and **{totals['Savings'] / take_home:.0%}** toward savings. Right now, {status}.\n"
        f"* At {money(lines['savings'])} a month, a \\$1,000 starter emergency fund takes about "
        + (f"**{math.ceil(1000 / lines['savings'])} months**." if lines["savings"] else "**forever**: add some savings.")))

display(widgets.interactive_output(summary, controls))
""")

nb.md(r"""
**Big ideas**
* **A budget is a plan, not a punishment.** Fun is a line in the plan.
* **Start from take-home pay**, not your hourly wage, and give every dollar a job.
* **The big decisions matter most.** For young adults, housing and transportation are most of the budget.
* **Pay yourself first, automatically.** Then you don't need willpower every month.
* **A small emergency fund keeps surprises from becoming debt.** That's Money Step 2.

Look back at your predictions. How close were you?
""")

nb.md(r"""
## Try this
1. Cut "eating out & fun" by \$50 a month. How many months sooner do you reach a \$1,000 emergency fund?
2. Give yourself a \$2/hour raise. Where would you put the extra money? (Look at the lifestyle-creep chart below first.)
3. In Part 4, find the cheapest way to get your rent under the 30% line: a different city, or a roommate?
4. In Part 3, set the starter fund to \$0 and surprises to 5 a year. What happens to the card balance?
""")

nb.md(r"""
## Go deeper (optional)
### Lifestyle creep
When you get a raise, it's easy to spend all of it: a nicer car, more takeout. That's called **lifestyle creep**. Two people start with the same take-home pay and get the same raise every year. One spends every raise. The other saves half of each raise and earns interest on it.
""")

nb.code(r"""
raise_pct = widgets.FloatSlider(value=3, min=0, max=10, step=0.5, description="Raise each year (%)", **SLIDER)
save_share = widgets.IntSlider(value=50, min=0, max=100, step=10, description="Share of each raise saved (%)", **SLIDER)
display(widgets.VBox([raise_pct, save_share]))

def creep(wage, hours, state, raise_pct, save_share, **lines):
    take_home = monthly_take_home(wage, hours, state)
    t = edu_finance.lifestyle_creep(take_home * 12, raise_rate=raise_pct / 100, years=10,
                                    save_share_of_raise=save_share / 100, return_rate=0.04)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 4.6))
    ax1.plot(t.index, t["spends_it_all"] / 12, color=SERIES[1], linewidth=2, label="Spends every raise")
    ax1.plot(t.index, t["saves_half"] / 12, color=SERIES[0], linewidth=2, label=f"Saves {save_share}% of each raise")
    ax1.yaxis.set_major_formatter(dollars)
    ax1.set_xlabel("Years from now")
    ax1.legend(loc="upper left", fontsize=9)
    ax1.set_title("Monthly spending", loc="left", fontweight="bold", fontsize=11)
    ax2.bar(t.index, t["savings"], color=SERIES[0], edgecolor="white", linewidth=2)
    ax2.text(t.index[-1], t["savings"].iloc[-1], f"{money(t['savings'].iloc[-1])}", ha="center", va="bottom", fontweight="bold")
    ax2.yaxis.set_major_formatter(dollars)
    ax2.set_xlabel("Years from now")
    ax2.grid(axis="x", visible=False)
    ax2.set_title("Savings from banking part of each raise", loc="left", fontweight="bold", fontsize=11)
    fig.text(0.01, -0.04, "Savings earn an assumed 4% a year. Pay is today's take-home pay; raises are in today's dollars.", fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()

display(widgets.interactive_output(creep, dict(controls, raise_pct=raise_pct, save_share=save_share)))
""")

nb.md(r"""
The person saving half their raises still spends more every single year. They just don't spend **all** of the increase. Their spending still goes up, and they build real savings at the same time.

### Budgeting when your income goes up and down
In Unit 1B you met **Jordan**, a tattoo artist who rents a booth. Jordan's bookings change with the seasons, so some months bring in much more than others. A budget can't start from an average month, because the slow months will come.

**The fix:** keep a **business account**. Every payment from customers goes in, along with the money set aside for taxes and booth rent. Then Jordan pays themselves the **same "salary" every month** into their personal account. Busy months fill the business account; slow months drain it.
""")

nb.code(r"""
# Jordan from Unit 1B: $65,000 a year from customers, $18,000 of business costs.
# The month-to-month pattern below is made up for this example.
SEASON = [0.6, 0.7, 0.9, 1.0, 1.2, 1.3, 1.3, 1.2, 1.0, 1.0, 0.8, 1.0]
RECEIPTS, COSTS = 65_000, 18_000
set_aside = edu_tax.set_aside_rate(RECEIPTS, COSTS, state="ME", p=P)["average"]
available = [RECEIPTS / 12 * m * (1 - set_aside) - COSTS / 12 for m in SEASON]
average = sum(available) / 12

salary = widgets.IntSlider(value=round(average * 0.95, -2), min=1000, max=4500, step=100, description="Jordan's monthly salary ($)", **SLIDER)
buffer = widgets.IntSlider(value=3500, min=0, max=8000, step=250, description="Starting business account ($)", **SLIDER)
display(widgets.VBox([salary, buffer]))

def irregular(salary, buffer):
    t = edu_finance.smooth_irregular_income(available, salary, buffer)
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 4.6))
    ax1.bar(months, t["income"], color=SERIES[0], edgecolor="white", linewidth=2, label="Left after taxes and booth costs")
    ax1.axhline(salary, color="#191919", linestyle="--", linewidth=1.5, label=f"Steady salary: {money(salary)}")
    ax1.yaxis.set_major_formatter(dollars)
    ax1.legend(loc="upper left", fontsize=9)
    ax1.grid(axis="x", visible=False)
    ax1.set_title("What Jordan's business brings in each month", loc="left", fontweight="bold", fontsize=11)
    colors = [SERIES[2] if b >= 0 else SERIES[1] for b in t["balance"]]
    ax2.bar(months, t["balance"], color=colors, edgecolor="white", linewidth=2)
    ax2.axhline(0, color="#191919", linewidth=1)
    ax2.yaxis.set_major_formatter(dollars)
    ax2.grid(axis="x", visible=False)
    low = t["balance"].min()
    verdict = "never runs out" if low >= 0 else f"runs short by {money(-low)}"
    ax2.set_title(f"Business account balance: {verdict}", loc="left", fontweight="bold", fontsize=11)
    if low < 0:
        ax2.text(0.99, 0.97, "Lower the salary or start\nwith more in the account", transform=ax2.transAxes,
                 ha="right", va="top", fontsize=9)
    fig.text(0.01, -0.04, f"Taxes set aside: {set_aside:.0%} of every payment (from Unit 1B). Seasonal pattern is made up for this example.",
             fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()

display(widgets.interactive_output(irregular, dict(salary=salary, buffer=buffer)))
""")

nb.code(r"""
display(Markdown(
    f"Jordan's slowest month leaves only **{money(min(available))}**, but the average month leaves **{money(average)}**. "
    "With a few thousand dollars in the business account to start, Jordan can pay themselves close to the average every month. "
    "**Try it:** set the starting balance to \\$0. What's the highest salary that never runs short?"))
""")

nb.code(r"""
# Notes and sources: written from the data files, so they update when the data does
deposit = FACTS["maine_security_deposit_max_months"]
fact = FACTS["cover_400_with_cash_share"]
lines = [
    "---",
    "**Notes and sources**",
    "* **What this notebook assumes:** take-home pay uses the Unit 1A paycheck calculator (single filer, paid every two weeks, "
    "no 401k or health premium). A teen claimed as a dependent may get some of their withholding back at tax time (Unit 1A, Part 4).",
    f"* **Household spending:** BLS Consumer Expenditure Survey, {CE_YEAR}, via FRED (series CXU…LB0402M for under 25, "
    "LB0101M for all households, LB0102M–LB0106M for income groups). Shares leave out personal insurance and pensions "
    "(mostly Social Security tax and retirement savings).",
    f"* **\\$400 emergency question:** [{fact['source']}]({fact['url']}).",
    f"* **Credit card rate:** Federal Reserve G.19, commercial bank interest rate on credit card plans, accounts assessed interest "
    f"(FRED: TERMCBCCINTNS), {CARD_DATE}.",
    "* **Emergency fund simulation:** illustrative. Surprise costs are example amounts, not data, and interest is charged monthly "
    "on the balance (real cards use the average daily balance).",
    f"* **Rents:** Zillow Observed Rent Index (ZORI), smoothed, all home types, metro areas, {RENT_DATE}. "
    "Free to use with credit to Zillow.",
    f"* **Security deposit limit:** [{deposit['source']}]({deposit['url']}). **30% guideline:** {FACTS['rent_burden_threshold']['source']}.",
    "* **Budgeting tools:** a spreadsheet (Google Sheets has free budget templates) or your bank's app works well. "
    "Track what you actually spend for a month before you set a plan.",
]
display(Markdown("\n".join(lines)))
""")

nb.write(sys.argv[1])
