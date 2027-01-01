"""Generates Topics/unit_09_replay_history.ipynb."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nbtools import Notebook, SETUP_CODE, colab_badge

FILE = "unit_09_replay_history.ipynb"
nb = Notebook()

nb.md(rf"""
# Unit 9: Is investing just gambling?

{colab_badge(FILE)}

**In this notebook you will:**
1. Compare stocks, bonds, and cash over 90 years
2. Replay history to see every result someone could have gotten, not just the average
3. Find out how time changes risk, and match investments to goals
4. Compare investing with sports betting and crypto

Run the **Setup** cell first, then move the sliders in ✏️ **YOUR NUMBERS**.
""")
nb.md("## Setup\nRun this cell first. You don't need to change it.")
nb.code(SETUP_CODE)
nb.md(r"""
## Where this fits: the Money Steps
This unit gets you ready for **step 6, invest for retirement**. It also explains why steps 2 and 5, your emergency fund, stay **out** of the stock market.
""")
nb.code(r"""
edu_course.show_money_steps(highlight=[6])
""")
nb.md(r"""
## The question
A friend says, *"Stocks are just gambling."* Another says, *"Stocks always go up."* Who's right?

Here's what you actually own with each type of investment:

| | What you own | How you make money | What can go wrong |
|---|---|---|---|
| **Stocks** | A small piece of a company | The company grows or pays you part of its profit (**dividends**) | The price can fall a lot, and a company can fail |
| **Bonds** | A loan you made to a government or company | They pay you interest | Prices fall when interest rates rise; inflation shrinks your payments |
| **Cash** (savings, T-bills) | Money in the bank, or a very short loan to the government | Interest | Inflation can grow faster than your interest |

Some key words:
* **Risk:** how uncertain the result is, including the chance of losing money.
* **Real return:** growth after inflation. **Every result here is a real return**, so "lost money" means "can buy less than before."
* **Time horizon:** how long until you need the money.
* **Diversified:** spread over many investments. "Stocks" here means hundreds of large U.S. companies together, **not** one company.
""")
nb.md(r"""
## Predict first
Double-click this cell, type your guesses, then press Shift + Enter.

1. Out of every 10 times, how often did U.S. stocks lose money over **1 year**? **My guess: \_\_\_\_**
2. How often did they lose money over **20 years**? **My guess: \_\_\_\_**
3. Over 20 years, which lost buying power more often: stocks or bonds? **My guess: \_\_\_\_**
""")

nb.md(r"""
## Part 1: Ninety years of stocks, bonds, and cash
What \$1,000 grew to, after inflation. The side scale is a **log scale**: each step up is 10 times more, so equal distances mean equal percentage growth.
""")
nb.code(r"""
stocks, bonds, cash = edu_data.stock_history(), edu_data.bond_history(), edu_data.cash_history()
COLORS = {"Stocks": SERIES[0], "Bonds": SERIES[1], "Cash": SERIES[2]}
first, last = cash.index[0], stocks.index[-1]
since_1934 = {"Stocks": stocks.loc[first:last], "Bonds": bonds.loc[first:last], "Cash": cash.loc[first:last]}
span = (len(since_1934["Cash"]) - 1) / 12

fig, ax = plt.subplots(figsize=(11, 5))
rows = {}
for name, s in since_1934.items():
    value = 1000 * s / s.iloc[0]
    ax.plot(value.index, value, color=COLORS[name], linewidth=2, label=name)
    ax.annotate(f"{name}: {money(value.iloc[-1])}", (last, value.iloc[-1]), xytext=(6, 0), textcoords="offset points",
                va="center", color=COLORS[name], fontweight="bold", annotation_clip=False)
    year = edu_finance.hold_outcomes(s, 1) - 1
    rows[name] = {"Average growth per year": f"{edu_finance.average_annual_rate(s.iloc[0], s.iloc[-1], span):.1%}",
                  "Worst 12 months": f"{year.min():.0%}", "Best 12 months": f"{year.max():+.0%}",
                  "Biggest fall from a high": f"{(s / s.cummax() - 1).min():.0%}"}
ax.set_yscale("log")
ax.yaxis.set_major_formatter(dollars)
ax.set_xlim(first, last + pd.Timedelta(days=365 * 17))
ax.set_title(f"\\$1,000 invested in {first:%B %Y}, in {first:%Y} dollars", loc="left", fontweight="bold")
fig.text(0.01, -0.03, "Dividends and interest reinvested. No fees or taxes. Sources: Robert Shiller (stocks, 10-year Treasury bonds); "
         "Federal Reserve and BLS via FRED (3-month Treasury bills, inflation).", fontsize=8, color="gray")
