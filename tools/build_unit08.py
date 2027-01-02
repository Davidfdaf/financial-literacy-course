"""Generates Topics/unit_08_insurance_and_turning_18.ipynb."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nbtools import Notebook, SETUP_CODE, colab_badge

FILE = "unit_08_insurance_and_turning_18.ipynb"
nb = Notebook()

nb.md(rf"""
# Unit 8: Is insurance a waste if you never use it?

{colab_badge(FILE)}

**In this notebook you will:**
1. See who pays after a car crash, with and without good coverage
2. Find out why health insurance matters even if you're healthy
3. Choose between two health plans at a first job
4. Decide what's worth insuring, and what changes if you work for yourself
5. Make a checklist for turning 18

Run the **Setup** cell first, then move the sliders in ✏️ **YOUR NUMBERS**.
""")
nb.md("## Setup\nRun this cell first. You don't need to change it.")
nb.code(SETUP_CODE)
nb.md(r"""
## Where this fits: the Money Steps
Insurance is an **essential** in step 1. Your starter emergency fund in **step 2** should cover your biggest **deductible**, which you'll learn about here.
""")
nb.code(r"""
edu_course.show_money_steps(highlight=[1, 2])
""")
nb.md(r"""
## The question
You drive for three years and never crash. You paid thousands of dollars for car insurance and got nothing back. Did you waste your money?

Some key words:
* **Premium:** what you pay for insurance, whether or not you use it.
* **Deductible:** what you pay yourself before the insurance starts paying.
* **Coinsurance:** your share of the bill after the deductible, such as 20%.
* **Out-of-pocket maximum:** the most you can pay in a year for covered health care, not counting premiums.
* **Liability:** harm you cause to **other** people. Liability insurance pays them for you.
* **Claim:** asking the insurance company to pay.
""")
nb.md(r"""
## Predict first
Double-click this cell, type your guesses, then press Shift + Enter.

1. You cause a crash that badly hurts someone. Their bills are \$300,000, and you have Maine's minimum insurance. How much could you still owe? **My guess: \$\_\_\_\_**
2. Out of 100 people, how many account for about half of all health spending in a year? **My guess: \_\_\_\_**
3. Does a healthy 20-year-old with no kids need life insurance? **My guess: \_\_\_\_**
4. You turn 18 and get hurt. Can the hospital tell your parents everything? **My guess: \_\_\_\_**
""")

nb.md(r"""
## Part 1: Car insurance
Car insurance is really several kinds in one:

| Part | Who it protects |
|---|---|
| **Liability** | **Other people** you hurt, and their property |
| **Collision** | **Your** car in a crash |
| **Comprehensive** | Your car if it's stolen, or damaged by a storm, a fire or a deer |
| **Uninsured motorist** | You, if the other driver has no insurance |
| **Medical payments** | You and your passengers |

Liability comes in three numbers. **50/100/25** means up to \$50,000 for each person hurt, \$100,000 for everyone hurt in the crash, and \$25,000 for property.

### ✏️ YOUR NUMBERS
You cause a crash. One other person is hurt.
""")
nb.code(r"""
AM, AC, TEEN = FACTS["auto_minimums"], FACTS["auto_claims"], FACTS["teen_drivers"]
CRASHES = {"Parking lot scrape": (0, 2_000, 1_500), "An average crash with an injury": (round(AC["injury"], -3), round(AC["property"], -3), round(AC["collision"], -3)),
           "Serious crash": (300_000, 40_000, 20_000)}
crash = widgets.Dropdown(options=list(CRASHES), value="Serious crash", description="What happened", **SLIDER)
deductible = widgets.Dropdown(options=[(f"${d:,}", d) for d in (250, 500, 1_000, 2_000)], value=500, description="Collision deductible", **SLIDER)
display(widgets.VBox([crash, deductible]))

