"""Generates Topics/unit_06_scams_and_fraud.ipynb."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nbtools import Notebook, SETUP_CODE, colab_badge

FILE = "unit_06_scams_and_fraud.ipynb"
nb = Notebook()

nb.md(rf"""
# Unit 6: Could you get scammed?

{colab_badge(FILE)}

**In this notebook you will:**
1. Find out who really loses money to scams
2. Sort real messages from fake ones
3. Watch a fake check empty a bank account
4. Test whether a "guaranteed" return is even possible
5. Make a plan for what to do if it happens to you or a friend

Run the **Setup** cell first, then move the sliders in ✏️ **YOUR NUMBERS**.
""")
nb.md("## Setup\nRun this cell first. You don't need to change it.")
nb.code(SETUP_CODE)
nb.md(r"""
## Where this fits: the Money Steps
Protecting your money isn't one step. One bad afternoon can undo **any** of them.
""")
nb.code(r"""
edu_course.show_money_steps()
""")
nb.md(r"""
## The question
You get a DM: *"Hi! We saw your profile. Work from home, \$35 an hour, no experience needed. Can you start today?"* You need a job. What do you do next?

Some key words:
* **Scam or fraud:** tricking someone out of money or information.
* **Phishing:** a fake message that pretends to be from a company or person you trust.
* **Imposter scam:** someone pretends to be your bank, the government, a business, or a friend.
* **Identity theft:** someone uses your personal information to open accounts or spend money as you.
* **Credit freeze:** a free lock on your credit report, so nobody can open new credit in your name.
* **Two-factor authentication (2FA):** logging in takes your password **and** a second proof, such as a code.
""")
nb.md(r"""
## Predict first
Double-click this cell, type your guesses, then press Shift + Enter.

1. True or false: "Only old people fall for scams." **My guess: \_\_\_\_**
2. When a teenager reports a scam to the government, how often did they lose money? **My guess: \_\_\_\_%**
3. Your bank shows a deposited check in your balance. Does that mean the check is good? **My guess: \_\_\_\_**
4. Which way of paying makes it hardest to get your money back? **My guess: \_\_\_\_**
""")

nb.md(r"""
## Part 1: Who loses money?
These are reports that people sent to the Federal Trade Commission (FTC), the agency that tracks scams.
""")
nb.code(r"""
FR, SM = FACTS["fraud"], FACTS["social_media_scams"]

def part1_age():
    fig, (ax, bars) = plt.subplots(1, 2, figsize=(13, 4.6))
    ages, spots = FR["ages"], range(len(FR["ages"]))
    for plot, values, title, label in [(ax, FR["age_loss_share"], "Share of reports where money was lost", lambda v: f"{v:.0%}"),
                                       (bars, FR["age_median_loss"], "Middle amount lost, when money was lost", money)]:
        plot.barh(spots, values, color=[SERIES[1]] * 2 + [SERIES[0]] * 6, height=0.65)
        for i, v in enumerate(values):
            plot.text(v, i, f" {label(v)}", va="center", fontweight="bold")
        plot.set_yticks(spots, ages)
        plot.invert_yaxis()
        plot.set_xlim(0, max(values) * 1.18)
        plot.grid(axis="y", visible=False)
        plot.set_title(title, loc="left", fontweight="bold", fontsize=11)
    ax.xaxis.set_major_formatter(percent)
    bars.xaxis.set_major_formatter(dollars)
    plt.tight_layout()
    plt.show()

