"""Generates Topics/unit_03_is_your_savings_keeping_up.ipynb."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nbtools import Notebook, SETUP_CODE, colab_badge

FILE = "unit_03_is_your_savings_keeping_up.ipynb"
nb = Notebook()

nb.md(rf"""
# Unit 3: Is your savings keeping up?

{colab_badge(FILE)}

**In this notebook you will:**
1. Compare where you can keep money: checking, savings, CDs, and Treasury bills
2. See what inflation does to money in a low-interest account
3. Check how safe banks really are, using every U.S. bank failure since 1934
4. Add up what bank fees, and having no bank at all, can cost

Run the **Setup** cell first, then move the sliders in ✏️ **YOUR NUMBERS**.
""")

nb.md("## Setup\nRun this cell first. You don't need to change it.")
nb.code(SETUP_CODE)

nb.md(r"""
## Where this fits: the Money Steps
Two Money Steps are about money you keep safe and ready to use:
* **Step 2, starter emergency fund** (\$500–1,000)
* **Step 5, full emergency fund** (3–6 months of expenses)

This unit is about **where** that money should live.
""")
nb.code(r"""
edu_course.show_money_steps(highlight=[2, 5])
""")

nb.md(r"""
## The question
A common belief: *"Money in the bank is safe, so it can't lose value."*

**Half right.** Money in an insured bank is extremely safe from *disappearing*. But it can still lose *buying power*: if prices rise faster than your account pays interest, the same dollars buy less every year. (Remember Unit 0.)

Some key words:
* **Checking account:** for paying bills and spending, with a debit card. Usually pays little or no interest.
* **Savings account:** for money you're saving. Pays interest. A **high-yield savings account** (often at an online bank) pays much more than a typical one.
* **Interest rate (APY):** how much the bank pays you per year, as a percentage of your balance.
* **CD (certificate of deposit):** you agree to leave money at a bank for a set time (say, 12 months) for a fixed rate. Taking it out early costs a penalty.
* **Treasury bill (T-bill):** a short loan to the U.S. government, from 4 weeks to 1 year. You can buy them at any brokerage.
* **FDIC / NCUA insurance:** the federal government's guarantee on bank (FDIC) and credit union (NCUA) deposits.
""")

nb.md(r"""
## Predict first
Double-click this cell, type your guesses, then press Shift + Enter.

1. You put \$1,000 in an average savings account in 2009 and never touched it. Today, does it buy **more** or **less** than it did in 2009? **My guess: \_\_\_\_**
2. Since 1934, how many people have lost money in FDIC-insured accounts when their bank failed? **My guess: \_\_\_\_**
""")

nb.md(r"""
## ✏️ YOUR NUMBERS
Move the sliders. Everything below updates.
* **Big-bank savings rate:** many large banks pay about 0.01% on basic savings accounts. Check what your bank pays and enter it.
""")

nb.code(r"""
cpi_monthly = edu_data.fred("CPIAUCNS").resample("MS").mean().interpolate(limit=1, limit_area="inside")
savings_rate = edu_data.national_savings_rate()
tbill = edu_data.fred("TB3MS")
cd_rate = edu_data.fred("NDR12MCD")
LAST_YEAR = cpi_monthly.index[-1].year

amount = widgets.IntSlider(value=1000, min=100, max=10_000, step=100, description="Amount saved ($)", **SLIDER)
start_year = widgets.IntSlider(value=2009, min=1934, max=LAST_YEAR - 1, description="Year you start saving", **SLIDER)
big_bank = widgets.FloatSlider(value=0.01, min=0, max=1, step=0.01, description="Big-bank savings rate (%)", readout_format=".2f", **SLIDER)
display(widgets.VBox([amount, start_year, big_bank]))
controls = dict(amount=amount, start_year=start_year, big_bank=big_bank)
""")

nb.md(r"""
## Part 1: Where should each dollar live?

