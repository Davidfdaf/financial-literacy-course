"""Generates Topics/unit_00_what_did_20_dollars_buy.ipynb."""
import json
import sys
from pathlib import Path

OUT = Path(sys.argv[1])

cells = []


def md(text):
    cells.append({"cell_type": "markdown", "metadata": {}, "source": text.strip("\n")})


def code(text):
    cells.append({
        "cell_type": "code", "metadata": {}, "execution_count": None,
        "outputs": [], "source": text.strip("\n"),
    })


md(r"""
# Unit 0: What did \$20 buy back then?

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NS-Coding/financial-literacy-course/blob/main/Topics/unit_00_what_did_20_dollars_buy.ipynb)

**In this notebook you will:**
0. Meet the **Money Steps**, the map for this whole course
1. Turn a price from the past into today's dollars
2. See how cash loses buying power over time
3. Find out which things got much more expensive and which got *cheaper*

### How to use a notebook
A notebook is made of **cells**. Text cells (like this one) explain things. Code cells (gray boxes) run Python.

* **Run a cell:** click it and press **Shift + Enter**, or click the ▶ button on its left.
* **Run everything:** in Colab, click **Runtime → Run all**.
* **Always run cells from top to bottom.** Later cells use results from earlier ones.
* **You can't break anything.** If something goes wrong, click **Runtime → Restart session and run all**.

You only need to change **one** cell, marked ✏️ **YOUR NUMBERS**.
""")

md(r"""
## Setup
Run the cell below first. It loads the class's shared tools and data. You don't need to change it.
""")

code(r"""
# SETUP: just run this cell. No need to change anything.
import sys
import subprocess
from pathlib import Path

REPO_URL = "https://github.com/NS-Coding/financial-literacy-course.git"
REPO_BRANCH = "main"

if "google.colab" in sys.modules:
    # In Colab: download the class files (only the first time)
    repo = Path("/content/financial-literacy-course")
    if not repo.exists():
        subprocess.run(
            ["git", "clone", "--quiet", "--depth", "1", "--branch", REPO_BRANCH, REPO_URL, str(repo)],
            check=True,
        )
    tools_folder = repo
else:
    # On your own computer: find the class files near this notebook
    tools_folder = next(
        folder
        for folder in [Path.cwd(), *Path.cwd().parents]
        if (folder / "edu_data.py").exists()
    )
sys.path.insert(0, str(tools_folder))

import edu_data
import edu_finance
import edu_course
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from IPython.display import display, Markdown

plt.rcParams.update({
    "figure.figsize": (10, 5.5), "figure.dpi": 110,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": 0.3, "font.size": 11,
})
dollars = FuncFormatter(lambda x, _: f"${x:,.0f}")

print("Setup complete ✅")
""")


md(r"""
## The course map: the Money Steps
Every money decision comes back to one question: **what should I do with my next dollar?**

The Money Steps answer that question in order. Finish (or mostly finish) one step before putting extra money into the next. Each unit in this course teaches one or two steps, and it will tell you which.
""")

code(r"""
edu_course.show_money_steps()
display(Markdown(edu_course.money_steps_table()))
""")

md(r"""
**Why this order?**
* **Steps 1–2 keep a small problem from becoming a big one.** Without a starter emergency fund, a flat tire goes on a credit card.
* **Step 3 comes before paying off debt** because an employer match is an instant 50–100% return. No debt costs that much.
* **Step 4 comes before investing** because paying off a card that charges 24% is a guaranteed 24% return. The stock market averages far less than that, and nothing about it is guaranteed.
* **Steps 5–7 build wealth** once the foundation is solid.

**Where are most teens?** Step 1 or 2. Step 3 usually doesn't apply until you have a job with a retirement plan. One exception: if you have a job and a starter emergency fund, you can open a small custodial Roth IRA early. You can take out what you put in (but not the growth) at any time, so it can also work as a backup emergency fund. Unit 11 covers how.

**Life doesn't always follow the order.** If your income is unsteady (gig work, seasonal jobs), build a bigger emergency fund before investing. Unit 3 covers how big. The steps are a starting point, not a rule.
""")