part1_age()
display(Markdown(f'''
* **Young people lost money more often.** People 19 and under lost money in **{FR["age_loss_share"][0]:.0%}** of their reports. People 80 and over did in {FR["age_loss_share"][-1]:.0%}.
* **Older people lost more each time,** partly because they have more savings to lose.
* **Be careful with these numbers.** They only count people who **reported**, and many people never do, often because they feel embarrassed. Young people might only bother to report when they've lost money. So this can't tell us exactly how likely you are to be scammed. It does show that scams hit every age.

Scammers are professionals who do this all day. Falling for one doesn't mean you're stupid.
'''))
""")
nb.md("### How do they reach you, and how do they want to be paid?")
nb.code(r"""
def part1_methods():
    fig, (ax, bars) = plt.subplots(1, 2, figsize=(13, 4.6))
    contact = {k: v[1] for k, v in FR["contact"].items()}
    paid = {k: v[1] for k, v in FR["payment"].items()}
    ax.barh(list(contact), list(contact.values()), color=SERIES[0], height=0.65)
    for i, v in enumerate(contact.values()):
        ax.text(v, i, f" {v:.0%}", va="center", fontweight="bold")
    ax.xaxis.set_major_formatter(percent)
    ax.set_title("Share of reports that lost money, by first contact", loc="left", fontweight="bold", fontsize=11)
    bars.barh(list(paid), list(paid.values()), color=SERIES[1], height=0.65)
    for i, v in enumerate(paid.values()):
        bars.text(v, i, f" \\${v:,.0f} million", va="center", fontweight="bold")
    bars.set_xticks([])
    bars.set_title("Total reported lost, by way of paying", loc="left", fontweight="bold", fontsize=11)
    for plot, values in ((ax, contact), (bars, paid)):
        plot.invert_yaxis()
        plot.grid(axis="y", visible=False)
        plot.set_xlim(0, max(values.values()) * 1.28)
    plt.tight_layout()
    plt.show()

part1_methods()
display(Markdown(f'''
* **Social media is risky.** When contact started there, {FR["contact"]["Social media"][1]:.0%} of reports involved a loss. In {SM["year"]}, **{SM["share_18_29"]:.0%}** of people 18 to 29 who lost money said it began on social media ([FTC]({SM["url"]})).
* **Scammers like payments that are hard to undo.** Bank transfers and cryptocurrency cost people the most. More reports mention credit cards, but far less money was lost that way.
* **The costliest types:** the middle loss was **{money(FR["investment_scams"][3])}** for investment scams and **{money(FR["job_scams"][3])}** for job and business scams.
'''))
""")

nb.md(r"""
## Part 2: Real, scam, or check first?
Pick a message, choose your answer, and read the explanation. All of these are made up, but each one copies a common pattern.

### ✏️ YOUR TURN
""")
nb.code(r"""
SCAM, CHECK, REAL = "Scam", "Check another way first", "Looks real"
MESSAGES = {
    "1. Job DM": ('"You\'re hired! $35 an hour from home, no interview needed. We\'ll mail you a check for a laptop. Deposit it, keep $300, and send the rest to our supplier."', SCAM,
        "No interview, and a check where you send part back. That's a **fake check scam** (see Part 3). Real employers don't pay you and ask for some of it back."),
    "2. Text from your bank": ('"Did you spend $43.10 at GAS MART? Reply YES or NO."', CHECK,
        "Banks do send texts like this, and so do scammers. Don't tap links or call a number in the text. Open your bank's app, or call the number **on the back of your card**."),
    "3. Payment from a stranger": ('A stranger sends you $200 on a payment app. "So sorry, wrong person! Can you send it back?"', SCAM,
        "The $200 may come from a stolen card. When it's reversed, you've lost the $200 you sent. Don't send anything. Report it to the **app** and let them fix it."),
    "4. Friend in trouble": ('From your friend\'s account: "My phone broke and I\'m stuck. Can you send $100? I\'ll pay you back tonight."', CHECK,
        "It could be true, or the account could be hacked. **Call them**, or ask something only they'd know. Voices can be faked with AI too, so a family code word helps."),
    "5. Trading coach": ('"I turned $500 into $9,000. I\'ll do it for you. Guaranteed 20% a month, paid in crypto."', SCAM,
        "**Nobody can guarantee high returns.** The website may even show your balance growing, but it's just numbers on a screen. You find out when you try to take money out."),
    "6. Financial aid email": ('"Your FAFSA is missing a signature. Sign in to your account at studentaid.gov to finish."', REAL,
        "It's a normal request, it names the official .gov site, and it doesn't ask for money or your password. Still, **type the address yourself** instead of tapping a link."),
    "7. The code": ('"Hey, I accidentally sent my login code to your number. Can you read it to me?"', SCAM,
        "That code is for **your** account. Anyone who asks for a code is trying to break in. Your bank won't ask you to read one out to a caller either."),
    "8. First day at work": ("You interviewed at a hardware store in town. On your first day, the manager asks for your Social Security number for tax forms.", REAL,
        "Employers need it for your W-4 and I-9 forms **after** they hire you. Be suspicious if someone wants it before you've met anyone."),
    "9. Cheap apartment": ('"Lots of people want it! Send the $900 deposit now and I\'ll mail you the keys. I\'m out of the country."', SCAM,
        "Never pay for a place that you, or someone you trust, hasn't seen inside. Scammers copy photos from real listings."),
}
message = widgets.Dropdown(options=list(MESSAGES), value="1. Job DM", description="Message", **SLIDER)
answer = widgets.Dropdown(options=["Choose an answer", SCAM, CHECK, REAL], value="Choose an answer", description="What is it?", **SLIDER)
display(widgets.VBox([message, answer]))

