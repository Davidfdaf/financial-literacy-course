"""Generates Topics/unit_13_your_financial_plan.ipynb."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nbtools import Notebook, SETUP_CODE, colab_badge

FILE = "unit_13_your_financial_plan.ipynb"
nb = Notebook()

nb.md(rf"""
# Unit 13: What happens if you follow a plan?

{colab_badge(FILE)}

**In this notebook you will:**
1. Choose a persona, or build your own
2. See where their first year of pay goes
3. Follow their money for 10 years, using real market history
4. Test what could go wrong, and what matters most
5. Finish your written plan and defend it in a letter to a friend

This is the last unit. Keep your "For your plan" notes from earlier units nearby.
""")
nb.md("## Setup\nRun this cell first. You don't need to change it.")
nb.code(SETUP_CODE)
nb.md("## Where this fits: the Money Steps\nThis unit uses **all** of them, in order.")
nb.code("edu_course.show_money_steps(highlight=[1, 2, 3, 4, 5, 6, 7])")
nb.md(r"""
## The question
Nobody can predict the next 10 years. Jobs change, cars break, and markets fall. So is a plan worth making?

Some key words:
* **Net worth:** everything you own minus everything you owe. It can be below zero, especially right after college.
* **Assumption:** a number you have to guess, like next year's raise.
* **Sensitivity test:** changing one assumption at a time to see how much the answer moves.
* **Tradeoff:** giving up one good thing to get another.
""")
nb.md(r"""
## Predict first
Double-click this cell, type your guesses, then press Shift + Enter.

1. Your persona is 18 today. What will their net worth be at 28? **My guess: \$\_\_\_\_**
2. Which would change that the most: a 10% pay cut, 20% higher rent, or a bad stock market? **My guess: \_\_\_\_**
3. What's the middle net worth of U.S. families headed by someone under 35? **My guess: \$\_\_\_\_**
""")

nb.md(r"""
## Part 1: Choose a persona
These people are made up, and so are their numbers. Each one starts at 18. Pick the one you've used all year, or move the sliders to build your own. You never have to use your own family's numbers.

### ✏️ YOUR NUMBERS
""")
nb.code(r"""
# Yearly: wages, profit, school_pay, borrow. Monthly: housing, needs, fun, school_costs. Percent: raise_pct, save401, match, creep, stick, stock_pct
START = dict(wages=0, profit=0, raise_pct=1.0, save401=0, match=0, housing=800, needs=1_300, fun=250, creep=50, stick=60, school_years=0,
             school_pay=0, school_costs=0, borrow=0, cash=500, card=0, fund_months=3, stock_pct=80, state="ME")
PEOPLE = {
    "Ava: office job plus weekend photography": dict(wages=38_000, profit=5_000, save401=4, match=4, housing=850, card=800),
    "Ben: electrician's apprentice": dict(wages=40_000, raise_pct=4.0, save401=5, match=3, housing=800),
    "Carla: community college, then a health care job": dict(wages=50_000, save401=4, match=4, school_years=2, school_pay=14_000, school_costs=950, housing=900),
    "Dev: four-year college with loans": dict(wages=56_000, raise_pct=2.0, save401=5, match=4, school_years=4, school_pay=9_000, school_costs=650, borrow=6_500, housing=1_000, needs=1_400, fun=350),
    "Erin: joins the military": dict(wages=30_000, raise_pct=3.0, save401=5, match=5, housing=0, needs=900, fun=450),
    "Jordan: self-employed tattoo artist": dict(profit=47_000, housing=900, needs=1_300, fun=300, fund_months=6, cash=3_000),
    "Lee: starts a landscaping business": dict(profit=34_000, raise_pct=3.0, housing=700, needs=1_200, fun=200, fund_months=6, cash=1_500),
    "Kai: warehouse job, helps support family": dict(wages=35_000, save401=3, match=3, housing=650, needs=1_350, fun=150, card=1_500),
}
def slider(text, low, high, step=1, kind=widgets.IntSlider):
    return kind(value=low, min=low, max=high, step=step, description=text, **SLIDER)

