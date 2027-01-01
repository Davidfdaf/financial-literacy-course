"""Generates Topics/unit_04_start_early.ipynb."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nbtools import Notebook, SETUP_CODE, colab_badge

FILE = "unit_04_start_early.ipynb"
nb = Notebook()

nb.md(rf"""
# Unit 4: Is it worth starting early?

{colab_badge(FILE)}

**In this notebook you will:**
1. See how compound growth works, for you and against you
2. Compare someone who invests from 18 to 28 and stops with someone who starts at 28 and keeps going
3. Test that comparison on 150 years of real stock market history
4. Take apart a car loan to see where each payment goes

Run the **Setup** cell first, then move the sliders in ✏️ **YOUR NUMBERS**.
""")

nb.md("## Setup\nRun this cell first. You don't need to change it.")
nb.code(SETUP_CODE)

nb.md(r"""
## Where this fits: the Money Steps
Compounding is the reason behind two of the steps:
* **Step 4, pay off high-interest debt:** compounding working **against** you
* **Step 6, invest for retirement:** compounding working **for** you
""")
nb.code(r"""
edu_course.show_money_steps(highlight=[4, 6])
""")

nb.md(r"""
## The question
You're 18 and could invest \$50 a month. Is it worth it, or is that too little to matter until you have a "real" job?

Some key words:
* **Simple interest:** you earn interest only on the money you put in.
* **Compound interest:** you earn interest on your money **and** on the interest it already earned.
* **Return:** how much an investment grows in a year, as a percentage. Unlike a bank's interest rate, it isn't guaranteed and can be negative.
* **Real return:** growth after subtracting inflation. It tells you how much more you can *buy*. (Remember Unit 0.)
* **Principal:** the amount you borrowed and still owe, not counting interest.
""")

nb.md(r"""
## Predict first
Double-click this cell, type your guesses, then press Shift + Enter.

**Early** invests \$50 a month from age 18 to 28, then never adds another dollar. **Late** invests \$50 a month from age 28 all the way to 65.

1. Who puts in more of their own money, and about how many times more? **My guess: \_\_\_\_**
2. Who has more at 65? **My guess: \_\_\_\_**
3. You borrow \$25,000 for a car. How much more interest do you pay over 7 years than over 3 years? **My guess: \_\_\_\_**
""")

nb.md(r"""
## Part 1: Interest on your interest
Move the sliders to compare simple and compound interest on the same \$1,000.
""")
nb.code(r"""
rate = widgets.FloatSlider(value=7, min=0.5, max=30, step=0.5, description="Yearly rate (%)", **SLIDER)
years = widgets.IntSlider(value=40, min=1, max=50, description="Years", **SLIDER)
display(widgets.VBox([rate, years]))

def part1_compound(rate, years):
    t = list(range(years + 1))
    simple = [1000 * (1 + rate / 100 * y) for y in t]
    compound = [1000 * (1 + rate / 100) ** y for y in t]
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.plot(t, compound, color=SERIES[0], linewidth=2.5, label=f"Compound: {money(compound[-1])}")
    ax.plot(t, simple, color=SERIES[1], linewidth=2.5, label=f"Simple: {money(simple[-1])}")
    ax.fill_between(t, simple, compound, color=SERIES[0], alpha=0.12, label="Interest earned on interest")
    ax.yaxis.set_major_formatter(dollars)
    ax.set_ylim(0)
    ax.set_xlabel("Years")
    ax.legend(frameon=False, loc="upper left")
    ax.set_title(f"\\$1,000 at {rate:g}% for {years} year{'s' if years != 1 else ''}", loc="left", fontweight="bold")
    plt.tight_layout()
    plt.show()

display(widgets.interactive_output(part1_compound, dict(rate=rate, years=years)))
""")

nb.md(r"""
**Notice:** the lines start out almost together. Compounding is slow at first, then speeds up, so **time** matters as much as the rate.

