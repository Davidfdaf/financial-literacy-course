"""Generates Topics/unit_05_minimum_payment_trap.ipynb."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nbtools import Notebook, SETUP_CODE, colab_badge

FILE = "unit_05_minimum_payment_trap.ipynb"
nb = Notebook()

nb.md(rf"""
# Unit 5: What does "just pay the minimum" cost?

{colab_badge(FILE)}

**In this notebook you will:**
1. Find out how long a credit card takes to pay off at the minimum payment
2. Compare what banks charge you to borrow with what they pay you to save
3. See what goes into a credit score, and how to build one without paying interest
4. Turn payday loan and late fees into yearly rates you can compare

Run the **Setup** cell first, then move the sliders in ✏️ **YOUR NUMBERS**.
""")
nb.md("## Setup\nRun this cell first. You don't need to change it.")
nb.code(SETUP_CODE)

nb.md(r"""
## Where this fits: the Money Steps
This unit is about **step 4, pay off high-interest debt**, and how to use credit so you never need that step.
""")
nb.code(r"""
edu_course.show_money_steps(highlight=[4])
""")

nb.md(r"""
## The question
Your credit card bill says you owe \$3,000, and the **minimum payment** is under \$100. You can afford that. So you're fine, right?

Some key words:
* **Credit card:** a way to borrow for purchases, up to a **credit limit**. You get a bill, called a **statement**, every month.
* **APR:** the yearly interest rate on what you owe. (Remember Unit 4.)
* **Minimum payment:** the least you can pay this month without being late.
* **Grace period:** the time between the end of a billing cycle and the due date. On most cards, if you pay the **full statement balance** by the due date every month, you pay **no interest** on purchases.
* **Credit report:** a record of how you've handled borrowed money. A **credit score** is a number calculated from it.
""")
nb.md(r"""
## Predict first
Double-click this cell, type your guesses, then press Shift + Enter.

You owe \$3,000 at the average credit card rate and stop using the card.

1. Paying only the minimum, how long until it's paid off? **My guess: \_\_\_\_ years**
2. How much interest will you pay in total? **My guess: \$\_\_\_\_**
3. What matters most to your credit score? **My guess: \_\_\_\_**
""")

nb.md(r"""
## ✏️ YOUR NUMBERS
You never need to enter your own or your family's real debt. The starting values are an example.
""")
nb.code(r"""
card_rate = edu_data.fred("TERMCBCCINTNS")
savings_rate = edu_data.national_savings_rate()
CARD_APR, CARD_DATE = float(card_rate.iloc[-1]), f"{card_rate.index[-1]:%B %Y}"

balance = widgets.IntSlider(value=3000, min=100, max=15_000, step=100, description="Card balance ($)", **SLIDER)
apr = widgets.FloatSlider(value=round(CARD_APR, 1), min=0, max=36, step=0.1, description="APR (%)", **SLIDER)
payment = widgets.IntSlider(value=150, min=25, max=1000, step=5, description="Your fixed payment ($/month)", **SLIDER)
display(widgets.VBox([balance, apr, payment]))
display(Markdown(f"The average rate on cards that charge interest was **{CARD_APR:.2f}%** in {CARD_DATE}."))
controls = dict(balance=balance, apr=apr, payment=payment)

def how_long(months):
    y, m = divmod(months, 12)
    parts = [f"{y} year{'s' if y != 1 else ''}"] if y else []
    if m or not y:
        parts.append(f"{m} month{'s' if m != 1 else ''}")
    return " ".join(parts)
""")

nb.md(r"""
## Part 1: The minimum payment trap
Here are three ways to pay off the same card, with no new purchases:
* **Only the minimum:** 1% of the balance plus that month's interest, or \$25 if that's more. This is a common formula. The payment **shrinks** as your balance does.
* **Freeze the first minimum:** pay the *first* month's minimum, then keep paying that same amount every month.
* **Your fixed payment:** the amount on your slider.
""")
nb.code(r"""
def three_ways(balance, apr, payment):
    first = edu_finance.minimum_payment(balance, apr / 100)
    return {
        "Only the minimum": edu_finance.card_payoff(balance, apr / 100),
        f"Freeze the first minimum ({money(first)})": edu_finance.card_payoff(balance, apr / 100, payment=first),
        f"Your fixed payment ({money(payment)})": edu_finance.card_payoff(balance, apr / 100, payment=payment),
    }