def part2_message(message, answer):
    text, right, why = (t.replace("$", r"\$") for t in MESSAGES[message])
    display(Markdown(f"> {text}"))
    if answer in (SCAM, CHECK, REAL):
        display(Markdown(("✅ **Yes.** " if answer == right else f"🤔 **Our answer: {right}.** ") + why))

display(widgets.interactive_output(part2_message, dict(message=message, answer=answer)))
""")
nb.md(r"""
### Four signs of a scam
1. They **pretend** to be someone you trust.
2. There's a **problem or a prize**.
3. They **rush** you, or tell you to keep it secret.
4. They want you to pay in a **specific way**: gift cards, crypto, a wire, or a payment app.

**The best defense is to slow down.** Stop, then check using a phone number or website you found **yourself**. A real company will still be there tomorrow.
""")

nb.md(r"""
## Part 3: The fake check
This one is common in fake job offers and online sales. It works because of a gap in how banks handle checks. A bank usually lets you spend the money within days, but it can take **weeks** to discover the check is fake. Then the bank takes the money back **from you**.
""")
nb.code(r"""
balance = widgets.IntSlider(value=400, min=0, max=5_000, step=50, description="Your balance before ($)", **SLIDER)
check = widgets.IntSlider(value=2_400, min=200, max=5_000, step=100, description="The check ($)", **SLIDER)
keep = widgets.IntSlider(value=300, min=0, max=1_000, step=50, description="They say you can keep ($)", **SLIDER)
bounce = widgets.IntSlider(value=14, min=4, max=30, description="Day the bank finds out", **SLIDER)
check_controls = dict(balance=balance, check=check, keep=keep, bounce=bounce)
display(widgets.VBox(list(check_controls.values())))

def part3_check(balance, check, keep, bounce):
    sent = max(0, check - keep)
    path = edu_finance.fake_check(balance, check, sent, bounce, days=bounce + 5)
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.step(path.index, path, where="post", color=SERIES[0], linewidth=2.6)
    ax.axhline(0, color="gray", linewidth=1)
    top, low = path.max(), min(0, path.min())
    room = (top - low) or 1
    for day, label in [(1, "Check\ndeposited"), (3, f"You send\n{money(sent)}"), (bounce, "Check\nbounces")]:
        ax.axvline(day, color="#999999", linestyle=":", linewidth=1)
        ax.text(day + 0.1, top + room * 0.05, label, fontsize=9, va="bottom")
    ax.plot(path.index[-1], path.iloc[-1], "o", color=SERIES[1], markersize=9)
    ax.text(path.index[-1] - 0.2, path.iloc[-1] + room * 0.05, f"{'-' if path.iloc[-1] < 0 else ''}\\${abs(path.iloc[-1]):,.0f}", ha="right", fontweight="bold", color=SERIES[1])
    ax.set_ylim(low - room * 0.1, top + room * 0.25)
    ax.set_xlim(0, bounce + 5)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{'-' if v < 0 else ''}\\${abs(v):,.0f}"))
    ax.set_xticks(range(0, bounce + 6, 1 if bounce <= 16 else 5))
    ax.set_xlabel("Day")
    ax.set_title("What your bank balance shows", loc="left", fontweight="bold", pad=14)
    plt.tight_layout()
    plt.show()
    end = path.iloc[-1]
    text = f"You lose the **\\${sent:,.0f}** you sent. The \"extra\" \\${min(keep, check):,.0f} was never real."
    if end < 0:
        text += f" You now **owe the bank \\${-end:,.0f}**, and there may be fees on top."
    display(Markdown(text))

