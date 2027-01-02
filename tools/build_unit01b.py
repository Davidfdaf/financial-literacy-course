"""Generates Topics/unit_01b_working_for_yourself.ipynb."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nbtools import Notebook, SETUP_CODE, colab_badge

FILE = "unit_01b_working_for_yourself.ipynb"
nb = Notebook()

nb.md(rf"""
# Unit 1B: Working for yourself

{colab_badge(FILE)}

**In this notebook you will:**
1. See how Americans actually get paid
2. Figure out how much of every payment a self-employed person should set aside for taxes
3. Learn why you're taxed on **profit**, not on everything customers pay you
4. Compare working for yourself with working for an employer, fairly

**How to use it:** click **Runtime → Run all**, pick a person in the ✏️ **YOUR NUMBERS** panel, then move the sliders.

*Money Steps: this is still **Step 1, budget and cover essentials**. When you work for yourself, "essentials" includes the tax money nobody takes out for you.*
""")

nb.md("## Setup\nRun this cell first. You don't need to change it.")
nb.code(SETUP_CODE)

nb.md(r"""
## Where this fits: the Money Steps
This unit is about **step 1, budget and cover essentials**, when you work for yourself. Your budget has to start from what's left *after* setting money aside for taxes, because nobody takes taxes out for you.

Notice one thing self-employed people don't get: **step 3, the employer match.** There's no employer, so there's no match. In Part 3 you'll see what that and other missing benefits are worth.
""")
nb.code(r"""
edu_course.show_money_steps(highlight=[1])
""")

nb.md(r"""
## How do Americans get paid?
""")

nb.code(r"""
# Yearly averages from the Current Population Survey (via FRED), newest complete year
jobs = edu_data.annual_average(edu_data.fred_many(["CE16OV", "LNS12027714", "LNU02048984"]))
jobs_note = edu_data.filled_months_note(jobs)
YEAR = int(jobs.dropna().index.max())
total, unincorporated, incorporated = jobs.loc[YEAR, ["CE16OV", "LNS12027714", "LNU02048984"]]

HOURLY_SHARE = FACTS["hourly_share"]["value"]   # share of wage and salary workers paid by the hour
employees = total - unincorporated - incorporated
groups = {
    "Hourly employees": employees * HOURLY_SHARE,
    "Salaried and other employees": employees * (1 - HOURLY_SHARE),
    "Self-employed, own a corporation": incorporated,
    "Self-employed, not incorporated": unincorporated,
}
colors = ["#1f4e79", "#6baed6", "#ff7f0e", "#d62728"]
counts = [round(v / total * 100) for v in groups.values()]
counts[0] += 100 - sum(counts)                      # make the squares add to exactly 100