def part1_trap(balance, apr, payment):
    ways = three_ways(balance, apr, payment)
    colors = [SERIES[1], SERIES[0], SERIES[2]]
    fig, (ax, bars) = plt.subplots(1, 2, figsize=(13, 4.8), gridspec_kw={"width_ratios": [1.4, 1]})
    names, costs, notes = [], [], []
    for (name, t), color in zip(ways.items(), colors):
        names.append(name.replace(" (", "\n("))
        if not t.attrs["paid_off"]:
            costs.append(0)
            notes.append("Never paid off")
            continue
        ax.plot([0, *(t.index / 12)], [balance, *t["balance"]], color=color, linewidth=2.5, label=name)
        costs.append(t["interest"].sum())
        notes.append(f"{money(costs[-1])}\n{how_long(len(t))}")
    ax.yaxis.set_major_formatter(dollars)
    ax.set_ylim(0)
    ax.set_xlim(0)
    ax.set_xlabel("Years")
    ax.set_ylabel("Still owed")
    ax.legend(frameon=False, loc="upper right", fontsize=9)
    ax.set_title(f"Paying off {money(balance)} at {apr:g}% APR", loc="left", fontweight="bold", fontsize=11)
    bars.barh(names, costs, color=colors, height=0.6)
    for i, (c, note) in enumerate(zip(costs, notes)):
        bars.text(c + max(max(costs), 1) * 0.02, i, note, va="center", fontsize=10)
    bars.set_xlim(0, max(max(costs), 1) * 1.45)
    bars.invert_yaxis()
    bars.xaxis.set_major_formatter(dollars)
    bars.xaxis.set_major_locator(plt.MaxNLocator(4))
    bars.grid(axis="y", visible=False)
    bars.set_title("Total interest, and time to pay it off", loc="left", fontweight="bold", fontsize=11)
    plt.tight_layout()
    plt.show()
    low = ways["Only the minimum"].iloc[0]
    message = (f"Your first minimum payment is **{money(low['payment'])}**, and **{money(low['interest'])}** of it is interest. "
               f"Only **{money(low['payment'] - low['interest'])}** goes toward what you owe.")
    if notes[2] == "Never paid off":
        message += (f"\n\n⚠️ A payment of {money(payment)} doesn't cover more than the first month's interest, so you'd **never** pay this off. "
                    "Raise the payment slider.")
    display(Markdown(message))

display(widgets.interactive_output(part1_trap, controls))
""")
nb.md(r"""
**Notice**
* The minimum is designed to keep you from being late. It isn't designed to get you out of debt.
* **Freezing the first minimum** costs nothing extra in month one, but it gets you out years sooner. The trap is letting your payment shrink.
* Your real card statement shows this too. Look for the **minimum payment warning** box, which says how long payoff takes if you pay only the minimum.
""")

nb.md(r"""
## Part 2: The gap between borrowing and saving
Banks pay you interest on savings and charge you interest on card debt. Here are the two rates over time.
""")
nb.code(r"""
start = savings_rate.index[0]
cards = card_rate.loc[start:]
fig, ax = plt.subplots(figsize=(11, 4.6))
ax.plot(cards.index, cards, color=SERIES[1], linewidth=2.5)
ax.plot(savings_rate.index, savings_rate, color=SERIES[0], linewidth=2.5)
ax.annotate(f"Credit cards\n{cards.iloc[-1]:.2f}%", (cards.index[-1], cards.iloc[-1]), xytext=(18, 0),
            textcoords="offset points", va="center", color=SERIES[1], fontweight="bold")
ax.annotate(f"Average savings\n{savings_rate.iloc[-1]:.2f}%", (savings_rate.index[-1], savings_rate.iloc[-1]), xytext=(8, 8),
            textcoords="offset points", va="center", color=SERIES[0], fontweight="bold")
ax.set_ylim(0, cards.max() * 1.15)
ax.set_xlim(start, savings_rate.index[-1] + pd.Timedelta(days=900))
ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.0f}%"))
ax.set_title("What banks charge you vs what they pay you", loc="left", fontweight="bold")
fig.text(0.01, -0.03, "Sources: Federal Reserve G.19 (cards charged interest) and FDIC national rates, via FRED.", fontsize=8, color="gray")
plt.tight_layout()
plt.show()