plt.tight_layout()
plt.show()
display(pd.DataFrame(rows).T)
""")
nb.md(r"""
**Notice**
* Stocks grew far more, **and** had the worst single year. That's the basic trade: you can't get the higher growth without accepting a bumpier ride.
* Higher risk doesn't *guarantee* a higher return. If it did, it wouldn't be risk.
* Look at the last column. Bonds and cash had huge falls too, but theirs were **slow**: inflation wore away their buying power over decades. Find it on the chart, from about 1940 to 1981.
""")

nb.md(r"""
## ✏️ YOUR NUMBERS
These sliders control Parts 2 and 3.
""")
nb.code(r"""
amount = widgets.IntSlider(value=1000, min=100, max=20_000, step=100, description="Amount invested ($)", **SLIDER)
years = widgets.IntSlider(value=1, min=1, max=40, description="Years you leave it alone", **SLIDER)
share = widgets.IntSlider(value=100, min=0, max=100, step=10, description="Percent in stocks (rest in bonds)", **SLIDER)
display(widgets.VBox([amount, years, share]))
controls = dict(amount=amount, years=years, share=share)

def mix_name(share):
    return "all stocks" if share == 100 else "all bonds" if share == 0 else f"{share}% stocks, {100 - share}% bonds"
def plural(n):
    return f"{n} year{'s' if n != 1 else ''}"