def coverages(deductible):
    me, nh = AM["ME"], AM["NH"]
    return {"No insurance": dict(), "New Hampshire's smallest\n(25/50/25)": dict(injury_limit=nh["injury_person"], property_limit=nh["property"]),
            "Maine's minimum\n(50/100/25)": dict(injury_limit=me["injury_person"], property_limit=me["property"]),
            "Maine's minimum\nplus collision": dict(injury_limit=me["injury_person"], property_limit=me["property"], collision=True, deductible=deductible),
            "Higher limits (250/500/100)\nplus collision": dict(injury_limit=250_000, property_limit=100_000, collision=True, deductible=deductible)}

def part1_crash(crash, deductible):
    bills = {name: edu_finance.crash_bill(*CRASHES[crash], **c) for name, c in coverages(deductible).items()}
    fig, ax = plt.subplots(figsize=(11, 4.4))
    you, them = [b["you"] for b in bills.values()], [b["insurer"] for b in bills.values()]
    ax.barh(list(bills), you, color=SERIES[1], height=0.62, label="You pay")
    ax.barh(list(bills), them, left=you, color="#c9d3dd", height=0.62, label="Insurance pays")
    total = max(b["total"] for b in bills.values())
    for i, v in enumerate(you):
        ax.text(total * 1.02, i, f"You: {money(v)}", va="center", fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlim(0, total * 1.25)
    ax.xaxis.set_major_formatter(dollars)
    ax.grid(axis="y", visible=False)
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.4, -0.1), ncol=2)
    ax.set_title(f"{crash}: {money(total)} in total costs", loc="left", fontweight="bold")
    plt.tight_layout()
    plt.show()
    injury, other, own = CRASHES[crash]
    display(Markdown(f"Injuries: {money(injury) if injury else 'none'}. Their car: {money(other)}. Your car: {money(own)}."))

display(widgets.interactive_output(part1_crash, dict(crash=crash, deductible=deductible)))
""")
nb.code(r"""
CP = FACTS["car_insurance_prices"]
ins_rise, all_rise = (CP[f"{k}_end"] / CP[f"{k}_start"] - 1 for k in ("insurance", "all_prices"))
display(Markdown(f'''
**What the chart teaches**
* **The minimum isn't much.** It keeps you legal. In a serious crash, you can be sued for the rest, and a court can take part of your future paychecks.
* **Maine requires insurance.** It also requires uninsured motorist and {money(AM["ME"]["medical"])} of medical payments coverage ([Maine]({AM["me_url"]})).
* **New Hampshire doesn't require a policy,** but you still have to pay for the harm you cause, and you can lose your license if you can't ([New Hampshire]({AM["nh_url"]})).
* **Higher liability limits often cost less than you'd expect,** because serious crashes are rare. Ask for the price.

**Why do teens pay so much?** Per mile driven, drivers 16 to 19 have about **{TEEN["fatal_crash_multiple"]} times** the fatal crash rate of drivers 20 and older ([IIHS]({TEEN["url"]})). One {TEEN["premium_year"]} estimate says adding a teen raises a family's bill by about **{money(TEEN["added_premium"])} a year**, but it varies a lot ([source]({TEEN["cost_url"]})). Prices for everyone have jumped too: from {CP["start"]} to {CP["end"]}, car insurance went up **{ins_rise:.0%}**, while prices overall went up {all_rise:.0%}.

**Ways to pay less:** join a parent's policy, ask about good-student and driver's-ed discounts, drive an older, safer car, compare at least three companies, and tell the insurer about everyone who drives the car. A **higher deductible** also lowers your premium, but only choose one your emergency fund can cover.
'''))
""")
nb.md(r"""
## Part 2: Health insurance when you feel fine
Picture 100 people, lined up by how much their health care costs in one year.
""")
nb.code(r"""
HS, JP, MK = FACTS["health_spending"], FACTS["job_health_plan"], FACTS["marketplace"]
groups = edu_finance.health_spending_groups(HS["top1_mean"], HS["top1_share"], HS["top5_share"], HS["bottom50_share"])
premium = widgets.IntSlider(value=round(JP["worker_premium"], -2), min=0, max=12_000, step=100, description="Premium you pay each year ($)", **SLIDER)
plan_ded = widgets.IntSlider(value=2_000, min=0, max=10_000, step=250, description="Deductible ($)", **SLIDER)
coins = widgets.IntSlider(value=20, min=0, max=50, step=5, description="Your share after that (%)", **SLIDER)
most = widgets.IntSlider(value=6_000, min=1_000, max=MK["out_of_pocket_max"], step=250, description="Out-of-pocket maximum ($)", **SLIDER)
health_controls = dict(premium=premium, plan_ded=plan_ded, coins=coins, most=most)
display(widgets.VBox(list(health_controls.values())))