display(widgets.interactive_output(part3_check, check_controls))
display(Markdown(f'''
**The rule:** if someone sends you a check and wants part of it back, it's a scam. Every time ([FTC]({FACTS["scam_help"]["check_url"]})).

**Another job trick, the "task" scam:** you get paid a little to like videos or rate products. Then you must put in **your own** money to unlock more tasks or your "earnings." No honest job makes you pay to get paid ([FTC]({FACTS["scam_help"]["job_url"]})).
'''))
""")

nb.md(r"""
## Part 4: "Guaranteed" returns
When someone promises a return, do the math. Here's what \$1,000 would become.
""")
nb.code(r"""
promise = widgets.FloatSlider(value=10, min=1, max=30, step=1, description="Promised return (% a MONTH)", **SLIDER)
promise_years = widgets.IntSlider(value=5, min=1, max=10, description="Years", **SLIDER)
display(widgets.VBox([promise, promise_years]))

def part4_promise(promise, promise_years):
    months = range(promise_years * 12 + 1)
    claimed = [1_000 * (1 + promise / 100) ** m for m in months]
    market = [1_000 * 1.10 ** (m / 12) for m in months]
    fig, ax = plt.subplots(figsize=(11, 4.3))
    ax.plot(months, claimed, color=SERIES[1], linewidth=2.6, label=f"The promise: {promise:.0f}% a month")
    ax.plot(months, market, color=SERIES[0], linewidth=2.6, label="A good long-term stock return: 10% a YEAR")
    ax.yaxis.set_major_formatter(dollars)
    ax.set_ylim(0)
    ax.set_xlim(0, months[-1])
    ax.set_xlabel("Months")
    ax.legend(frameon=False, loc="upper left")
    ax.set_title("\\$1,000 invested", loc="left", fontweight="bold")
    plt.tight_layout()
    plt.show()
    million = next(m for m in range(1, 2_000) if 1_000 * (1 + promise / 100) ** m >= 1_000_000)
    display(Markdown(f"{promise:.0f}% a month is **{(1 + promise / 100) ** 12 - 1:,.0%} a year**. In {promise_years} year{'s' if promise_years > 1 else ''}, \\$1,000 would become **{money(claimed[-1])}**. "
                     f"It would pass \\$1 million in {million / 12:.1f} years. If that were real, why would they need **your** \\$1,000?"))

display(widgets.interactive_output(part4_promise, dict(promise=promise, promise_years=promise_years)))
""")
nb.md(r"""
**High return and no risk never come together.** If stocks can fall by half (Unit 9), nobody can honestly "guarantee" more than stocks earn. Safe, guaranteed products such as CDs and Treasury bills exist, but they pay modest rates (Unit 3).

**How do these scams seem to work at first?** In a **Ponzi scheme**, early people are paid with money from new people. It looks great until new people stop joining. In a **relationship investment scam**, someone spends weeks becoming your friend or partner online, then shows you a fake trading app.

### Legal, but be skeptical
These aren't always scams, but they're often sold in misleading ways on social media.