""")
nb.md(r"""
## Part 2: Replay history
Pretend you invested in January 1871, then February 1871, and so on, holding for the same number of years each time. Here is **every** result.
""")
nb.code(r"""
def part2_replay(amount, years, share):
    results = amount * edu_finance.hold_outcomes(edu_finance.mix_index(stocks, bonds, share / 100), years)
    lost = (results < amount).mean()
    top = results.quantile(0.995)
    bins = [amount * i / 10 for i in range(0, 21)]               # bins line up with the amount you put in
    width = max(amount / 10, top / 45)
    low = amount - width * int(amount / width)
    bins = [low + width * i for i in range(int((top - low) / width) + 2)]
    fig, ax = plt.subplots(figsize=(11, 4.6))
    _, edges, bars = ax.hist(results.clip(upper=bins[-1]), bins=[0, *bins] if low > 0 else bins,
                             weights=[1 / len(results)] * len(results), edgecolor="white")
    for left, bar in zip(edges, bars):
        bar.set_facecolor(SERIES[1] if left < amount - width * 0.01 else SERIES[0])
    ax.axvline(amount, color="#191919", linestyle="--", linewidth=1.3)
    ax.text(amount, ax.get_ylim()[1] * 1.02, " You put in " + money(amount), fontsize=9)
    ax.xaxis.set_major_formatter(dollars)
    ax.yaxis.set_major_formatter(percent)
    ax.set_ylabel("Share of starting months")
    ax.set_xlabel(f"Value after {plural(years)}, after inflation")
    ax.set_ylim(0, ax.get_ylim()[1] * 1.1)
    ax.set_title(f"{plural(years)}, {mix_name(share)}: lost buying power {lost:.1%} of the time", loc="left", fontweight="bold", pad=14)
    fig.text(0.01, -0.03, f"{len(results):,} starting months, {results.index[0]:%Y}–{results.index[-1]:%Y}. Orange = ended with less than you put in. "
             "The last bar includes anything higher.", fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()
    display(Markdown(f"Worst: **{money(results.min())}** (started {results.idxmin():%B %Y}). Middle: **{money(results.median())}**. "
                     f"Best: **{money(results.max())}** (started {results.idxmax():%B %Y})."))

display(widgets.interactive_output(part2_replay, controls))
""")
nb.md(r"""
**Try it:** slide the years from 1 to 5, 10, and 20. Watch the orange shrink. Then set stocks to 0% and do it again. Does it shrink as fast?
""")

nb.md(r"""
## Part 3: What time does, and what it doesn't do
""")
nb.code(r"""
def part3_time(amount, years, share):
    index = edu_finance.mix_index(stocks, bonds, share / 100)
    spans = list(range(1, 41))
    levels = [0, 0.1, 0.5, 0.9, 1]
    ends = pd.DataFrame({y: edu_finance.hold_outcomes(index, y).quantile(levels) for y in spans}).T
    yearly = ends.pow(1 / pd.Series(spans, index=spans), axis=0) - 1
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    for ax, data, fmt, base in [(axes[0], yearly, percent, 0), (axes[1], ends * amount, dollars, amount)]:
        ax.fill_between(spans, data[0], data[1], color=SERIES[0], alpha=0.15, label="All results")
        ax.fill_between(spans, data[0.1], data[0.9], color=SERIES[0], alpha=0.35, label="Middle 80%")
        ax.plot(spans, data[0.5], color=SERIES[0], linewidth=2.5, label="Middle result")
        ax.axhline(base, color="#191919", linestyle="--", linewidth=1.2)
        ax.axvline(years, color=SERIES[1], linewidth=1.5)
        ax.yaxis.set_major_formatter(fmt)
        ax.set_xlim(0, 40)
        ax.set_xlabel("Years held")
    axes[0].legend(frameon=False)
    axes[0].set_title("Growth per YEAR: the range narrows", loc="left", fontweight="bold", fontsize=11)
    axes[1].set_title("Ending DOLLARS: the range widens", loc="left", fontweight="bold", fontsize=11)
    fig.text(0.01, -0.03, f"Mix: {mix_name(share)}. Dashed line = no gain or loss after inflation. Orange line = your years slider.", fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()

display(widgets.interactive_output(part3_time, controls))
""")
nb.md(r"""
**Both charts show the same results.** Over long periods, good and bad years partly cancel, so your growth *per year* becomes more predictable. But small yearly differences add up, so your final *dollar amount* becomes **harder** to predict. Time made a loss less likely. It didn't make the result certain.

### Which is "safe"? It depends on when you need the money
""")
nb.code(r"""
spans = [1, 5, 10, 20, 30]
loss = pd.DataFrame({n: [(edu_finance.hold_outcomes(s, y) < 1).mean() for y in spans] for n, s in since_1934.items()}, index=spans)
fig, ax = plt.subplots(figsize=(11, 4.6))
for k, name in enumerate(loss):
    x = [i + (k - 1) * 0.27 for i in range(len(spans))]
    ax.bar(x, loss[name], width=0.25, color=COLORS[name], label=name)
    for xi, v in zip(x, loss[name]):
        ax.text(xi, v, f"{v:.0%}", ha="center", va="bottom", fontsize=9)
ax.set_xticks(range(len(spans)), [plural(y) for y in spans])
ax.set_ylim(0, loss.max().max() * 1.2)
ax.yaxis.set_major_formatter(percent)
ax.grid(axis="x", visible=False)
ax.legend(frameon=False, ncol=3, loc="upper right")
ax.set_title(f"How often each lost buying power, {first:%Y}–{last:%Y}", loc="left", fontweight="bold")
plt.tight_layout()
plt.show()
one = {n: edu_finance.hold_outcomes(s, 1).min() - 1 for n, s in since_1934.items()}
display(Markdown(f"How **often** isn't the whole story. **How much** matters too: in the worst 12 months, stocks lost **{-one['Stocks']:.0%}** of their buying power, "
                 f"bonds **{-one['Bonds']:.0%}**, and cash **{-one['Cash']:.0%}**."))
""")
nb.md(r"""
* **For money you need soon**, cash is the safe choice. Its losses are usually small and slow, and you can count on the dollars being there.
* **For money you need decades from now**, cash and bonds have their own risk: inflation quietly eats them.
* **Be careful with this evidence.** These starting months overlap, so 90 years holds only about three separate 30-year periods. It's also one country that did very well. Japan's main stock index peaked in 1989 and didn't get back to that level until 2024.

### Match the money to the goal
Where would you keep the money for each goal? Decide, then open the answers.
1. A car repair fund
2. A security deposit for an apartment next summer
3. A house down payment in about 7 years
4. Retirement in 45 years

<details><summary><b>Click for suggested answers</b></summary>

1. **Cash.** You could need it tomorrow.
2. **Cash.** One year is too short to recover from a fall.
3. **It depends.** Mostly cash and bonds if the date is firm. Some stocks if you could wait a few extra years.
4. **Mostly stocks**, spread over many companies, with time to recover from crashes. (Unit 10 shows how.)
</details>
""")

nb.md(r"""
## Part 4: What a crash feels like
Averages hide the hard part. Here is every time U.S. stocks fell at least 30% after inflation, and how long they took to get back.
""")
nb.code(r"""
falls = edu_finance.crashes(stocks, drop=0.3)
fig, ax = plt.subplots(figsize=(12, 4))
below = stocks / stocks.cummax() - 1
ax.fill_between(below.index, below, 0, color=SERIES[1], alpha=0.6)
ax.axhline(-0.3, color="#191919", linestyle=":", linewidth=1)
ax.yaxis.set_major_formatter(percent)
ax.set_ylabel("Below the previous high")
ax.set_title("Stocks spend a lot of time below their last high", loc="left", fontweight="bold")
plt.tight_layout()
plt.show()
display(pd.DataFrame({
    "High point": falls["peak"].dt.strftime("%b %Y"), "Low point": falls["bottom"].dt.strftime("%b %Y"),
    "Fell": falls["fall"].map("{:.0%}".format),
    "$1,000 became": (1000 * (1 - falls["fall"])).map("${:,.0f}".format),
    "Back to even": [f"{d:%b %Y}" if pd.notna(d) else "not yet" for d in falls["recovered"]],
    "Years it took": ["" if pd.isna(y) else f"{y:.1f}" for y in falls["years_to_recover"]],
}).set_index("High point"))
""")
nb.md(r"""
**Think about it:** you have \$1,000 invested and it drops to \$500. The news says it will get worse. Do you sell?

People who sold near the low points locked in their losses and often missed the recovery. That's why investing money you might need soon is risky: a bill could **force** you to sell at the worst time.
""")

nb.md(r"""
## Part 5: So is it gambling?
The key idea is **expected value**: the average result per try if you repeat something many times.

On a typical sports bet, you risk **\$11 to win \$10**. If each side wins half the time, you lose a little on average. That gap is how the sportsbook makes money.
""")
nb.code(r"""
win_chance = widgets.FloatSlider(value=50, min=40, max=60, step=0.5, description="Chance of winning each bet (%)", **SLIDER)
bet_years = widgets.IntSlider(value=5, min=1, max=30, description="Years", **SLIDER)
display(widgets.VBox([win_chance, bet_years]))
STAKE, WIN = 11, 10

def part5_bets(win_chance, bet_years):
    bets = 52 * bet_years
    total = STAKE * bets
    profit = edu_finance.simulate_bets(bets, STAKE, win_chance / 100, WIN, people=1000, seed=4)
    monthly_amount = total / (12 * bet_years)
    invest = edu_finance.replay_history(stocks, edu_finance.monthly_plan(0, bet_years, 0, monthly_amount)) - total
    fig, ax = plt.subplots(figsize=(11, 3.6))
    groups = [("1,000 simulated bettors", profit, SERIES[1]), ("Stock investors, every start since 1871", invest.to_numpy(), SERIES[0])]
    for i, (name, data, color) in enumerate(groups):
        low, mid, high = pd.Series(data).quantile([0.1, 0.5, 0.9])
        ax.plot([low, high], [i, i], color=color, linewidth=14, alpha=0.4, solid_capstyle="butt")
        ax.plot([mid], [i], "o", color=color, markersize=11)
        ax.text(mid, i - 0.25, f"middle: {'+' if mid > 0 else '-' if mid < 0 else ''}{money(abs(mid))}", ha="center", fontsize=10)
        ax.text(0.99, i + 0.3, f"{(data > 0).mean():.0%} came out ahead", transform=ax.get_yaxis_transform(), ha="right", fontsize=10, color=color, fontweight="bold")
    ax.axvline(0, color="#191919", linestyle="--", linewidth=1.2)
    ax.set_yticks([0, 1], [g[0] for g in groups])
    ax.set_ylim(1.6, -0.6)
    ax.margins(x=0.15)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"-${-x:,.0f}" if x < 0 else f"${x:,.0f}"))
    ax.grid(axis="y", visible=False)
    ax.set_title(f"\\$11 a week for {plural(bet_years)} ({money(total)} in total): profit or loss", loc="left", fontweight="bold")
    fig.text(0.01, -0.03, "Bar = middle 80% of results, dot = middle. Investing results are after inflation and before fees and taxes.", fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()
    ev = edu_finance.expected_profit(STAKE, win_chance / 100, WIN)
    sign = "lose" if ev < 0 else "make"
    display(Markdown(f"At a {win_chance:g}% chance of winning, you **{sign} about {money(abs(ev))} per bet** on average. "
                     f"To break even you must win more than **{STAKE / (STAKE + WIN):.1%}** of your bets."))

display(widgets.interactive_output(part5_bets, dict(win_chance=win_chance, bet_years=bet_years)))
""")
nb.code(r"""
age = FACTS["maine_sports_betting_age"]
display(Markdown(f'''
**What's the difference?**

| | Betting | Investing in many companies |
|---|---|---|
| Where the money comes from | Other players' losses, after the house takes its cut | Companies making and selling things |
| Average result | Negative | Positive in the past, not guaranteed |
| What more time does | Makes losing **more** certain | Has made losing **less** likely |

* Could someone win more than 52.4% of bets? A few professionals might. Sportsbooks can limit people who win a lot.
* The same math covers lotteries, online casinos, and betting-style prediction markets: someone takes a cut, so the average player loses.
* **Buying one hot stock because it's going up is closer to gambling** than owning hundreds of companies for decades.
* In Maine, you must be **{age["value"]}** to bet on sports ([law]({age["url"]})). If betting is causing problems for you or someone you know, call **1-800-GAMBLER**, or **211** in Maine. It's free and confidential.
'''))
""")
nb.md(r"""
### What about crypto?
A stock is a claim on a company's profits. Bitcoin doesn't make profits or pay interest, so its price depends on what the next person will pay. Buying something mainly because you hope the price goes up is called **speculation**.
""")
nb.code(r"""
bitcoin = edu_data.fred("CBBTCUSD")
btc_falls = edu_finance.crashes(bitcoin.resample("MS").mean().dropna(), drop=0.5)
stock_falls = edu_finance.crashes(stocks, drop=0.5)
smooth = bitcoin.rolling(7, center=True, min_periods=1).median()      # 7-day middle price, skips one-day data errors
below = smooth / smooth.cummax() - 1
fig, (top, low) = plt.subplots(2, 1, figsize=(11, 5.6), sharex=True, gridspec_kw={"height_ratios": [1.4, 1]})
top.plot(smooth.index, smooth, color=SERIES[3], linewidth=1.6)
top.yaxis.set_major_formatter(dollars)
top.set_ylim(0)
top.set_title("Bitcoin's price", loc="left", fontweight="bold")
low.fill_between(below.index, below, 0, color=SERIES[1], alpha=0.6)
low.yaxis.set_major_formatter(percent)
low.set_title("How far below its previous high", loc="left", fontweight="bold", fontsize=11)
fig.text(0.01, -0.03, f"Source: Coinbase via FRED, {bitcoin.index[0]:%B %Y} – {bitcoin.index[-1]:%B %Y}. 7-day middle price, not adjusted for inflation.", fontsize=8, color="gray")
plt.tight_layout()
plt.show()
def times(n):
    return "once" if n == 1 else f"{n} times"
btc_years = (bitcoin.index[-1] - bitcoin.index[0]).days / 365.25
display(Markdown(f"Using monthly averages, Bitcoin fell by half or more **{times(len(btc_falls))} in about {btc_years:.0f} years**. "
                 f"The whole U.S. stock market did that **{times(len(stock_falls))} in about {len(stocks) / 12:.0f} years**. "
                 "Some people made a lot of money on Bitcoin. Others bought near the top. About a decade of prices isn't enough to know its long-run return.\n\n"
                 "If someone wants to try it, a sensible limit is an amount they could lose completely without missing a bill or a Money Step."))
""")

nb.md("## What did we find?\nThe cell below writes a summary from **your** numbers.")
nb.code(r"""
def summary(amount, years, share):
    index = edu_finance.mix_index(stocks, bonds, share / 100)
    results = amount * edu_finance.hold_outcomes(index, years)
    def lost(s, y):
        return f"{(edu_finance.hold_outcomes(s, y) < 1).mean():.1%}"
    display(Markdown(
        f"* Since 1871, stocks lost buying power in **{lost(stocks, 1)}** of 1-year periods and **{lost(stocks, 20)}** of 20-year periods.\n"
        f"* Bonds lost buying power in **{lost(bonds, 1)}** of 1-year periods and **{lost(bonds, 20)}** of 20-year periods.\n"
        f"* Your choice: {money(amount)} in {mix_name(share)} for {plural(years)} ended anywhere from **{money(results.min())}** to "
        f"**{money(results.max())}**, with a middle result of **{money(results.median())}**."))

display(widgets.interactive_output(summary, controls))
""")
nb.md(r"""
**Big ideas**
* **Both friends are wrong.** Stocks don't always go up. But owning many companies for a long time isn't like betting, because the average result has been positive instead of negative.
* **Look at the whole range of results**, not one average.
* **Match the investment to when you need the money.** Soon: cash. Decades away: mostly stocks.
* **"Safe" has two meanings.** Cash protects you from sudden drops. It doesn't protect you from inflation.
* **The past isn't a promise.** It's the best evidence we have, from one country, with few truly separate long periods.

Look back at your predictions. How close were you?
""")
nb.md(r"""
## Try this
1. For all stocks, what's the shortest holding period with losses under 5% of the time?
2. Compare 100%, 60%, and 0% stocks at 1 year. What happens to the worst result? Now compare the middle results at 30 years.
3. In Part 5, set the win chance to 53%. How often do bettors still lose over 1 year? Over 30 years?
4. Which crash took the longest to recover from? How old would you be if it started today?

**For your plan:** list your persona's goals, sort them by how soon the money is needed, and choose cash, bonds, stocks, or a mix for each.

**Exit ticket:** a friend says, *"Stocks are just gambling."* Use one number about betting and one about stocks from this notebook to reply. Then name one way your friend has a point.
""")
nb.md(r"""
## Go deeper (optional)
### Does mixing in bonds help?
This chart shows different stock/bond mixes. Each dot is one mix. Further right means a worse fall, and higher means more growth.
""")
nb.code(r"""
fig, ax = plt.subplots(figsize=(10, 4.8))
points = []
for s in range(0, 101, 20):
    m = edu_finance.mix_index(stocks, bonds, s / 100)
    points.append((-(m / m.cummax() - 1).min(), edu_finance.average_annual_rate(m.iloc[0], m.iloc[-1], (len(m) - 1) / 12), s))
ax.plot([p[0] for p in points], [p[1] for p in points], "o-", color=SERIES[0], markersize=9)
for x, y, s in points:
    ax.annotate(f"{s}% stocks", (x, y), xytext=(8, -12), textcoords="offset points", fontsize=9)
ax.xaxis.set_major_formatter(percent)
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.1%}"))
ax.margins(x=0.12, y=0.12)
ax.set_xlabel("Biggest fall from a high, 1871 on")
ax.set_ylabel("Average growth per year")
ax.set_title("Growth vs worst fall for six mixes", loc="left", fontweight="bold")
plt.tight_layout()
plt.show()
""")
nb.md(r"""
**Investigate:** did all bonds have the smallest fall? Why might a mix fall less than either one alone? (Hint: do stocks and bonds always drop at the same time? And what did inflation do to bonds from the 1940s to 1981?)