controls = dict(
    wages=slider("Job pay ($/year)", 0, 150_000, 500), profit=slider("Self-employed profit ($/year)", 0, 150_000, 500),
    raise_pct=slider("Raises above inflation (%/year)", 0, 6, 0.5, widgets.FloatSlider),
    save401=slider("You put in the 401(k) (% of job pay)", 0, 25), match=slider("Employer matches up to (% of pay)", 0, 10),
    housing=slider("Housing ($/month)", 0, 3_000, 25), needs=slider("Other needs ($/month)", 0, 4_000, 25), fun=slider("Fun and wants ($/month)", 0, 2_000, 25),
    creep=slider("Share of raises you spend (%)", 0, 100, 5),
    school_years=slider("Years in school first", 0, 6), school_pay=slider("Pay while in school ($/year)", 0, 40_000, 500),
    school_costs=slider("Living costs in school ($/month)", 0, 3_000, 25), borrow=slider("Borrowed each school year ($)", 0, 7_500, 250),
    stick=slider("How much of the leftover you really save (%)", 0, 100, 5),
    cash=slider("Savings today ($)", 0, 30_000, 250), card=slider("Card debt today ($)", 0, 15_000, 100),
    fund_months=slider("Full emergency fund (months)", 1, 12), stock_pct=slider("Stocks in your investments (%)", 0, 100, 10),
    state=widgets.Dropdown(options=[("Maine", "ME"), ("New Hampshire", "NH")], value="ME", description="State", **SLIDER),
    redraw=widgets.IntSlider(value=0, min=0, max=100_000, description="redraw"))      # hidden: redraws once after a persona loads
person = widgets.Dropdown(options=list(PEOPLE), value=list(PEOPLE)[0], description="Persona", **SLIDER)
loading = False

def load_person(change):
    global loading
    loading = True                       # don't redraw for every single slider
    for name, value in {**START, **PEOPLE[change["new"]]}.items():
        controls[name].value = value
    loading = False
    controls["redraw"].value += 1

load_person({"new": person.value})
person.observe(load_person, names="value")

def group(title, *names):
    return [widgets.HTML(value=f"<b>{title}</b>")] + [controls[n] for n in names]
display(widgets.VBox([person] + group("Money in", "wages", "profit", "raise_pct", "save401", "match", "state")
                     + group("Money out", "housing", "needs", "fun", "creep")
                     + group("School first? (leave at 0 if not)", "school_years", "school_pay", "school_costs", "borrow")
                     + group("Starting point and choices", "stick", "cash", "card", "fund_months", "stock_pct")))
""")
nb.md("**Other needs** means food, transportation, insurance, phone, utilities and health costs.")

nb.md("## Part 2: Where does the first year's pay go?\nFor someone who goes to school first, this is their first year of full-time work.")
nb.code(r"""
from functools import lru_cache
LOANS, REPAY = FACTS["student_loans"], FACTS["student_loan_repayment"]
CARD_RATE = edu_data.fred("TERMCBCCINTNS").dropna().iloc[-1] / 100
STOCKS, BONDS = edu_data.stock_history(), edu_data.bond_history()
UNEVEN = [0.6, 0.7, 0.9, 1.0, 1.1, 1.2, 1.3, 1.3, 1.1, 1.0, 0.9, 0.9]     # made-up seasons for self-employed income; averages 1

def signed(x):
    return ("-" if x < 0 else "") + money(abs(x))

def year_of_work(k, growth=1.0):
    wages, profit = k["wages"] * growth, k["profit"] * growth
    own = wages * k["save401"] / 100
    taxes = edu_tax.tax_return(w2_wages=wages, se_profit=profit, pretax_401k=own, state=k["state"], p=P)
    return dict(pay=wages + profit, own=own, matched=wages * min(k["save401"], k["match"]) / 100, tax=taxes["total_tax"], take_home=taxes["take_home"])

