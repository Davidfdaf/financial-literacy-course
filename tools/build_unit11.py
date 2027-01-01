"""Generates Topics/unit_11_accounts_and_taxes.ipynb."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nbtools import Notebook, SETUP_CODE, colab_badge

FILE = "unit_11_accounts_and_taxes.ipynb"
nb = Notebook()

nb.md(rf"""
# Unit 11: Where should your investments live?

{colab_badge(FILE)}

**In this notebook you will:**
1. Learn the difference between an **account** and an **investment**
2. See how much free money an employer match is worth
3. Compare Roth, Traditional and regular accounts after 40 years
4. Test what a teenager's summer-job money could become
5. Find out how selling an investment is taxed
6. Decide which accounts to use, and in what order

Run the **Setup** cell first, then move the sliders in ✏️ **YOUR NUMBERS**.
""")
nb.md("## Setup\nRun this cell first. You don't need to change it.")
nb.code(SETUP_CODE)
nb.md(r"""
## Where this fits: the Money Steps
This unit covers **step 3, get the full employer match**, and **step 6, invest for retirement**. Unit 10 was about *what* to buy. This one is about *where* to keep it.
""")
nb.code(r"""
edu_course.show_money_steps(highlight=[3, 6])
""")
nb.md(r"""
## The question
You earned \$2,000 at a summer job and want to invest some of it. Two apps offer you an account. One says "Roth IRA" and the other says "brokerage." You could buy the **same fund** in either one. Does it matter which you pick?

Some key words:
* **Account:** a container that holds money and investments. The type of account decides how you're taxed.
* **Investment:** what goes inside the container, such as an index fund.
* **401(k) or 403(b):** a retirement account you get through a job.
* **IRA:** a retirement account you open yourself. You need income from working.
* **Traditional:** skip the tax now, and pay it when you take the money out.
* **Roth:** pay the tax now, and pay none later if you follow the rules.
* **Brokerage account:** a regular investing account. No special tax break, and no limits on when you use the money.
* **Capital gain:** the profit when you sell something for more than you paid.
""")
nb.md(r"""
## Predict first
Double-click this cell, type your guesses, then press Shift + Enter.

1. True or false: "A Roth IRA is an investment." **My guess: \_\_\_\_**
2. Your tax rate is the same now and in retirement. Which leaves you more to spend, Roth or Traditional? **My guess: \_\_\_\_**
3. You invest \$2,000 a year from age 15 through 18, then stop. What is it worth at 65, in today's dollars? **My guess: \$\_\_\_\_**
4. Which saves you more: a \$1,000 tax deduction or a \$1,000 tax credit? **My guess: \_\_\_\_**
""")

nb.md("## Part 1: The container and what's inside\nThink of a lunchbox and a sandwich. The account is the lunchbox. The investment is the sandwich.")
nb.code(r"""
L, ROTH, TRUMP = FACTS["account_limits"], FACTS["roth_ira_rules"], FACTS["trump_accounts"]
display(Markdown(f'''
| Account | Who can use it | Tax deal | Most you can add ({L["year"]}) | Getting money out |
|---|---|---|---|---|
| **401(k) / 403(b)** | Workers whose job offers one | Traditional or Roth | {money(L["workplace"])} from you, **plus** any match | Meant for retirement. Before 59½ there's usually tax and a 10% penalty |
| **Traditional IRA** | Anyone with work income | Often no tax now, taxed later | {money(L["ira"])} across all your IRAs | Same as above, with some exceptions |
| **Roth IRA** | Anyone with work income, up to an income limit | Taxed now, tax-free later | (shared with the line above) | What you **put in** can come out anytime. **Growth** has rules |
| **HSA** | People with certain high-deductible health plans | No tax going in, growing, **or** coming out for medical costs | {money(L["hsa_self_only"])} for one person | Medical costs anytime |
| **529** | Anyone saving for education | Growth is tax-free for education, including many trade programs | Varies by state | Other uses: tax and a penalty on growth |
| **Trump Account** | Children under 18 with a Social Security number | Growth isn't taxed until it comes out | {money(TRUMP["yearly_limit"])} | Generally not before the year you turn 18, then IRA rules |
| **Brokerage** | Anyone (under 18 needs an adult) | No special deal: dividends and gains can be taxed | No limit | Anytime |

* IRA contributions can't be more than what you **earned from working** that year. Earn \\$1,200, and \\$1,200 is the most you can add.
* Roth IRA growth comes out tax-free after age 59½, if you first put money in a Roth IRA at least {ROTH["years"]} tax years ago. Up to {money(ROTH["first_home_lifetime"])} can also go toward a first home.
* Single people earning more than {money(L["roth_phaseout_single"][0])} can add less to a Roth IRA, and nothing directly above {money(L["roth_phaseout_single"][1])}.
* Babies born {TRUMP["seed_birth_years"][0]}–{TRUMP["seed_birth_years"][1]} who are U.S. citizens can get {money(TRUMP["seed"])} from the government in a Trump Account, but an adult has to ask for it. You may have a little brother, sister or cousin who qualifies.
* Leftover 529 money can sometimes move to a Roth IRA for the same person, if the account has been open more than 15 years.
'''))
""")
nb.md(r"""
### Account or investment?
Decide for each one, then open the answers.