### Change the code (Tier 2)
Edit the years or the drop size, then run the cell.
""")
nb.code(r"""
YEARS = 15          # try 3, 7, or 25
DROP = 0.20         # try 0.10 or 0.40

result = edu_finance.hold_outcomes(stocks, YEARS)
print(f"Over {YEARS} years, stocks lost buying power in {(result < 1).mean():.1%} of starting months.")
print(f"Stocks fell at least {DROP:.0%} from a high {len(edu_finance.crashes(stocks, DROP))} times since {stocks.index[0]:%Y}.")
""")
nb.code(r"""
# Notes and sources: written from the data files, so they update when the data does
lines = [
    "---",
    "**Notes and sources**",
    f"* **Stocks and bonds:** Robert Shiller, [Yale online data](http://www.econ.yale.edu/~shiller/data.htm): S&P Composite real total return price and "
    f"real total return on 10-year U.S. Treasury bonds, {stocks.index[0]:%B %Y} – {stocks.index[-1]:%B %Y}. Prices are monthly averages, which makes crashes "
    "look a little smaller than they were day to day. Early years are reconstructed, and bond values are rounded.",
    f"* **Cash:** 3-month Treasury bills (FRED TB3MS) adjusted with CPI (CPIAUCNS), from {cash.index[0]:%Y}. Many savings accounts paid less (Unit 3).",
    "* **Bitcoin:** Coinbase price via FRED (CBBTCUSD).",
    f"* **Maine betting age:** [{age['source']}]({age['url']}).",
    "* **Assumptions:** dividends and interest are reinvested, and mixes are reset to their target every month. No fees or taxes are included; both would lower results (Units 10–11). "
    "Starting months overlap, so percentages describe the past and aren't precise odds for the future. Bettors are simulated; \\$11 to win \\$10 is a common price, but odds vary.",
]
display(Markdown("\n".join(lines)))
""")
nb.write(sys.argv[1])