def with_plan(bill, premium, plan_ded, coins, most):
    return edu_finance.health_plan_cost(bill, premium, plan_ded, coins / 100, most)

def part2_health(**k):
    bills = groups["average_bill"]
    insured = [with_plan(b, **k) for b in bills]
    fig, ax = plt.subplots(figsize=(11, 4.6))
    spots = range(len(bills))
    ax.bar([i - 0.2 for i in spots], bills, width=0.38, color=SERIES[1], label="No insurance")
    ax.bar([i + 0.2 for i in spots], insured, width=0.38, color=SERIES[0], label="With this plan (premium included)")
    for i, (a, b) in enumerate(zip(bills, insured)):
        ax.text(i - 0.2, a, money(round(a, -1)), ha="center", va="bottom", fontweight="bold", fontsize=10)
        ax.text(i + 0.2, b, money(round(b, -1)), ha="center", va="bottom", fontweight="bold", fontsize=10)
    ax.set_xticks(list(spots), [f"{g} {'people' if n > 1 else 'person'}" for g, n in zip(groups.index, groups["people"])])
    ax.yaxis.set_major_formatter(dollars)
    ax.set_ylim(0, bills.max() * 1.1)
    ax.grid(axis="x", visible=False)
    ax.legend(frameon=False, loc="upper left")
    ax.set_title("What one year could cost you, depending on where you land", loc="left", fontweight="bold")
    fig.text(0.01, -0.03, f"Average bill in each group, people of all ages, {HS['year']}. Younger adults usually spend less. Uninsured people may be charged different prices.", fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()
    worst = k["premium"] + k["most"]
    display(Markdown(f"With this plan, your worst year costs about **{money(worst)}** for covered care. Without it, the unluckiest person faces about **{money(HS['top1_mean'])}**."))

display(widgets.interactive_output(part2_health, health_controls))
display(Markdown(f'''
* **Five people out of 100 account for about {HS["top5_share"]:.0%} of all the spending.** The healthiest 50 account for only {HS["bottom50_share"]:.0%} ([AHRQ]({HS["url"]})).
* **Most people "lose" money on insurance in most years.** That's how it's supposed to work. You're trading a small, certain cost for protection from a huge one.
* You can't know which group you'll be in. A car crash, appendicitis or a broken leg can happen to anyone.

**Where young adults get coverage**
* **A parent's plan until you turn {MK["parent_plan_until"]}.** It doesn't matter if you're married, in school, or living somewhere else ([HealthCare.gov]({MK["parent_url"]})).
* **A job.** In {JP["year"]}, a single worker paid about **{money(JP["worker_premium"])}** a year, and the employer paid the rest of the **{money(JP["total_premium"])}** ([KFF]({JP["url"]})).
* **The marketplace,** at [CoverME.gov](https://www.coverme.gov) in Maine or [HealthCare.gov](https://www.healthcare.gov) in New Hampshire. You may get help with the cost if your income is low or moderate. Extra help that started during the pandemic ended after 2025, so many people now pay more ([KFF]({MK["url"]})). In {MK["year"]}, covered care in one of these plans can't cost one person more than {money(MK["out_of_pocket_max"])} out of pocket.
* **MaineCare or New Hampshire Medicaid,** if your income is very low. It's free or nearly free.
'''))
""")

nb.md(r"""
## Part 3: Your first job offers two plans
At a first job, you may get a week to choose. These two are made up, but typical.

| | **Plan A: lower deductible** | **Plan B: high deductible with an HSA** |
|---|---|---|
| Premium you pay | \$1,900 a year | \$1,100 a year |
| Deductible | \$1,000 | \$2,500 |
| Your share after that | 20% | 20% |
| Out-of-pocket maximum | \$4,000 | \$6,000 |
| Employer puts in your HSA | nothing | \$500 a year |

An **HSA** is a savings account for medical costs with three tax breaks (Unit 11). The money stays yours, even if you leave the job.
""")
nb.code(r"""
PLANS = {"Plan A": dict(premium=1_900, deductible=1_000, coinsurance=0.20, out_of_pocket_max=4_000),
         "Plan B": dict(premium=1_100, deductible=2_500, coinsurance=0.20, out_of_pocket_max=6_000, employer_hsa=500)}
bill = widgets.IntSlider(value=1_000, min=0, max=40_000, step=250, description="Your medical bills this year ($)", **SLIDER)
display(bill)

def part3_plans(bill):
    bills = list(range(0, 40_001, 250))
    fig, ax = plt.subplots(figsize=(11, 4.4))
    cost = {}
    for (name, plan), color in zip(PLANS.items(), SERIES):
        cost[name] = edu_finance.health_plan_cost(bill, **plan)
        ax.plot(bills, [edu_finance.health_plan_cost(b, **plan) for b in bills], color=color, linewidth=2.6, label=f"{name}: {money(cost[name])} at your bills")
    ax.axvline(bill, color="#191919", linestyle="--", linewidth=1.2)
    ax.xaxis.set_major_formatter(dollars)
    ax.yaxis.set_major_formatter(dollars)
    ax.set_xlim(0, 40_000)
    ax.set_ylim(0)
    ax.set_xlabel("Total medical bills in the year, before insurance")
    ax.legend(frameon=False, loc="lower right")
    ax.set_title("What the year costs you: premium plus your share, minus HSA money", loc="left", fontweight="bold")
    plt.tight_layout()
    plt.show()
    a, b = cost["Plan A"], cost["Plan B"]
    display(Markdown("The plans cost the same here." if abs(a - b) < 1 else f"**{'Plan A' if a < b else 'Plan B'}** costs you **{money(abs(a - b))}** less."))

display(widgets.interactive_output(part3_plans, dict(bill=bill)))
""")
nb.md(r"""
**How to choose**
* **Healthy, with savings to cover the deductible?** Plan B often wins, especially if you invest the HSA money.
* **Regular prescriptions, a planned surgery, or no savings?** Plan A's smaller surprises may be worth more.
* **Check the network.** Seeing a doctor who isn't in the plan can cost far more. Look up your doctors and medicines first.
* **Don't skip the other benefits:** the 401(k) match (Unit 11), and **disability insurance**, which pays part of your paycheck if you can't work.
""")

nb.md(r"""
## Part 4: What's worth insuring?
Insurance companies need to cover their costs and make a profit. So on average, you'll pay **more** than you get back. That's worth it for some losses and not for others.
""")
nb.code(r"""
EXAMPLES = "Phone plan: $15 a month, $800 phone. Renters: about $15 a month, $20,000 of belongings."
loss = widgets.IntSlider(value=800, min=100, max=100_000, step=100, description="Size of the loss ($)", **SLIDER)
chance = widgets.FloatSlider(value=10, min=0.1, max=40, step=0.1, description="Chance it happens this year (%)", **SLIDER)
price = widgets.IntSlider(value=180, min=10, max=5_000, step=10, description="Insurance costs each year ($)", **SLIDER)
cushion = widgets.IntSlider(value=1_000, min=0, max=50_000, step=250, description="Your savings ($)", **SLIDER)
worth_controls = dict(loss=loss, chance=chance, price=price, cushion=cushion)
display(Markdown(EXAMPLES.replace("$", r"\$")), widgets.VBox(list(worth_controls.values())))

def part4_worth(loss, chance, price, cushion):
    average = loss * chance / 100
    fits = loss <= cushion
    lines = [f"* On average, this loss costs **{money(average)}** a year. The insurance costs **{money(price)}**.",
             f"* If it happened, it would take **{'all' if loss >= cushion else format(loss / cushion, '.0%') + ' of'}** your savings." if cushion else "* You have no savings to cover it."]
    if average >= price:
        lines.append("* **Worth it, even on average.** That's unusual, so check that the chance is right and read what isn't covered.")
    elif fits:
        lines.append("* **You could cover this yourself.** Skipping the insurance and saving the premium usually leaves you ahead.")
    else:
        lines.append("* **You couldn't cover this yourself.** Insurance can make sense, even though it costs more on average.")
    display(Markdown("\n".join(lines)))

display(widgets.interactive_output(part4_worth, worth_controls))
""")
nb.md(r"""
**The rule:** insure what would **ruin** you. Save up for what would only **annoy** you.
""")
nb.code(r"""
RI, LI, DI = FACTS["renters_insurance"], FACTS["life_insurance"], FACTS["disability_chance"]
display(Markdown(f'''
| Insurance | Do most young adults need it? | Why |
|---|---|---|
| **Health** | **Yes** | One bad year can cost more than a house |
| **Car liability** | **Yes, if you drive** | You could owe someone for life-changing injuries |
| **Renters** | **Usually, if you rent** | About {money(RI["yearly"])} a year covers your belongings, **and** liability if someone is hurt in your home. Your landlord's policy doesn't cover your things |
| **Disability** | **Yes, once you live on your paycheck** | SSA estimates that about **{DI["chance"]:.0%}** of insured workers who are 20 today will become disabled before retirement ([SSA]({DI["url"]})). Many jobs offer coverage cheaply |
| **Life** | **Usually not yet** | It replaces income for people who depend on you. No kids or shared debts? You can probably wait |
| **Phone, extended warranties** | **Usually not** | A small loss you could save up for |

**If someone does depend on you, compare term and whole life.** **Term** covers a set number of years. **Whole** covers your whole life and includes a savings part. One {LI["year"]} estimate for {money(LI["coverage"])} of coverage for a healthy 40-year-old woman: about **\\${LI["term_40_low"]} a month** for 20-year term and **\\${LI["whole_40_low"]} a month** for whole life ([source]({LI["url"]})). Whole life helps in a few special cases. For most families, term plus investing the difference works better.
'''))
""")

nb.md(r"""
### If you work for yourself
A job quietly protects you in ways you might never notice. When you work for yourself, you have to set these up, or save for them.
""")
nb.code(r"""
SC, JB = FACTS["self_employed_cover"], FACTS["job_benefits"]
display(Markdown(f'''
| If this happens | At many jobs | Working for yourself |
|---|---|---|
| **You're hurt at work** | **Workers' compensation** pays medical bills and part of your wages. Most employers must have it | Usually nothing, unless you choose to buy in ([Maine]({SC["me_comp_url"]}), [New Hampshire]({SC["nh_comp_url"]})) |
| **Work dries up** | Often **unemployment** benefits | Usually nothing, so you need a bigger emergency fund |
| **You're sick or hurt for months** | **Disability insurance,** if the job offers it. Fewer than half of private-sector workers are offered a long-term plan ([BLS]({JB["url"]})) | Your own policy |
| **Your work hurts someone, or breaks something** | Usually the employer's insurance | Your own **liability insurance** |
| **You need health insurance** | Often a plan the employer helps pay for | A parent's plan until 26, a spouse's plan, Medicaid or the marketplace. You can often deduct what you pay |
| **You die** | Often a small life insurance policy, which usually ends when you leave | Your own policy, **only if someone depends on your income** |

* **Both groups** can get Social Security disability if they've paid in long enough. It's strict, and it starts after a five-month wait. Income you don't report doesn't count toward it (Unit 1B).
* **Maine** lets self-employed people join its paid leave program. It cost {SC["me_leave_rate"]:.1%} of income for {SC["me_leave_rate_years"]}, and you must stay in at least {SC["me_leave_min_years"]} years ([Maine]({SC["me_leave_url"]})). **New Hampshire's** plan appears to leave out most self-employed people ([New Hampshire]({SC["nh_leave_url"]})).
* **Driving for work?** Personal car insurance may not cover rideshare or delivery driving. Ask before you start.
'''))
""")
nb.md(r"""
### ✏️ YOUR NUMBERS: Jordan breaks a hand
Jordan is the tattoo artist from Unit 1B, with about \$47,000 a year in profit. With a broken hand, Jordan can't work, but the bills and the booth rent keep coming.
""")
nb.code(r"""
JORDAN_PROFIT = 47_000
months_out = widgets.IntSlider(value=4, min=1, max=24, description="Months without work", **SLIDER)
bills = widgets.IntSlider(value=2_800, min=500, max=6_000, step=100, description="Living costs each month ($)", **SLIDER)
booth = widgets.IntSlider(value=500, min=0, max=2_000, step=50, description="Booth rent each month ($)", **SLIDER)
jordan_saved = widgets.IntSlider(value=3_000, min=0, max=40_000, step=500, description="Savings ($)", **SLIDER)
replaces = widgets.IntSlider(value=60, min=40, max=70, step=5, description="Policy pays (% of profit)", **SLIDER)
waiting = widgets.Dropdown(options=[("1 month", 1), ("2 months", 2), ("3 months", 3), ("6 months", 6)], value=1, description="Waiting period", **SLIDER)
gap_controls = dict(months_out=months_out, bills=bills, booth=booth, jordan_saved=jordan_saved, replaces=replaces, waiting=waiting)
display(widgets.VBox(list(gap_controls.values())))

def part4_gap(months_out, bills, booth, jordan_saved, replaces, waiting):
    benefit = JORDAN_PROFIT / 12 * replaces / 100
    without = edu_finance.time_off_work(months_out, bills + booth, jordan_saved)
    insured = edu_finance.time_off_work(months_out, bills + booth, jordan_saved, benefit, waiting)
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.plot(insured, color=SERIES[0], lw=3, marker="o", label="With a disability policy")
    ax.plot(without, color=SERIES[1], lw=3, marker="o", label="No policy")
    ax.axhline(0, color="black", lw=1)
    ax.xaxis.get_major_locator().set_params(integer=True)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"-${-v:,.0f}" if v < 0 else f"${v:,.0f}"))
    ax.set_xlabel("Months without work")
    ax.set_title("Jordan's savings (below zero means debt)", loc="left", fontweight="bold")
    ax.legend(frameon=False)
    plt.tight_layout()
    plt.show()
    def ending(left):
        return f"**{money(-left[-1])} short**" if left[-1] < 0 else f"with **{money(left[-1])}** left"
    low, high = (JORDAN_PROFIT * SC[f"disability_cost_{k}"] for k in ("low", "high"))
    display(Markdown(f"After {months_out} month{'s' if months_out > 1 else ''}, Jordan ends up {ending(without)} without a policy, and {ending(insured)} with one. "
                     f"The policy pays {money(benefit)} a month after the waiting period. This leaves out its price, often about {SC['disability_cost_low']:.0%} to {SC['disability_cost_high']:.0%} of income: {money(low)} to {money(high)} a year for Jordan."))