| The pitch | What to ask |
|---|---|
| **"Be your own boss!"** Multi-level marketing (MLM) | Do people earn from selling to real customers, or from **recruiting**? Ask for the written income disclosure. See "Go deeper" |
| **"Be your own bank"** with whole life or indexed universal life insurance | What are the fees and the sales commission? What do I get back if I quit in 5 years? Would cheap term insurance plus an index fund do better? |
| **"Market gains with no losses"** from an annuity or structured product | What's the limit on my gains? What does it cost to leave early? |
| **"Buy my course"** | If their method works, why do they earn their money from courses? |
""")

nb.md(r"""
## Part 5: If it happens
**Act fast, and tell someone.** Choose how the money was paid.
""")
nb.code(r"""
CP, HELP = FACTS["card_protection"], FACTS["scam_help"]
STEPS = {
    "Credit card": ("Good", f"Call the card company and dispute the charge. By law, the most you can owe for charges you **didn't approve** is {money(CP['credit_limit'])}, and many companies charge nothing."),
    "Debit card": ("Fair", f"Call your bank right away. If your card is stolen and you report it within {CP['debit_fast_days']} business days, the most you can lose is {money(CP['debit_fast'])}. Wait longer and it can be {money(CP['debit_slow'])}. Wait more than {CP['debit_statement_days']} days after your statement and it can be **much more**."),
    "Payment app (Venmo, Cash App, Zelle)": ("Poor to fair", "Report it in the app, then call the bank or card linked to it. If someone **broke into** your account, you have legal protection. If you were tricked into sending the money yourself, you may not get it back."),
    "Gift card": ("Poor", "Call the company on the back of the card right away and say it was used in a scam. Keep the card and the receipt. Sometimes they can freeze what's left."),
    "Wire or bank transfer": ("Poor", "Call the bank or wire company immediately and ask them to reverse it. Hours matter."),
    "Cryptocurrency": ("Very poor", "Contact the company you used to send it. Crypto payments usually can't be reversed."),
    "I gave out personal information": ("Act today", "Change your passwords, starting with email. Turn on 2FA. Go to [IdentityTheft.gov](https://www.identitytheft.gov) for a step-by-step plan, and freeze your credit."),
}
how = widgets.Dropdown(options=list(STEPS), value="Payment app (Venmo, Cash App, Zelle)", description="How was it paid?", **SLIDER)
display(how)

def part5_steps(how):
    chance, steps = STEPS[how]
    label = "**When?**" if how.startswith("I gave") else "**Chance of getting money back:**"
    display(Markdown(f"{label} {chance}\n\n{steps}"))

display(widgets.interactive_output(part5_steps, dict(how=how)))
display(Markdown(f'''
**Then report it.** It takes a few minutes and helps stop the next one.
* **Any scam:** [ReportFraud.ftc.gov](https://reportfraud.ftc.gov). **Online crime:** the FBI at [ic3.gov](https://www.ic3.gov). **Banks, cards and apps:** [consumerfinance.gov/complaint](https://www.consumerfinance.gov/complaint/).
* **Watch for a second scam.** People who promise to recover your money for a fee are usually scammers too.
* More help: [What to do if you were scammed]({HELP["paid_url"]}).

### If someone threatens to share a private picture of you
This crime is called **sextortion**. Criminals target teens, often by pretending to be someone their age, and then demand money. **It is not your fault, and you're not the one in trouble.**
* **Don't pay, and don't send anything more.** Paying rarely makes it stop.
* **Report** the account in the app, then **block** it. **Don't delete** the messages. They're evidence.
* **Tell an adult you trust.** You can also call or text **{HELP["ncmec_phone"]}** (the National Center for Missing & Exploited Children) at any hour, or read [their guide]({HELP["ncmec_url"]}).
* A free service called [Take It Down]({HELP["takedown_url"]}) can help get pictures of people under 18 removed from many sites.
* If you ever feel hopeless or unsafe, call or text **988**. It's free, and someone will answer.
'''))
""")

nb.md("""
## Part 6: Lock your doors
Most of this takes less than an hour, and it's free. How many have you done?
""")
nb.code(r"""
CHECKLIST = {
    "Different password for every account, saved in a password manager": "If one site is hacked, the thieves try that password everywhere.",
    "2FA on email, bank and payment apps": "Start with **email**. Whoever controls it can reset your other passwords.",
    "Alerts on for every bank and card purchase": "You'll spot a problem the same day.",
    "Payment apps set to private": "By default, some show your payments to other people.",
    "Credit frozen at Equifax, Experian and TransUnion": f"Free, and you can unfreeze it when you need to borrow. At 16 or 17 you can ask for it yourself. Under 16, a parent or guardian can ([FTC]({HELP['freeze_url']})).",
    "Software updates turned on": "Updates fix holes that thieves already know about.",
    "A family code word": "It helps when a call sounds like someone you love asking for money.",
}
done = widgets.IntSlider(value=0, min=0, max=len(CHECKLIST), description="How many have you done?", **SLIDER)
display(Markdown("| | Do this | Why |\n|---|---|---|\n" + "\n".join(f"| ☐ | **{k}** | {v} |" for k, v in CHECKLIST.items())))
display(done)