def part2_first_year(redraw, **k):
    if loading:
        return
    y = year_of_work(k)
    if not y["pay"]:
        display(Markdown("Add some pay or profit to see this chart."))
        return
    parts = {"Taxes": y["tax"], "401(k)": y["own"], "Housing": 12 * k["housing"], "Other needs": 12 * k["needs"], "Fun and wants": 12 * k["fun"]}
    left = y["pay"] - sum(parts.values())
    parts["Left for the Money Steps" if left >= 0 else "Short"] = left
    names, values = list(parts), list(parts.values())
    fig, ax = plt.subplots(figsize=(10, 4))
    bars = ax.barh(names, [abs(v) for v in values], color=[SERIES[0]] * 5 + [SERIES[2] if left >= 0 else SERIES[1]])
    ax.bar_label(bars, labels=[f"${abs(v):,.0f}  ({abs(v) / y['pay']:.0%})".replace("$", r"\$") for v in values], padding=5)
    ax.invert_yaxis()
    ax.set_xlim(0, max(abs(v) for v in values) * 1.25)
    ax.xaxis.set_major_formatter(dollars)
    ax.grid(axis="y", visible=False)
    ax.set_title(f"Where {money(y['pay'])} a year goes", loc="left", fontweight="bold")
    plt.tight_layout()
    plt.show()
    lines = [f"* Take-home pay: about **{money(y['take_home'] / 12)} a month**."]
    lines.append(f"* **{money(left / 12)} a month** is left for savings, debt and investing." if left >= 0 else
                 f"* ⚠️ This budget is **{money(-left / 12)} a month short.** The gap will use up savings, then go on a credit card. What could change?")
    if y["matched"]:
        lines.append(f"* The employer adds **{money(y['matched'])}** a year to the 401(k).")
    if k["match"] > k["save401"] and k["wages"]:
        lines.append(f"* You're missing **{money(k['wages'] * (k['match'] - k['save401']) / 100)}** a year of free match (step 3).")
    if k["profit"]:
        extra = y["tax"] - year_of_work({**k, "profit": 0})["tax"]
        lines.append(f"* Nobody takes taxes out of self-employed income. Set aside about **{extra / k['profit']:.0%} of profit** for them (Unit 1B).")
    if 12 * k["housing"] > 0.3 * y["pay"]:
        lines.append("* Housing takes more than 30% of pay, a common sign that money will be tight (Unit 2).")
    display(Markdown("\n".join(lines)))

display(widgets.interactive_output(part2_first_year, controls))
""")

nb.md(r"""
## Part 3: The next 10 years
Each month, this follows the **Money Steps**: pay for living costs and minimum payments, build a \$1,000 starter fund, pay off card debt, finish the emergency fund, then invest the rest. The 401(k) comes out of each paycheck.

Real people don't save every leftover dollar. The **"How much of the leftover you really save"** slider starts at 60%, and the rest gets spent.

For the investments, it replays **every 10-year stretch** of U.S. market history since 1871 (Unit 9). Everything is in **today's dollars**.
""")
nb.code(r"""
@lru_cache(maxsize=64)
def mix(stock_pct):
    return edu_finance.after_fee(edu_finance.mix_index(STOCKS, BONDS, stock_pct / 100), 0.001)

@lru_cache(maxsize=256)
def _simulate(items, off_months, surprise):
    k = dict(items)
    school = k["school_years"]
    income, costs, retire, borrow = [], [], [], []
    first = year_of_work(k)["take_home"] / 12
    for year in range(10):
        if year < school:
            pay = edu_tax.tax_return(w2_wages=k["school_pay"], state=k["state"], dependent=True, p=P)["take_home"] / 12
            income += [pay] * 12
            costs += [k["school_costs"]] * 12
            retire += [0.0] * 12
            borrow += [k["borrow"] / 12] * 12
        else:
            y = year_of_work(k, (1 + k["raise_pct"] / 100) ** (year - school))
            pay = y["take_home"] / 12
            own_share = k["profit"] / (k["wages"] + k["profit"]) if k["profit"] else 0
            income += [pay * (1 - own_share + own_share * season) for season in UNEVEN]
            costs += [k["housing"] + k["needs"] + k["fun"] + k["creep"] / 100 * max(0, pay - first)] * 12
            retire += [(y["own"] + y["matched"]) / 12] * 12
            borrow += [0.0] * 12
    off = 12 * (school + 1)                          # time off starts in the second year of work
    for m in range(off, min(120, off + off_months)):
        income[m] = retire[m] = 0.0
    costs[off] += surprise
    return edu_finance.life_plan(income, costs, retire, cash=k["cash"], card=k["card"], card_rate=CARD_RATE, borrow=borrow, loan_rate=LOANS["undergrad_rate"],
                                 repay_from=12 * school, loan_tiers=REPAY["standard_tiers"], fund_months=k["fund_months"], stick=k["stick"] / 100)