### A shortcut: the Rule of 72
Divide 72 by the yearly rate to get roughly how many years it takes to double. The same rule works for money you **save** and money you **owe**.
""")
nb.code(r"""
import math
savings_rate = edu_data.national_savings_rate()
tbill = edu_data.fred("TB3MS")
card_apr = edu_data.fred("TERMCBCCINTNS")

def double_row(name, r):
    r = float(r)
    return {"": name, "Yearly rate": f"{r:.2f}%", "Rule of 72 says": f"{72 / r:.1f} years",
            "Exact answer": f"{math.log(2) / math.log(1 + r / 100):.1f} years"}

display(pd.DataFrame([
    double_row(f"Average savings account ({savings_rate.index[-1]:%b %Y})", savings_rate.iloc[-1]),
    double_row(f"3-month Treasury bill ({tbill.index[-1]:%b %Y})", tbill.iloc[-1]),
    double_row(f"Credit card debt, if you paid nothing ({card_apr.index[-1]:%b %Y})", card_apr.iloc[-1]),
]).set_index(""))
display(Markdown("The rule is a good estimate for rates of roughly 4–12%, and gets less exact outside that range. "
                 "The credit card row ignores late fees, which would make the debt double even sooner."))
""")

nb.md(r"""
## ✏️ YOUR NUMBERS
These sliders control Parts 2 and 3.
* All amounts are in **today's dollars**, so the results show real buying power. That assumes both people raise their monthly amount with inflation.
* **Real return** only affects Part 2. Part 3 uses what actually happened.
""")
nb.code(r"""
stocks = edu_data.stock_history()          # U.S. stocks since 1871, dividends reinvested, inflation removed
HISTORY_AVG = edu_finance.average_annual_rate(stocks.iloc[0], stocks.iloc[-1], (len(stocks) - 1) / 12)
display(Markdown(f"From {stocks.index[0]:%Y} to {stocks.index[-1]:%Y}, large U.S. stocks grew about "
                 f"**{HISTORY_AVG:.1%} a year** after inflation, before any fees or taxes. "
                 "That's the past, not a promise."))

monthly = widgets.IntSlider(value=50, min=10, max=500, step=10, description="Invested per month ($)", **SLIDER)
early_start = widgets.IntSlider(value=18, min=14, max=25, description="Early starts at age", **SLIDER)
early_years = widgets.IntSlider(value=10, min=1, max=20, description="Early invests for (years)", **SLIDER)
late_start = widgets.IntSlider(value=28, min=26, max=50, description="Late starts at age", **SLIDER)
retire = widgets.IntSlider(value=65, min=55, max=70, description="Both stop at age", **SLIDER)
real_return = widgets.FloatSlider(value=7, min=0, max=10, step=0.25, description="Real return per year (%)", readout_format=".2f", **SLIDER)
display(widgets.VBox([monthly, early_start, early_years, late_start, retire, real_return]))
plan_controls = dict(monthly=monthly, early_start=early_start, early_years=early_years, late_start=late_start, retire=retire)

EARLY, LATE, ALWAYS = SERIES[0], SERIES[1], SERIES[2]

def plans(monthly, early_start, early_years, late_start, retire):
    '''Month-by-month contributions for the three people.'''
    span = retire - early_start
    return {
        "Early": edu_finance.monthly_plan(0, early_years, span - early_years, monthly),
        "Late": edu_finance.monthly_plan(late_start - early_start, retire - late_start, 0, monthly),
        "Never stops": edu_finance.monthly_plan(0, span, 0, monthly),
    }