def part6_done(done):
    left = len(CHECKLIST) - done
    display(Markdown("🔒 **All done.** Now help someone else in your family do it." if left == 0 else f"**{done} done, {left} to go.** Pick one to finish today. If you can only do one, turn on 2FA for your email."))

display(widgets.interactive_output(part6_done, dict(done=done)))
""")

nb.md("## What did we find?\nThe cell below writes a summary from **your** numbers.")
nb.code(r"""
def summary(balance, check, keep, bounce, promise, promise_years, done):
    sent = max(0, check - keep)
    end = edu_finance.fake_check(balance, check, sent, bounce, days=bounce).iloc[-1]
    display(Markdown(
        f"* People 19 and under lost money in **{FR['age_loss_share'][0]:.0%}** of the scams they reported. The middle loss was {money(FR['age_median_loss'][0])}.\n"
        f"* A fake \\${check:,.0f} check costs you **\\${sent:,.0f}**" + (f" and leaves you owing the bank \\${-end:,.0f}.\n" if end < 0 else ".\n")
        + f"* A promise of {promise:.0f}% a month means {(1 + promise / 100) ** 12 - 1:,.0%} a year. Nobody can guarantee that.\n"
        f"* You've finished **{done} of {len(CHECKLIST)}** steps to protect yourself."))

display(widgets.interactive_output(summary, dict(**check_controls, promise=promise, promise_years=promise_years, done=done)))
""")
nb.md(r"""
**Big ideas**
* **Anyone can be scammed.** Young people report losing money often.
* **Slow down and check another way.** Rushing is the scammer's best tool.
* **Money in your balance isn't always yours yet.** A fake check can take weeks to bounce.
* **Guaranteed high returns don't exist.**
* **If it happens, tell someone fast.** Speed matters more than feeling embarrassed.

Look back at your predictions. How close were you?
""")
nb.md(r"""
## Try this
1. In Part 1, why might teens lose money in more of their reports but lose less each time? Give two reasons.
2. In Part 3, set your balance to \$0. How much do you owe at the end? Who pays it?
3. In Part 4, lower the promise to 2% a month. Is it still hard to believe? Compare it with stocks.
4. Write your own fake message for Part 2. Swap with a partner. Can they name the signs?

**For your plan:** add your persona's "protect yourself" checklist. Which three things will they do first, and who will they call if something goes wrong?

**Exit ticket:** a friend says, *"I'm too smart to get scammed."* What would you tell them?
""")
nb.md(r"""
## Go deeper (optional)
### Why recruiting can't go on forever
In a **pyramid scheme**, each person must recruit more people to earn anything. Suppose everyone has to recruit 6. The bars show how many new people each level needs.
""")
nb.code(r"""
US_PEOPLE = edu_data.fred("POPTHM").iloc[-1] * 1_000
recruits = widgets.IntSlider(value=6, min=2, max=15, description="People each person must recruit", **SLIDER)
display(recruits)

