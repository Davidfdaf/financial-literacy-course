"""Generates Topics/unit_10_diversification_and_fees.ipynb."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nbtools import Notebook, SETUP_CODE, colab_badge

FILE = "unit_10_diversification_and_fees.ipynb"
nb = Notebook()

nb.md(rf"""
# Unit 10: Is a 1% fee small?

{colab_badge(FILE)}

**In this notebook you will:**
1. See what fees do to an investment over a working lifetime
2. Find out why picking a few stocks is risky, even if you pick well-known companies
3. See what happened to people who owned only one country's stocks
4. Test what happens if you jump in and out of the market
5. Learn what to look for in a fund

Run the **Setup** cell first, then move the sliders in ✏️ **YOUR NUMBERS**.
""")
nb.md("## Setup\nRun this cell first. You don't need to change it.")
nb.code(SETUP_CODE)
nb.md(r"""
## Where this fits: the Money Steps
This unit is about **how** to do **step 6, invest for retirement**: what to buy, and what it costs.
""")
nb.code(r"""
edu_course.show_money_steps(highlight=[6])
""")
nb.md(r"""
## The question
Two funds own almost the same companies. One charges 0.05% a year and the other charges 1%. That's less than a penny on the dollar. Does it matter?

Some key words:
* **Fund:** many people's money pooled to buy many investments at once. You own a slice of everything in it.
* **Mutual fund and ETF:** the two main kinds. An ETF trades all day like a stock. A mutual fund trades once a day.
* **Index fund:** a fund that owns everything on a list, such as 500 large U.S. companies, without trying to pick winners. Also called **passive**.
* **Active fund:** a fund whose manager picks investments and tries to beat the index.
* **Expense ratio:** the fund's yearly fee, as a percentage of your **whole balance**, not just your gains. You never get a bill. It's taken out before you see your return.
* **Diversification:** spreading money over many investments, so no single one can ruin you.
""")
nb.md(r"""
## Predict first
Double-click this cell, type your guesses, then press Shift + Enter.

1. You invest \$200 a month for 40 years. How much does a 1% yearly fee cost you in total? **My guess: \$\_\_\_\_**
2. Out of 100 professional stock-picking funds, how many lost to a simple index in 2025? **My guess: \_\_\_\_**
3. Over their whole lives, what share of U.S. stocks did worse than super-safe Treasury bills? **My guess: \_\_\_\_%**
""")

nb.md(r"""
## ✏️ YOUR NUMBERS
These sliders control Part 1. All amounts are in today's dollars.
""")
nb.code(r"""
stocks = edu_data.stock_history()
fees = FACTS["fund_fees"]
monthly = widgets.IntSlider(value=200, min=25, max=2_000, step=25, description="Invested per month ($)", **SLIDER)
years = widgets.IntSlider(value=40, min=5, max=50, description="Years", **SLIDER)
low_fee = widgets.FloatSlider(value=round(fees["index"] * 100, 2), min=0, max=3, step=0.01, description="Low-cost fund: yearly fee (%)", readout_format=".2f", **SLIDER)
high_fee = widgets.FloatSlider(value=1, min=0, max=3, step=0.01, description="High-cost fund: yearly fee (%)", readout_format=".2f", **SLIDER)
display(widgets.VBox([monthly, years, low_fee, high_fee]))
controls = dict(monthly=monthly, years=years, low_fee=low_fee, high_fee=high_fee)
display(Markdown(f"In {fees['year']}, the average dollar in stock **index** mutual funds paid **{fees['index']:.2%}** a year. In **active** U.S. stock funds it paid **{fees['active']:.2%}** ([ICI]({fees['url']})). "
                 "A financial advisor who manages your money often charges about 1% **on top** of fund fees."))

def typical_growth(monthly, years, fee):
    '''Replay every start month since 1871 with a fee; return all ending values.'''
    return edu_finance.replay_history(edu_finance.after_fee(stocks, fee / 100), edu_finance.monthly_plan(0, years, 0, monthly))
