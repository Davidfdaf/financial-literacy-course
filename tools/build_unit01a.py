"""Generates Topics/unit_01a_your_paycheck.ipynb."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nbtools import Notebook, SETUP_CODE, colab_badge

FILE = "unit_01a_your_paycheck.ipynb"
nb = Notebook()

nb.md(rf"""
# Unit 1A: Your paycheck

{colab_badge(FILE)}

**In this notebook you will:**
1. Turn an hourly wage into a real pay stub and see where every dollar goes
2. Learn how tax brackets *actually* work
3. Find out whether a raise can ever lower your take-home pay
4. See why a teen with a summer job should file a tax return

**How to use it:** click **Runtime → Run all**. Then move the sliders in the ✏️ **YOUR NUMBERS** panel. Every chart and number below updates when you let go of a slider.

*Money Steps: this unit is **Step 1, budget and cover essentials**. You can't budget until you know what actually lands in your account.*
""")

nb.md("## Setup\nRun this cell first. You don't need to change it.")
nb.code(SETUP_CODE)

nb.md(r"""
## Where this fits: the Money Steps
Every Money Step starts with money coming in. This unit covers two of them:
* **Step 1, budget and cover essentials:** your take-home pay, not your hourly wage, is what you actually have to spend. That's the number you budget with in Unit 2.
* **Step 3, get the full employer match:** many jobs put extra money into your 401k when you contribute some of your own pay. You'll see a 401k line on the pay stub below; try the 401k slider to see what it does to your paycheck.
""")
nb.code(r"""
edu_course.show_money_steps(highlight=[1, 3])
""")

nb.md(r"""
## The question

> You're offered a job paying **\$20 an hour**, full time. That's \$20 × 40 hours × 52 weeks = **\$41,600 a year**.
>
> You're paid every two weeks, so you might expect \$41,600 ÷ 26 = **\$1,600 per paycheck**.

**How much actually lands in your bank account each payday?**

Some key words:
* **Gross pay**: what you earn before anything is taken out.
* **Net pay** or **take-home pay**: what's left after taxes and deductions.
* **Withholding**: tax your employer takes out of each paycheck and sends to the government for you.
""")

nb.md(r"""
## Predict first
Double-click this cell, type your guesses, then press Shift + Enter.

1. Out of a \$1,600 paycheck, how much do you take home? **My guess: \$\_\_\_\_**
2. Can getting a raise ever make your take-home pay go *down*? **My guess: yes / no**
""")

nb.md(r"""
## ✏️ YOUR NUMBERS
Move the sliders. Everything below updates.
* **401k**: money you save for retirement straight from your paycheck, before income tax.
* **Health premium**: what you pay for health insurance through your job, per paycheck.
""")

nb.code(r"""
wage = widgets.FloatSlider(value=20, min=10, max=60, step=0.25, description="Hourly wage ($)", readout_format=".2f", **SLIDER)
hours = widgets.IntSlider(value=40, min=5, max=60, description="Hours per week", **SLIDER)
pay_frequency = widgets.Dropdown(options=list(edu_tax.PAY_PERIODS), value="Every 2 weeks", description="How often you're paid", **SLIDER)
state = widgets.Dropdown(options=[("Maine", "ME"), ("New Hampshire (no income tax)", "NH")], value="ME", description="State", **SLIDER)
k401_pct = widgets.IntSlider(value=0, min=0, max=20, description="401k (% of pay)", **SLIDER)
health = widgets.IntSlider(value=0, min=0, max=300, step=5, description="Health premium per paycheck ($)", **SLIDER)