def simulate(k, off_months=0, surprise=0):
    return _simulate(tuple(sorted(k.items())), off_months, surprise)

def investments(plan, stock_pct, years=10):
    "Value of the investments after this many years, for every starting month in history"
    return edu_finance.replay_history(mix(stock_pct), plan["invested"].iloc[1:12 * years + 1])

def net_worth(k, luck=0.5, **shock):
    plan = simulate(k, **shock)
    last = plan.iloc[-1]
    return last["cash"] - last["card"] - last["loan"] + investments(plan, k["stock_pct"]).quantile(luck)

def first_month(test):
    hits = test[test].index
    return None if not len(hits) else int(hits[0])

def when(month):
    return "today" if month == 0 else f"age {18 + month // 12}" + (f" and {month % 12} month{'s' if month % 12 > 1 else ''}" if month % 12 else "")

def part3_ten_years(redraw, **k):
    if loading:
        return
    plan = simulate(k)
    yearly = plan.iloc[::12]
    ages = [18 + m / 12 for m in yearly.index]
    owed = (yearly["card"] + yearly["loan"]).to_numpy()
    low, mid, high = ([0.0] + [investments(plan, k["stock_pct"], y).quantile(q) for y in range(1, 11)] for q in (0.1, 0.5, 0.9))
    base = yearly["cash"].to_numpy() - owed
    fig, (left, right) = plt.subplots(1, 2, figsize=(13, 4.8))
    left.fill_between(ages, base + low, base + high, color=SERIES[0], alpha=0.2, label="8 out of 10 stretches of history")
    left.plot(ages, base + mid, color=SERIES[0], lw=3, label="Middle result")
    left.set_title("Net worth", loc="left", fontweight="bold")
    right.plot(ages, mid, color=SERIES[0], lw=3, label="Investments (middle result)")
    right.plot(ages, yearly["cash"], color=SERIES[2], lw=3, label="Emergency savings")
    right.plot(ages, owed, color=SERIES[1], lw=3, label="Debt")
    right.set_title("What it's made of", loc="left", fontweight="bold")
    for ax in (left, right):
        ax.axhline(0, color="gray", lw=0.8)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"-${-v:,.0f}" if v < 0 else f"${v:,.0f}"))
        ax.set_xlabel("Age")
        ax.set_xticks(range(18, 29, 2))
        ax.legend(frameon=False, loc="upper left")
        ax.margins(y=0.15)
    plt.tight_layout()
    plt.show()
    end = plan.iloc[-1]
    lines = [f"* **At 28:** net worth of about **{signed(base[-1] + mid[-1])}**. In 8 out of 10 stretches of history, it was between {signed(base[-1] + low[-1])} and {signed(base[-1] + high[-1])}."]
    work = plan.loc[12 * k["school_years"]:]
    had_card = plan["card"].max() > 1
    if had_card:
        lines.append(f"* **Card debt:** {money(end['card'])} at 28. ⚠️ Living costs are more than this pay covers." if end["card"] > 1 else
                     f"* **Card debt:** it peaks at {money(plan['card'].max())}, and it's gone for good by {when(int(plan.index[plan['card'] > 1][-1]) + 1)}.")
    full = first_month(work["cash"] >= work["fund_goal"] - 1)
    lines.append(f"* **Full emergency fund:** reached at {when(full)}." if full else ("* **Full emergency fund:** already there on the first day of work." if full == 0 else "* **Full emergency fund:** not reached by 28."))
    if k["borrow"] and k["school_years"]:
        lines.append(f"* **Student loans:** {money(plan['loan'].max())} at the most, and {money(end['loan'])} left at 28.")
    display(Markdown("\n".join(lines)))