""")
nb.md(r"""
## Part 1: What a "small" fee costs
Both funds own the same stocks. Only the fee is different. We replay every starting month since 1871, like in Unit 9, and look at the middle result.
""")
nb.code(r"""
def part1_fees(monthly, years, low_fee, high_fee):
    spans = sorted({*range(5, years + 1, 5), years})
    path = pd.DataFrame({fee_name: {0: 0.0, **{y: typical_growth(monthly, y, f).median() for y in spans}}
                         for fee_name, f in [("low", low_fee), ("high", high_fee), ("none", 0.0)]})
    low, high = path["low"].iloc[-1], path["high"].iloc[-1]
    put_in = monthly * 12 * years
    fig, (ax, bars) = plt.subplots(1, 2, figsize=(13, 4.8), gridspec_kw={"width_ratios": [1.5, 1]})
    ax.plot(path.index, path["low"], color=SERIES[0], linewidth=2.5, label=f"{low_fee:.2f}% fee: {money(low)}")
    ax.plot(path.index, path["high"], color=SERIES[1], linewidth=2.5, label=f"{high_fee:.2f}% fee: {money(high)}")
    ax.fill_between(path.index, path["low"], path["high"], color=SERIES[1], alpha=0.15)
    ax.yaxis.set_major_formatter(dollars)
    ax.set_ylim(0)
    ax.set_xlim(0, years)
    ax.set_xlabel("Years of investing")
    ax.legend(frameon=False, loc="upper left")
    ax.set_title(f"Middle result of investing {money(monthly)} a month", loc="left", fontweight="bold", fontsize=11)
    cost = {"You put in": put_in, f"Lost to the\n{low_fee:.2f}% fee": path["none"].iloc[-1] - low, f"Lost to the\n{high_fee:.2f}% fee": path["none"].iloc[-1] - high}
    bars.bar(list(cost), list(cost.values()), color=["#b5b5b5", SERIES[0], SERIES[1]], width=0.6)
    for i, v in enumerate(cost.values()):
        bars.text(i, v, money(v), ha="center", va="bottom", fontweight="bold")
    bars.yaxis.set_major_formatter(dollars)
    bars.set_ylim(0, max(cost.values()) * 1.15)
    bars.grid(axis="x", visible=False)
    bars.set_title("What the fees took", loc="left", fontweight="bold", fontsize=11)
    plt.tight_layout()
    plt.show()
    gap, which = low - high, "high-cost" if low >= high else "low-cost"
    display(Markdown(f"The {which} fund left you with **{money(abs(gap))} less** after {years} years. That's **{abs(gap) / max(low, high):.0%}** of what you could have had."))

display(widgets.interactive_output(part1_fees, controls))
""")
nb.md(r"""
**Why so much?** The fee is charged on your **whole balance, every year**. And the money it takes never gets to grow for you. Fees compound, just like interest.

Fees have one nice feature: they're the part of investing you can **control and know in advance**.

### Don't you get what you pay for?
""")
nb.code(r"""
lag = FACTS["active_funds_lag"]
display(Markdown(f'''
Usually not. Professional managers are smart and work hard. But their funds have to beat the index **after** fees, while competing with each other.
* In {lag["year"]}, **{lag["one_year"]:.0%}** of active funds that own large U.S. companies did **worse** than the S&P 500 index.
* Over 5 years, about **{lag["five_year"]:.0%}** did worse ([S&P]({lag["url"]})). S&P sells indexes, so it benefits from this message. Academic studies have found similar patterns.

Some funds do win. The hard part is knowing **which ones in advance**, since past winners often don't keep winning.
'''))
""")

nb.md(r"""
## Part 2: Why not just pick good stocks?
""")
nb.code(r"""
bess = FACTS["stocks_vs_tbills"]
display(Markdown(f'''
A researcher looked at nearly every U.S. stock from {bess["period"].replace("-", " to ")} ([study]({bess["url"]})):
* About **{bess["below_tbills"]:.0%}** earned less over their lifetimes than **Treasury bills**, one of the safest investments there is.
* About **{bess["wealth_share"]:.0%}** of companies produced **all** of the stock market's gains above Treasury bills.

So the market's growth comes from a few giant winners. If you own everything, you're sure to own them. If you own five stocks, you'll probably miss them.
'''))
""")
nb.md(r"""
Let's test that with a **made-up market** of 500 stocks. No stock is better than another on purpose: each has the same average return, plus its own good and bad luck. 1,000 people each pick stocks at random and hold them.
""")
nb.code(r"""
picks = widgets.Dropdown(options=[1, 2, 5, 10, 20, 50, 100, 200], value=5, description="Stocks each person picks", **SLIDER)
pick_years = widgets.IntSlider(value=20, min=1, max=40, description="Years they hold them", **SLIDER)
display(widgets.VBox([picks, pick_years]))