controls = dict(wage=wage, hours=hours, pay_frequency=pay_frequency, state=state, k401_pct=k401_pct, health=health)
display(widgets.VBox(list(controls.values())))
""")

nb.md(r"""
## Part 1: Your pay stub
""")

nb.code(r"""
def part1_pay_stub(wage, hours, pay_frequency, state, k401_pct, health):
    periods = edu_tax.PAY_PERIODS[pay_frequency]
    annual = wage * hours * 52
    stub = edu_tax.paycheck(annual, periods, k401_pct / 100, health, state, P)

    display(Markdown(f"**Yearly gross pay:** {money(annual)}  ·  **{periods} paychecks a year**"))
    signed = lambda x, d: ("-" if x < -0.005 else "") + f"${abs(x):,.{d}f}"
    table = pd.DataFrame({"This paycheck": stub.map(lambda x: signed(x, 2)),
                          "Per year": (stub * periods).map(lambda x: signed(x, 0))})
    display(table)

    # Waterfall: start at gross pay and step down one deduction at a time
    steps = stub.drop(["Gross pay", "Take-home pay"])
    steps = steps[steps != 0]
    labels = ["Gross pay", *steps.index, "Take-home pay"]
    fig, ax = plt.subplots(figsize=(10, 5.5))
    level = stub["Gross pay"]
    ax.bar(0, level, color="#1f4e79")
    ax.text(0, level, money(level), ha="center", va="bottom", fontweight="bold")
    for i, (name, amount) in enumerate(steps.items(), start=1):
        color = "#4c72b0" if "pre-tax" in name else "#d62728"
        ax.bar(i, -amount, bottom=level + amount, color=color)
        ax.text(i, level, f"-{money(-amount)}", ha="center", va="bottom", fontsize=10)
        level += amount
    ax.bar(len(labels) - 1, level, color="#2ca02c")
    ax.text(len(labels) - 1, level, money(level), ha="center", va="bottom", fontweight="bold")
    ax.set_xticks(range(len(labels)), [l.replace(" (pre-tax)", "\n(pre-tax)").replace(" income tax", "\nincome tax") for l in labels], fontsize=9)
    ax.yaxis.set_major_formatter(dollars)
    kept = stub["Take-home pay"] / stub["Gross pay"]
    ax.set_title(f"You keep {money(stub['Take-home pay'])} of every {money(stub['Gross pay'])} paycheck ({kept:.0%})",
                 loc="left", fontweight="bold")
    ax.grid(axis="x", visible=False)
    fig.text(0.01, -0.03, "Blue = saved or spent on benefits before tax. Red = taxes. "
             f"Tax figures: IRS and SSA {P.year}; {P.states[state].name} {P.year} (see notes at the end).", fontsize=8, color="gray")
    plt.show()

display(widgets.interactive_output(part1_pay_stub, controls))
""")

nb.md(r"""
**Reading your pay stub**
* **Federal income tax** and **state income tax** depend on how much you earn (more on this in Part 2).
* **Social Security (6.2%)** and **Medicare (1.45%)** are together called **FICA**. They're a flat percentage of your pay and fund benefits for retirees and people with disabilities, which you'll get one day too.
* **401k** money isn't lost: it's moved into your own retirement account. It lowers your income tax, but you still pay Social Security and Medicare on it.
* Set the 401k slider to 5%. Your paycheck shrinks by *less* than the 401k contribution. Why? (Hint: look at federal income tax.)
""")

nb.md(r"""
## Part 2: How tax brackets really work

The federal income tax has **brackets**. A common myth: *"If I move into the 22% bracket, ALL my income gets taxed at 22%."* **Wrong.**

Brackets work like **buckets**. Your income fills the 10% bucket first, then spills into the 12% bucket, then the 22% bucket, and so on. Each bucket's rate applies **only to the dollars in that bucket**.
""")

nb.code(r"""
display(Markdown(f"You also don't pay income tax on all of your income. The **standard deduction** "
                 f"({money(P.standard_deduction)} in {P.year}) is tax-free, so only income above it goes into the buckets."))