owe, earn = 1000 * cards.iloc[-1] / 100, 1000 * savings_rate.iloc[-1] / 100
display(Markdown(f"For a year, **\\$1,000 of card debt costs about {money(owe)}**, while \\$1,000 in an average savings account earns about {money(earn)}. "
                 "Paying off the card is like earning the card's rate, guaranteed. "
                 "That's why Money Step 4 comes before investing.\n\n"
                 f"**What about 2% cash back?** One month of interest at this rate is **{cards.iloc[-1] / 12:.2f}%** of what you owe. "
                 "So carrying a purchase for about a month cancels the reward. Rewards only pay off if you pay in full."))
""")

nb.md(r"""
## Part 3: Your credit score
Landlords, lenders, and in many states insurance companies may look at your credit. Some employers check credit *reports* too. So a good record can save you money even if you rarely borrow.
""")
nb.code(r"""
fico = FACTS["fico_weights"]
weights = pd.Series(fico["value"])
meaning = {"Payment history": "Do you pay on time?", "Amounts owed": "How much of your limit do you use?",
           "Length of credit history": "How long have you had credit?", "New credit": "Did you just apply for a lot?",
           "Credit mix": "Do you have different types, like a card and a loan?"}
fig, ax = plt.subplots(figsize=(11, 3.8))
ax.barh(weights.index, weights, color=[SERIES[0] if w >= 0.3 else "#a9c9ef" for w in weights], height=0.65)
for i, (name, w) in enumerate(weights.items()):
    ax.text(w + 0.006, i, f"{w:.0%}  {meaning[name]}", va="center", fontsize=10)
ax.set_xlim(0, 0.75)
ax.invert_yaxis()
ax.xaxis.set_visible(False)
ax.spines["bottom"].set_visible(False)
ax.grid(visible=False)
ax.set_title(f"Two habits make up {weights.iloc[:2].sum():.0%} of a FICO score", loc="left", fontweight="bold")
fig.text(0.01, -0.03, "Source: myFICO. Weights are for people in general and can differ from person to person.", fontsize=8, color="gray")
plt.tight_layout()
plt.show()

reports, stay = FACTS["free_weekly_credit_reports"], FACTS["credit_report_years"]
display(Markdown(
    "* **Not in your score:** your income, age, or where you live.\n"
    f"* **Check your reports free every week** at [AnnualCreditReport.com](https://www.annualcreditreport.com) ([FTC]({reports['url']})). "
    "Checking your own credit does **not** lower your score.\n"
    f"* **Mistakes fade.** Late payments generally stay on your report for {stay['late_payment']} years ([CFPB]({stay['url']}))."))
""")
nb.md(r"""
### How much of your limit are you using?
**Utilization** is your card balance divided by your credit limit. Lower is generally better. First cards often have small limits, so an ordinary purchase can use up a lot of yours.
""")
nb.code(r"""
limit = widgets.IntSlider(value=500, min=200, max=5000, step=100, description="Credit limit ($)", **SLIDER)
charged = widgets.IntSlider(value=200, min=0, max=5000, step=10, description="Statement balance ($)", **SLIDER)
display(widgets.VBox([limit, charged]))

def utilization(limit, charged):
    if charged > limit:
        display(Markdown("⚠️ That's over your limit. The purchase would probably be declined."))
        return
    used = charged / limit
    fig, ax = plt.subplots(figsize=(10, 1.7))
    ax.barh([0], [1], color="#e8e8e8", height=0.5)
    ax.barh([0], [used], color=SERIES[0], height=0.5)
    ax.set_xlim(0, 1)
    ax.xaxis.set_major_formatter(percent)
    ax.yaxis.set_visible(False)
    ax.grid(visible=False)
    ax.set_title(f"You're using {used:.0%} of your limit", loc="left", fontweight="bold")
    plt.tight_layout()
    plt.show()
    display(Markdown(f"A common guideline is to stay under 30%. On this card that's **{money(limit * 0.3)}**. "
                     "It isn't a cliff: using less is generally better, and you can pay early to lower the balance that gets reported."))