1. An S&P 500 index fund  2. A Roth IRA  3. A 401(k)  4. A bond fund  5. A share of a shoe company  6. An HSA

<details><summary><b>Click for answers</b></summary>

**Accounts:** 2, 3 and 6. **Investments:** 1, 4 and 5.

**Common mistake:** some people put money in an IRA and never choose an investment. The money just sits there as cash. Opening the account is step one. **Buying something inside it is step two.**
</details>
""")

nb.md(r"""
## Part 2: The employer match
Many employers add money when you do. A common deal is "50% of the first 6% of your pay."

### ✏️ YOUR NUMBERS
""")
nb.code(r"""
salary = widgets.IntSlider(value=42_000, min=15_000, max=150_000, step=1_000, description="Yearly pay ($)", **SLIDER)
contribute = widgets.IntSlider(value=3, min=0, max=15, description="You contribute (% of pay)", **SLIDER)
match_rate = widgets.Dropdown(options=[("25 cents per $1", 0.25), ("50 cents per $1", 0.5), ("$1 per $1", 1.0)], value=0.5, description="Employer adds", **SLIDER)
match_cap = widgets.IntSlider(value=6, min=1, max=10, description="...on the first (% of pay)", **SLIDER)
state = widgets.Dropdown(options=[(s.name, code) for code, s in P.states.items()], value="ME", description="State", **SLIDER)
match_controls = dict(salary=salary, contribute=contribute, match_rate=match_rate, match_cap=match_cap, state=state)
display(widgets.VBox(list(match_controls.values())))

def whole(x):
    '''Like money(), but always whole dollars, so zero shows as $0.'''
    return f"\\${x:,.0f}"

def paycheck_cost(salary, saved, state):
    '''How much take-home pay falls when you save this much in a Traditional 401(k).'''
    return edu_tax.tax_return(salary, state=state, p=P)["take_home"] - edu_tax.tax_return(salary, pretax_401k=saved, state=state, p=P)["take_home"]

def part2_match(salary, contribute, match_rate, match_cap, state):
    saved = [edu_finance.employer_match(salary, c / 100, match_rate, match_cap / 100) for c in range(16)]
    you, boss = [m["you"] for m in saved], [m["employer"] for m in saved]
    fig, ax = plt.subplots(figsize=(11, 4.6))
    bars = [*ax.bar(range(16), you, color=SERIES[0]), *ax.bar(range(16), boss, bottom=you, color=SERIES[2])]
    for bar in bars:
        if round(bar.get_x() + bar.get_width() / 2) != contribute:
            bar.set_alpha(0.35)
    total = you[contribute] + boss[contribute]
    ax.text(contribute, total, whole(total), ha="center", va="bottom", fontweight="bold")
    ax.yaxis.set_major_formatter(dollars)
    ax.set_xticks(range(16), [f"{c}%" for c in range(16)])
    ax.set_ylim(0, (you[-1] + boss[-1]) * 1.1)
    ax.grid(axis="x", visible=False)
    ax.set_xlabel("Share of pay you contribute")
    ax.set_title("Money added to your 401(k) in one year", loc="left", fontweight="bold")
    ax.legend([plt.Rectangle((0, 0), 1, 1, color=SERIES[0]), plt.Rectangle((0, 0), 1, 1, color=SERIES[2])], ["You", "Employer"], frameon=False, loc="upper left")
    plt.tight_layout()
    plt.show()
    m = saved[contribute]
    missed = m["most_available"] - m["employer"]
    text = f"You add **{whole(m['you'])}** and your employer adds **{whole(m['employer'])}**. "
    if contribute:
        text += f"Because Traditional 401(k) money skips income tax for now, your take-home pay falls by only about **{whole(paycheck_cost(salary, m['you'], state))}** for the year. "
    text += (f"\n\n⚠️ You're leaving **{whole(missed)} of free money** behind every year. Contribute {match_cap}% to get it all." if missed > 0.5
             else "\n\n✅ You're getting the full match.")
    display(Markdown(text))