""")

nb.code(r"""
def part2_brackets(wage, hours, pay_frequency, state, k401_pct, health):
    annual = wage * hours * 52
    periods = edu_tax.PAY_PERIODS[pay_frequency]
    r = edu_tax.tax_return(w2_wages=annual, pretax_401k=annual * k401_pct / 100,
                           pretax_health=health * periods, state=state, p=P)
    taxable = r["federal_taxable_income"]
    buckets = edu_tax.bracket_breakdown(taxable, P.brackets)
    top = int(buckets.index[buckets["income_in_bracket"] > 0].max()) if taxable > 0 else 0
    shown = buckets.loc[: min(top + 1, len(buckets) - 1)]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.2), gridspec_kw={"width_ratios": [1, 1.15]})
    for i, row in shown.iterrows():
        width = row["end"] - row["start"] if row["end"] != float("inf") else row["income_in_bracket"] * 1.2 + 1
        ax1.barh(i, width, color="none", edgecolor="#999999", linewidth=1.2)
        ax1.barh(i, row["income_in_bracket"], color="#d62728", alpha=0.25 + 0.6 * row["rate"] / 0.37)
        note = f"{money(row['income_in_bracket'])} × {row['rate']:.0%} = {money(row['tax'])}" if row["income_in_bracket"] > 0 else "empty"
        ax1.text(max(width, row["income_in_bracket"]) * 1.02, i, note, va="center", fontsize=10)
    ax1.set_yticks(shown.index, [f"{r:.0%} bucket" for r in shown["rate"]])
    ax1.invert_yaxis()
    ax1.xaxis.set_major_formatter(kdollars)
    widest = max(shown["end"].replace(float("inf"), 0).max(), taxable, 1)
    ax1.set_xlim(0, widest * 1.8)
    ax1.set_title(f"Your {money(taxable)} of taxable income, bucket by bucket\nFederal income tax = {money(r['federal_income_tax'])}",
                  loc="left", fontweight="bold", fontsize=11)
    ax1.grid(axis="y", visible=False)

    incomes = list(range(0, 200_001, 500))
    marginal, average = [], []
    for g in incomes:
        t = edu_tax.bracket_tax(max(0, g - P.standard_deduction), P.brackets)
        t2 = edu_tax.bracket_tax(max(0, g + 100 - P.standard_deduction), P.brackets)
        marginal.append((t2 - t) / 100)
        average.append(t / g if g else 0)
    ax2.step(incomes, marginal, where="post", color="#d62728", linewidth=2, label="Bracket rate on your NEXT dollar")
    ax2.plot(incomes, average, color="#1f4e79", linewidth=2.5, label="Average rate on ALL your income")
    ax2.axvline(annual, color="gray", linestyle="--", linewidth=1)
    you_avg = r["federal_income_tax"] / annual if annual else 0
    you_next = (edu_tax.bracket_tax(taxable + 100, P.brackets) - edu_tax.bracket_tax(taxable, P.brackets)) / 100
    ax2.annotate(f"You: next dollar taxed {you_next:.0%},\naverage {you_avg:.1%}",
                 (annual, you_avg), xytext=(30, 70), textcoords="offset points", fontsize=10, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color="gray"))
    ax2.yaxis.set_major_formatter(percent)
    ax2.xaxis.set_major_formatter(kdollars)
    ax2.set_ylim(0, 0.4)
    ax2.set_xlabel("Gross pay per year (no 401k or health premium)")
    ax2.set_title("Your average rate is always below your bracket rate", loc="left", fontweight="bold", fontsize=11)
    ax2.legend(loc="upper left", fontsize=9)
    fig.text(0.01, -0.03, f"Federal income tax only, single filer, {P.year} brackets (IRS {P.references['irs_rev_proc']}).", fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()

display(widgets.interactive_output(part2_brackets, controls))
""")

nb.md(r"""
**Takeaway:** your *bracket* (the rate on your next dollar) is always higher than your *average* rate. When someone says "I'm in the 22% bracket," they pay much less than 22% of their income in federal income tax.
""")

nb.md(r"""
## Part 3: Can a raise ever hurt you?
Use the **raise** slider. The chart shows take-home pay (after *all* taxes) for every possible salary.
""")

nb.code(r"""
raise_amount = widgets.IntSlider(value=2_000, min=0, max=20_000, step=500, description="Raise ($ per year)", **SLIDER)
display(raise_amount)

def part3_raise(wage, hours, pay_frequency, state, k401_pct, health, raise_amount):
    annual = wage * hours * 52
    before = edu_tax.tax_return(w2_wages=annual, state=state, p=P)
    after = edu_tax.tax_return(w2_wages=annual + raise_amount, state=state, p=P)
    extra_take_home = after["take_home"] - before["take_home"]
    kept = extra_take_home / raise_amount if raise_amount else 0

    grosses = list(range(0, 150_001, 250))
    take_home = [edu_tax.tax_return(w2_wages=g, state=state, p=P)["take_home"] for g in grosses]
    fig, ax = plt.subplots()
    ax.plot(grosses, grosses, color="#bbbbbb", linestyle="--", label="If there were no taxes")
    ax.plot(grosses, take_home, color="#2ca02c", linewidth=2.5, label="Take-home pay after all taxes")
    ax.scatter([annual, annual + raise_amount], [before["take_home"], after["take_home"]], color=["#1f4e79", "#d62728"], zorder=3, s=60)
    ax.annotate("now", (annual, before["take_home"]), xytext=(-35, 10), textcoords="offset points", color="#1f4e79", fontweight="bold")
    ax.annotate("after raise", (annual + raise_amount, after["take_home"]), xytext=(8, -18), textcoords="offset points", color="#d62728", fontweight="bold")
    ax.xaxis.set_major_formatter(dollars)
    ax.yaxis.set_major_formatter(dollars)
    ax.set_xlabel("Gross pay per year")
    ax.set_ylabel("Take-home pay per year")
    ax.set_title(f"A {money(raise_amount)} raise adds {money(extra_take_home)} to your take-home pay. "
                 f"You keep {kept * 100:.0f}¢ of every raise dollar.", loc="left", fontweight="bold", fontsize=11)
    ax.legend(loc="upper left")
    fig.text(0.01, -0.02, f"{P.states[state].name}, single filer, {P.year} federal, state, Social Security and Medicare taxes.", fontsize=8, color="gray")
    plt.show()

display(widgets.interactive_output(part3_raise, {**controls, "raise_amount": raise_amount}))
""")

nb.md(r"""
**Takeaway:** the green line **never goes down**. A raise always means more take-home pay, because only the *new* dollars are taxed at the higher rate. Turning down a raise to "stay in a lower bracket" always costs you money.
""")

nb.md(r"""
## Part 4: Your summer job
Say you're 16 and work a summer job. Your employer withholds taxes **as if you earned that paycheck all year**. But you only work part of the year, and you're claimed as a dependent on a parent's return, so you probably owe little or no income tax.

**The withheld income tax is yours to get back, but only if you file a tax return.**
""")

nb.code(r"""
summer_wage = widgets.FloatSlider(value=17, min=10, max=30, step=0.25, description="Summer hourly wage ($)", readout_format=".2f", **SLIDER)
summer_hours = widgets.IntSlider(value=40, min=10, max=50, description="Hours per week", **SLIDER)
summer_weeks = widgets.IntSlider(value=10, min=4, max=14, description="Weeks worked", **SLIDER)
summer_controls = dict(summer_wage=summer_wage, summer_hours=summer_hours, summer_weeks=summer_weeks, state=state)
display(widgets.VBox([summer_wage, summer_hours, summer_weeks]))

def part4_summer(summer_wage, summer_hours, summer_weeks, state):
    paychecks = summer_weeks / 2                        # paid every 2 weeks
    per_check = summer_wage * summer_hours * 2
    total = per_check * paychecks
    wh = edu_tax.withholding_per_paycheck(per_check, 26, state, P)
    owed = edu_tax.tax_return(w2_wages=total, dependent=True, state=state, p=P)
    withheld_fed, withheld_state = wh["federal_income_tax"] * paychecks, wh["state_income_tax"] * paychecks
    refund = (withheld_fed - owed["federal_income_tax"]) + (withheld_state - owed["state_income_tax"])

    fig, ax = plt.subplots(figsize=(9, 4.5))
    names = ["Federal income tax", f"{P.states[state].name} income tax"]
    x = range(len(names))
    ax.bar([i - 0.2 for i in x], [withheld_fed, withheld_state], width=0.4, color="#d62728", label="Withheld from your paychecks")
    ax.bar([i + 0.2 for i in x], [owed["federal_income_tax"], owed["state_income_tax"]], width=0.4, color="#1f4e79", label="What you actually owe")
    for bars in ax.containers:
        ax.bar_label(bars, labels=[money(b.get_height()) for b in bars], padding=3, fontsize=10)
    ax.set_xticks(list(x), names)
    ax.yaxis.set_major_formatter(dollars)
    ax.margins(y=0.15)
    ax.legend()
    ax.set_title(f"Summer pay {money(total)}: file a return and get about {money(max(refund, 0))} back",
                 loc="left", fontweight="bold")
    ax.grid(axis="x", visible=False)
    plt.show()
    display(Markdown(
        f"Social Security and Medicare ({money(owed['social_security'] + owed['medicare'])}) are **not** refunded. "
        "They count toward your future benefits."))

display(widgets.interactive_output(part4_summer, summer_controls))
""")

nb.md(r"""
## What did we find?
""")

nb.code(r"""
def summary(wage, hours, pay_frequency, state, k401_pct, health):
    periods = edu_tax.PAY_PERIODS[pay_frequency]
    annual = wage * hours * 52
    stub = edu_tax.paycheck(annual, periods, k401_pct / 100, health, state, P)
    r = edu_tax.tax_return(w2_wages=annual, pretax_401k=annual * k401_pct / 100,
                           pretax_health=health * periods, state=state, p=P)
    nxt = edu_tax.marginal_rate(w2_wages=annual, pretax_401k=annual * k401_pct / 100,
                                pretax_health=health * periods, state=state, p=P)
    taxable = r["federal_taxable_income"]
    bracket = (edu_tax.bracket_tax(taxable + 100, P.brackets) - edu_tax.bracket_tax(taxable, P.brackets)) / 100
    display(Markdown(f'''
1. At {money(wage)}/hour for {hours} hours a week, your gross pay is {money(annual)} a year, or {money(stub["Gross pay"])} per paycheck.
2. You take home **{money(stub["Take-home pay"])} per paycheck** ({stub["Take-home pay"] / stub["Gross pay"]:.0%} of gross).
3. All taxes together take **{r["average_rate"]:.1%}** of your pay on average, but **{nxt:.0%}** of your *next* dollar.
4. Your federal bracket is **{bracket:.0%}**, but you pay only **{r["federal_income_tax"] / annual:.1%}** of your pay in federal income tax, because each bracket only taxes the dollars inside it.
'''))

display(widgets.interactive_output(summary, controls))
""")

nb.md(r"""
**Big ideas**
* **Gross pay is not what you get.** Budget from your take-home pay (Unit 2).
* **Brackets are buckets.** Only the dollars inside a bracket get that bracket's rate.
* **A raise always increases take-home pay.**
* **File a tax return**, even for a summer job. Over-withheld income tax only comes back if you file.

Look back at your predictions. How close were you?
""")

nb.md(r"""
## Try this
1. Switch the state to **New Hampshire**. How much more do you take home per paycheck? (Many Mainers near the border work in New Hampshire, but if you *live* in Maine you still owe Maine income tax on that pay.)
2. Set the 401k to **5%**. How much does your paycheck shrink, compared with how much you saved?
3. Find the wage where your **bracket** jumps from 12% to 22% in Part 2. Does your take-home pay in Part 3 jump down there?
4. In Part 4, what's the most you can earn in a summer and still owe \$0 in federal income tax?
""")

nb.md(r"""
## Go deeper (optional): Maine vs New Hampshire
""")

nb.code(r"""
rows = []
for salary in [25_000, 40_000, 60_000, 100_000]:
    me = edu_tax.tax_return(w2_wages=salary, state="ME", p=P)
    nh = edu_tax.tax_return(w2_wages=salary, state="NH", p=P)
    rows.append({"Salary": f"${salary:,}", "Maine income tax": f"${me['state_income_tax']:,.0f}",
                 "Take-home in Maine": f"${me['take_home']:,.0f}", "Take-home in New Hampshire": f"${nh['take_home']:,.0f}",
                 "Maine tax as % of pay": f"{me['state_income_tax'] / salary:.1%}"})
display(pd.DataFrame(rows))
""")

nb.md(r"""
**Something to discuss:** New Hampshire has no income tax, but it raises money in other ways (for example, higher property taxes). Maine uses income tax to pay for schools, roads and services. Which is better is a values question, not a math question.
""")

nb.code(r"""
# Notes and sources: written from the tax file, so they update when the figures do
ref, me, temp = P.references, P.states["ME"], P.temporary_deductions
maine_rates = " / ".join(f"{rate * 100:g}%" for start, rate in me.brackets if start < 1_000_000)
notes = f'''
---
**Notes and sources**
* **What this notebook assumes:** a single filer who takes the standard deduction and claims no tax credits. There are no local income taxes. Your real withholding can differ slightly: employers use IRS Publication 15-T tables, and this notebook uses the same idea without the table rounding. Maine's phase-out of its standard deduction and exemption at higher incomes (above about {money(me.phase_out_start or 0)}) is not modeled.
* **Federal ({P.year}):** brackets and the {money(P.standard_deduction)} standard deduction come from the [IRS {P.year} inflation adjustments]({ref["irs_inflation_release"]}) ({ref["irs_rev_proc"]}).
* **Social Security and Medicare:** Social Security is {P.ss_rate:.1%} on pay up to the [{money(P.ss_wage_base)} {P.year} wage base (SSA)]({ref["ssa_wage_base"]}). Medicare is {P.medicare_rate:.2%}, plus {P.addl_medicare_rate:.1%} above {money(P.addl_medicare_threshold)}.
* **Maine ({P.year}):** the {maine_rates} brackets, {money(me.standard_deduction)} standard deduction and {money(me.personal_exemption)} personal exemption come from the [Maine Revenue Services rate schedule]({me.schedule_url}).{" *Teacher: confirm these against the official PDF.*" if "verify" in me.status.lower() else ""}
* **Teacher notes, not modeled:**
  * A dependent's standard deduction is their earned income + {money(P.dependent_addon)}, up to the regular amount. Part 4 uses this.
'''
if temp and P.year <= temp["last_year"]:
    notes += (f"  * Through {temp['last_year']}: deductions for tips (up to {money(temp['tips_max'])}) and overtime pay "
              f"(the extra \"half\" of time-and-a-half, up to {money(temp['overtime_max_single'])} for single filers). "
              "Both apply without itemizing, and neither reduces Social Security or Medicare tax.\n")
notes += (f"* All figures live in `Datasets/tax_params_{P.year}.json`, and the math lives in `edu_tax.py`, "
          "which is checked by `tests/test_edu_tax.py`.")
display(Markdown(notes))
""")

nb.write(sys.argv[1])