fig, ax = plt.subplots(figsize=(10, 5))
square = 0
for (label, value), color, n in zip(groups.items(), colors, counts):
    for _ in range(n):
        ax.add_patch(plt.Rectangle((square % 10, 9 - square // 10), 0.9, 0.9, color=color))
        square += 1
for i, ((label, value), color, n) in enumerate(zip(groups.items(), colors, counts)):
    ax.text(11, 8.5 - i * 1.6, f"{n} {label}", color=color, fontsize=13, fontweight="bold", va="center")
    ax.text(11, 7.9 - i * 1.6, f"about {value / 1e3:,.1f} million people", color="gray", fontsize=10, va="center")
ax.set_xlim(0, 20); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(f"Out of every 100 working Americans ({YEAR})", loc="left", fontweight="bold")
fig.text(0.01, 0.02, "Sources: BLS Current Population Survey via FRED (CE16OV, LNS12027714, LNU02048984); hourly share from "
         f"{FACTS['hourly_share']['source']}. Main jobs only: side gigs aren't counted.", fontsize=8, color="gray")
plt.show()
""")

nb.code(r"""
contractors = FACTS["independent_contractor_share"]
display(Markdown(
    f"About **1 in {round(total / (unincorporated + incorporated))}** working Americans work for themselves, and many more earn "
    "money on the side (gig apps, reselling, babysitting) that this chart doesn't count. "
    f"**{contractors['value']:.1%}** of workers are independent contractors on their main job (BLS, {contractors['period']}).\n\n"
    "For many teens, your first money is already self-employment: babysitting, mowing lawns, pet sitting, or reselling, "
    "paid in cash or Venmo."))
""")

nb.md(r"""
## The question

> Maya is 16 and earns \$3,000 babysitting this year, paid in cash and Venmo. Jordan is a tattoo artist who rents a booth at a shop and brings in \$65,000 from clients.
>
> **Nobody takes taxes out of their pay.** No employer, no withholding, no W-2.

**How much of every payment should each of them set aside for taxes?**

Key words:
* **Self-employed / independent contractor**: you work for yourself and get paid by customers or clients, not as an employee.
* **Gross receipts** (or **revenue**): everything customers pay you.
* **Business expenses**: what you spend to do the work (booth rent, supplies, mileage).
* **Profit**: receipts minus expenses. **This is what gets taxed.**
""")

nb.md(r"""
## Predict first
Double-click, type your guesses, then Shift + Enter.

1. What percent of each payment should Jordan set aside for taxes? **My guess: \_\_\_\_%**
2. Maya owes \$0 in income tax. Does she owe *any* tax on her babysitting money? **My guess: yes / no**
""")

nb.md(r"""
## ✏️ YOUR NUMBERS
Pick a person to load their numbers, then change anything you like. These are **made-up examples**, not averages.
* **Day-job wages** are for someone who also has a regular job (that's very common).
* **Claimed as a dependent** means a parent claims you on their tax return (most high schoolers).
""")

nb.code(r"""
PEOPLE = {
    "Maya, 16, babysitting and lawn care":        dict(receipts=3_000,  expenses=100,    w2=0,      dependent=True,  benefits=0),
    "Sam, gig delivery driver":                    dict(receipts=30_000, expenses=9_000,  w2=0,      dependent=False, benefits=0),
    "Jordan, tattoo artist renting a booth":       dict(receipts=65_000, expenses=18_000, w2=0,      dependent=False, benefits=6_000),
    "Riley, reseller/content creator + day job":   dict(receipts=8_000,  expenses=3_000,  w2=30_000, dependent=False, benefits=0),
}
person = widgets.Dropdown(options=list(PEOPLE), description="Person", **SLIDER)
receipts = widgets.IntSlider(value=3_000, min=0, max=150_000, step=500, description="What customers pay you ($/year)", **SLIDER)
expenses = widgets.IntSlider(value=100, min=0, max=60_000, step=100, description="Business expenses ($/year)", **SLIDER)
w2 = widgets.IntSlider(value=0, min=0, max=80_000, step=500, description="Day-job wages ($/year)", **SLIDER)
dependent = widgets.Checkbox(value=True, description="Claimed as a dependent", indent=False)
state = widgets.Dropdown(options=[("Maine", "ME"), ("New Hampshire (no income tax)", "NH")], value="ME", description="State", **SLIDER)

def load_person(change):
    preset = PEOPLE[change["new"]]
    receipts.value, expenses.value, w2.value, dependent.value = (
        preset["receipts"], preset["expenses"], preset["w2"], preset["dependent"])
    if "benefits_value" in globals():          # the Part 3 slider, once that cell has run
        benefits_value.value = preset["benefits"]
person.observe(load_person, names="value")

controls = dict(receipts=receipts, expenses=expenses, w2=w2, dependent=dependent, state=state)
display(widgets.VBox([person, receipts, expenses, w2, dependent, state]))

def business_taxes(receipts, expenses, w2, dependent, state):
    # Extra tax caused by the business = taxes with it minus taxes without it
    kw = dict(w2_wages=w2, dependent=dependent, state=state, p=P)
    without = edu_tax.tax_return(**kw)
    with_biz = edu_tax.tax_return(se_profit=receipts - expenses, **kw)
    return {name: with_biz[key] - without[key] for name, key in [
        ("Self-employment tax", "self_employment_tax"), ("Federal income tax", "federal_income_tax"),
        (f"{P.states[state].name} income tax", "state_income_tax")]}
""")

nb.md(r"""
## Part 1: Where each dollar goes
""")

nb.code(r"""
def part1_where_it_goes(receipts, expenses, w2, dependent, state):
    taxes = business_taxes(receipts, expenses, w2, dependent, state)
    rate = edu_tax.set_aside_rate(receipts, expenses, w2, state, dependent, P)
    kept = receipts - expenses - sum(taxes.values())

    display(Markdown(f"### Set aside **{rate['average']:.0%}** of every payment for taxes\n"
                     f"Of every \\$100 a customer pays you, put **{money(rate['average'] * 100)}** in a separate savings account."))

    labels = ["Customers pay you", "Business expenses", *taxes, "You keep"]
    fig, ax = plt.subplots(figsize=(10, 5.2))
    level = receipts
    ax.bar(0, level, color="#1f4e79"); ax.text(0, level, money(level), ha="center", va="bottom", fontweight="bold")
    for i, (name, amount) in enumerate([("Business expenses", expenses), *taxes.items()], start=1):
        ax.bar(i, amount, bottom=level - amount, color="#7f7f7f" if i == 1 else "#d62728")
        ax.text(i, level, f"-{money(amount)}" if amount >= 0.5 else "$0".replace("$", r"\$"), ha="center", va="bottom", fontsize=10)
        level -= amount
    ax.bar(len(labels) - 1, level, color="#2ca02c")
    ax.text(len(labels) - 1, level, money(level), ha="center", va="bottom", fontweight="bold")
    ax.set_xticks(range(len(labels)), [l.replace(" income tax", "\nincome tax").replace("-employment", "-\nemployment").replace(" pay you", "\npay you").replace("Business ", "Business\n") for l in labels], fontsize=9)
    ax.yaxis.set_major_formatter(dollars)
    ax.set_title(f"Profit {money(receipts - expenses)} · taxes {money(sum(taxes.values()))} · you keep {money(kept)}",
                 loc="left", fontweight="bold")
    ax.grid(axis="x", visible=False)
    fig.text(0.01, -0.03, f"Gray = business expenses. Red = taxes caused by this income. {P.year} IRS, SSA and {P.states[state].name} figures.", fontsize=8, color="gray")
    plt.show()

display(widgets.interactive_output(part1_where_it_goes, controls))
""")

nb.code(r"""
employee_share = P.ss_rate + P.medicare_rate
se_rate = P.se_ss_rate + P.se_medicare_rate
display(Markdown(
    f"**What is self-employment tax?** It's Social Security and Medicare. An employee pays {employee_share:.2%} and their employer "
    f"pays the other {employee_share:.2%}. **When you work for yourself, you're both**, so you pay **{se_rate:.1%}** "
    f"(on {P.se_factor:.2%} of your profit). It's due once your profit reaches about {money(P.se_minimum / P.se_factor)} "
    f"({money(P.se_minimum)} after that {P.se_factor:.2%} adjustment), **even if you owe no income tax**. "
    "That's Maya's answer: she owes self-employment tax even though her income tax is \\$0."))
""")

nb.md(r"""
The good news: self-employment tax earns you Social Security credits for retirement and disability, the same way an employee's paycheck does. **Not reporting cash income means lower benefits later.**
""")

nb.md(r"""
## Part 2: Is "set aside 25–30%" right?
You'll often hear *"set aside 25–30% for taxes."* The chart shows what the right share actually is at every income level, keeping your expenses as the same share of what customers pay.
""")

nb.code(r"""
def part2_rule_of_thumb(receipts, expenses, w2, dependent, state):
    expense_share = expenses / receipts if receipts else 0
    grid = list(range(500, 150_001, 500))
    average, marginal = [], []
    for g in grid:
        r = edu_tax.set_aside_rate(g, g * expense_share, w2, state, dependent, P)
        average.append(r["average"]); marginal.append(r["marginal"])
    you = edu_tax.set_aside_rate(receipts, expenses, w2, state, dependent, P)

    fig, ax = plt.subplots()
    ax.axhspan(0.25, 0.30, color="#ffbf00", alpha=0.25, label="The 25–30% rule of thumb")
    ax.plot(grid, average, color="#1f4e79", linewidth=2.5, label="Share of EVERY payment to set aside")
    ax.plot(grid, marginal, color="#d62728", linewidth=1.5, linestyle="--", label="Share of your NEXT \\$100")
    ax.scatter([receipts], [you["average"]], color="#1f4e79", s=70, zorder=3)
    ax.annotate(f"You: {you['average']:.0%}", (receipts, you["average"]), xytext=(8, -18), textcoords="offset points", fontweight="bold")
    ax.xaxis.set_major_formatter(kdollars); ax.yaxis.set_major_formatter(percent)
    ax.set_ylim(0, 0.5)
    ax.set_xlabel(f"What customers pay you per year (expenses = {expense_share:.0%} of that)")
    ax.set_title("Low earners need to set aside less than 25%; higher earners need more", loc="left", fontweight="bold")
    ax.legend(loc="upper left", fontsize=9)
    plt.show()

display(widgets.interactive_output(part2_rule_of_thumb, controls))
""")

nb.md(r"""
**Takeaway:** at low profits, the set-aside is mostly the 15.3% self-employment tax, because the standard deduction wipes out your income tax. As profit grows, income tax kicks in and the share rises. Use **your** number. If you can't calculate it, 25–30% is a safe cushion for most people: any extra just comes back to you.
""")

nb.md(r"""
## Part 3: Working for yourself vs working for an employer
Comparing "same pay" isn't quite fair. An employer pays **its half of Social Security and Medicare** on top of your wage, and often **benefits** like health insurance and a 401k match. A self-employed person pays all of that themselves.

The chart makes two comparisons:
1. **Same pay:** the employee's wage equals the self-employed person's profit.
2. **Same cost to the business:** the self-employed person is paid what an employer would have spent on the employee (wage + employer taxes + benefits). They then buy their own benefits out of that.
""")

nb.code(r"""
benefits_value = widgets.IntSlider(value=PEOPLE[person.value]["benefits"], min=0, max=20_000, step=500,
                                   description="Employer benefits ($/year)", **SLIDER)
display(benefits_value)
display(Markdown("*Benefits are an assumption you choose: employer-paid health insurance plus any 401k match. "
                 "Many part-time and lower-wage jobs offer little or none. Jordan's example uses \\$6,000; try other values.*"))

def part3_compare(receipts, expenses, w2, dependent, state, benefits_value):
    profit = max(receipts - expenses, 0)
    kw = dict(dependent=dependent, state=state, p=P)
    employee = edu_tax.tax_return(w2_wages=profit, **kw)["take_home"]
    same_pay = edu_tax.tax_return(se_profit=profit, **kw)["take_home"]
    employer_cost = profit * (1 + P.ss_rate + P.medicare_rate) + benefits_value
    same_cost = edu_tax.tax_return(se_profit=employer_cost, **kw)["take_home"] - benefits_value

    names = [f"Employee\nwage {money(profit)}", f"Self-employed\nprofit {money(profit)}",
             f"Self-employed, paid\n{money(employer_cost)}\n(employer's full cost)"]
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(names, [employee, same_pay, same_cost], color=["#1f4e79", "#d62728", "#ff7f0e"])
    ax.bar(names[0], benefits_value, bottom=employee, color="#1f4e79", alpha=0.35, hatch="//", label="Benefits the employer pays for")
    for i, v in enumerate([employee + benefits_value, same_pay, same_cost]):
        ax.text(i, v, money(v), ha="center", va="bottom", fontweight="bold")
    ax.yaxis.set_major_formatter(dollars)
    ax.set_ylabel("Take-home pay + benefits per year")
    ax.set_title(f"Same pay: self-employed keeps {money(employee + benefits_value - same_pay)} less per year",
                 loc="left", fontweight="bold")
    if benefits_value > 0:
        ax.legend(loc="upper left", bbox_to_anchor=(1.0, 1.0), frameon=False)
    ax.margins(y=0.12)
    ax.grid(axis="x", visible=False)
    plt.show()

display(widgets.interactive_output(part3_compare, {**controls, "benefits_value": benefits_value}))
""")

nb.md(r"""
**Takeaway:** at the same pay, working for yourself means **more tax and no benefits**. That's why self-employed people need to **charge more** than an employee's hourly wage (see Go deeper). What you get in return: you set your own hours, prices and clients, and you keep the upside if business grows. You also lose some protections a job gives you, like workers' compensation. Unit 8 covers those.
""")

nb.md(r"""
## Part 4: You're taxed on profit, not revenue
""")

nb.code(r"""
def part4_receipts(receipts, expenses, w2, dependent, state):
    kw = dict(w2_wages=w2, dependent=dependent, state=state, p=P)
    no_receipts = edu_tax.tax_return(se_profit=receipts, **kw)["total_tax"]
    with_receipts = edu_tax.tax_return(se_profit=receipts - expenses, **kw)["total_tax"]
    per_100 = edu_tax.marginal_rate(income="se_profit", se_profit=receipts - expenses, **kw) * 100

    fig, ax = plt.subplots(figsize=(9, 4.2))
    bars = ax.barh(["Forgot to track expenses", "Kept receipts and deducted expenses"],
                   [no_receipts, with_receipts], color=["#d62728", "#2ca02c"])
    ax.bar_label(bars, labels=[money(no_receipts), money(with_receipts)], padding=4, fontweight="bold")
    ax.xaxis.set_major_formatter(dollars)
    ax.margins(x=0.2)
    ax.set_title(f"Keeping receipts saves {money(no_receipts - with_receipts)} in taxes this year", loc="left", fontweight="bold")
    ax.grid(axis="y", visible=False)
    plt.show()
    display(Markdown(f"Each extra \\$100 of real business expenses lowers your taxes by about **{money(per_100)}**. "
                     f"But it still costs you \\$100, so only spend money the business actually needs."))

display(widgets.interactive_output(part4_receipts, controls))
""")

nb.md(r"""
**What counts as a business expense?** Things you need to do the work: a tattoo artist's booth rent, ink, needles and licenses; a driver's mileage; a reseller's shipping and fees. **Keep receipts** (a phone photo works) and use a **separate bank account** for the business so you can prove it.
""")

nb.code(r"""
display(Markdown(
    f"**Income is taxable whether or not you get a form.** A business that pays you {money(P.form_1099_nec_threshold)} or more "
    f"in {P.year} sends you a **1099-NEC**, and payment apps send a **1099-K** above {money(P.form_1099_k_threshold)} and "
    f"{P.form_1099_k_transactions} payments. But cash and small payments are taxable too."))
""")

nb.md(r"""
## Good to know
* **Booth renter or employee?** A tattoo artist who rents a booth, sets their own prices and hours, and brings their own clients is self-employed. If the shop sets your schedule and prices and takes a commission, you might legally be an **employee**, and the shop should be paying half your Social Security and Medicare. If you're not sure, the IRS can decide (Form SS-8).
* **Licenses:** many trades need a state license (Maine licenses tattoo artists and body piercers), and some towns require a business license. Selling products like prints or merch may mean collecting **sales tax**. Check your state.
* **You don't need an LLC to start.** By default, a one-person LLC is taxed exactly like you are without one. An LLC can help protect your personal belongings from the **business's** debts. It generally **doesn't** protect you from harm **you** cause, like injuring a client ([explanation](https://www.boardmanclark.com/publications/business-minute/llcs-may-not-protect-members-for-personal-acts)). That's what liability insurance is for (Unit 8).
""")

nb.md(r"""
## What did we find?
""")

nb.code(r"""
def summary(receipts, expenses, w2, dependent, state):
    taxes = business_taxes(receipts, expenses, w2, dependent, state)
    rate = edu_tax.set_aside_rate(receipts, expenses, w2, state, dependent, P)
    se = taxes["Self-employment tax"]
    display(Markdown(f'''
1. Customers pay {money(receipts)}; after {money(expenses)} of expenses, the profit is {money(receipts - expenses)}.
2. This income adds **{money(sum(taxes.values()))}** in taxes, including {money(se)} of self-employment tax.
3. Set aside **{rate["average"]:.0%} of every payment** ({money(rate["average"] * 100)} of every \\$100).
4. The *next* \\$100 you earn would add {money(rate["marginal"] * 100)} in taxes.
'''))

display(widgets.interactive_output(summary, controls))
""")

nb.md(r"""
**Big ideas**
* **Nobody withholds for you.** Move your set-aside into a separate savings account every time you get paid.
* **You're taxed on profit, not revenue.** Track expenses and keep receipts.
* **Self-employment tax is 15.3%**, both halves of Social Security and Medicare, and it applies even when you owe no income tax.
* **Compare fairly.** At the same pay, an employee comes out ahead because of employer taxes and benefits, so the self-employed need to charge more.

Look back at your predictions. How close were you?
""")

nb.md(r"""
## Try this
1. Pick **Maya** and uncheck *Claimed as a dependent*. Does her set-aside change? Why or why not?
2. Pick **Sam** and set expenses to \$0 (forgot to track mileage). How much more tax does Sam pay?
3. Pick **Riley**. Riley's side income is taxed at a *higher* rate than Maya's. Why? (Hint: the day job already used up the standard deduction.)
4. Pick **Jordan**. In Part 3, set benefits to \$0, then \$12,000. How does the gap change?
""")

nb.md(r"""
## Go deeper (optional)

### Quarterly estimated taxes
""")

nb.code(r"""
est = P.estimated
due = [pd.to_datetime(d) for d in est["due_dates"]]
due_text = ", ".join(f"{d:%B} {d.day}, {d.year}" for d in due[:-1]) + f" and {due[-1]:%B} {due[-1].day}, {due[-1].year}"
lines = [
    f"The IRS expects self-employed people to pay during the year, not all in April. For {P.year}, payments are due **{due_text}**. "
    "You owe **no penalty** if:",
    f"* you'll owe less than **{money(est['no_penalty_if_owed_under'])}** after any withholding, or",
    "* you owed **\\$0 last year** (true for most people in their first year of earning), or",
    f"* you pay at least **{est['safe_harbor_prior_year_share']:.0%} of last year's tax** "
    f"({est['safe_harbor_prior_year_share_high_agi']:.0%} if your income was over {money(est['high_agi_threshold'])}) "
    f"or {est['safe_harbor_current_year_share']:.0%} of this year's.",
    "",
    "Have a day job too? You can raise the withholding on your W-4 instead of making quarterly payments. "
    "Maine has a similar system for state tax.",
]
display(Markdown("\n".join(lines)))
""")

nb.code(r"""
first_year = widgets.Checkbox(value=True, description="I owed $0 in tax last year (e.g. first year earning)", indent=False)
display(first_year)

def quarterly(receipts, expenses, w2, dependent, state, first_year):
    kw = dict(w2_wages=w2, dependent=dependent, state=state, p=P)
    full = edu_tax.tax_return(se_profit=receipts - expenses, **kw)
    federal_due = full["federal_income_tax"] + full["self_employment_tax"]
    withheld = edu_tax.tax_return(**kw)["federal_income_tax"]          # day-job withholding (estimate)
    sched = edu_tax.estimated_tax_schedule(federal_due, withheld, prior_year_tax=0 if first_year else federal_due, p=P)
    if sched["payment"].sum() == 0:
        display(Markdown(f"**No federal estimated payments required.** You'll owe about {money(max(federal_due - withheld, 0))} "
                         "when you file, so keep setting money aside!"))
    else:
        display(Markdown(f"Federal tax for the year: {money(federal_due)}. Pay these to avoid a penalty:"))
        display(sched.assign(due_date=sched["due_date"].dt.strftime("%B %d, %Y"),
                             payment=sched["payment"].map(lambda x: f"${x:,.0f}")))

display(widgets.interactive_output(quarterly, {**controls, "first_year": first_year}))
""")

nb.md(r"""
### What do you need to charge per hour?
To match a salaried job, a self-employed person has to cover the taxes and benefits an employer would pay, **plus time they can't bill for**: consults, drawing designs, cleanup, marketing, no-shows. The share of work hours you actually get paid for is your **utilization**. Nobody publishes a statistic for this, so it's an assumption: move the slider.
""")

nb.code(r"""
target_salary = widgets.IntSlider(value=50_000, min=20_000, max=120_000, step=1_000, description="Salary to match ($/year)", **SLIDER)
weeks = widgets.IntSlider(value=48, min=30, max=52, description="Weeks worked per year", **SLIDER)
work_hours = widgets.IntSlider(value=40, min=10, max=60, description="Work hours per week", **SLIDER)
utilization = widgets.IntSlider(value=60, min=20, max=100, step=5, description="% of work hours you can bill", **SLIDER)
display(widgets.VBox([target_salary, weeks, work_hours, utilization]))

def hourly_rate(target_salary, weeks, work_hours, utilization, expenses, state, benefits_value):
    billable = weeks * work_hours * utilization / 100
    rate = edu_tax.breakeven_hourly_rate(target_salary, benefits_value, billable, expenses, state, P)
    employee_hourly = target_salary / 2080
    utils = list(range(20, 101, 5))
    rates = [edu_tax.breakeven_hourly_rate(target_salary, benefits_value, weeks * work_hours * u / 100, expenses, state, P) for u in utils]

    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.plot(utils, rates, color="#ff7f0e", linewidth=2.5)
    ax.axhline(employee_hourly, color="#1f4e79", linestyle="--", label=f"Employee's hourly pay: {money(employee_hourly)}")
    ax.scatter([utilization], [rate], color="#d62728", s=70, zorder=3)
    ax.annotate(f"Charge {money(rate)}/hour", (utilization, rate), xytext=(10, 10), textcoords="offset points", fontweight="bold")
    ax.yaxis.set_major_formatter(dollars)
    ax.set_xlabel("% of work hours you can bill")
    ax.set_ylabel("Hourly rate to charge")
    ax.set_title(f"To match a {money(target_salary)} job (+ {money(benefits_value)} benefits, {money(expenses)} expenses), "
                 f"charge about {money(rate)}/hour", loc="left", fontweight="bold", fontsize=11)
    ax.legend()
    plt.show()

display(widgets.interactive_output(hourly_rate, dict(target_salary=target_salary, weeks=weeks, work_hours=work_hours,
                                                     utilization=utilization, expenses=expenses, state=state,
                                                     benefits_value=benefits_value)))
""")

nb.md(r"""
### The QBI deduction
Owners of small businesses get to deduct **20% of their business profit** (after half of self-employment tax) from their taxable income: the **qualified business income (QBI) deduction**. It lowers income tax, *not* self-employment tax, and it was made permanent in 2025. The math in this notebook includes it. Limits apply at incomes far above what's shown here.
""")

nb.code(r"""
# Notes and sources: written from the tax and facts files, so they update when the figures do
ref, me = P.references, P.states["ME"]
hourly, contractors = FACTS["hourly_share"], FACTS["independent_contractor_share"]
maine_check = " *Teacher: confirm the Maine figures against the official PDF.*" if "verify" in me.status.lower() else ""
lines = [
    "---",
    "**Notes and sources**",
    "* **What this notebook assumes:**",
    "  * a single filer who takes the standard deduction and claims no credits",
    "  * the self-employed health insurance and retirement deductions and Maine's high-income phase-outs are not modeled",
    "  * benefits value and utilization are assumptions you choose, not data",
    f"* **Self-employment tax:** {P.se_ss_rate + P.se_medicare_rate:.1%} on {P.se_factor:.2%} of net profit. The Social Security part "
    f"({P.se_ss_rate:.1%}) applies up to the {money(P.ss_wage_base)} {P.year} wage base, shared with any W-2 wages. "
    f"Half is deductible for income tax. [IRS: self-employment tax]({ref['irs_se_tax']})",
    f"* **Forms and QBI:** 1099-NEC threshold {money(P.form_1099_nec_threshold)}; QBI deduction {P.qbi_rate:.0%} "
    f"(permanent since the 2025 One Big Beautiful Bill Act). [IRS: what gig workers should know]({ref['irs_gig_workers']})",
    f"* **Estimated taxes:** [IRS Form 1040-ES]({ref['irs_1040es']})",
    f"* **Federal brackets** come from the [IRS {P.year} inflation adjustments]({ref['irs_inflation_release']}). "
    f"**Maine** comes from the [Maine Revenue Services {P.year} rate schedule]({me.schedule_url}).{maine_check}",
    "* **How Americans get paid:**",
    "  * BLS Current Population Survey via FRED: total employment (CE16OV), unincorporated self-employed (LNS12027714), "
    f"incorporated self-employed (LNU02048984). These are {YEAR} yearly averages. {jobs_note}",
    f"  * [{hourly['source']}]({hourly['url']}): {hourly['value']:.1%} of wage and salary workers paid hourly.",
    f"  * [{contractors['source']}]({contractors['url']}): {contractors['value']:.1%} independent contractors.",
    f"* All tax figures live in `Datasets/tax_params_{P.year}.json`, and the math lives in `edu_tax.py`, "
    "which is checked by `tests/test_edu_tax.py`.",
]
display(Markdown("\n".join(lines)))
""")

nb.write(sys.argv[1])