""")

nb.md(r"""
## Part 2: Early vs Late at a steady return
First, the version you may have seen online: everyone earns the same return every single year.
""")
nb.code(r"""
def part2_steady(real_return, **who):
    p = plans(**who)
    paths = {name: edu_finance.grow_contributions(c, real_return / 100) for name, c in p.items()}
    ages = [who["early_start"] + (m + 1) / 12 for m in range(len(p["Early"]))]
    fig, (ax, bars) = plt.subplots(1, 2, figsize=(13, 5), gridspec_kw={"width_ratios": [1.5, 1]})
    for name, color in [("Early", EARLY), ("Late", LATE)]:
        ax.plot(ages, paths[name], color=color, linewidth=2.5, label=name)
    ax.axvspan(who["early_start"], who["early_start"] + who["early_years"], color=EARLY, alpha=0.1)
    ax.text(who["early_start"] + 0.4, 0.72, "Early is\ninvesting", color=EARLY, fontsize=9, va="top",
            transform=ax.get_xaxis_transform())
    ax.yaxis.set_major_formatter(dollars)
    ax.set_ylim(0)
    ax.set_xlabel("Age")
    ax.legend(frameon=False, loc="upper left")
    ax.set_title(f"Balance at {real_return:g}% a year (today's dollars)", loc="left", fontweight="bold", fontsize=11)

    names = ["Early", "Late"]
    put_in = [p[n].sum() for n in names]
    ends = [paths[n][-1] for n in names]
    x = range(len(names))
    bars.bar([i - 0.2 for i in x], put_in, width=0.38, color="#b5b5b5", label="Put in")
    bars.bar([i + 0.2 for i in x], ends, width=0.38, color=[EARLY, LATE])
    for i in x:
        bars.text(i - 0.2, put_in[i], money(put_in[i]), ha="center", va="bottom", fontsize=9)
        bars.text(i + 0.2, ends[i], money(ends[i]), ha="center", va="bottom", fontsize=9)
    bars.set_xticks(list(x), names)
    bars.set_ylim(0, max(ends + put_in) * 1.12)
    bars.yaxis.set_major_formatter(dollars)
    bars.grid(axis="x", visible=False)
    bars.set_title(f"Put in (gray) vs value at {who['retire']} (color)", loc="left", fontweight="bold", fontsize=11)
    plt.tight_layout()
    plt.show()

    ahead = "Early" if ends[0] > ends[1] else "Late"
    display(Markdown(f"At {real_return:g}% a year, **{ahead}** finishes ahead: Early has {money(ends[0])} from {money(put_in[0])} put in, "
                     f"and Late has {money(ends[1])} from {money(put_in[1])}. "
                     f"Someone who starts with Early and **never stops** would have **{money(paths['Never stops'][-1])}**."))

display(widgets.interactive_output(part2_steady, dict(real_return=real_return, **plan_controls)))
""")

nb.md(r"""
**Try it now:** slide the real return down to 6%, then 5%. Who wins? A small change in one assumption flips the answer, so whoever picks the return can pick the winner. We need real data.
""")

nb.md(r"""
## Part 3: What really happened?
Real markets don't grow by the same amount every year. So let's **replay history**: pretend Early began investing in January 1871, then January 1872, and so on, and use the actual returns that followed.
""")
nb.code(r"""
def replay(who):
    '''Ending values for each January start, one column per person.'''
    ends = pd.DataFrame({name: edu_finance.replay_history(stocks, c) for name, c in plans(**who).items()})
    ends = ends[ends.index.month == 1]
    ends.index = ends.index.year
    return ends