display(widgets.interactive_output(part2_match, match_controls))
""")
nb.code(r"""
SM = FACTS["savers_match"]
display(Markdown(f'''
**Is a match really a 50% or 100% return?** Yes, on the day it goes in, because \\$1 becomes \\$1.50 or \\$2. It happens once for each dollar you add, not every year.

**Vesting:** your own money is always yours. The employer's part may take time to become yours. For example, a plan might let you keep none of the match if you leave before 3 years, and all of it after. **Ask about vesting before you quit a job.**

**New in {SM["year"]}, the Saver's Match:** the government adds up to {SM["rate"]:.0%} of the first {whole(SM["max_contribution"])} you save for retirement, so as much as **{whole(SM["max_match"])}** a year. A single person gets the full match with income up to {whole(SM["full_match_income_single"])}, and it shrinks to zero at {whole(SM["no_match_income_single"])}. You must be at least 18, **not** a full-time student, and **not** claimed as a dependent, so most of you will have to wait. Remember it for your first full-time job ([IRS]({SM["url"]})).
'''))
""")

nb.md(r"""
## Part 3: Roth, Traditional, or regular?
Start with the **same slice of your pay**, before tax. All three accounts own the same fund.

* **Traditional:** the whole slice goes in. You pay tax on everything you take out.
* **Roth:** you pay tax first, so less goes in. You take it out tax-free.
* **Brokerage:** you pay tax first, pay some tax along the way, and pay tax on the gain when you sell.
""")
nb.code(r"""
RATES = [(f"{r:.0%}", r) for r in [0.0] + [rate for _, rate in P.brackets]]
slice_ = widgets.IntSlider(value=3_000, min=500, max=20_000, step=500, description="Pay set aside each year, before tax ($)", **SLIDER)
acct_years = widgets.IntSlider(value=40, min=1, max=50, description="Years", **SLIDER)
tax_now = widgets.Dropdown(options=RATES, value=0.12, description="Your income tax rate now", **SLIDER)
tax_later = widgets.Dropdown(options=RATES, value=0.22, description="Your income tax rate in retirement", **SLIDER)
gains_rate = widgets.Dropdown(options=[(f"{r:.0%}", r) for _, r in P.capital_gains], value=0.15, description="Brokerage: tax on gains and dividends", **SLIDER)
dividend = widgets.FloatSlider(value=1.5, min=0, max=5, step=0.5, description="Brokerage: dividends each year (%)", **SLIDER)
turnover = widgets.IntSlider(value=5, min=0, max=100, step=5, description="Brokerage: share sold and rebought yearly (%)", **SLIDER)
account_controls = dict(slice_=slice_, acct_years=acct_years, tax_now=tax_now, tax_later=tax_later, gains_rate=gains_rate, dividend=dividend, turnover=turnover)
for w in account_controls.values():
    w.style, w.layout = {"description_width": "300px"}, widgets.Layout(width="620px")
display(widgets.VBox(list(account_controls.values())))

def accounts(slice_, acct_years, tax_now, tax_later, gains_rate, dividend, turnover):
    return edu_finance.compare_accounts(slice_, acct_years, tax_now, tax_later, dividend_yield=dividend / 100, turnover=turnover / 100,
                                        dividend_tax=gains_rate, gains_tax=gains_rate)