display(widgets.interactive_output(utilization, dict(limit=limit, charged=charged)))
""")
nb.md(r"""
### Your first card
* **Under 21?** You need to show your own income that can cover the payments, or have a cosigner who is 21 or older.
* **Student cards** and **secured cards** are common first cards. With a secured card you put down a deposit, which usually sets your limit.
* **Authorized user:** someone adds you to their card. It can help you build history, but their late payments can hurt you too.
* **The simple plan:** put one small, regular bill on the card, set up **autopay for the full statement balance**, and stop there. You do **not** need to carry a balance or pay interest to build credit.

### Who is building credit?
Decide for each person, then open the answers.
1. **Ana** charges \$40 a month and pays the full statement balance on autopay.
2. **Ben** carries \$450 on a \$500 limit and always pays the minimum on time.
3. **Cam** pays the full amount every month, but often two months late.
4. **Dee** only uses a debit card.

<details><summary><b>Click for answers</b></summary>

1. **Ana:** yes, at no cost. On-time payments and low utilization.
2. **Ben:** partly. The on-time payments help, but using 90% of the limit hurts, and Ben is paying interest.
3. **Cam:** no. Payment history matters most, and late payments can stay on a report for years.
4. **Dee:** no. Debit cards use your own money and generally aren't reported. That's not bad, but it doesn't build a credit history.
</details>
""")

nb.md(r"""
## Part 4: Small fees, huge rates
Payday lenders and pay-later apps often show you a **fee** instead of a yearly rate. To compare them with a credit card, turn the fee into an APR:

**APR = (fee ÷ amount borrowed) × (365 ÷ days)**
""")
nb.code(r"""
payday, maine = FACTS["payday_loan_example"], FACTS["maine_payday_minimum_charge"]
LATE_FEE, LATE_AMOUNT, LATE_DAYS = 7, 50, 14        # made-up example of a pay-later late fee
offers = pd.Series({
    f"Typical payday loan\n\\${payday['fee']} per \\${payday['borrowed']}, {payday['days']} days":
        edu_finance.fee_as_apr(payday["fee"], payday["borrowed"], payday["days"]),
    f"Payday loan, Maine example\n\\${maine['fee']} on \\${maine['borrowed']}, 14 days":
        edu_finance.fee_as_apr(maine["fee"], maine["borrowed"], 14),
    f"Pay-later late fee (made-up example)\n\\${LATE_FEE} on \\${LATE_AMOUNT}, {LATE_DAYS} days late":
        edu_finance.fee_as_apr(LATE_FEE, LATE_AMOUNT, LATE_DAYS),
    "Average credit card": CARD_APR / 100,
}).sort_values()
fig, ax = plt.subplots(figsize=(11, 4.2))
ax.barh(offers.index, offers, color=[SERIES[0] if "credit card" in n else SERIES[1] for n in offers.index], height=0.6)
for i, v in enumerate(offers):
    ax.text(v + offers.max() * 0.01, i, f"{v:.0%}", va="center", fontweight="bold")
ax.set_xlim(0, offers.max() * 1.12)
ax.xaxis.set_major_formatter(percent)
ax.grid(axis="y", visible=False)
ax.set_title("The same fees as yearly rates (APR)", loc="left", fontweight="bold")
plt.tight_layout()
plt.show()
bnpl = FACTS["bnpl_multiple_loans_share"]
display(Markdown(f"Maine law limits that minimum charge to \\${maine['fee']} when you borrow \\${maine['borrowed']} or more "
                 f"([statute]({maine['url']})). Other states' limits differ."))
""")
nb.md(r"""
A \$15 fee doesn't sound terrible if you borrow once. The danger is **rolling over**: when you can't repay the whole loan, you pay another fee to push it back two more weeks.
""")
nb.code(r"""
borrowed = widgets.IntSlider(value=300, min=100, max=1000, step=50, description="Payday loan ($)", **SLIDER)
rollovers = widgets.IntSlider(value=5, min=0, max=25, description="Times rolled over", **SLIDER)
display(widgets.VBox([borrowed, rollovers]))

def payday_cost(borrowed, rollovers):
    fees = borrowed * payday["fee"] / payday["borrowed"] * (rollovers + 1)
    weeks = (rollovers + 1) * payday["days"] / 7
    card = borrowed * CARD_APR / 100 * weeks / 52
    display(Markdown(f"After **{weeks:.0f} weeks** you've paid **{money(fees)} in fees** and still owe the original **{money(borrowed)}**. "
                     f"Owing the same amount on an average credit card would cost about {money(card)} in interest."))