def part7_pyramid(recruits):
    levels = edu_finance.recruiting_levels(recruits, US_PEOPLE)
    n = len(levels)
    fig, ax = plt.subplots(figsize=(11, 4.3))
    ax.bar(range(1, n + 1), levels, color=[SERIES[0] if v <= US_PEOPLE else SERIES[1] for v in levels], width=0.7)
    ax.axhline(US_PEOPLE, color="#191919", linestyle="--", linewidth=1.3)
    ax.text(1, US_PEOPLE * 1.3, f"Everyone in the U.S.: {US_PEOPLE / 1e6:,.0f} million", fontsize=9)
    ax.set_yscale("log")
    ax.set_ylim(0.7, max(levels) * 8)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
    step = 1 if n <= 15 else 2
    ax.set_xticks(range(1, n + 1, step))
    ax.grid(axis="x", visible=False)
    ax.set_xlabel("Level")
    ax.set_title(f"By level {n}, there aren't enough people in the country", loc="left", fontweight="bold")
    fig.text(0.01, -0.03, "Each step up the side multiplies by 10 or more (log scale).", fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()
    full = levels[:-1]
    display(Markdown(f"Whenever it stops, the newest level has nobody below it. At level {len(full)}, that's **{full[-1] / sum(full):.0%} of everyone who joined**."))

display(widgets.interactive_output(part7_pyramid, dict(recruits=recruits)))
""")
nb.md(r"""
A legal MLM sells real products, and a pyramid scheme mostly pays for recruiting. The line between them can be hard to see. Either way, look at who the money really comes from.

### Change the code (Tier 2): how strong is a password?
This counts how long it would take to try every possible password. Change the list, then run the cell. **Don't type a real password.**
""")
nb.code(r"""
# name: (number of possible characters, or words in the list; how many you use)
PASSWORDS = {"8 lowercase letters": (26, 8), "8 letters, numbers, symbols": (95, 8),
             "14 letters, numbers, symbols": (95, 14), "5 random words": (7_776, 5)}
GUESSES_PER_SECOND = 10_000_000_000      # a made-up fast computer

for name, (choices, length) in PASSWORDS.items():
    days = choices ** length / GUESSES_PER_SECOND / 86_400
    print(f"{name:30} {f'{days * 24 * 60:,.1f} minutes' if days < 0.05 else f'{days:,.0f} days' if days < 1_000 else f'{days / 365:,.0f} years'}")
""")
nb.md(r"""
This only works for passwords picked **at random**. "Password1!" has a number and a symbol, but thieves try it first. Length and randomness beat clever tricks.
""")
nb.code(r"""
# Notes and sources: written from the data files, so they update when the data does
lines = [
    "---",
    "**Notes and sources**",
    f"* **Scam reports:** [{FR['source']}]({FR['url']}). {FR['reports'] / 1e6:.1f} million fraud reports in {FR['year']}; {FR['share_with_loss']:.0%} reported losing money, and {FR['share_with_age']:.0%} gave an age. "
    "These are reports, not a survey, so they don't show how common scams are. Only some reports name a contact or payment method. \"Other\" contact methods are left out of the chart.",
    f"* **Social media:** [{SM['source']}]({SM['url']}).",
    f"* **Getting money back:** [{CP['credit_source']}]({CP['credit_url']}), [{CP['source']}]({CP['url']}), and [FTC, What To Do if You Were Scammed]({HELP['paid_url']}). The ratings (good, fair, poor) are our summary, not official.",
    f"* **Checks and jobs:** [FTC on fake checks]({HELP['check_url']}) and [FTC on job scams]({HELP['job_url']}). The days in Part 3 are examples. Real timing varies.",
    f"* **Sextortion:** [National Center for Missing & Exploited Children]({HELP['ncmec_url']}).",
    "* **Population:** U.S. Census Bureau and Bureau of Economic Analysis, via FRED.",
    "* The messages in Part 2 are made up. Any match with a real business is an accident.",
]
display(Markdown("\n".join(lines)))
""")
nb.write(sys.argv[1])