def part3_history(**who):
    ends = replay(who)
    wins = (ends["Early"] > ends["Late"]).mean()
    fig, ax = plt.subplots(figsize=(12, 5.2))
    ax.plot(ends.index, ends["Early"], color=EARLY, linewidth=2.2, label="Early")
    ax.plot(ends.index, ends["Late"], color=LATE, linewidth=2.2, label="Late")
    ax.fill_between(ends.index, ends["Early"], ends["Late"], where=ends["Early"] > ends["Late"],
                    interpolate=True, color=EARLY, alpha=0.18)
    ax.fill_between(ends.index, ends["Early"], ends["Late"], where=ends["Early"] <= ends["Late"],
                    interpolate=True, color=LATE, alpha=0.18)
    ax.yaxis.set_major_formatter(dollars)
    ax.set_ylim(0)
    ax.set_xlabel(f"Year Early turned {who['early_start']}")
    ax.set_ylabel(f"Value at {who['retire']}, today's dollars")
    ax.legend(frameon=False, loc="upper left")
    ax.set_title(f"Early beat Late in {wins:.0%} of {len(ends)} starting years", loc="left", fontweight="bold")
    fig.text(0.01, -0.03, f"The last starting year is {ends.index[-1]}: anyone who started later hasn't reached {who['retire']} "
             "in the data yet. Source: Robert Shiller, Yale. No fees or taxes.", fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()
    table = pd.DataFrame({
        "Put in": {n: c.sum() for n, c in plans(**who).items()},
        "Worst start year": ends.min(), "Middle (median)": ends.median(), "Best start year": ends.max(),
    })
    display(table.apply(lambda col: col.map(lambda v: f"${v:,.0f}")))

display(widgets.interactive_output(part3_history, plan_controls))
""")

nb.md(r"""
**Reading the chart**
* Each point is a whole investing lifetime. Blue shading means Early finished ahead; orange means Late did.
* With the starting slider values, **Early loses a little more often than not**. The popular claim that the early starter always wins isn't true.
* But look at the "Put in" column. Early usually ends up **close to Late with about a quarter of the money**. That's what time does.
* The person who **never stops** beats both, every time.
* **Be careful with the percentage.** 1950's lifetime and 1951's lifetime share almost all the same years, so these aren't 100 separate experiments. 150 years holds only about three lifetimes that don't overlap.
* This is one country that did unusually well, and it leaves out fees and taxes. Your future could be better or worse.
""")

nb.md(r"""
## Part 4: The other direction, borrowing
With a car loan, a mortgage, or a federal student loan, you pay **interest on what you still owe**. Each payment covers that month's interest first, and the rest pays down the principal. Paying a loan off this way is called **amortization**.
""")
nb.code(r"""
car_rate = edu_data.fred("TERMCBAUTO48NS")
price = widgets.IntSlider(value=25_000, min=2_000, max=60_000, step=500, description="Amount borrowed ($)", **SLIDER)
apr = widgets.FloatSlider(value=round(float(car_rate.iloc[-1]), 1), min=0, max=25, step=0.1, description="Loan rate, APR (%)", **SLIDER)
term = widgets.Dropdown(options=[(f"{m} months ({m // 12} years)", m) for m in (36, 48, 60, 72, 84)], value=72, description="Length of loan", **SLIDER)
display(widgets.VBox([price, apr, term]))
display(Markdown(f"The average bank rate on a 4-year new car loan was **{car_rate.iloc[-1]:.2f}%** in {car_rate.index[-1]:%B %Y}. "
                 "First-time borrowers often pay more."))
loan_controls = dict(price=price, apr=apr, term=term)

def part4_loan(price, apr, term):
    s = edu_finance.loan_schedule(price, apr / 100, term)
    fig, ax = plt.subplots(figsize=(12, 4.4))
    ax.bar(s.index, s["principal"], color=SERIES[0], width=0.85, label="Pays down what you owe")
    ax.bar(s.index, s["interest"], bottom=s["principal"], color=SERIES[1], width=0.85, label="Interest")
    ax.yaxis.set_major_formatter(dollars)
    ax.set_xlabel("Month")
    ax.set_ylim(0, s["payment"].max() * 1.25)
    ax.grid(axis="x", visible=False)
    ax.legend(frameon=False, loc="upper right", ncol=2)
    ax.set_title(f"Payment: {money(s['payment'].iloc[0])} a month. Total interest: {money(s['interest'].sum())}",
                 loc="left", fontweight="bold")
    plt.tight_layout()
    plt.show()

    rows = []
    for months in (36, 48, 60, 72, 84):
        t = edu_finance.loan_schedule(price, apr / 100, months)
        rows.append({"Length": f"{months} months", "Monthly payment": f"${t['payment'].iloc[0]:,.0f}",
                     "Total interest": f"${t['interest'].sum():,.0f}", "Total paid": f"${t['payment'].sum():,.0f}",
                     "Still owed after 3 years": f"${t['balance'].loc[36]:,.0f}"})
    display(pd.DataFrame(rows).set_index("Length"))

display(widgets.interactive_output(part4_loan, loan_controls))
""")
nb.md(r"""
**Notice**
* A longer loan has a **smaller payment but a bigger total cost**. Ads show you the payment. Ask for the total.
* Look at the last column. Cars lose value quickly, so with a long loan you can owe more than the car is worth. That's called being **underwater**, and it's a problem if the car is wrecked or you need to sell it.
* **Credit cards are different.** Most add interest **every day**, and unpaid interest starts earning interest too. That's true compounding against you, and it's where Unit 5 starts.
""")

nb.md("## What did we find?\nThe cell below writes a summary from **your** numbers.")
nb.code(r"""
def summary(price, apr, term, **who):
    p, ends = plans(**who), replay(who)
    mid = ends.median()
    interest = {m: edu_finance.loan_schedule(price, apr / 100, m)["interest"].sum() for m in (36, 84)}
    display(Markdown(
        f"* Early put in **{money(p['Early'].sum())}** and Late put in **{money(p['Late'].sum())}**.\n"
        f"* In a middle-of-the-road starting year, Early ended with **{money(mid['Early'])}**, Late with **{money(mid['Late'])}**, "
        f"and someone who never stopped with **{money(mid['Never stops'])}**.\n"
        f"* Early finished ahead of Late in **{(ends['Early'] > ends['Late']).mean():.0%}** of starting years.\n"
        f"* Borrowing {money(price)} at {apr:g}% costs **{money(interest[36])}** in interest over 3 years and **{money(interest[84])}** over 7."))

display(widgets.interactive_output(summary, dict(**loan_controls, **plan_controls)))
""")
nb.md(r"""
**Big ideas**
* **Time does a lot of the work.** Small amounts invested early can rival much larger amounts invested later.
* **Starting early *and* continuing beats everything else.** If you're already past 18, the best time left to start is now.
* **Check the assumptions.** A convincing chart can depend on one number someone chose.
* **Compounding doesn't take sides.** It builds savings, and it builds unpaid debt.
* **Order still matters.** An emergency fund and paying off high-interest debt come before investing (Money Steps 2 and 4). Not everyone can invest at 18, and that's okay.

Look back at your predictions. How close were you?
""")

nb.md(r"""
## Try this
1. Set "Early invests for" to 5 years. How often does Early win now?
2. Move Late's start to 35. What does waiting 7 more years cost Late?
3. Find the real return in Part 2 where Early and Late tie.
4. Find a car you'd like, enter the price, and compare a 36-month loan with an 84-month one. Which payment would fit your Unit 2 budget?

**For your plan:** choose a monthly amount your persona could invest in their first year of work. Set both the amount and the starting age, then record what the "never stops" person has at 65 in the middle starting year.

**Exit ticket:** a friend says, *"Starting 10 years later just means 10 years less growth."* Use a number from this notebook to explain what they're missing.
""")

nb.md(r"""
## Go deeper (optional)
### APR vs APY
* **APR** is the yearly rate *before* counting compounding. Lenders advertise it.
* **APY** is what you actually earn or owe over a year *after* compounding. Banks advertise it for savings.

The more often interest is added, the bigger the gap.
""")
nb.code(r"""
latest_card = float(card_apr.iloc[-1])
rows = []
for name, r in [("Savings at 4%", 4.0), (f"Average credit card rate, {latest_card:.2f}%", latest_card)]:
    rows.append({"APR": name, **{label: f"{((1 + r / 100 / n) ** n - 1) * 100:.2f}%"
                 for label, n in [("Added yearly", 1), ("Added monthly", 12), ("Added daily", 365)]}})
display(pd.DataFrame(rows).set_index("APR"))
""")
nb.md(r"""
### A mortgage, and the power of paying extra
Over 30 years, interest can cost more than the house loan itself. See what an extra payment each month does.
""")
nb.code(r"""
mortgage_rate = edu_data.fred("MORTGAGE30US")
loan = widgets.IntSlider(value=300_000, min=50_000, max=800_000, step=10_000, description="Mortgage ($)", **SLIDER)
m_rate = widgets.FloatSlider(value=round(float(mortgage_rate.iloc[-1]), 1), min=1, max=12, step=0.1, description="Rate (%)", **SLIDER)
extra = widgets.IntSlider(value=200, min=0, max=2_000, step=50, description="Extra per month ($)", **SLIDER)
display(widgets.VBox([loan, m_rate, extra]))

def mortgage(loan, m_rate, extra):
    base = edu_finance.loan_schedule(loan, m_rate / 100, 360)
    more = edu_finance.loan_schedule(loan, m_rate / 100, 360, extra=extra)
    fig, ax = plt.subplots(figsize=(11, 4.4))
    ax.plot([0, *(base.index / 12)], [loan, *base["balance"]], color=SERIES[1], linewidth=2.3, label="Regular payments")
    ax.plot([0, *(more.index / 12)], [loan, *more["balance"]], color=SERIES[0], linewidth=2.3, label=f"With {money(extra)} extra a month")
    ax.yaxis.set_major_formatter(dollars)
    ax.set_ylim(0)
    ax.set_xlabel("Years")
    ax.set_ylabel("Still owed")
    ax.legend(frameon=False)
    ax.set_title(f"Paid off in {len(more) / 12:.1f} years instead of 30", loc="left", fontweight="bold")
    plt.tight_layout()
    plt.show()
    first = base.iloc[0]
    display(Markdown(f"* Of the first {money(first['payment'])} payment, **{money(first['interest'])}** is interest.\n"
                     f"* Total interest: **{money(base['interest'].sum())}** with regular payments, "
                     f"**{money(more['interest'].sum())}** with the extra."))

display(widgets.interactive_output(mortgage, dict(loan=loan, m_rate=m_rate, extra=extra)))
""")
nb.md(r"""
### Student loans: when simple interest turns into compound
Federal student loans charge **simple** interest: interest is figured on the principal only. But on an **unsubsidized** loan, interest builds up while you're in school. If that unpaid interest is later added to the principal, which is called **capitalizing**, you then pay interest on it too.

**Investigate:** a student borrows \$5,000 at 6% and pays nothing for 4 years. How much interest builds up? If all of it is capitalized, how much interest builds up in the next year, and how much would it have been otherwise? (Check your answer: \$1,200, then \$372 instead of \$300.)

Unit 7 covers how to pay for college.
""")

nb.code(r"""
# Notes and sources: written from the data files, so they update when the data does
lines = [
    "---",
    "**Notes and sources**",
    f"* **Stock history:** Robert Shiller, [Yale online data](http://www.econ.yale.edu/~shiller/data.htm), S&P Composite real total return "
    f"price, {stocks.index[0]:%B %Y} – {stocks.index[-1]:%B %Y}. Dividends are reinvested and inflation is removed. "
    "Prices are monthly averages, and early years come from reconstructed records. No one could buy a fund tracking this index for most of that time.",
    f"* **Loan rates:** Federal Reserve G.19 via FRED: 48-month new car loans at banks (TERMCBAUTO48NS, {car_rate.index[-1]:%B %Y}) and "
    f"credit cards (TERMCBCCINTNS, {card_apr.index[-1]:%B %Y}). Mortgages: Freddie Mac 30-year average via FRED (MORTGAGE30US, {mortgage_rate.index[-1]:%B %Y}).",
    "* **Savings and Treasury bill rates:** FDIC national rates and Federal Reserve H.15 via FRED (SNDR, TB3MS).",
    "* **Assumptions:** money is invested at the start of each month, and monthly amounts rise with inflation. "
    "Investment results leave out fees and taxes, which would lower them (Units 10–11). Loan examples leave out fees, sales tax, and trade-ins.",
]
display(Markdown("\n".join(lines)))
""")

nb.write(sys.argv[1])