display(widgets.interactive_output(payday_cost, dict(borrowed=borrowed, rollovers=rollovers)))
""")
nb.code(r"""
display(Markdown(f'''
**Buy now, pay later (BNPL)**
* Many plans split a purchase into four payments with no interest. Paid on time, that can cost nothing extra.
* The risk is **stacking**. In a government study, **{bnpl["value"]:.0%} of BNPL borrowers** had several loans at the same time at some point in the year, and {bnpl["lenders_value"]:.0%} used more than one BNPL company ([CFPB]({bnpl["url"]})). Four small payments here and there add up to a budget problem that's hard to see.
* Most of these loans aren't reported to credit bureaus, so paying on time may not build credit. An unpaid one sent to a debt collector can still hurt it. This is changing, and there are now FICO scores that can include BNPL.

**Rent-to-own** stores usually show a weekly price. Multiply by the number of weeks and compare that with the price of buying it.

**If you need money fast,** try these first: your emergency fund (Unit 3), asking the company you owe for a payment plan, or a small loan from a credit union.
'''))
""")

nb.md("## What did we find?\nThe cell below writes a summary from **your** numbers.")
nb.code(r"""
def summary(balance, apr, payment):
    low, frozen, yours = three_ways(balance, apr, payment).values()
    line = (f"Paying {money(payment)} every month takes **{how_long(len(yours))}** and costs **{money(yours['interest'].sum())}** in interest."
            if yours.attrs["paid_off"] else f"Paying {money(payment)} a month would **never** pay it off.")
    display(Markdown(
        f"* Paying only the minimum on {money(balance)} at {apr:g}% takes **{how_long(len(low))}** and costs **{money(low['interest'].sum())}** in interest.\n"
        f"* Freezing the first minimum takes **{how_long(len(frozen))}** and costs **{money(frozen['interest'].sum())}**.\n"
        f"* {line}\n"
        "* Paying the full statement balance on time, every month, usually costs **nothing**."))

display(widgets.interactive_output(summary, controls))
""")
nb.md(r"""
**Big ideas**
* **The minimum keeps you out of trouble this month, not out of debt.**
* **Only charge what you can pay in full.** Then a card is free to use and builds your credit.
* **Pay on time, and use a small part of your limit.** Those two habits matter most to your score.
* **Turn fees into APRs** before you compare ways to borrow.
* **Debt isn't a character flaw.** People often end up with it after a medical bill, a lost job, or a car repair. What helps is a plan.

Look back at your predictions. How close were you?
""")
nb.md(r"""
## Try this
1. Find the fixed payment that clears \$3,000 in about one year.
2. Set your payment to \$50. What happens, and why?
3. Set the APR to 30%, which some store cards charge. How much does the minimum-only interest change?
4. How many rollovers does it take before the payday fees are more than the amount borrowed?

**For your plan:** write your persona's credit-building plan. Which first card or account? What will they charge to it each month? How will they make sure it's paid in full?

**Exit ticket:** a friend says, *"I always make the minimum payment, so I'm fine."* Use a number from this notebook to reply, without making them feel bad.
""")

nb.md(r"""
## Go deeper (optional)
### Which debt first?
Suppose you have two cards. After paying both minimums, where should extra money go?
* **Avalanche:** the card with the **highest rate** first. This costs the least interest.
* **Snowball:** the card with the **smallest balance** first. This gives you a quick win, which helps some people stick with it.

The cell below compares them. You can edit the first two lines and run it again.
""")
nb.code(r"""
CARDS = {"Store card": (2500, 0.30), "Bank card": (1000, 0.18)}     # name: (balance, APR)
BUDGET = 200                                                        # total paid each month

def pay_two_cards(cards, budget, first):
    '''Pay minimums on every card, then send what's left to cards in the order given by first.'''
    owed = {n: b for n, (b, _) in cards.items()}
    months, interest = 0, 0.0
    while sum(owed.values()) > 0.005 and months < 600:
        months += 1
        due = {n: edu_finance.minimum_payment(b, cards[n][1]) for n, b in owed.items()}
        left = budget - sum(due.values())
        if left < 0:
            return None
        for n in owed:
            charge = owed[n] * cards[n][1] / 12
            interest += charge
            owed[n] += charge - due[n]
        for n in sorted(owed, key=first):
            extra = min(owed[n], left)
            owed[n] -= extra
            left -= extra
    return months, interest