display(widgets.interactive_output(part3_ten_years, controls))
""")
nb.md(r"""
This is a **sketch, not a forecast**. Real life has job changes, repairs and family emergencies that aren't in here. Use it to compare choices.
""")

nb.md(r"""
## Part 4: What could change the plan?
This is your **sensitivity test**. It changes **one thing at a time** and shows how much net worth at 28 moves.
""")
nb.code(r"""
def what_ifs(k):
    base = net_worth(k)
    tests = {"Pay is 10% lower": net_worth({**k, "wages": k["wages"] * 0.9, "profit": k["profit"] * 0.9}),
             "Housing costs 20% more": net_worth({**k, "housing": k["housing"] * 1.2}),
             "No raises above inflation": net_worth({**k, "raise_pct": 0}),
             "No income for 4 months": net_worth(k, off_months=4),
             "A $3,000 surprise bill": net_worth(k, surprise=3_000),
             "Weak markets (worst 1 in 10)": net_worth(k, luck=0.1),
             "Strong markets (best 1 in 10)": net_worth(k, luck=0.9),
             "Spend $100 a month less": net_worth({**k, "needs": k["needs"] - 100}),
             "Save every raise": net_worth({**k, "creep": 0}),
             "Really save all of the leftover": net_worth({**k, "stick": 100})}
    return base, pd.Series(tests).sub(base).sort_values()

def part4_what_if(redraw, **k):
    if loading:
        return
    base, moves = what_ifs(k)
    fig, ax = plt.subplots(figsize=(11, 5))
    bars = ax.barh([n.replace("$", r"\$") for n in moves.index], moves, color=[SERIES[1] if v < 0 else SERIES[0] for v in moves])
    ax.bar_label(bars, labels=[("-" if v <= -0.5 else "+" if v >= 0.5 else "") + rf"\${abs(v):,.0f}" for v in moves], padding=5)
    ax.axvline(0, color="black", lw=1)
    ax.margins(x=0.18)
    ax.grid(axis="y", visible=False)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"-${-v:,.0f}" if v < 0 else f"${v:,.0f}"))
    ax.set_title(f"Change in net worth at 28, compared with {signed(base)}", loc="left", fontweight="bold")
    plt.tight_layout()
    plt.show()
    worst, best = moves.index[0], moves.index[-1]
    display(Markdown(f"* **Hurts the most:** {worst.replace('$', chr(92) + '$')} ({signed(moves.iloc[0])}).\n* **Helps the most:** {best.replace('$', chr(92) + '$')} (+{money(moves.iloc[-1])}).\n\n"
                     "Which of these can your persona control? Which can they only prepare for?"))