display(widgets.interactive_output(part4_gap, gap_controls))
""")
nb.md(r"""
**What to notice:** a longer waiting period makes a policy cheaper, but your savings have to last until it starts. Many policies make you wait three months, so try that. The emergency fund and the insurance work together.

Ask whether the policy is **"own occupation,"** which pays if you can't do **your** job. It can cost more or be harder to get for hands-on work, and insurers usually ask for proof of past income.
""")

nb.md(r"""
## Part 5: The day you turn 18
At 18 you're legally an adult, even if nothing else changes. Your parents lose the automatic right to see your medical records or decide for you, **even if they pay the bills**.
""")
nb.code(r"""
SELECT = FACTS["selective_service"]
display(Markdown(f'''
| ☐ | Do this | Why |
|---|---|---|
| ☐ | **Sign a health care power of attorney** (also called a health care proxy or advance directive) | Names someone to decide for you if you can't speak |
| ☐ | **Sign a HIPAA release** | Lets doctors talk with the people **you** choose. You can limit what they share. A college clinic may have its own form |
| ☐ | **Think about a financial power of attorney** | Lets someone you trust handle a bank or a bill if you can't. It's powerful, so choose carefully |
| ☐ | **Name a beneficiary** on bank and retirement accounts | Says who gets the money if you die. It usually overrides a will, so update it when life changes |
| ☐ | **Register to vote** | [vote.gov](https://vote.gov) |
| ☐ | **Men: check your Selective Service record** | The law now says the government registers men automatically, starting {SELECT["automatic_from"]}. When this was written, the details weren't clear ([news]({SELECT["url"]})), so look yourself up at [sss.gov]({SELECT["check_url"]}) |
| ☐ | **Learn what you can now sign** | At 18 you can sign a lease, a loan or a contract, and you're responsible for it. Nobody has to co-sign, and nobody can undo it for you |

Both states have free forms for health care decisions. Search for "Maine advance directive" or "New Hampshire advance directive," and use a hospital or state website. This is a choice. Talk it over with someone you trust.
'''))
""")
nb.md("## What did we find?\nThe cell below writes a summary from **your** numbers.")
nb.code(r"""
def summary(crash, deductible, bill, premium, plan_ded, coins, most):
    c = coverages(deductible)
    low, high = (edu_finance.crash_bill(*CRASHES[crash], **c[k])["you"] for k in ("Maine's minimum\n(50/100/25)", "Higher limits (250/500/100)\nplus collision"))
    a, b = (edu_finance.health_plan_cost(bill, **p) for p in PLANS.values())
    display(Markdown(
        f"* **{crash}:** you'd owe **{money(low)}** with Maine's minimum and **{money(high)}** with higher limits plus collision.\n"
        f"* Your worst year with the health plan in Part 2 costs **{money(premium + most)}**. Without insurance, it could be **{money(HS['top1_mean'])}** or more.\n"
        f"* With {money(bill) if bill else 'no'} medical bills, a year costs **{money(a)}** in Plan A and **{money(b)}** in Plan B."))