md(r"""
## Quick check: which step is each person on?
Read each person's situation and decide which step their **next dollar** should go to. Double-click this cell to type your answers.

1. **Alex, 16**, works weekends at a grocery store. Alex pays for their own phone, has \$150 saved and owes nothing. **Step: \_\_\_**
2. **Priya, 23**, has \$1,000 in savings and \$3,000 on a credit card charging 24%. Her job matches 401k contributions up to 4% of her pay, and she isn't contributing yet. **Step: \_\_\_**
3. **Marcus, 30**, has 6 months of expenses saved, puts 15% of his pay into retirement, and owes only a car loan at 5%. He wants to buy a house. **Step: \_\_\_**
4. **Dana, 19**, is paid every two weeks but is late on rent and the phone bill most months. Dana has \$400 in savings. **Step: \_\_\_**

<details>
<summary><b>Check your answers</b> (click)</summary>

1. **Alex: step 2.** Essentials are covered, so build the starter emergency fund up to \$500–1,000.
2. **Priya: step 3.** Contribute enough to get the full 4% match first. It's a 100% return, which beats the 24% card. Then step 4: throw everything else at the card.
3. **Marcus: step 7.** Steps 1–6 are done. A 5% car loan isn't high-interest, so saving for a down payment comes next.
4. **Dana: step 1.** Dana has some savings, but the bills aren't covered. A budget (Unit 2) comes first. Late fees and a damaged credit score cost more than the savings earn.
</details>
""")

md(r"""
## The question

> Your grandparent says: *"When I was a kid in 1975, a movie ticket cost \$2.50!"*
>
> Movie tickets cost a lot more than that today. **But was a movie really cheaper back then, or do dollars just not buy as much as they used to?**

Prices in general go up over time. This is called **inflation**. To compare prices from different years fairly, we convert old prices into today's dollars. Economists call these **real** (inflation-adjusted) dollars. Prices that haven't been converted are called **nominal** dollars.

We'll use the **Consumer Price Index (CPI)**, which the government calculates every month by tracking the prices of thousands of things people buy.
""")

md(r"""
## Predict first
Before running anything, **double-click this cell** and type your guesses, then press Shift + Enter.

1. What is \$2.50 from 1975 worth in today's dollars? **My guess: \$\_\_\_\_**
2. Which do you think got more expensive since 2000: college, cars, or computers? **My guess: \_\_\_\_**
""")

md(r"""
## ✏️ YOUR NUMBERS
Change the values below, then click **Runtime → Run all** (or run this cell and every cell after it).

Ideas: the year you were born, a price a family member remembers, or a price from an old ad or movie.
""")

code(r"""
# ✏️ YOUR NUMBERS: change these
THEN_YEAR = 1975          # a year in the past (1913 or later)
THEN_PRICE = 2.50         # what something cost in that year, in dollars
ITEM = "a movie ticket"   # what it was
NOW_YEAR = "latest"       # the year to compare with ("latest" = the most recent full year of data)

ITEMS_START_YEAR = 2000   # where Part 3's chart starts (1998 or later)
""")

md(r"""
## Part 1: That price in today's dollars
""")

code(r"""
cpi = edu_data.annual_average(edu_data.fred("CPIAUCNS"))   # yearly average CPI since 1913
if NOW_YEAR == "latest":
    NOW_YEAR = int(cpi.index.max())
now_price = edu_finance.inflation_adjust(THEN_PRICE, THEN_YEAR, NOW_YEAR, cpi)
price_multiple = cpi[NOW_YEAR] / cpi[THEN_YEAR]

print(f"{ITEM.capitalize()} for ${THEN_PRICE:,.2f} in {THEN_YEAR} "
      f"costs the same as ${now_price:,.2f} in {NOW_YEAR} dollars.")
print(f"Overall, prices in {NOW_YEAR} were {price_multiple:.1f} times what they were in {THEN_YEAR}.")
""")

code(r"""
fig, ax = plt.subplots()
ax.plot(cpi.index, cpi.values, color="#1f4e79", linewidth=2)

for year, label in [(THEN_YEAR, "then"), (NOW_YEAR, "now")]:
    ax.scatter(year, cpi[year], color="#d62728", zorder=3, s=50)
    ax.annotate(f"{year} ({label})", (year, cpi[year]), xytext=(-10, 12),
                textcoords="offset points", ha="right", color="#d62728", fontweight="bold")

ax.set_title(f"Prices in {NOW_YEAR} were {price_multiple:.1f}x what they were in {THEN_YEAR}",
             loc="left", fontweight="bold")
ax.set_ylabel("Consumer Price Index (1982–84 = 100)")
ax.set_xlabel("Year")
fig.text(0.01, -0.02, "Source: U.S. Bureau of Labor Statistics, CPI for All Urban Consumers (CPIAUCNS), "
         "via FRED. Yearly averages.", fontsize=8, color="gray")
plt.show()
""")

md(r"""
**How to read this chart:** the line is the price level. When the line is twice as high, the same basket of stuff costs twice as many dollars. Notice the line is almost flat before 1940 and climbs steeply after about 1970.
""")

md(r"""
## Part 2: What happens to cash under a mattress?
Suppose you hid \$100 in cash under your mattress in your **THEN_YEAR** and never touched it. You still have \$100. But how much *stuff* can it buy each year?
""")