def part2_picks(picks, pick_years):
    sim = edu_finance.simulate_stock_picks(picks, years=pick_years, seed=10)
    ratio = pd.Series(sim["picks"] / sim["market"])
    lost = (ratio < 1).mean()
    fig, ax = plt.subplots(figsize=(11, 4.2))
    bins = [i / 10 for i in range(0, 31)]
    _, edges, bars = ax.hist(ratio.clip(upper=2.99), bins=bins, weights=[1 / len(ratio)] * len(ratio), edgecolor="white")
    for left, bar in zip(edges, bars):
        bar.set_facecolor(SERIES[1] if left < 0.999 else SERIES[0])
    ax.axvline(1, color="#191919", linestyle="--", linewidth=1.3)
    ax.text(1.02, ax.get_ylim()[1] * 1.0, "Same as owning everything", fontsize=9, va="bottom")
    ax.set_ylim(0, ax.get_ylim()[1] * 1.12)
    ax.set_xticks([0, 0.5, 1, 1.5, 2, 2.5, 3], ["\\$0", "half", "same", "1.5x", "2x", "2.5x", "3x or more"])
    ax.yaxis.set_major_formatter(percent)
    ax.set_ylabel("Share of people")
    ax.set_xlabel("Ending money, compared with owning all 500 stocks")
    ax.set_title(f"Picking {picks} stock{'s' if picks > 1 else ''} for {pick_years} year{'s' if pick_years > 1 else ''}: {lost:.0%} did worse than owning everything",
                 loc="left", fontweight="bold", pad=12)
    fig.text(0.01, -0.03, "A simulation with made-up stocks, not real data. Buying and holding, no fees.", fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()
    display(Markdown(f"The unluckiest 10% ended with **{ratio.quantile(0.1):.0%}** or less of what owning everything gave. The luckiest 10% got **{ratio.quantile(0.9):.0%}** or more."))

display(widgets.interactive_output(part2_picks, dict(picks=picks, pick_years=pick_years)))
""")
nb.md(r"""
**Notice:** a few big winners pull the average up, so **most** small collections fall below it. With more stocks, luck matters less. That's what diversification does: it removes the risk you **don't** get paid for.

It doesn't remove every risk. In a crash, nearly all stocks fall together (Unit 9).

**Watch out for the stock you know best.** If you own lots of stock in the company you work for and it fails, you could lose your job and your savings at the same time.
""")

nb.md(r"""
## Part 3: Spread across countries too
Being diversified in one country still means betting on that country. Pick one and see the longest time its stock prices took to get back to an old high.
""")
nb.code(r"""
world = edu_data.world_stock_prices()

def longest_wait(s):
    '''Longest stretch below a previous high: (peak date, end date, years, recovered?).'''
    s = s.dropna()
    high = s.cummax()
    best = None
    for _, spell in s.groupby(high.ne(high.shift()).cumsum()):
        later = s.index[s.index > spell.index[-1]]
        end = later[0] if len(later) else s.index[-1]
        wait = (end - spell.index[0]).days / 365.25
        if best is None or wait > best[2]:
            best = (spell.index[0], end, wait, len(later) > 0)
    return best

country = widgets.Dropdown(options=list(world.columns), value="Japan", description="Country", **SLIDER)
display(country)

def part3_world(country):
    fig, ax = plt.subplots(figsize=(11, 4.6))
    since = world.loc["1985":].dropna(how="all")
    scaled = since / since.apply(lambda c: c.dropna().iloc[0])
    for name in scaled:
        if name not in (country, "United States"):
            ax.plot(scaled.index, scaled[name], color="#d0d0d0", linewidth=1)
    if country != "United States":
        ax.plot(scaled.index, scaled["United States"], color=SERIES[0], linewidth=2, label="United States")
    ax.plot(scaled.index, scaled[country], color=SERIES[1], linewidth=2.6, label=country)
    ax.set_yscale("log")
    ax.set_yticks([1, 2, 5, 10, 20, 50], ["1x", "2x", "5x", "10x", "20x", "50x"])
    ax.minorticks_off()
    ax.legend(frameon=False, loc="upper left")
    start, end, wait, back = longest_wait(world[country])
    ax.set_title(f"{country}: stocks peaked in {start:%B %Y} and {'took' if back else 'are still below that high after'} {wait:.0f} years" + (" to get back" if back else ""),
                 loc="left", fontweight="bold")
    fig.text(0.01, -0.04, "Stock prices compared with January 1985, in each country's own currency (log scale). Gray = other countries. "
             "Leaves out dividends and inflation. Source: OECD via FRED.", fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()

display(widgets.interactive_output(part3_world, dict(country=country)))
waits = {c: longest_wait(world[c]) for c in world}
display(pd.DataFrame({c: {"Old high": f"{a:%b %Y}", "Back to it": f"{b:%b %Y}" if ok else "not yet", "Years": f"{w:.0f}"}
                      for c, (a, b, w, ok) in sorted(waits.items(), key=lambda x: -x[1][2])}).T)
""")
nb.md(r"""
* In 1989, Japan looked unbeatable, and its companies were among the largest in the world. Many people there had no reason to look elsewhere.
* U.S. stocks have done very well. Nobody knew that in advance, and nobody knows which country will do best next.
* A **total world** or **international** index fund lets you own thousands of companies in many countries at once. How much to hold outside the U.S. is something careful people disagree on.
* **Dividends matter.** These lines leave them out, so real investors recovered sooner than the chart shows. Inflation works the other way.
""")

nb.md(r"""
## Part 4: Can't I get out before a crash?
Some people try to **time the market**: sell before it drops and buy back before it rises. Here's what missing a few months does.
""")
nb.code(r"""
since_year = widgets.IntSlider(value=1985, min=1900, max=stocks.index[-1].year - 10, description="Start year", **SLIDER)
missed = widgets.IntSlider(value=10, min=1, max=30, description="Months missed", **SLIDER)
display(widgets.VBox([since_year, missed]))

def part4_timing(since_year, missed):
    s = stocks.loc[str(since_year):]
    results = {"Stayed invested": edu_finance.without_months(s), f"Missed the {missed} BEST months": edu_finance.without_months(s, best=missed),
               f"Missed the {missed} WORST months": edu_finance.without_months(s, worst=missed),
               "Missed both": edu_finance.without_months(s, best=missed, worst=missed)}
    values = [1000 * v for v in results.values()]
    fig, ax = plt.subplots(figsize=(11, 3.6))
    ax.barh(list(results), values, color=["#8c8c8c", SERIES[1], SERIES[0], SERIES[3]], height=0.6)
    for i, v in enumerate(values):
        ax.text(v, i, f"  {money(v)}", va="center", fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlim(0, max(values) * 1.18)
    ax.xaxis.set_major_formatter(dollars)
    ax.grid(axis="y", visible=False)
    ax.set_title(f"\\$1,000 in stocks, {since_year}–{s.index[-1].year}, after inflation", loc="left", fontweight="bold")
    fig.text(0.01, -0.03, f"{missed} of {len(s) - 1} months. Money earns nothing while it's out of the market.", fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()

display(widgets.interactive_output(part4_timing, dict(since_year=since_year, missed=missed)))
trade = FACTS["frequent_traders"]
change = stocks.pct_change()
best, worst = change.nlargest(10).index, change.nsmallest(10).index
near = sum(any(abs((b - w).days) <= 366 for w in worst) for b in best)
display(Markdown(f'''
**Be fair to both sides.** You may see ads that show only the "missed the best days" bar. Missing the **worst** months would have been wonderful. The problem is that nobody reliably knows which months those will be, and good and bad ones often come close together: **{near} of the 10 best months** since {stocks.index[0]:%Y} came within a year of one of the 10 worst.

**What happens to people who trade a lot?** A study of {trade["households"]:,} households from {trade["period"].replace("-", " to ")} found that those who traded the most earned **{trade["traders"]:.1%} a year**, while the market earned **{trade["market"]:.1%}** ([study]({trade["url"]})). That was before free trading apps, so costs are lower now. But easy trading also makes it easier to trade too much.

**Be extra careful with** options, borrowed money (**leverage** or **margin**), and "funded trader" challenges that charge you a fee to try out. With leverage you can lose everything quickly, and sometimes more than you put in.
'''))
""")

nb.md(r"""
## Part 5: What to look for
| What you might buy | What it holds | Typical cost | Good to know |
|---|---|---|---|
| **Total market or S&P 500 index fund** | Hundreds to thousands of U.S. companies | Very low | The simple starting point for many people |
| **Total world or international index fund** | Companies in many countries | Low | Adds countries you'd otherwise miss |
| **Target date fund** | A mix of stock and bond funds that gets safer as you near a chosen year | Low to medium: check | One fund does everything. Common in 401(k)s |
| **Active fund** | What the manager picks | Medium to high | Most have lagged their index |
| **Single stocks** | One company each | No yearly fee | Much riskier. Only money you can afford to lose |

**Reading a fund's page:** find the **expense ratio**, what it **holds**, and any **sales charge** (also called a "load"). If you can't tell what it owns or what it costs, don't buy it.

### Which fund would you choose?
These funds are made up. Decide, then open the answers.
1. **Fund A:** owns 3,500 U.S. companies. Expense ratio 0.04%.
2. **Fund B:** "Top Tech Winners." Owns 25 companies. Expense ratio 0.95%. It gained 60% last year.
3. **Fund C:** Target date 2075. Owns U.S. and international stocks and some bonds. Expense ratio 0.12%.
4. **Fund D:** owns the S&P 500. Expense ratio 0.90%, plus a 5% sales charge.

<details><summary><b>Click for answers</b></summary>

* **A** and **C** are both reasonable for long-term money. C adds other countries and bonds, and adjusts itself over time.
* **B** isn't diversified, costs a lot, and last year's gain doesn't predict next year's.
* **D** holds the same stocks as funds that cost almost nothing. The 5% charge means \$50 of every \$1,000 is gone on the first day.
</details>

### Getting help
* A **fiduciary** must put your interests first. Ask, *"Are you a fiduciary at all times when working with me?"* and *"How are you paid?"*
* **Fee-only** advisors are paid only by you. Others may earn a **commission** for selling you something, which can affect what they recommend.
* A **robo-advisor** is a service that invests for you automatically, usually for less than a human advisor.
* You can look up anyone's record for free at [Investor.gov](https://www.investor.gov).
""")

nb.md("## What did we find?\nThe cell below writes a summary from **your** numbers.")
nb.code(r"""
def summary(monthly, years, low_fee, high_fee, picks, pick_years):
    low, high = (typical_growth(monthly, years, f).median() for f in (low_fee, high_fee))
    sim = edu_finance.simulate_stock_picks(picks, years=pick_years, seed=10)
    a, b, w, ok = waits["Japan"]
    display(Markdown(
        f"* Investing {money(monthly)} a month for {years} years, the middle result was **{money(low)}** with a {low_fee:.2f}% fee and **{money(high)}** with a {high_fee:.2f}% fee.\n"
        f"* In our made-up market, **{(sim['picks'] < sim['market']).mean():.0%}** of people who picked {picks} stock{'s' if picks > 1 else ''} did worse than owning everything.\n"
        f"* Japan's stock prices took **{w:.0f} years** to get back to their {a:%Y} high."))

display(widgets.interactive_output(summary, dict(**controls, picks=picks, pick_years=pick_years)))
""")
nb.md(r"""
**Big ideas**
* **A 1% fee isn't small.** It's charged every year on everything you have.
* **Own a lot of companies, in more than one country.** You don't have to guess the winners.
* **Cheap and boring is hard to beat.** Most professionals don't.
* **Staying invested matters more than perfect timing.** Trading a lot has usually hurt people.
* **If you don't understand it, don't buy it.**

Look back at your predictions. How close were you?
""")
nb.md(r"""
## Try this
1. Set the high fee to 2%, like a 1% fund plus a 1% advisor. What share of your money is gone after 40 years?
2. In Part 2, how many stocks does it take before the unluckiest 10% still end with at least 60% of the market's result?
3. In Part 3, which country had the shortest "longest wait"? Would you have guessed it in 1985?
4. In Part 4, compare "Stayed invested" with "Missed both." What does that tell you?

**For your plan:** choose an investment mix for your persona's long-term money. Name the kinds of funds, the most you'd accept for an expense ratio, and how much (if any) goes outside the U.S. Explain why in two sentences.

**Exit ticket:** a friend says, *"It's only 1%. Who cares?"* Use a number from this notebook to reply.
""")
nb.md(r"""
## Go deeper (optional)
### How risk falls as you add stocks
""")
nb.code(r"""
counts = [1, 2, 5, 10, 20, 50, 100, 200]
bands = pd.DataFrame({n: pd.Series((lambda r: r["picks"] / r["market"])(edu_finance.simulate_stock_picks(n, years=20, seed=10))).quantile([0.1, 0.5, 0.9]) for n in counts}).T
fig, ax = plt.subplots(figsize=(10, 4.4))
ax.fill_between(range(len(counts)), bands[0.1], bands[0.9], color=SERIES[0], alpha=0.25, label="Middle 80% of people")
ax.plot(range(len(counts)), bands[0.5], "o-", color=SERIES[0], linewidth=2.4, label="Middle person")
ax.axhline(1, color="#191919", linestyle="--", linewidth=1.2)
ax.set_xticks(range(len(counts)), counts)
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}x"))
ax.set_ylim(0)
ax.set_xlabel("Number of stocks owned")
ax.set_ylabel("Ending money vs owning everything")
ax.legend(frameon=False)
ax.set_title("More stocks, less luck (20 years, made-up market)", loc="left", fontweight="bold")
plt.tight_layout()
plt.show()
""")
nb.md(r"""
**Investigate:** older books often say 20 to 30 stocks are enough. They looked at how much prices bounce from year to year. What does this chart say about 20 stocks held for 20 years?

### Should you get safer as you get older?
A target date fund moves from stocks toward bonds as you near retirement. This is called a **glide path**. It lowers the chance that a crash hits right before you need the money. The cost is lower expected growth. Some recent research argues for holding more stocks for life. It's a **tradeoff**, not a settled question. Use the mix slider in Unit 9 to see both sides.

### Change the code (Tier 2)
Add a fund of your own to the list, then run the cell.
""")
nb.code(r"""
FUNDS = {"Index fund": 0.05, "Active fund": 0.64, "Fund plus advisor": 1.64}      # name: yearly fee in percent
MONTHLY, YEARS = 100, 30

for name, fee in FUNDS.items():
    print(f"{name:20} {fee:.2f}%   middle result ${typical_growth(MONTHLY, YEARS, fee).median():,.0f}")
""")
nb.code(r"""
# Notes and sources: written from the data files, so they update when the data does
sec = FACTS["sec_fee_bulletin"]
lines = [
    "---",
    "**Notes and sources**",
    f"* **Stock history:** Robert Shiller, [Yale online data](http://www.econ.yale.edu/~shiller/data.htm), {stocks.index[0]:%Y}–{stocks.index[-1]:%Y}, after inflation with dividends reinvested. "
    "Fees are taken out monthly. Starting months overlap. No taxes.",
    f"* **Fund fees:** [{fees['source']}]({fees['url']}); averages weighted by how much money is in each fund. **How fees work:** [{sec['source']}]({sec['url']}).",
    f"* **Active funds:** [{lag['source']}]({lag['url']}). **Single stocks:** [{bess['source']}]({bess['url']}). **Trading:** [{trade['source']}]({trade['url']}).",
    f"* **Countries:** OECD, Main Economic Indicators, share prices, via FRED (SPASTT01 series), through {world.dropna(how='all').index[-1]:%B %Y}. Different indexes for the same country can have slightly different dates: "
    "Japan's best-known index, the Nikkei 225, got back to its 1989 high in 2024.",
    "* **Made-up market:** 500 stocks with the same expected return (7% a year), shared market swings of 16% a year, and individual swings of 40% a year. These are round numbers chosen for teaching. "
    "Real stocks differ in size, and real markets have bigger surprises.",
]
display(Markdown("\n".join(lines)))
""")
nb.write(sys.argv[1])