def part3_accounts(**k):
    result = accounts(**k)
    fig, ax = plt.subplots(figsize=(11, 3.6))
    names = {"Roth": "Roth", "Traditional": "Traditional", "Taxable": "Brokerage"}
    ax.barh(list(names.values()), [result[n] for n in names], color=[SERIES[2], SERIES[0], SERIES[1]], height=0.6)
    for i, n in enumerate(names):
        ax.text(result[n], i, f"  {whole(result[n])}", va="center", fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlim(0, max(result.values()) * 1.18)
    ax.xaxis.set_major_formatter(dollars)
    ax.grid(axis="y", visible=False)
    ax.set_title(f"What you can spend after {k['acct_years']} year{'s' if k['acct_years'] > 1 else ''}, after all taxes", loc="left", fontweight="bold")
    fig.text(0.01, -0.04, "Today's dollars. Assumes a steady 6% a year after inflation and 2.5% inflation. Real returns bounce around. Leaves out state tax.", fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()
    roth, trad = result["Roth"], result["Traditional"]
    if abs(roth - trad) < 1:
        verdict = "**Roth and Traditional tie exactly**, because your tax rate is the same now and later."
    elif roth > trad:
        verdict = f"**Roth wins by {whole(roth - trad)}**, because your tax rate is lower now than it will be later."
    else:
        verdict = f"**Traditional wins by {whole(trad - roth)}**, because your tax rate is higher now than it will be later."
    display(Markdown(verdict))

display(widgets.interactive_output(part3_accounts, account_controls))
""")
nb.md(r"""
**Try it:** set both tax rates to 22%. Surprised? Paying 22% of a small amount now, or 22% of a big amount later, leaves you the same.

**The rule of thumb**
* **Low tax rate now, higher later → Roth.** That describes most teenagers and many people early in their careers.
* **High tax rate now, lower later → Traditional.** That can describe people in their highest-earning years.
* **Not sure? Use some of both.** Nobody knows future tax rates.

**Two honest details**
* In retirement, part of your Traditional money may fall in the 0%, 10% and 12% layers (Unit 1A). So the rate that matters later is often **lower** than your top bracket.
* A brokerage account can come close to a Roth if your gains are taxed at 0%. It's also the most flexible. It's not a bad account; it just has no special tax break.
""")

nb.md(r"""
## Part 4: The summer-job Roth
If you're under 18, an adult can open a **custodial Roth IRA** for you. They manage it until you reach adulthood (the age depends on your state), but the money is yours.

**The rule:** you need income from real work, and can't add more than you earned. Babysitting and mowing lawns count, but keep records. An allowance doesn't count. The dollars don't have to be the same ones you earned: a parent or grandparent can put in a matching gift, up to what you made.
""")
nb.code(r"""
stocks = edu_data.stock_history()
earned = widgets.IntSlider(value=4_000, min=0, max=15_000, step=250, description="You earn each year ($)", **SLIDER)
invest = widgets.IntSlider(value=2_000, min=0, max=10_000, step=250, description="You'd like to invest each year ($)", **SLIDER)
start_age = widgets.IntSlider(value=15, min=13, max=22, description="Starting age", **SLIDER)
teen_years = widgets.IntSlider(value=4, min=1, max=10, description="Number of years", **SLIDER)
teen_controls = dict(earned=earned, invest=invest, start_age=start_age, teen_years=teen_years)
display(widgets.VBox(list(teen_controls.values())))

def teen_roth(earned, invest, start_age, teen_years, delay=0):
    '''(amount allowed each year, value at 65 for every starting month in history)'''
    allowed = min(earned, invest, L["ira"])
    wait = 65 - start_age - delay - teen_years
    return allowed, edu_finance.replay_history(stocks, edu_finance.monthly_plan(0, teen_years, wait, allowed / 12))

def part4_teen(earned, invest, start_age, teen_years):
    allowed, now = teen_roth(earned, invest, start_age, teen_years)
    if allowed < invest:
        why = "you can't add more than you earn" if earned <= L["ira"] else f"{whole(L['ira'])} is the yearly limit"
        display(Markdown(f"ℹ️ You can add **{whole(allowed)}** a year, because {why}."))
    if allowed == 0:
        display(Markdown("Set both dollar sliders above zero to see the chart."))
        return
    _, later = teen_roth(earned, invest, start_age, teen_years, delay=10)
    put_in = allowed * teen_years
    fig, (ax, bars) = plt.subplots(1, 2, figsize=(13, 4.6), gridspec_kw={"width_ratios": [1.5, 1]})
    values = [put_in, now.quantile(0.1), now.median(), now.quantile(0.9)]
    labels = ["You put in", "Unlucky (1 in 10 did worse)", "Middle result", "Lucky (1 in 10 did better)"]
    ax.barh(labels, values, color=["#b5b5b5", SERIES[1], SERIES[0], SERIES[2]], height=0.6)
    for i, v in enumerate(values):
        ax.text(v, i, f"  {whole(v)}", va="center", fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlim(0, max(values) * 1.22)
    ax.xaxis.set_major_formatter(kdollars)
    ax.grid(axis="y", visible=False)
    ax.set_title(f"{whole(allowed)} a year for {teen_years} year{'s' if teen_years > 1 else ''}, starting at {start_age}: value at 65", loc="left", fontweight="bold", fontsize=11)
    compare = [now.median(), later.median()]
    bars.bar([f"Start at {start_age}", f"Start at {start_age + 10}"], compare, color=[SERIES[0], SERIES[3]], width=0.55)
    for i, v in enumerate(compare):
        bars.text(i, v, whole(v), ha="center", va="bottom", fontweight="bold")
    bars.set_ylim(0, max(compare) * 1.15)
    bars.yaxis.set_major_formatter(kdollars)
    bars.grid(axis="x", visible=False)
    bars.set_title("Same plan, 10 years later (middle result)", loc="left", fontweight="bold", fontsize=11)
    fig.text(0.01, -0.03, f"Today's dollars, U.S. stocks, every starting month since {stocks.index[0]:%Y}. Starting months overlap. No fund fees. History may not repeat.", fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()
    display(Markdown(f"You'd put in **{whole(put_in)}**, and the middle result at 65 is **{whole(now.median())}** in today's buying power. In a Roth IRA, no income tax is due on that if you follow the rules."))

display(widgets.interactive_output(part4_teen, teen_controls))
""")
nb.md(r"""
**Why Roth when you're young?** Many teens earn so little that they owe **no federal income tax**. So they pay 0% going in and 0% coming out.

**Is it realistic?** Not for everyone. If your family needs your paycheck, or you're saving for a car to get to work, that comes first. Even \$100 is a real start. You can also take out what you **put in** (not the growth) at any time without tax or penalty.
""")

nb.md(r"""
## Part 5: How is selling taxed?
In a brokerage account, you owe tax when you **sell for a profit**. A price that went up but hasn't been sold isn't taxed yet. How long you held it matters:

* **Short-term:** held one year or less. Taxed like wages.
* **Long-term:** held **more than** one year. Taxed at lower rates, and sometimes 0%.
""")
nb.code(r"""
wages = widgets.IntSlider(value=45_000, min=0, max=300_000, step=1_000, description="Wages this year ($)", **SLIDER)
gain = widgets.IntSlider(value=5_000, min=0, max=100_000, step=500, description="Profit when you sell ($)", **SLIDER)
display(widgets.VBox([wages, gain]))

def part5_sale(wages, gain):
    taxes = [edu_tax.tax_on_sale(wages, gain, long_term, P) for long_term in (False, True)]
    fig, ax = plt.subplots(figsize=(11, 2.8))
    labels = ["Held 1 year or less", "Held more than 1 year"]
    ax.barh(labels, taxes, color=[SERIES[1], SERIES[0]], height=0.55)
    for i, t in enumerate(taxes):
        ax.text(t, i, f"  {whole(t)}" + (f" ({t / gain:.0%} of the profit)" if gain else ""), va="center", fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlim(0, max(max(taxes) * 1.35, 1))
    ax.xaxis.set_major_formatter(dollars)
    ax.grid(axis="y", visible=False)
    ax.set_title(f"Federal tax on a {whole(gain)} profit", loc="left", fontweight="bold")
    plt.tight_layout()
    plt.show()
    text = f"Waiting until you've held it more than a year saves **{whole(taxes[0] - taxes[1])}**."
    if gain and taxes[1] == 0:
        text += " Your long-term profit falls in the **0% bracket**."
    display(Markdown(text))

display(widgets.interactive_output(part5_sale, dict(wages=wages, gain=gain)))
zero_top = P.capital_gains[1][0]
display(Markdown(f'''
* **The 0% bracket is real.** In {P.year}, a single person pays 0% federal tax on long-term gains until their taxable income passes {whole(zero_top)}. With only wages and the standard deduction, that's about {whole(zero_top + P.standard_deduction)} of total income.
* **If a parent claims you,** this chart doesn't fit you. You get a smaller standard deduction, and investment income above {whole(P.kiddie_threshold)} is taxed at your **parents'** rate. This is called the **kiddie tax**.
* **Dividends** are taxed in the year you get them, even if you reinvest them. Most from ordinary stock funds get the lower long-term rates.
* **States have their own rules.** Maine taxes these gains like other income. New Hampshire doesn't tax them.
* **Inside an IRA or 401(k), none of this happens.** You can sell and switch funds without tax.
* **Don't let taxes run everything.** Holding a bad investment just to save on tax can cost more than the tax.
'''))
""")

nb.md(r"""
## Part 6: Deductions and credits
* A **deduction** lowers the **income** that gets taxed.
* A **credit** lowers the **tax** itself.

The chart shows what \$1,000 of each saves someone, depending on their pay.
""")
nb.code(r"""
def part6_chart():
    pay = list(range(0, 250_001, 1_000))
    worth = [edu_tax.deduction_and_credit_value(w, 1_000, P) for w in pay]
    fig, ax = plt.subplots(figsize=(11, 4.3))
    ax.plot(pay, [w["credit"] for w in worth], color=SERIES[2], linewidth=2.6, label="\\$1,000 credit")
    ax.plot(pay, [w["deduction"] for w in worth], color=SERIES[0], linewidth=2.6, label="\\$1,000 deduction")
    ax.yaxis.set_major_formatter(dollars)
    ax.xaxis.set_major_formatter(kdollars)
    ax.set_ylim(0, 1_120)
    ax.set_xlim(0, pay[-1])
    ax.set_xlabel("Yearly wages (single, standard deduction)")
    ax.set_title("Federal income tax saved", loc="left", fontweight="bold")
    ax.legend(frameon=False, loc="center right")
    plt.tight_layout()
    plt.show()

part6_chart()
EC, CTC, IT = FACTS["education_credit"], FACTS["child_tax_credit"], FACTS["itemized_share"]
display(Markdown(f'''
* **A credit is worth more** once you owe tax. A deduction saves you only your tax rate: at 22%, \\$1,000 off your income saves \\$220.
* **Notice the left side.** If you owe no income tax, an ordinary credit saves you nothing. A **refundable** credit is different: you can get money back even if you owe zero. That's why very low-income workers should still file.
* **Credits worth knowing:** the American Opportunity credit for college (up to {whole(EC["maximum"])} a year, {EC["refundable_share"]:.0%} of it refundable), the Earned Income credit for lower-paid workers, and the Child Tax credit (up to {whole(CTC["maximum"])} per child in {CTC["year"]}).
* **Standard or itemized?** You can take one flat deduction ({whole(P.standard_deduction)} if single in {P.year}) or list your actual ones. About {IT["before"]:.0%} of tax returns listed them in {IT["before_year"]}, and only about {IT["after"]:.0%} in {IT["after_year"]}, after the flat amount nearly doubled ([USAFacts]({IT["url"]})). So "it's tax-deductible" often saves people nothing extra.
* **Some deductions don't need a list.** Traditional IRA and HSA contributions and some student loan interest come off your income first. What's left is called **adjusted gross income (AGI)**.
'''))
""")

nb.md(r"""
## Part 7: What order?
A common order, which follows the Money Steps:

1. **401(k), up to the full match.** Nothing else pays you 50% or 100% on day one.
2. **Pay off high-interest debt**, then build your emergency fund.
3. **HSA**, if you have the right kind of health plan, and **Roth IRA** (or Traditional, if your tax rate is high now).
4. **More in the 401(k)**, until you reach about 15% of your pay.
5. **Brokerage account** for goals before retirement, or if you've filled the others.

This is a guide, not a law. A 401(k) with expensive funds, or a goal that's three years away, can change the order.

### What would you tell them?
1. **Ava, 16,** earned \$1,800 scooping ice cream. She already has \$600 in savings.
2. **Marcus, 22,** has his first full-time job. The match is \$1 per \$1 on the first 4%. He owes \$2,500 on a card at 24%.
3. **Jo, 24,** wants to buy a house in three years and has \$8,000 saved for it.
4. **Sam, 19,** mows lawns and made \$6,000 after expenses. No employer, no 401(k).

<details><summary><b>Click for ideas</b></summary>

* **Ava:** a custodial Roth IRA is a good fit for money she won't need soon. She can add up to \$1,800, but any amount is fine. She pays little or no income tax now.
* **Marcus:** contribute 4% to get the full match, then attack the card with everything else. Paying off a 24% card is like earning 24% for sure.
* **Jo:** this isn't retirement money, and three years is short for stocks (Unit 9). High-yield savings, a CD or T-bills fit better (Unit 3).
* **Sam:** self-employment income counts, so a Roth IRA works. Sam should set aside money for self-employment tax first (Unit 1B).
</details>
""")

nb.md("## What did we find?\nThe cell below writes a summary from **your** numbers.")
nb.code(r"""
def summary(salary, contribute, match_rate, match_cap, state, earned, invest, start_age, teen_years, **k):
    m, result = edu_finance.employer_match(salary, contribute / 100, match_rate, match_cap / 100), accounts(**k)
    allowed, now = teen_roth(earned, invest, start_age, teen_years)
    display(Markdown(
        f"* Saving {contribute}% of {whole(salary)} gets you **{whole(m['employer'])}** a year from your employer, out of a possible {whole(m['most_available'])}.\n"
        f"* Setting aside {whole(k['slice_'])} of pay a year for {k['acct_years']} year{'s' if k['acct_years'] > 1 else ''} leaves **{whole(result['Roth'])}** in a Roth, **{whole(result['Traditional'])}** in a Traditional account, and **{whole(result['Taxable'])}** in a brokerage account, after tax.\n"
        f"* Investing {whole(allowed)} a year for {teen_years} year{'s' if teen_years > 1 else ''} from age {start_age} had a middle result of **{whole(now.median())}** at 65."))

display(widgets.interactive_output(summary, dict(**match_controls, **account_controls, **teen_controls)))
""")
nb.md(r"""
**Big ideas**
* **An account isn't an investment.** Open the account, then choose what goes in it.
* **Get the full match first.** It's part of your pay.
* **Roth when your tax rate is low, Traditional when it's high.** If the rates are equal, they tie.
* **Hold for more than a year** before selling in a brokerage account, when you can.
* **A credit beats a deduction** of the same size, if you owe the tax.

Look back at your predictions. How close were you?
""")
nb.md(r"""
## Try this
1. In Part 2, find the contribution that gets the full match at \$1 per \$1 on the first 4%. How much does it lower your take-home pay?
2. In Part 3, set the tax now to 24% and later to 12%. Which wins? Who might this describe?
3. In Part 3, set the tax on gains to 0%. How close does the brokerage account get to the Roth? Why?
4. In Part 5, keep the profit at \$5,000. What is the highest pay where the long-term tax is still \$0?

**For your plan:** list the accounts your persona will use, in order, with a dollar amount or percentage for each. Say whether you chose Roth or Traditional, and why.

**Exit ticket:** a friend says, *"I already have an investment. It's called a Roth IRA."* What would you ask them next?
""")
nb.md(r"""
## Go deeper (optional)
### What does frequent selling cost in taxes?
\$1,000 a year for 30 years in a brokerage account. Everyone owns the same investments and earns the same return before tax. Only the selling differs.
""")
nb.code(r"""
def part8_drag():
    styles = {"Never sells until the end": dict(turnover=0),
              "Sells 20% a year (held over a year)": dict(turnover=0.2),
              "Sells it all once a year (held over a year)": dict(turnover=1.0),
              "Sells it all within a year (22% bracket)": dict(turnover=1.0, gains_tax=0.22)}
    values = [edu_finance.taxable_account(1_000, 30, final_tax=0.15 if "gains_tax" not in s else 0.22, **s) for s in styles.values()]
    fig, ax = plt.subplots(figsize=(11, 3.4))
    ax.barh(list(styles), values, color=[SERIES[0], SERIES[2], SERIES[3], SERIES[1]], height=0.6)
    for i, v in enumerate(values):
        ax.text(v, i, f"  {whole(v)}" + (f" ({v / values[0] - 1:.0%})" if i else ""), va="center", fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlim(0, max(values) * 1.22)
    ax.xaxis.set_major_formatter(dollars)
    ax.grid(axis="y", visible=False)
    ax.set_title("After-tax value in today's dollars", loc="left", fontweight="bold")
    fig.text(0.01, -0.04, "6% a year after inflation, 2.5% inflation, 1.5% dividends taxed at 15%, long-term gains taxed at 15%.", fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()

part8_drag()
""")
nb.md(r"""
Waiting to sell lets money you'd owe in tax keep growing. This is called **deferring** the tax.

**A hidden cost:** taxes ignore inflation. If prices rise 2.5% and your investment rises 2.5%, you can't buy anything more, but you can still owe tax on the "gain."

**Step-up at death:** when someone dies, the cost of their investments is usually reset to the current value for whoever inherits them. The gain up to then is never taxed as income. People disagree about whether that's fair.

### Why maxing out favors Roth
The yearly limit is the same for both kinds. But \$7,500 in a Roth is already taxed, while part of \$7,500 in a Traditional IRA belongs to the government later. If you fill your account to the limit, the Roth shelters more of **your** money.

### If you work for yourself
Besides an IRA, self-employed people can use a **SEP IRA** or a **Solo 401(k)**. A SEP is limited to about 20% of your profit, after taking off half of self-employment tax. A Solo 401(k) usually allows more at lower incomes.
""")
nb.code(r"""
for profit in (6_000, 25_000, 60_000):
    half = edu_tax.self_employment_tax(profit, P)["deductible_half"]
    print(f"${profit:,} profit: a SEP allows about ${0.2 * (profit - half):,.0f}")
""")
nb.md(r"""
### Change the code (Tier 2)
Change the people or add your own, then run the cell.
""")
nb.code(r"""
# name: (tax rate now, tax rate in retirement)
PEOPLE = {"Teen worker": (0.00, 0.12), "New teacher": (0.12, 0.12), "Surgeon": (0.35, 0.22)}
PAY_SET_ASIDE, YEARS = 3_000, 30

for name, (now, later) in PEOPLE.items():
    r = edu_finance.compare_accounts(PAY_SET_ASIDE, YEARS, now, later)
    best = "tie" if abs(r["Roth"] - r["Traditional"]) < 1 else max(("Roth", "Traditional"), key=r.get)
    print(f"{name:12} Roth ${r['Roth']:,.0f}   Traditional ${r['Traditional']:,.0f}   Better: {best}")
""")
nb.code(r"""
# Notes and sources: written from the data files, so they update when the data does
lines = [
    "---",
    "**Notes and sources**",
    f"* **Tax rates:** {P.year} federal rates for a single filer, {P.references['irs_rev_proc']} and [IRS Topic 409](https://www.irs.gov/taxtopics/tc409). **Contribution limits:** {L['year']}, [{L['source']}]({L['url']}) and [{L['hsa_source']}]({L['hsa_url']}).",
    f"* **Account rules:** [{ROTH['source']}]({ROTH['url']}), [{TRUMP['source']}]({TRUMP['url']}), [{SM['source']}]({SM['url']}). **Credits and 529 plans:** [{EC['source']}]({EC['url']}), [{CTC['source']}]({CTC['url']}).",
    f"* **Who itemizes:** [{IT['source']}]({IT['url']}).",
    f"* **Stock history (Part 4):** Robert Shiller, [Yale online data](http://www.econ.yale.edu/~shiller/data.htm), {stocks.index[0]:%Y}–{stocks.index[-1]:%Y}, after inflation with dividends reinvested.",
    "* **Brokerage model:** tax is charged on gains before inflation is removed, the way the real tax works, using one average cost for the whole account. Results are then shown in today's dollars.",
    "* **Left out:** state tax in Parts 3, 5 and 6, and the extra 3.8% tax on investment income at high incomes. Parts 3 and 4 use today's rules for the whole period, and tax laws will change.",
    "* This is for learning, not personal tax advice. Free tax help: [IRS VITA](https://www.irs.gov/individuals/free-tax-return-preparation-for-qualifying-taxpayers).",
]
display(Markdown("\n".join(lines)))
""")
nb.write(sys.argv[1])