display(widgets.interactive_output(summary, dict(crash=crash, deductible=deductible, bill=bill, **health_controls)))
""")
nb.md(r"""
**Big ideas**
* **Insurance you never use isn't wasted.** You paid for protection, and you had it. Not needing it is the good outcome.
* **Insure what would ruin you.** Cover small losses with savings.
* **The legal minimum isn't the same as enough.**
* **Keep your deductible in your emergency fund.**
* **Working for yourself means building your own safety net.**
* **At 18, paperwork matters.** Choose who can speak for you **before** an emergency.

Look back at your predictions. How close were you?
""")
nb.md(r"""
## Try this
1. In Part 1, which coverage would you choose? What else would you want to know about its price?
2. In Part 3, find the bills where Plan A starts to beat Plan B.
3. In Part 4, test renters insurance: a \$20,000 loss, a 0.5% chance, \$180 a year, \$1,000 in savings. Then try \$50,000 in savings. What changes?
4. In Part 4, how much would Jordan need in savings to get through four months **without** a policy? What if the policy has a three-month wait?
5. Ask an adult you trust: has insurance ever saved you from a big bill, or refused to pay one? (Skip this if you'd rather not.)

**For your plan:** write your persona's insurance checklist: what they need now, what can wait, and what has to change before that. Include their biggest deductible, and check that the emergency fund covers it. If they work for themselves, say how they'd replace workers' compensation, unemployment and disability insurance.

**Exit ticket:** a friend says, *"Insurance is a waste if I never file a claim."* What would you say?
""")
nb.md(r"""
## Go deeper (optional)
### Insurance against living too long
An **annuity** is the opposite of life insurance. You give an insurer a lump sum, and it pays you as long as you live. People who die early help pay for those who live to 100.

This estimates the yearly income from \$100,000, using U.S. death rates, and compares it with the 4% rule (Unit 12).
""")
nb.code(r"""
life = edu_data.life_table()["all"]
buy_age = widgets.IntSlider(value=70, min=60, max=90, description="Age you buy it", **SLIDER)
real_rate = widgets.FloatSlider(value=2, min=0, max=5, step=0.25, description="Interest above inflation (%)", **SLIDER)
cut = widgets.IntSlider(value=12, min=0, max=30, description="Insurer keeps (%)", **SLIDER)
display(widgets.VBox([buy_age, real_rate, cut]))

def part6_annuity(buy_age, real_rate, cut):
    pays = 100_000 * edu_finance.annuity_payout(life, buy_age, real_rate / 100, cut / 100)
    display(Markdown(f"Buying at {buy_age}: about **{money(pays)} a year for life**, rising with inflation. The 4% rule gives **{money(4_000)}**, but you keep control of the money and can leave some to your family."))

display(widgets.interactive_output(part6_annuity, dict(buy_age=buy_age, real_rate=real_rate, cut=cut)))
""")
nb.md(r"""
**Investigate:** why does the payment go up when you buy later? Real annuities usually pay a fixed amount that **doesn't** rise with prices, and some have high fees and hard-to-read contracts. Simple ones with a low cost can be useful. Many others mostly help the person selling them (Unit 6).

### Change the code (Tier 2)
How likely is a 25-year-old to die within 20 years? Change the ages and run it again. Use it to explain why term life insurance is cheap when you're young.
""")
nb.code(r"""
AGE, YEARS, COVERAGE = 25, 20, 500_000

chance_of_dying = 1 - life[AGE + YEARS] / life[AGE]
print(f"Chance of dying between {AGE} and {AGE + YEARS}: {chance_of_dying:.1%}")
print(f"Average payout per person: ${chance_of_dying * COVERAGE:,.0f}, or about ${chance_of_dying * COVERAGE / YEARS / 12:,.0f} a month")
""")
nb.md("*This uses everyone in the country. Insurers charge healthy nonsmokers less, because they're less likely to die young.*")
nb.code(r"""
# Notes and sources: written from the data files, so they update when the data does
lines = [
    "---",
    "**Notes and sources**",
    f"* **Car insurance rules:** [{AM['me_source']}]({AM['me_url']}) and [{AM['nh_source']}]({AM['nh_url']}). **Average crash:** [{AC['source']}]({AC['url']}), {AC['period']}, rounded. The serious crash is made up. Leaves out legal costs, and assumes one injured person.",
    f"* **Teen drivers:** [{TEEN['source']}]({TEEN['url']}); cost from [{TEEN['cost_source']}]({TEEN['cost_url']}). Other estimates differ. **Price changes:** [{CP['source']}]({CP['url']}).",
    f"* **Health spending:** [{HS['source']}]({HS['url']}), {HS['year']}. The groups are worked out from the published shares. The plan is simplified: no copays, and all care is covered and in the network.",
    f"* **Job plans:** [{JP['source']}]({JP['url']}). The average deductible there was {money(JP['deductible'])} for plans that have one. Plans A and B are made up.",
    f"* **Renters:** [{RI['source']}]({RI['url']}), {RI['year']}, so expect to pay somewhat more now. **Life insurance prices:** [{LI['source']}]({LI['url']}).",
    f"* **Disability:** [{DI['source']}]({DI['url']}). **Annuity:** CDC death rates for {FACTS['life_table']['year']}; it stops at age 100, so the real payment would be slightly lower. Real prices differ.",
    f"* **Working for yourself:** job benefits from [{JB['source']}]({JB['url']}), {JB['period']}. Disability policy prices from [{SC['disability_cost_source']}]({SC['disability_cost_url']}), which sells insurance. Jordan is made up, and the example leaves out taxes.",
    "* This is for learning, not legal or insurance advice. Rules differ by state.",
]
display(Markdown("\n".join(lines)))
""")
nb.write(sys.argv[1])