display(widgets.interactive_output(part4_what_if, controls))
""")
nb.md(r"""
The time without income and the surprise bill both happen in the second year of work. The time off leaves out unemployment benefits, which an employee might get and a self-employed person usually wouldn't (Unit 8).
""")

nb.md(r"""
## Part 5: How does this compare?
""")
nb.code(r"""
NW = FACTS["net_worth_by_age"]
groups = pd.Series(NW["median"])
fig, ax = plt.subplots(figsize=(10, 4))
bars = ax.bar(groups.index, groups, color=SERIES[0], width=0.65)
ax.bar_label(bars, labels=[rf"\${v:,.0f}" for v in groups], padding=3)
ax.yaxis.set_major_formatter(dollars)
ax.grid(axis="x", visible=False)
ax.margins(y=0.12)
ax.set_xlabel("Age of the main person in the family")
ax.set_title(f"Middle net worth of U.S. families, {NW['year']}", loc="left", fontweight="bold")
plt.tight_layout()
plt.show()
display(Markdown(f'''
* Half of families under 35 have less than **{money(groups.iloc[0])}**, and half have more ([Federal Reserve]({NW["url"]})).
* Your persona may come out well ahead of that. They never lose a job, get sick or have to help a relative with a big bill, and they put money in the 401(k) every month. Real life isn't that smooth.
* Older families have had decades to save, and many own homes. This compares different people, not the same people as they age.
* **Net worth isn't a grade.** Family help, health, local rents and luck all matter. What counts is whether **your** line is heading where you want it to go.
'''))
""")

nb.md("## What did we find?\nThese are **your** persona's numbers. Copy the ones you need into your plan below.")
nb.code(r"""
def summary(redraw, **k):
    if loading:
        return
    y, plan = year_of_work(k), simulate(k)
    spend = k["housing"] + k["needs"] + k["fun"]
    base, moves = what_ifs(k)
    surplus = (y["take_home"] / 12 - spend)
    rows = [("Take-home pay", f"{money(y['take_home'])} a year, or {money(y['take_home'] / 12)} a month"),
            ("Monthly budget", f"Housing {money(k['housing'])}, other needs {money(k['needs'])}, fun {money(k['fun'])}, {'left over' if surplus >= 0 else 'short'} {money(abs(surplus))}"),
            ("Full emergency fund", f"{k['fund_months']} months of costs: {money(k['fund_months'] * spend)}"),
            ("401(k) each year", f"{money(y['own'])} from you, {money(y['matched'])} from the employer"),
            ("Card debt today", money(k["card"]) if k["card"] else "None"),
            ("Student loans", f"{money(plan['loan'].max())} at the most" if plan["loan"].max() > 0 else "None"),
            ("Investment mix", f"{k['stock_pct']}% stocks, {100 - k['stock_pct']}% bonds"),
            ("Net worth at 28", f"{signed(base)} (weak markets: {signed(base + moves['Weak markets (worst 1 in 10)'])}, strong markets: {signed(base + moves['Strong markets (best 1 in 10)'])})"),
            ("Biggest risk tested", moves.index[0].replace("$", r"\$") + f": {signed(moves.iloc[0])}")]
    display(Markdown("| Your plan | Number |\n|---|---|\n" + "\n".join(f"| **{a}** | {b} |" for a, b in rows)))

display(widgets.interactive_output(summary, controls))
""")
nb.md(r"""
**Big ideas**
* **A plan isn't a prediction.** It shows you which choices matter, and what to do when things change.
* **Follow the steps in order.** Each one protects the next.
* **Early on, what you save often matters as much as what the market does.** You control more of the first one. Check whether that's true for your persona.
* **Safety first makes investing possible.** An emergency fund keeps a bad month from turning into card debt.
* **Redo the plan every year,** and whenever something big changes.

Look back at your predictions. How close were you?
""")

nb.md(r"""
## Your plan
Double-click this cell and fill it in. Use your notes from each unit. If the numbers above changed your mind, change the plan and say why.

**Persona and goals (Units 0 and 9):** Who are they? List three goals, and when each one needs the money.

**1. Pay (Unit 1):** job, self-employed, or both? Take-home pay:

**2. Budget (Unit 2):** monthly needs, wants and savings:

**3. Emergency fund (Units 2 and 3):** starter amount, full amount, and where the money is kept:

**4. Investing start (Unit 4):** first monthly amount, and the age they start:

**5. Credit (Unit 5):** first card or account, and how it gets paid in full:

**6. Protection from scams (Unit 6):** the first three things they'll do:

**7. College, training and car (Unit 7):** the path, how it's paid for, and the most they'll borrow:

**8. Insurance (Unit 8):** what they need now, and what can wait:

**9. Investment mix and fees (Units 9 and 10):** the mix, and the highest fund fee they'd accept:

**10. Accounts (Unit 11):** which ones, in what order:

**11. Ten years out (Units 12 and 13):** net worth at 28, and whether they plan to rent or buy:

**12. Sensitivity test:** the change that hurt the most, and how the plan prepares for it:
""")
nb.md(r"""
## Advise a friend
Your persona is your friend, and they ask, *"Why should I do it this way?"* Write them a **one-page letter**, or give a **three-minute talk**. Include:

1. The **two most important choices** in the plan, with a number from this notebook for each
2. One **tradeoff:** what they give up, and why it's worth it
3. One way the plan could **go wrong**, and what they'd do then
4. One thing you **aren't sure about**

| | Strong | Getting there | Not yet |
|---|---|---|---|
| **Accuracy** | Numbers are right and match the plan | A few small mistakes | Mistakes change the advice |
| **Evidence** | Each main choice is backed by a number or chart from the course | Some choices are backed up | Mostly opinions |
| **Tradeoffs** | Explains what's given up, and why | Names a tradeoff without a reason | No tradeoff |
| **Reflection** | Says what's uncertain and what would change the plan | Mentions uncertainty | Treats the plan as certain |

*You're graded on your reasoning, never on how much money the persona ends up with.*
""")
nb.md(r"""
## Try this
1. Compare two personas. Who has the higher net worth at 22? At 28? Why does the order change, or not?
2. Set "Share of raises you spend" to 100%, then 0%. How much does it change net worth at 28?
3. Set the 401(k) to 0%. Besides your own savings, what else disappears?
4. Find a change that makes up for 20% higher housing costs.
5. Set "How much of the leftover you really save" to 20%, then 100%. What could make saving happen without willpower? (Hint: Unit 2.)

**If you want to, in real life** (optional, never graded): freeze your credit, name a savings goal, try the federal student aid estimator, or check whether you're owed a tax refund.

**Exit ticket:** a friend says, *"Plans are pointless, because life never goes the way you expect."* What would you say?
""")
nb.md(r"""
## Go deeper (optional)
### Change the code (Tier 2)
What's the most your persona could spend on housing and still have a positive net worth at 28 in weak markets? This tries many rents. Change `GOAL` to ask for more.
""")
nb.code(r"""
GOAL = 0          # net worth at 28, in weak markets

mine = {name: c.value for name, c in controls.items() if name != "redraw"}
works = [rent for rent in range(0, 3_001, 50) if net_worth({**mine, "housing": rent}, luck=0.1) >= GOAL]
print(f"Highest housing cost that reaches ${GOAL:,}: ${max(works):,} a month" if works else f"No housing cost reaches ${GOAL:,}. What else could change?")
""")
nb.md("*If you move a slider, run that cell again. It doesn't update by itself.*")
nb.code(r"""
# Notes and sources: written from the data files, so they update when the data does
lines = [
    "---",
    "**Notes and sources**",
    f"* **Personas:** made up, and so are their pay and costs. Real military pay, apprentice wages and rents vary. Taxes use {P.year} rules for a single person, and a student is treated as a dependent.",
    f"* **Markets:** Robert Shiller's U.S. stock and bond data, 1871 to {STOCKS.index[-1]:%Y}, after inflation and a 0.1% yearly fee. Stretches of history overlap, and the U.S. did unusually well. Taxes on investments are left out.",
    f"* **Card rate:** {CARD_RATE:.1%}, Federal Reserve G.19 via FRED. **Student loans:** [{LOANS['source']}]({LOANS['url']}), {LOANS['undergrad_rate']:.2%}, on the [standard plan]({REPAY['standard_url']}). Interest builds from the day you borrow, so subsidized loans would cost less.",
    f"* **Net worth by age:** [{NW['source']}]({NW['url']}). It counts families, not single people.",
    "* **Simplified:** inflation is 2.5%, and savings earn just enough to match it. The 60% starting point for saving what's left is our guess, not data. With little savings, a slow season can show up as card debt. 401(k) money is counted before the tax you'd owe when you take it out.",
    "* Tuition and aid aren't modeled. Borrowed money is assumed to pay the school.",
    "* This is for learning, not financial advice.",
]
display(Markdown("\n".join(lines)))
""")
nb.write(sys.argv[1])