results = {"Avalanche (highest rate first)": pay_two_cards(CARDS, BUDGET, lambda n: -CARDS[n][1]),
           "Snowball (smallest balance first)": pay_two_cards(CARDS, BUDGET, lambda n: CARDS[n][0])}
if None in results.values():
    print("BUDGET is too small to cover both minimum payments. Try a bigger number.")
else:
    display(pd.DataFrame({k: {"Time to pay off": how_long(m), "Total interest": f"${i:,.0f}"} for k, (m, i) in results.items()}).T)
""")
nb.md(r"""
### What a better score can be worth
Lenders offer lower rates to people with stronger credit. The two rates below are **examples**. Look up real ones and enter them.
""")
nb.code(r"""
loan = widgets.IntSlider(value=20_000, min=2_000, max=60_000, step=1_000, description="Car loan, 5 years ($)", **SLIDER)
good = widgets.FloatSlider(value=6, min=0, max=25, step=0.25, description="Rate with strong credit (%)", **SLIDER)
weak = widgets.FloatSlider(value=14, min=0, max=25, step=0.25, description="Rate with weak credit (%)", **SLIDER)
display(widgets.VBox([loan, good, weak]))

def score_value(loan, good, weak):
    a, b = (edu_finance.loan_schedule(loan, r / 100, 60) for r in (good, weak))
    gap = b["payment"].sum() - a["payment"].sum()
    display(Markdown(f"* Strong credit: **{money(a['payment'].iloc[0])}** a month, {money(a['interest'].sum())} in interest\n"
                     f"* Weak credit: **{money(b['payment'].iloc[0])}** a month, {money(b['interest'].sum())} in interest\n"
                     f"* Difference for the same car: **{money(abs(gap))}**"))

display(widgets.interactive_output(score_value, dict(loan=loan, good=good, weak=weak)))
""")
nb.code(r"""
display(Markdown(f'''
### Bankruptcy, briefly
**Bankruptcy** is a legal process for people who can't repay what they owe. **Chapter 7** can cancel many debts, though a person may have to give up some property. **Chapter 13** sets up a repayment plan, usually over 3 to 5 years. Some debts, such as child support and most student loans, usually aren't erased.

It stays on a credit report for up to {stay["chapter_7"]} years for Chapter 7 and usually {stay["chapter_13"]} for Chapter 13 ([CFPB]({stay["url"]})). It has real costs, and it also exists so people can start over. Anyone considering it should talk to a nonprofit credit counselor or a lawyer first.
'''))
""")
nb.code(r"""
# Notes and sources: written from the data files, so they update when the data does
lines = [
    "---",
    "**Notes and sources**",
    f"* **Credit card rate:** Federal Reserve G.19, average rate on accounts charged interest, via FRED (TERMCBCCINTNS), {CARD_DATE}.",
    f"* **Savings rate:** FDIC national average via FRED (SAVNRNJ to March 2021, then SNDR), through {savings_rate.index[-1]:%B %Y}.",
    f"* **Credit scores:** [{fico['source']}]({fico['url']}) "
    "**Checking your own credit:** [CFPB](https://www.consumerfinance.gov/ask-cfpb/does-requesting-my-credit-report-hurt-my-credit-score-en-1229/).",
    "* **Grace periods:** [CFPB, credit card key terms](https://www.consumerfinance.gov/consumer-tools/credit-cards/answers/key-terms/). "
    "**Cards under 21:** [Regulation Z, 1026.51](https://www.consumerfinance.gov/rules-policy/regulations/1026/51/).",
    f"* **Payday loans:** [{payday['source']}]({payday['url']}) **Maine:** [{maine['source']}]({maine['url']}).",
    f"* **BNPL:** [{bnpl['source']}]({bnpl['url']}). "
    "**BNPL and credit scores:** [CFPB](https://www.consumerfinance.gov/ask-cfpb/will-a-buy-now-pay-later-bnpl-loan-impact-my-credit-scores-en-2117/).",
    "* **Assumptions:** no new purchases or late fees. Interest is added monthly; most real cards add it daily, which costs slightly more. "
    "Minimum payment formulas vary by card. The pay-later late fee, the two-card example, and the car loan rates are made-up examples.",
]
display(Markdown("\n".join(lines)))
""")
nb.write(sys.argv[1])