code(r"""
years = cpi.loc[THEN_YEAR:NOW_YEAR].index
buying_power = 100 * cpi[THEN_YEAR] / cpi.loc[years]
end_value = buying_power.iloc[-1]

fig, ax = plt.subplots()
ax.fill_between(years, buying_power, color="#2ca02c", alpha=0.25)
ax.plot(years, buying_power, color="#2ca02c", linewidth=2)
ax.axhline(100, color="gray", linestyle="--", linewidth=1)
ax.annotate(f"${end_value:,.2f}", (years[-1], end_value), xytext=(5, 0),
            textcoords="offset points", va="center", fontweight="bold", color="#2ca02c")

ax.yaxis.set_major_formatter(dollars)
ax.set_ylim(0, 110)
ax.set_title(f"\\$100 saved as cash in {THEN_YEAR} buys only \\${end_value:,.2f} worth of stuff in {NOW_YEAR}",
             loc="left", fontweight="bold")
ax.set_ylabel(f"What $100 can buy (in {THEN_YEAR} dollars)")
ax.set_xlabel("Year")
fig.text(0.01, -0.02, "Source: BLS CPI (CPIAUCNS) via FRED. Yearly averages.", fontsize=8, color="gray")
plt.show()
""")

md(r"""
**Takeaway:** cash that just sits there slowly loses buying power. This is why later in the course we'll look at savings accounts, bonds, and investing: places where money can grow at least as fast as prices.
""")

md(r"""
## Part 3: Not everything gets more expensive at the same speed
"Prices went up 3%" is an average. Some things rise much faster than average and some actually get **cheaper**.

The chart below starts every line at **100** in your starting year. A line at 200 means that thing now costs **twice** as much as it did then. The dashed lines are the average of all prices and the average hourly wage, to compare against.
""")

code(r"""
series = {
    "CUUR0000SEEB":   ("Tuition & childcare",   "#d62728", "-"),
    "CPIMEDSL":       ("Medical care",          "#9467bd", "-"),
    "CUSR0000SEHA":   ("Rent",                  "#ff7f0e", "-"),
    "CPIUFDSL":       ("Food",                  "#8c564b", "-"),
    "AHETPI":         ("Average hourly wage",   "#555555", "--"),
    "CPIAUCNS":       ("All prices (average)",  "#000000", "--"),
    "CUSR0000SETA01": ("New cars",              "#1f77b4", "-"),
    "CUUR0000SEEE01": ("Computers",             "#2ca02c", "-"),
}

all_prices = edu_data.annual_average(edu_data.fred_many(list(series)))
prices = all_prices.loc[ITEMS_START_YEAR:NOW_YEAR].dropna(axis=1, subset=[ITEMS_START_YEAR])
growth = prices / prices.loc[ITEMS_START_YEAR] * 100

fig, ax = plt.subplots(figsize=(10, 6.5))
end_points = []
for series_id in growth.columns:
    label, color, style = series[series_id]
    line = growth[series_id]
    ax.plot(line.index, line.values, color=color, linestyle=style, linewidth=2.2)
    end_points.append([line.iloc[-1], f"{label}: {line.iloc[-1]:.0f}", color])

# Label each line at its right end, nudging labels apart so they don't overlap
end_points.sort()
min_gap = (growth.max().max() - growth.min().min()) * 0.045
for i in range(1, len(end_points)):
    end_points[i][0] = max(end_points[i][0], end_points[i - 1][0] + min_gap)
for y, text, color in end_points:
    ax.annotate(text, (growth.index[-1], y), xytext=(8, 0), textcoords="offset points",
                va="center", color=color, fontweight="bold", fontsize=10)

ax.axhline(100, color="gray", linewidth=1)
ax.set_xlim(ITEMS_START_YEAR, growth.index[-1])
ax.set_title(f"Price change since {ITEMS_START_YEAR} ({ITEMS_START_YEAR} = 100)", loc="left", fontweight="bold")
ax.set_ylabel(f"Price ({ITEMS_START_YEAR} = 100)")
ax.set_xlabel("Year")
fig.text(0.01, -0.02, "Sources: BLS Consumer Price Index categories and Average Hourly Earnings of Production "
         "and Nonsupervisory Employees (AHETPI), via FRED. Yearly averages.", fontsize=8, color="gray")
plt.show()
""")

md(r"""
## What did we find?
The cell below writes a summary from **your** numbers.
""")