| | Checking | Savings / high-yield savings | CD | Treasury bills | Stocks (Unit 10) |
|---|---|---|---|---|---|
| **Best for** | Paying bills, spending | Emergency fund, goals in the next few years | Money you won't need for a set time | Money you won't need for weeks to a year | Goals 5+ years away |
| **Can you get it anytime?** | Yes | Yes | Only with a penalty | Sell anytime at a brokerage (the price can move a little) | Yes, but the price can be way down |
| **Protected by** | FDIC / NCUA | FDIC / NCUA | FDIC / NCUA | The U.S. government | Nothing protects the price |
| **Can the value drop?** | No | No | No | Very little, if held to the end | Yes, a lot |
| **Interest** | Little or none | Low to good | Fixed for the term | Changes with the market | None guaranteed |

Here's what each pays right now, compared with inflation over the past year.
""")

nb.code(r"""
def part1_rates(amount, start_year, big_bank):
    inflation = (cpi_monthly.iloc[-1] / cpi_monthly.iloc[-13] - 1) * 100
    rates = pd.Series({
        "Big-bank savings (your slider)": big_bank,
        "Average savings account": savings_rate.iloc[-1],
        "Average 12-month CD": cd_rate.iloc[-1],
        "3-month Treasury bill": tbill.iloc[-1],
    }).sort_values()
    fig, ax = plt.subplots(figsize=(11, 4.2))
    colors = [SERIES[2] if r > inflation else SERIES[1] for r in rates.values]
    ax.barh(rates.index, rates.values, color=colors, edgecolor="white", linewidth=2, height=0.6)
    for i, r in enumerate(rates.values):
        ax.text(r + 0.05, i, f"{r:.2f}%", va="center", fontsize=10)
    ax.axvline(inflation, color="#191919", linestyle="--", linewidth=1.3)
    ax.text(inflation, len(rates) - 0.45, f" Inflation, past 12 months: {inflation:.1f}%", fontsize=9, va="bottom")
    ax.set_xlim(0, max(rates.max(), inflation) * 1.3)
    ax.set_ylim(-0.6, len(rates))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.0f}%"))
    ax.grid(axis="y", visible=False)
    beat = (rates > inflation).sum()
    ax.set_title(f"{beat} of {len(rates)} beat inflation right now (aqua = beats it, orange = loses buying power)",
                 loc="left", fontweight="bold", fontsize=11)
    dates = (f"Rates: FDIC national averages ({savings_rate.index[-1]:%B %Y}), Treasury bill ({tbill.index[-1]:%B %Y}). "
             f"Inflation: CPI, {cpi_monthly.index[-13]:%B %Y} to {cpi_monthly.index[-1]:%B %Y}.")
    fig.text(0.01, -0.03, dates, fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()

display(widgets.interactive_output(part1_rates, controls))
""")

nb.md(r"""
**Notice:** the *average* savings account pays far less than a T-bill. Averages include lots of big banks paying almost nothing. Online banks and many credit unions often pay much more, so **shop around before you open an account**: the difference can be 10 times or more.
""")

nb.md(r"""
## Part 2: Your savings over time, in buying power
What can your money buy over the years if you leave it in each place? This chart adjusts for inflation, like Unit 0. A falling line means your money buys less, even if the dollar amount went up.
""")

nb.code(r"""
def part2_growth(amount, start_year, big_bank):
    cpi = cpi_monthly.loc[f"{start_year}-01-01":]
    accounts = {"Under the mattress (0%)": 0.0, f"Big-bank savings ({big_bank:.2f}%)": big_bank}
    if start_year >= savings_rate.index[0].year:   # data starts May 2009; earlier months use the first rate
        accounts["Average savings account"] = savings_rate
    accounts["3-month Treasury bills"] = tbill
    power = edu_finance.grow_savings(amount, accounts, cpi)
    nominal = power.attrs["nominal"]

    fig, ax = plt.subplots(figsize=(11, 5.2))
    # Each account keeps the same color whichever lines are shown
    palette = {"Under the mattress": "#8c8c8c", "Big-bank": SERIES[1], "Average savings": SERIES[0], "3-month Treasury": SERIES[2]}
    color_for = {name: next(c for key, c in palette.items() if name.startswith(key)) for name in power.columns}
    for name in power.columns:
        ax.plot(power.index, power[name], color=color_for[name], linewidth=2)
    span = power.index[-1] - power.index[0]
    # End labels, nudged apart so lines that finish close together stay readable
    ends = power.iloc[-1].sort_values()
    lo, hi = min(power.min().min(), amount), max(power.max().max(), amount)
    gap = (hi - lo) * 0.05
    placed = []
    for name, value in ends.items():
        y = max(value, placed[-1] + gap) if placed else value
        placed.append(y)
        ax.annotate(f"{name}: {money(value)}", (power.index[-1], value), xytext=(power.index[-1] + span * 0.015, y),
                    textcoords="data", va="center", fontsize=9, color="#191919",
                    xycoords="data", annotation_clip=False)
    ax.axhline(amount, color="#999999", linewidth=1, linestyle=":")
    ax.yaxis.set_major_formatter(dollars)
    first, last = power.index[0].year, power.index[-1].year
    step = next(s for s in [1, 2, 5, 10, 20] if (last - first) / s <= 9)
    years = [y for y in range(first, last + 1) if y % step == 0 or y == first]
    if len(years) > 1 and years[1] - years[0] <= step / 2:
        years.pop(1)
    ax.set_xticks([pd.Timestamp(f"{y}-01-01") for y in years], [str(y) for y in years])
    ax.set_xlim(power.index[0], power.index[-1] + span * 0.42)
    ax.set_ylabel(f"What it buys, in {start_year} dollars")
    ax.set_title(f"{money(amount)} saved in {start_year}: what it can buy today", loc="left", fontweight="bold")
    note = (f"Average savings rate data starts {savings_rate.index[0]:%B %Y}; earlier months in {start_year} use that first rate. "
            if "Average savings account" in power.columns
            else f"The average savings account line starts in {savings_rate.index[0]:%Y}; pick a later year to see it. ")
    fig.text(0.01, -0.03, note + "Interest added monthly. Buying power adjusted with CPI. Sources: FDIC national rates and "
             "Federal Reserve T-bill rates via FRED.", fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()

    table = pd.DataFrame({
        "Dollars in the account today": nominal.iloc[-1].map(lambda v: f"${v:,.0f}"),
        f"What that buys, in {start_year} dollars": power.iloc[-1].map(lambda v: f"${v:,.0f}"),
    })
    display(table)

display(widgets.interactive_output(part2_growth, controls))
""")

nb.md(r"""
**Reading the chart**
* The dotted line is what your money could buy when you saved it. **Above the line, you're beating inflation. Below it, you're losing buying power.**
* The big-bank account's balance barely grows, so it falls almost exactly as fast as cash under a mattress.
* **T-bills** (and good high-yield savings accounts, which move with them) are about the best a safe account can do. Over long stretches they've roughly **matched** inflation: a little ahead starting from 1950, 1970, or 1980, a little behind starting from 2000. Since 2009 they've fallen behind, because rates sat near zero in 2009–2015 and 2020–2021, and inflation jumped in 2021–2022.
* So even the best safe account mostly **keeps up**; it doesn't get you ahead. Try start years of 1950, 1980, and 2000 to see for yourself.
* **This is why the Money Steps don't stop at saving.** An emergency fund's job is to be safe and ready. Money for goals decades away belongs in investments (Units 9–11).
""")

nb.md(r"""
## Part 3: Is the bank safe?
When a bank fails, the FDIC steps in. Here is every FDIC-insured bank failure since insurance began in 1934.
""")

nb.code(r"""
failures = edu_data.fdic_bank_failures()
per_year = failures.groupby(failures["date"].dt.year).size().reindex(range(1934, failures["date"].dt.year.max() + 1), fill_value=0)

fig, ax = plt.subplots(figsize=(12, 4.8))
ax.bar(per_year.index, per_year.values, color=SERIES[0], width=0.8)
for (lo, hi), label in {(1984, 1992): "Savings-and-loan crisis\n(1980s–early 1990s)",
                        (2008, 2012): "2008 financial crisis",
                        (2023, 2023): "2023: Silicon Valley Bank,\nSignature, First Republic"}.items():
    peak = per_year.loc[lo:hi]
    ax.annotate(label, (peak.idxmax(), peak.max()), xytext=(0, 18), textcoords="offset points",
                ha="center", fontsize=9, arrowprops=dict(arrowstyle="-", color="#999999"))
ax.set_ylim(0, per_year.max() * 1.3)
ax.set_ylabel("Banks that failed")
ax.grid(axis="x", visible=False)
ax.set_title(f"{len(failures):,} U.S. bank failures since 1934", loc="left", fontweight="bold")
fig.text(0.01, -0.03, f"Source: FDIC BankFind failures data, through {failures['date'].max():%B %Y}.", fontsize=8, color="gray")
plt.tight_layout()
plt.show()

fact = FACTS["fdic_no_insured_loss"]
limit = FACTS["deposit_insurance_limit"]
display(Markdown(f"**And yet:** *\"{fact['quote']}\"* ([FDIC]({fact['url']}))\n\n"
                 f"Banks fail. Insured money doesn't disappear. The limit is **{money(limit['value'])} per person, per bank, "
                 "per type of account** (for example, your own account and a joint account are covered separately). "
                 "Credit unions are covered to the same limit by the NCUA."))
""")

nb.code(r"""
sipc = FACTS["sipc_limit"]
display(Markdown(f'''
**Watch out: not everything that holds your money is a bank.**
* **Many money apps aren't banks.** They partner with a bank behind the scenes. Your money is only FDIC-insured if it actually reaches that bank *and* the records show it's yours. In 2024, Synapse, a company that connected several apps to their partner banks, went bankrupt, and some customers couldn't get to their money for months. Before you keep savings in an app, find the name of the bank that holds the money.
* **Brokerages are covered by SIPC, not the FDIC.** If a brokerage firm fails, SIPC protects up to {money(sipc["value"])} per customer, including {money(sipc["cash_limit"])} of cash. It does **not** protect you if your investments lose value. ([SIPC]({sipc["url"]}))
* **Crypto exchanges** are not banks and not covered by the FDIC.
'''))
""")

nb.md(r"""
## Part 4: What fees can cost you
""")

nb.code(r"""
unbanked = FACTS["unbanked_share"]
display(Markdown(
    f"In {unbanked['year']}, **{unbanked['value']:.1%} of U.S. households** (about {unbanked['households_millions']} million) "
    f"had no bank or credit union account. The most common reason they gave: not having enough money to keep an account. "
    f"([FDIC survey]({unbanked['url']}))\n\n"
    "Without an account, cashing a paycheck usually costs a fee every time. With an account, the trap to watch for is "
    "**overdraft fees**: if you spend more than you have, many banks cover it and charge you a fee. "
    "The fee amounts below are examples. Fees vary a lot, so check your bank's fee list."))

overdrafts = widgets.IntSlider(value=6, min=0, max=24, description="Overdrafts per year", **SLIDER)
overdraft_fee = widgets.IntSlider(value=30, min=0, max=40, description="Overdraft fee ($)", **SLIDER)
checks = widgets.IntSlider(value=26, min=0, max=52, description="Paychecks cashed per year", **SLIDER)
check_amount = widgets.IntSlider(value=1300, min=100, max=3000, step=50, description="Paycheck amount ($)", **SLIDER)
cash_fee = widgets.FloatSlider(value=3, min=0, max=6, step=0.25, description="Check-cashing fee (%)", **SLIDER)
display(widgets.VBox([overdrafts, overdraft_fee, checks, check_amount, cash_fee]))
fee_controls = dict(overdrafts=overdrafts, overdraft_fee=overdraft_fee, checks=checks, check_amount=check_amount, cash_fee=cash_fee)

def part4_fees(overdrafts, overdraft_fee, checks, check_amount, cash_fee):
    costs = pd.Series({
        "Free checking account,\nno overdrafts": 0.0,
        "Bank account with\noverdrafts": edu_finance.yearly_fee_cost(overdraft_fee, overdrafts),
        "No bank account:\ncheck-cashing fees": edu_finance.yearly_fee_cost(check_amount * cash_fee / 100, checks),
    })
    fig, ax = plt.subplots(figsize=(11, 4))
    ax.barh(costs.index, costs.values, color=[SERIES[2], SERIES[1], SERIES[1]], edgecolor="white", linewidth=2, height=0.6)
    for i, c in enumerate(costs.values):
        label = "\\$0 a year" if c == 0 else f"{money(c)} a year  (about {c / 20:.0f} hours of work at \\$20/hour)"
        ax.text(c + costs.max() * 0.01 + 1, i, label, va="center", fontsize=10)
    ax.set_xlim(0, max(costs.max(), 1) * 1.9)
    ax.xaxis.set_major_formatter(dollars)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    ax.set_title("What a year of fees costs", loc="left", fontweight="bold")
    fig.text(0.01, -0.03, "Fee amounts are examples you set with the sliders, not data.", fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()

display(widgets.interactive_output(part4_fees, fee_controls))
""")

nb.md(r"""
**How to avoid overdraft fees**
* **Say no to overdraft coverage for debit cards.** By law, banks need your permission before charging overdraft fees on ATM and everyday debit card purchases. If you don't opt in, the purchase is simply declined.
* **Turn on low-balance alerts** in your bank's app.
* **Link your savings account** so the bank can move money over instead of charging a fee (check whether this costs anything).
* **Look for accounts with no overdraft fees.** Many online banks and credit unions have dropped them.
""")

nb.md(r"""
## What did we find?
The cell below writes a summary from **your** numbers.
""")

nb.code(r"""
def summary(amount, start_year, big_bank):
    cpi = cpi_monthly.loc[f"{start_year}-01-01":]
    power = edu_finance.grow_savings(amount, {"bank": big_bank, "tbill": tbill}, cpi)
    bank_end, tbill_end = power["bank"].iloc[-1], power["tbill"].iloc[-1]
    display(Markdown(
        f"* {money(amount)} in a {big_bank:.2f}% account from {start_year} now buys what **{money(bank_end)}** bought then: "
        f"a loss of **{1 - bank_end / amount:.0%}** of its buying power.\n"
        f"* The same money in 3-month Treasury bills buys what **{money(tbill_end)}** bought then.\n"
        f"* Since 1934, {len(failures):,} banks have failed, and no one has lost a penny of FDIC-insured money."))

display(widgets.interactive_output(summary, controls))
""")

nb.md(r"""
**Big ideas**
* **Match the account to the job.** Spending money in checking; emergency fund in high-yield savings; money you won't need for a while in CDs or T-bills; long-term money in investments.
* **Insured bank money is extremely safe from loss**, but not from inflation. A 0.01% account loses buying power every year.
* **Rates vary a lot between banks.** Shopping around is one of the easiest money wins there is.
* **Check that it's really a bank.** Apps, brokerages, and crypto exchanges have different protections, or none.
* **Fees add up.** A free account with overdraft coverage turned off costs nothing.

Look back at your predictions. How close were you?
""")

nb.md(r"""
## Try this
1. Set the start year to the year you were born. How much buying power did a big-bank account lose?
2. Set the start year to 2020. What happened to every account in 2021–2022, and why?
3. Look up the savings rate at your family's bank or a local credit union and enter it. Does it beat inflation?
4. In Part 4, how many overdrafts a year would cost more than a new phone?
""")

nb.md(r"""
## Go deeper (optional)
### CD or Treasury bill? Taxes can decide
Interest from banks (savings and CDs) is taxed by the federal government **and** by your state. Interest from Treasury bills is taxed federally but **not by states**. In a state with an income tax like Maine, a T-bill can come out ahead even when its rate is a little lower.

Enter a CD rate you found. The T-bill rate is the latest one from the data.
""")

nb.code(r"""
cd_found = widgets.FloatSlider(value=round(tbill.iloc[-1] + 0.2, 2), min=0, max=7, step=0.05, description="CD rate you found (%)", readout_format=".2f", **SLIDER)
salary = widgets.IntSlider(value=41_600, min=0, max=200_000, step=1_000, description="Your yearly pay ($)", **SLIDER)
tax_state = widgets.Dropdown(options=[("Maine", "ME"), ("New Hampshire (no income tax)", "NH")], value="ME", description="State", **SLIDER)
display(widgets.VBox([cd_found, salary, tax_state]))

def after_tax(cd_found, salary, tax_state):
    rates = edu_tax.interest_tax_rates(salary, tax_state, p=P)
    t = tbill.iloc[-1]
    results = pd.Series({
        f"CD at {cd_found:.2f}%": edu_finance.after_tax_yield(cd_found, rates["federal"], rates["state"]),
        f"T-bill at {t:.2f}%": edu_finance.after_tax_yield(t, rates["federal"], rates["state"], treasury=True),
    })
    fig, ax = plt.subplots(figsize=(10, 3))
    ax.barh(results.index, results.values, color=[SERIES[0], SERIES[2]], edgecolor="white", linewidth=2, height=0.55)
    for i, r in enumerate(results.values):
        ax.text(r + 0.03, i, f"{r:.2f}% after tax  (keeps {money(r * 100)} per \\$10,000 a year)", va="center", fontsize=10)
    ax.set_xlim(0, results.max() * 1.9)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.0f}%"))
    ax.grid(axis="y", visible=False)
    winner = results.idxmax().split(" at")[0]
    ax.set_title(f"After taxes, the {winner} wins (federal {rates['federal']:.0%}, state {rates['state']:.2%} on your next dollar)",
                 loc="left", fontweight="bold", fontsize=11)
    plt.tight_layout()
    plt.show()

display(widgets.interactive_output(after_tax, dict(cd_found=cd_found, salary=salary, tax_state=tax_state)))
""")

nb.md(r"""
### Jordan's tax account
Jordan (the tattoo artist from Units 1B and 2) sets aside money for taxes from every payment and pays it to the IRS and Maine four times a year. That money sits for weeks or months before it's due. In a high-yield savings account, it earns interest the whole time instead of sitting in checking at 0%.
""")

nb.code(r"""
SEASON = [0.6, 0.7, 0.9, 1.0, 1.2, 1.3, 1.3, 1.2, 1.0, 1.0, 0.8, 1.0]   # same made-up pattern as Unit 2
RECEIPTS, COSTS = 65_000, 18_000
rate = edu_tax.set_aside_rate(RECEIPTS, COSTS, state="ME", p=P)["average"]
hysa = tbill.iloc[-1]          # assume a high-yield account pays close to the T-bill rate
due_months = [pd.Timestamp(d).month for d in P.estimated["due_dates"][:3]]   # April, June, September; the 4th is in January

balance, interest, path = 0.0, 0.0, []
for month in range(1, 13):
    if month in due_months:
        balance = 0.0           # mid-month payment covers what was saved in the months before (simplified)
    balance += RECEIPTS / 12 * SEASON[month - 1] * rate
    earned = balance * hysa / 100 / 12
    balance += earned
    interest += earned
    path.append(balance)

fig, ax = plt.subplots(figsize=(11, 3.8))
months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
ax.bar(months, path, color=SERIES[2], edgecolor="white", linewidth=2)
for m in due_months:
    ax.annotate("Paid taxes\nthis month", (m - 1, path[m - 1]), xytext=(0, 6), textcoords="offset points", ha="center", fontsize=8)
ax.yaxis.set_major_formatter(dollars)
ax.grid(axis="x", visible=False)
ax.set_title(f"Jordan's tax account earns about {money(interest)} a year at {hysa:.2f}%, instead of \\$0 in checking",
             loc="left", fontweight="bold", fontsize=11)
fig.text(0.01, -0.04, f"Sets aside {rate:.0%} of every payment (Unit 1B). Money saved Sep–Dec is paid January 15, "
         "after this chart ends. Seasonal pattern is made up.", fontsize=8, color="gray")
plt.tight_layout()
plt.show()
""")

nb.md(r"""
### I bonds
**I bonds** are U.S. savings bonds built to keep up with inflation. Their interest rate has two parts: a **fixed rate** that stays the same for the life of the bond, plus an **inflation rate** that resets every 6 months based on the CPI (the same index from Unit 0). So when inflation jumps, I bond interest jumps too.

The catches:
* You buy them only at **TreasuryDirect.gov**, not at a bank or brokerage, and there's a yearly purchase limit per person.
* You can't cash them in for the **first year**, and if you cash them before **5 years** you give up the last 3 months of interest.
* Like T-bills, the interest is taxed federally but not by states.

That makes I bonds a good home for money you're sure you won't need for at least a year, but not for a starter emergency fund. Check [TreasuryDirect](https://www.treasurydirect.gov/savings-bonds/i-bonds/) for the current rate and purchase limit before you buy.

**Investigate:** look up the current I bond rate. Is it above or below this year's inflation? Why might the fixed part matter more over 20 years?
""")

nb.code(r"""
# Notes and sources: written from the data files, so they update when the data does
lines = [
    "---",
    "**Notes and sources**",
    f"* **Savings rates:** FDIC national average savings rate via FRED: SAVNRNJ (May 2009 – March 2021) joined to SNDR "
    f"(April 2021 on, after the FDIC changed its method), through {savings_rate.index[-1]:%B %Y}. 12-month CD: FRED NDR12MCD.",
    f"* **Treasury bills:** 3-month T-bill rate, Federal Reserve H.15 via FRED (TB3MS), through {tbill.index[-1]:%B %Y}. "
    "It's quoted on a discount basis, which is slightly below the yield you'd earn.",
    "* **Inflation:** CPI for all urban consumers, not seasonally adjusted (CPIAUCNS).",
    f"* **Bank failures:** [FDIC BankFind]({'https://banks.data.fdic.gov/'}) failures data. "
    f"**No-loss record:** [{FACTS['fdic_no_insured_loss']['source']}]({FACTS['fdic_no_insured_loss']['url']}). "
    f"**Coverage:** [{FACTS['deposit_insurance_limit']['source']}]({FACTS['deposit_insurance_limit']['url']}).",
    f"* **Unbanked households:** [{FACTS['unbanked_share']['source']}]({FACTS['unbanked_share']['url']}).",
    f"* **SIPC:** [{FACTS['sipc_limit']['source']}]({FACTS['sipc_limit']['url']}).",
    "* **Assumptions:** the big-bank rate, fees, CD rate, and Jordan's seasonal income are values you choose or made-up examples. "
    "Interest is added monthly. Tax rates come from the Unit 1 tax calculator (single filer, standard deduction).",
]
display(Markdown("\n".join(lines)))
""")

nb.write(sys.argv[1])