code(r"""
change = growth.iloc[-1].rename(lambda s: series[s][0]).drop(["All prices (average)", "Average hourly wage"])
fastest, slowest = change.idxmax(), change.idxmin()
avg_rate = edu_finance.average_annual_rate(cpi[THEN_YEAR], cpi[NOW_YEAR], NOW_YEAR - THEN_YEAR)

print(f"1. {ITEM.capitalize()} for ${THEN_PRICE:,.2f} in {THEN_YEAR} = ${now_price:,.2f} in {NOW_YEAR} dollars.")
print(f"2. Prices rose about {avg_rate:.1%} a year on average from {THEN_YEAR} to {NOW_YEAR}.")
print(f"3. $100 of cash from {THEN_YEAR} only buys ${end_value:,.2f} of stuff in {NOW_YEAR}.")
slowest_text = (f"{slowest} got CHEAPER: they cost {change[slowest]:.0f}% of their {ITEMS_START_YEAR} price."
                if change[slowest] < 100 else
                f"{slowest} rose the least ({change[slowest] / 100:.1f}x the price).")
print(f"4. Since {ITEMS_START_YEAR}, {fastest.lower()} rose the most "
      f"(now {change[fastest] / 100:.1f}x the price). {slowest_text}")
wage_vs_prices = growth.iloc[-1]["AHETPI"] - growth.iloc[-1]["CPIAUCNS"]
print(f"5. Since {ITEMS_START_YEAR}, the average hourly wage grew "
      f"{'faster' if wage_vs_prices > 0 else 'slower'} than average prices.")
""")

md(r"""
**Big ideas**
* **A dollar today is not the same as a dollar in the past.** To compare money across years, convert to real (inflation-adjusted) dollars. Every chart in this course uses real dollars.
* **Cash loses buying power** slowly but steadily. Saving isn't enough; your money needs to keep up with prices.
* **Different things inflate at different speeds.** Things made mostly by people's time (tuition, childcare, healthcare) have risen fastest. Things made by improving technology (computers) have become much cheaper for what you get.
* **Wages rise too.** Whether life feels more expensive depends on whether your income keeps up.
* **Inflation is why the Money Steps don't stop at saving cash.** An emergency fund (steps 2 and 5) belongs in a high-yield savings account that keeps up with inflation, and money for goals decades away (step 6) gets invested so it grows faster than prices.

Look back at your predictions. How close were you?
""")

md(r"""
## Try this
1. Change `THEN_YEAR` to the year you were born. How much has \$100 lost since then?
2. Ask a family member what something cost when they were your age (gas, a movie, a burger) and enter it.
3. Set `THEN_YEAR = 1913` and `THEN_PRICE = 1`. What is a 1913 dollar worth today?
4. Change `ITEMS_START_YEAR` to 2010 or 2020. Does the ranking of what rose fastest change?
""")

md(r"""
## Go deeper (optional)
**Average yearly inflation.** If prices grow by the same percentage every year, what percentage turns the THEN price level into the NOW price level? The formula is:

$$\text{average rate} = \left(\frac{\text{CPI}_{\text{now}}}{\text{CPI}_{\text{then}}}\right)^{1/\text{years}} - 1$$

**Rule of 72 preview:** at an average inflation rate of *r*%, prices double (and cash loses half its buying power) in about **72 ÷ r** years. We'll use this again in Unit 4.
""")

code(r"""
years_between = NOW_YEAR - THEN_YEAR
avg_rate = edu_finance.average_annual_rate(cpi[THEN_YEAR], cpi[NOW_YEAR], years_between)
print(f"Average inflation {THEN_YEAR}–{NOW_YEAR}: {avg_rate:.2%} per year")
print(f"Rule of 72: prices double about every {72 / (avg_rate * 100):.0f} years at that rate")
""")

md(r"""
---
**About the data.** All price data comes from the U.S. Bureau of Labor Statistics through FRED (Federal Reserve Bank of St. Louis), averaged by year. Series: CPIAUCNS (all items), CUUR0000SEEB (tuition, other school fees, and childcare), CPIMEDSL (medical care), CUSR0000SEHA (rent of primary residence), CPIUFDSL (food), CUSR0000SETA01 (new vehicles), CUUR0000SEEE01 (computers, peripherals, and smart home assistants), and AHETPI (average hourly earnings of production and nonsupervisory employees). The CPI computer index accounts for quality: a \$1,000 laptop today counts as much cheaper than a \$1,000 computer in 2000 because it does far more. Data is saved in `Datasets/cache/` so everyone in class gets the same numbers.
""")

code(r"""
display(Markdown(edu_data.filled_months_note(cpi, all_prices)))
""")

nb = {
    "cells": cells,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python"},
        "colab": {"provenance": []},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}
for i, c in enumerate(nb["cells"]):
    c["id"] = f"cell-{i:02d}"
OUT.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n")
print(f"wrote {OUT} ({len(cells)} cells)")
