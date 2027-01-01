"""Generates Topics/unit_07_college_and_cars.ipynb."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nbtools import Notebook, SETUP_CODE, colab_badge

FILE = "unit_07_college_and_cars.ipynb"
nb = Notebook()

nb.md(rf"""
# Unit 7: Is it worth the price? College and cars

{colab_badge(FILE)}

**In this notebook you will:**
1. Compare a college's advertised price with what students really pay
2. See debt and pay for different majors, including programs in Maine and New Hampshire
3. Compare paths after high school, including what happens if you don't finish
4. Work out what a student loan payment would be
5. Add up what a car really costs

Run the **Setup** cell first. There are sliders and menus in every part.
""")
nb.md("## Setup\nRun this cell first. You don't need to change it.")
nb.code(SETUP_CODE)
nb.md(r"""
## Where this fits: the Money Steps
College and cars are **step 7, other goals**. For many people they're also the first big loans, so they affect every other step.
""")
nb.code(r"""
edu_course.show_money_steps(highlight=[7])
""")
nb.md(r"""
## The question
One college costs about \$29,000 a year. Another costs over \$87,000. Which one is cheaper?

You can't tell yet. Some key words:
* **Sticker price (cost of attendance):** the full yearly cost before any help: tuition, fees, books, housing, and food.
* **Grants and scholarships:** money for college you **don't** pay back.
* **Net price:** sticker price minus grants and scholarships. This is the number to compare.
* **Loan:** money you **do** pay back, with interest. An aid offer may list loans next to grants, but loans don't make college cheaper.
* **Work-study:** a part-time job through the school. You earn it as you work.
* **FAFSA:** the free form that schools, states, and the federal government use to decide your aid.

**There's no single right path.** A four-year college, community college, a trade program, an apprenticeship, the military, and going straight to work can all be good choices.
""")
nb.md(r"""
## Predict first
Double-click this cell, type your guesses, then press Shift + Enter.

1. Bates College has a sticker price of about \$87,500 a year. What did students from families earning under \$30,000 pay, on average? **My guess: \$\_\_\_\_**
2. Which matters more for pay five years after graduation: the **school** or the **major**? **My guess: \_\_\_\_**
3. What does it cost per month to own a \$35,000 new car? **My guess: \$\_\_\_\_**
""")

nb.md(r"""
## Part 1: Sticker price vs net price
Pick two schools and an **example** family income. Use your persona's. You don't need to share anything about your own family.
""")
nb.code(r"""
schools = edu_data.scorecard("schools")
schools["label"] = schools["school"] + " (" + schools["state"] + ")"
schools = schools.set_index("label")
SC = FACTS["college_scorecard"]
INCOMES = {"Everyone with federal aid": "net_price", "$0 – 30,000": "net_price_0-30k", "$30,001 – 48,000": "net_price_30-48k",
           "$48,001 – 75,000": "net_price_48-75k", "$75,001 – 110,000": "net_price_75-110k", "Over $110,000": "net_price_110k+"}
names = list(schools.index)
school_a = widgets.Dropdown(options=names, value="University of Maine (ME)", description="School A", **SLIDER)
school_b = widgets.Dropdown(options=names, value="Bates College (ME)", description="School B", **SLIDER)
income = widgets.Dropdown(options=list(INCOMES), value="$0 – 30,000", description="Example family income", **SLIDER)
display(widgets.VBox([school_a, school_b, income]))

def part1_price(school_a, school_b, income):
    picks = [school_a] if school_a == school_b else [school_a, school_b]
    fig, ax = plt.subplots(figsize=(11, 1.4 + 1.3 * len(picks)))
    for i, name in enumerate(picks):
        row = schools.loc[name]
        sticker, net = row["sticker_price"], row[INCOMES[income]]
        ax.barh(i - 0.19, sticker, height=0.34, color="#c9d3dd")
        ax.text(sticker, i - 0.19, f"  Sticker {money(sticker)}", va="center", fontsize=10)
        if pd.isna(net):
            ax.text(0, i + 0.19, "  Net price not reported for this income (too few students)", va="center", fontsize=10)
        else:
            ax.barh(i + 0.19, net, height=0.34, color=SERIES[0])
            ax.text(net, i + 0.19, f"  Net {money(net)}", va="center", fontsize=10, fontweight="bold")
    ax.set_yticks(range(len(picks)), picks)
    ax.invert_yaxis()
    ax.set_xlim(0, schools.loc[picks, "sticker_price"].max() * 1.25)
    ax.xaxis.set_major_formatter(dollars)
    ax.grid(axis="y", visible=False)
    who = "everyone with federal aid" if income.startswith("Everyone") else "family income " + income.replace("$", r"\$").replace("Over", "over")
    ax.set_title(f"Average price for one year, {who}", loc="left", fontweight="bold")
    fig.text(0.01, -0.04, f"Full-time, first-year students who got federal aid, {SC['cost_year']}. Public universities and colleges: in-state students. "
             "Source: College Scorecard.", fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()
    lines = [f"* **{n}:** {schools.loc[n, 'graduation_rate']:.0%} of full-time, first-time students graduated on a reasonable schedule (within 1.5 times the normal length)."
             for n in picks if pd.notna(schools.loc[n, "graduation_rate"])]
    display(Markdown("\n".join(lines)))

display(widgets.interactive_output(part1_price, dict(school_a=school_a, school_b=school_b, income=income)))
""")
nb.code(r"""
fafsa, free = FACTS["fafsa"], FACTS["maine_free_college"]
display(Markdown(f'''
**What to take from this**
* **Don't rule out a school because of its sticker price.** Some expensive private colleges give large grants to lower-income families. They're also very hard to get into. Every college has a free **net price calculator** on its website.
* **Net price includes food and housing.** Living at home can lower it a lot.
* **File the FAFSA even if you think you won't qualify.** There's no income cutoff for filing, and many schools need it for their own aid. If you start college in fall 2027, file the {fafsa["school_year"]} form, which is open now ([details]({fafsa["url"]})).
* **Maine's Free College Scholarship:** if you finish high school and have lived in Maine for at least a year, community college **tuition** is free after other grants. You still pay for things like fees, books, and living costs, and time limits apply ([rules]({free["url"]})). The prices in the chart are from before some of today's rules.
* **Look at graduation rates too.** Community college rates look low partly because many students transfer or go part-time.
'''))
""")

nb.md(r"""
## Part 2: Debt and pay by major
Each dot is a bachelor's degree major, combining schools across the country. Pick one to highlight.
""")
nb.code(r"""
# Put every pay and debt figure into the newest full year's dollars
cpi = edu_data.annual_average(edu_data.fred("CPIAUCNS"))
NOW = int(cpi.index.max())
UP = edu_finance.inflation_adjust(1, SC["dollar_year"], NOW, cpi)
majors, programs = edu_data.scorecard("majors"), edu_data.scorecard("programs")
for table in (majors, programs):
    pay = [c for c in table.columns if c.startswith("earnings")]
    table[pay] = table[pay] * UP
bachelors = majors[majors["level"] == "Bachelor's degree"].dropna(subset=["debt"]).sort_values("major").set_index("major")
hs_weekly = edu_data.fred("LEU0252917300Q")

def short(name, n=46):
    return name if len(name) <= n else name[:n - 1].rstrip(" ,") + "…"

major = widgets.Dropdown(options=[(short(m, 70), m) for m in bachelors.index], value="Psychology, General", description="Major", **SLIDER)
display(major)

def part2_majors(major):
    row = bachelors.loc[major]
    fig, ax = plt.subplots(figsize=(11, 5.4))
    ax.scatter(bachelors["debt"], bachelors["earnings_5yr"], s=(bachelors["graduates"] / 250).clip(12, 900), color=SERIES[0], alpha=0.3, edgecolor="white")
    for name, label in [("Computer Science", "Computer science"), ("Registered Nursing, Nursing Administration, Nursing Research and Clinical Nursing", "Nursing"),
                        ("Music", "Music"), ("Mechanical Engineering", "Mechanical engineering"), ("Psychology, General", "Psychology"),
                        ("Business Administration, Management and Operations", "Business administration")]:
        if name in bachelors.index and name != major:
            ax.annotate(label, (bachelors.loc[name, "debt"], bachelors.loc[name, "earnings_5yr"]), xytext=(6, 5), textcoords="offset points", fontsize=9, color="#555555")
    ax.scatter([row["debt"]], [row["earnings_5yr"]], s=150, color=SERIES[1], edgecolor="#191919", zorder=5)
    ax.annotate(short(major), (row["debt"], row["earnings_5yr"]), xytext=(10, -14), textcoords="offset points", fontweight="bold", color="#191919")
    ax.xaxis.set_major_formatter(dollars)
    ax.yaxis.set_major_formatter(dollars)
    ax.set_xlabel("Typical federal loan debt at graduation (people who borrowed)")
    ax.set_ylabel(f"Typical pay 5 years later ({NOW} dollars)")
    ax.set_title("Debt is similar across most majors. Pay isn't.", loc="left", fontweight="bold")
    fig.text(0.01, -0.03, "Bigger dot = more graduates. Pay covers graduates with a job who aren't in school. Source: College Scorecard.", fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()
    display(Markdown(
        f"**{major}:** typical debt {money(row['debt'])}. Typical pay {money(row['earnings_1yr'])} after 1 year and **{money(row['earnings_5yr'])}** after 5 years.\n\n"
        f"**Schools differ too.** From a lower-paying program (10th percentile) to a higher-paying one (90th), 5-year pay runs from "
        f"{money(row['earnings_5yr_low'])} to {money(row['earnings_5yr_high'])}."))
    local = programs[(programs["major"] == major) & (programs["level"] == "Bachelor's degree")].sort_values("earnings_5yr", ascending=False)
    if len(local):
        display(pd.DataFrame({"School": local["school"] + " (" + local["state"] + ")", "Graduates counted": local["graduates"].map("{:,.0f}".format),
                              "Pay after 5 years": local["earnings_5yr"].map("${:,.0f}".format),
                              "Typical debt": ["hidden" if pd.isna(x) else f"${x:,.0f}" for x in local["debt"]]}).set_index("School"))
    else:
        display(Markdown("*No Maine or New Hampshire program has enough graduates to report.*"))

display(widgets.interactive_output(part2_majors, dict(major=major)))
across = bachelors["earnings_5yr"].quantile([0.1, 0.9])
within = (bachelors["earnings_5yr_high"] - bachelors["earnings_5yr_low"]).median()
display(Markdown(f"**School or major?** Both matter. Going from a lower-paying to a higher-paying **major** (10th to 90th percentile) changes 5-year pay by about "
                 f"**{money(across.iloc[1] - across.iloc[0])}**. Within a typical major, going from a lower-paying to a higher-paying **school** changes it by about **{money(within)}**. "
                 "One campus is listed for each college, even if it has several."))
""")
nb.md(r"""
**Read this carefully**
* These are **middle** results. Half of graduates earned more and half earned less.
* A big difference in pay doesn't prove the major **caused** it. People who choose different majors and schools already differ in interests, grades, family money, and where they live.
* The pay was measured in 2020 and 2021, during the pandemic, for people who finished around 2015. Small programs bounce around a lot.
* Only graduates who got federal aid are counted. The debt doesn't include private loans or loans parents took out.
* Some careers, such as counseling, often need a graduate degree before pay rises.
* Pay isn't the only reason to choose a career. Knowing it helps you decide **how much to borrow**.

### Two-year degrees and certificates can pay well
""")
nb.code(r"""
level = widgets.Dropdown(options=["Associate degree", "Certificate"], value="Associate degree", description="Type of program", **SLIDER)
display(level)

def part2_short(level):
    t = majors[majors["level"] == level].sort_values("earnings_5yr")
    show = pd.concat([t.head(5), t.tail(8)]).drop_duplicates()
    fig, ax = plt.subplots(figsize=(11, 5.4))
    ax.barh([short(m, 52) for m in show["major"]], show["earnings_5yr"], color=[SERIES[1]] * 5 + [SERIES[0]] * (len(show) - 5), height=0.65)
    for i, v in enumerate(show["earnings_5yr"]):
        ax.text(v, i, f"  {money(v)}", va="center", fontsize=9)
    typical = bachelors["earnings_5yr"].median()
    ax.axvline(typical, color="#191919", linestyle="--", linewidth=1.2)
    ax.text(typical, len(show) - 0.35, f"Middle bachelor's major: {money(typical)}", ha="center", fontsize=9)
    ax.set_xlim(0, max(show["earnings_5yr"].max(), typical) * 1.15)
    ax.set_ylim(-0.6, len(show) + 0.2)
    ax.xaxis.set_major_formatter(dollars)
    ax.grid(axis="y", visible=False)
    ax.set_title(f"{level}: 8 highest and 5 lowest paying fields, 5 years later", loc="left", fontweight="bold", pad=12)
    plt.tight_layout()
    plt.show()

display(widgets.interactive_output(part2_short, dict(level=level)))
""")

nb.md(r"""
## Part 3: Compare paths
College costs money **and** time you could have spent working. This chart adds up pay and subtracts college costs, year by year. Every number is a slider, so you can try your persona's plan.
""")
nb.code(r"""
typical_cost = int(round(schools.loc["University of Maine (ME)", "net_price"], -2))
cc_rows = schools[(schools["state"] == "ME") & (schools["type"] == "Community college")]
hs_pay = widgets.IntSlider(value=35_000, min=15_000, max=80_000, step=1_000, description="No college: starting pay ($)", **SLIDER)
hs_later = widgets.IntSlider(value=int(round(hs_weekly.iloc[-1] * 52, -3)), min=15_000, max=120_000, step=1_000, description="No college: pay after 5 years ($)", **SLIDER)
path_years = widgets.IntSlider(value=4, min=1, max=6, description="Years of college", **SLIDER)
path_cost = widgets.IntSlider(value=typical_cost, min=0, max=90_000, step=100, description="Net price per year ($)", **SLIDER)
path_start = widgets.IntSlider(value=int(round(bachelors["earnings_1yr"].median(), -3)), min=15_000, max=150_000, step=1_000, description="Graduate: starting pay ($)", **SLIDER)
path_later = widgets.IntSlider(value=int(round(bachelors["earnings_5yr"].median(), -3)), min=15_000, max=200_000, step=1_000, description="Graduate: pay after 5 years ($)", **SLIDER)
school_pay = widgets.IntSlider(value=6_000, min=0, max=60_000, step=500, description="Earned per year in school ($)", **SLIDER)
display(widgets.VBox([hs_pay, hs_later, path_years, path_cost, path_start, path_later, school_pay]))
path_controls = dict(hs_pay=hs_pay, hs_later=hs_later, path_years=path_years, path_cost=path_cost, path_start=path_start, path_later=path_later, school_pay=school_pay)
HORIZON = 25

def catch_up(path, work):
    '''First year the path is ahead of working, and stays ahead.'''
    ahead = path >= work
    behind = [y for y in range(1, len(work)) if not ahead[y]]
    if not behind:
        return 1
    return behind[-1] + 1 if behind[-1] < len(work) - 1 else None

def part3_paths(hs_pay, hs_later, path_years, path_cost, path_start, path_later, school_pay):
    work = edu_finance.career_path(0, 0, hs_pay, hs_later, HORIZON)
    finish = edu_finance.career_path(path_years, path_cost, path_start, path_later, HORIZON, school_pay)
    left_after = max(1, path_years // 2)
    quit_ = edu_finance.career_path(left_after, path_cost, hs_pay, hs_later, HORIZON, school_pay)
    fig, ax = plt.subplots(figsize=(11, 5))
    for name, path, color, style in [("Finishes college", finish, SERIES[0], "-"), ("Goes straight to work", work, SERIES[2], "-"),
                                     (f"Leaves college after {left_after} year{'s' if left_after > 1 else ''}", quit_, SERIES[1], "--")]:
        ax.plot(range(HORIZON + 1), path, color=color, linewidth=2.4, linestyle=style, label=name)
    ax.axhline(0, color="#191919", linewidth=0.8)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{'-' if x < 0 else ''}${abs(x) / 1000:,.0f}k"))
    ax.set_xlabel("Years after high school")
    ax.set_ylabel("Total pay minus college costs")
    ax.legend(frameon=False, loc="upper left")
    year = catch_up(finish, work)
    ax.set_title(f"College catches up with working after {year} years" if year else f"College doesn't catch up within {HORIZON} years",
                 loc="left", fontweight="bold")
    fig.text(0.01, -0.03, "Before taxes and loan interest. Pay stays level after five years of work.", fontsize=8, color="gray")
    plt.tight_layout()
    plt.show()
    display(Markdown(f"After {HORIZON} years, finishing college is **{money(abs(finish[-1] - work[-1]))} {'ahead of' if finish[-1] >= work[-1] else 'behind'}** going straight to work. "
                     f"Starting and not finishing is **{money(abs(quit_[-1] - work[-1]))} {'ahead' if quit_[-1] >= work[-1] else 'behind'}**."))

display(widgets.interactive_output(part3_paths, path_controls))
display(Markdown(f"**Where the starting numbers come from:** the net price is the University of Maine's average. Graduate pay is the middle bachelor's major. "
                 f"The no-college starting pay is about \\$17 an hour. Its later pay is the U.S. median for full-time workers 25 and older with only a high school diploma ({hs_weekly.index[-1]:%Y}). "
                 "Many people take longer than 5 years to reach that, and skilled trades often pay more."))
""")
nb.code(r"""
cc_cost, cc_tuition_note = cc_rows["net_price"].median(), FACTS["maine_free_college"]
aa = majors[majors["level"] == "Associate degree"]
display(Markdown(f'''
**Try these paths**
* **Community college:** 2 years, net price about {money(cc_cost)} (the middle Maine community college, before the newest free-tuition rules), then {money(round(aa["earnings_1yr"].median(), -3))} rising to {money(round(aa["earnings_5yr"].median(), -3))} for the middle two-year field.
* **Start at community college, then transfer:** 4 years, with a cost halfway between the two schools. Check first that your credits will transfer.
* **Apprenticeship:** 4 years, cost \\$0, and \\$35,000 or more earned per year while you train.

**The riskiest line is the dashed one.** Students who leave early have the costs without the higher pay. Before you enroll, look at the graduation rate and what support the school offers.
'''))
""")

nb.md(r"""
## Part 4: How much is OK to borrow?
A common rule of thumb: **keep your total student debt below the pay you expect in your first year of work.** Lower is better.
""")
nb.code(r"""
loans, repay = FACTS["student_loans"], FACTS["student_loan_repayment"]
debt = widgets.IntSlider(value=27_000, min=1_000, max=120_000, step=1_000, description="Total borrowed ($)", **SLIDER)
loan_rate = widgets.FloatSlider(value=round(loans["undergrad_rate"] * 100, 2), min=0, max=15, step=0.01, description="Interest rate (%)", readout_format=".2f", **SLIDER)
first_pay = widgets.IntSlider(value=45_000, min=10_000, max=150_000, step=1_000, description="First-year pay ($)", **SLIDER)
display(widgets.VBox([debt, loan_rate, first_pay]))
loan_controls = dict(debt=debt, loan_rate=loan_rate, first_pay=first_pay)

def two_plans(debt, loan_rate, first_pay):
    years = edu_finance.standard_plan_years(debt, repay["standard_tiers"])
    standard = edu_finance.loan_schedule(debt, loan_rate / 100, years * 12)
    return years, standard, edu_finance.rap_schedule(debt, loan_rate / 100, first_pay)

def part4_loans(debt, loan_rate, first_pay):
    years, standard, rap = two_plans(debt, loan_rate, first_pay)
    fig, ax = plt.subplots(figsize=(11, 4.4))
    ax.plot([0, *(standard.index / 12)], [debt, *standard["balance"]], color=SERIES[0], linewidth=2.4, label="Tiered Standard plan")
    ax.plot([0, *rap.index], [debt, *rap["balance"]], color=SERIES[1], linewidth=2.4, label="Repayment Assistance Plan (RAP)")
    ax.set_ylim(0)
    ax.set_xlim(0)
    ax.yaxis.set_major_formatter(dollars)
    ax.set_xlabel("Years after you start repaying")
    ax.set_ylabel("Still owed")
    ax.legend(frameon=False)
    ratio = debt / first_pay
    ax.set_title(f"Debt is {ratio:.0%} of first-year pay: {'within' if ratio < 1 else 'over'} the rule of thumb", loc="left", fontweight="bold")
    plt.tight_layout()
    plt.show()
    rap_years = (len(rap) - 1) + rap["months"].iloc[-1] / 12
    display(pd.DataFrame({
        "First payment": [f"${standard['payment'].iloc[0]:,.0f}", f"${rap['monthly_payment'].iloc[0]:,.0f}"],
        "Share of monthly pay": [f"{standard['payment'].iloc[0] * 12 / first_pay:.0%}", f"{rap['monthly_payment'].iloc[0] * 12 / first_pay:.0%}"],
        "Years to finish": [f"{years}", f"{rap_years:.0f}"],
        "Total paid": [f"${standard['payment'].sum():,.0f}", f"${rap['paid'].sum():,.0f}"],
        "Forgiven at the end": ["$0", f"${rap.attrs['forgiven']:,.0f}"],
    }, index=["Tiered Standard", "RAP"]))

display(widgets.interactive_output(part4_loans, loan_controls))
limits = loans["annual_limits"]
display(Markdown(f'''
**Federal loans first, private loans last**
* **Federal loans** have a fixed rate ({loans["undergrad_rate"]:.2%} for undergraduates in {loans["school_year"]}), and your credit score doesn't matter. Most students who depend on their parents can borrow up to {", ".join(f"{money(v)} ({k.lower()})" for k, v in limits.items())}, and {money(loans["total_limit"])} in total ([limits]({loans["limits_url"]})).
* **Private loans** come from banks. They usually need a cosigner, rates depend on credit, and there's less help if you can't pay.
* **New rules** apply to federal loans first paid out on or after July 1, 2026. There are two main plans. The **Tiered Standard** plan has a fixed payment for 10 to 25 years, depending on how much you owe ([rules]({repay["standard_url"]})). With **RAP**, the payment depends on your income, and anything left after 30 years is forgiven ([rules]({repay["rap_url"]})).
* A lower payment isn't always cheaper. Compare the **total paid**.
'''))
""")

nb.md(r"""
## Part 5: What does a car really cost?
The price is only part of it. A car also **loses value** (called **depreciation**) and needs insurance, gas, and repairs. Compare a new car with a used one. All of the starting values are examples, so look up real ones.
""")
nb.code(r"""
car_rate = edu_data.fred("TERMCBAUTO48NS")
r0 = round(float(car_rate.iloc[-1]), 1)
W = dict(style={"description_width": "190px"}, layout=widgets.Layout(width="440px"), continuous_update=False)
def car_sliders(price, rate, lost, costs):
    return [widgets.IntSlider(value=price, min=1_000, max=80_000, step=500, description="Price ($)", **W),
            widgets.IntSlider(value=2_000, min=0, max=30_000, step=500, description="Down payment ($)", **W),
            widgets.FloatSlider(value=rate, min=0, max=25, step=0.1, description="Loan rate (%)", **W),
            widgets.IntSlider(value=lost, min=0, max=30, description="Value lost per year (%)", **W),
            widgets.IntSlider(value=costs, min=500, max=12_000, step=100, description="Insurance, gas, repairs ($/yr)", **W)]
new_car = car_sliders(35_000, r0, 15, 4_500)
used_car = car_sliders(14_000, r0 + 3, 10, 5_000)
own_years = widgets.IntSlider(value=5, min=1, max=10, description="Years you keep it", **SLIDER)
display(widgets.HBox([widgets.VBox([widgets.HTML(value="<b>New car</b>"), *new_car]), widgets.VBox([widgets.HTML(value="<b>Used car</b>"), *used_car])]), own_years)
KEYS = ["price", "down", "rate", "lost", "costs"]
car_controls = {**{f"new_{k}": w for k, w in zip(KEYS, new_car)}, **{f"used_{k}": w for k, w in zip(KEYS, used_car)}, "own_years": own_years}

def both_cars(v):
    return {name: edu_finance.car_cost(v[f"{k}_price"], min(v[f"{k}_down"], v[f"{k}_price"]), v[f"{k}_rate"] / 100, 60, v[f"{k}_costs"],
                                       v["own_years"], v[f"{k}_lost"] / 100) for name, k in [("New", "new"), ("Used", "used")]}

def part5_cars(**v):
    cars, years = both_cars(v), v["own_years"]
    parts = ["Value lost", "Loan interest", "Insurance, gas, and repairs"]
    fig, ax = plt.subplots(figsize=(11, 3.4))
    for i, (name, c) in enumerate(cars.items()):
        left = 0
        for part, color in zip(parts, [SERIES[1], SERIES[3], SERIES[0]]):
            ax.barh(i, c[part], left=left, color=color, edgecolor="white", height=0.6, label=part if i == 0 else None)
            left += c[part]
        ax.text(left, i, f"  {money(c['Total'])} = {money(c['Total'] / years / 12)} a month", va="center", fontweight="bold", fontsize=10)
    ax.set_yticks([0, 1], list(cars))
    ax.invert_yaxis()
    ax.set_xlim(0, max(c["Total"] for c in cars.values()) * 1.45)
    ax.xaxis.set_major_formatter(dollars)
    ax.grid(axis="y", visible=False)
    ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.45, -0.15), fontsize=9)
    ax.set_title(f"Cost of owning each car for {years} year{'s' if years > 1 else ''}", loc="left", fontweight="bold")
    plt.tight_layout()
    plt.show()
    gap = cars["New"]["Total"] - cars["Used"]["Total"]
    display(Markdown(f"The {'used' if gap >= 0 else 'new'} car costs **{money(abs(gap))} less** over {years} year{'s' if years > 1 else ''}. "
                     f"At the end, the new car is worth about {money(cars['New']['Worth at the end'])} and the used one about {money(cars['Used']['Worth at the end'])}. Both loans are for 5 years."))

display(widgets.interactive_output(part5_cars, car_controls))
""")
nb.md(r"""
**Before you buy**
* **Get an insurance quote first.** For teen drivers, insurance can cost more than the loan payment. (More in Unit 8.)
* **Pay for an inspection** of any used car by a mechanic you choose.
* **Get a loan offer from a bank or credit union** before you visit a dealer, so you have something to compare.
* **Compare total cost, not the monthly payment.** (Remember Unit 4.)
* **Don't buy for a tax break.** There's a temporary federal deduction for loan interest on some new cars. A deduction only gives back a small part of the interest, so it doesn't turn an expensive car into a cheap one.
""")

nb.md("## What did we find?\nThe cell below writes a summary from **your** choices.")
nb.code(r"""
def summary(school_a, school_b, income, major, debt, loan_rate, first_pay):
    col = INCOMES[income]
    def net(s):
        x = schools.loc[s, col]
        return "not reported" if pd.isna(x) else money(x)
    row = bachelors.loc[major]
    years, standard, rap = two_plans(debt, loan_rate, first_pay)
    display(Markdown(
        f"* **{school_a}:** sticker {money(schools.loc[school_a, 'sticker_price'])}, net {net(school_a)}. "
        f"**{school_b}:** sticker {money(schools.loc[school_b, 'sticker_price'])}, net {net(school_b)}.\n"
        f"* The middle {major} graduate earned **{money(row['earnings_5yr'])}** after 5 years, with {money(row['debt'])} of debt if they borrowed.\n"
        f"* Borrowing {money(debt)} means paying about **{money(standard['payment'].iloc[0])} a month for {years} years** on the standard plan."))

display(widgets.interactive_output(summary, dict(school_a=school_a, school_b=school_b, income=income, major=major, **loan_controls)))
""")
nb.md(r"""
**Big ideas**
* **Compare net prices, not sticker prices.** You won't know yours until you apply for aid.
* **Debt is similar across most majors, but pay isn't.** Decide how much to borrow with your expected pay in mind.
* **Finishing matters.** Costs without a credential are the worst outcome.
* **There are several good paths.** Some two-year programs lead to more pay than many four-year majors.
* **A car costs much more than its payment.**

Look back at your predictions. How close were you?
""")
nb.md(r"""
## Try this
1. Find a school whose sticker price is higher than UMaine's but whose net price is lower for some income level.
2. Pick a major you like. How do the Maine and New Hampshire programs compare? How many graduates is each number based on?
3. In Part 3, find a net price at which college never catches up in 25 years. Then lower the "Years of college" to 2.
4. In Part 4, borrow \$60,000 with a first-year pay of \$40,000. What happens to each plan?
5. In Part 5, keep the new car for 10 years. Does the gap per month shrink?

**For your plan:** describe your persona's path after high school, how each year is paid for, and the total they'd borrow. Then decide whether they need a car, and which one.

**Exit ticket:** a friend says, *"I can't even apply there. It costs \$87,000 a year."* Use numbers from this notebook to reply.
""")
nb.md(r"""
## Go deeper (optional)
### Pay by education level
""")
nb.code(r"""
levels = {"Less than high school": "LEU0252916700Q", "High school diploma": "LEU0252917300Q",
          "Some college or associate": "LEU0254929400Q", "Bachelor's degree only": "LEU0252919100Q"}
weekly = pd.Series({k: edu_data.fred(v).iloc[-1] for k, v in levels.items()})
quarter = hs_weekly.index[-1]
fig, ax = plt.subplots(figsize=(10, 3.4))
ax.barh(weekly.index, weekly, color=SERIES[0], height=0.6)
for i, v in enumerate(weekly):
    ax.text(v, i, f"  {money(v)} a week", va="center", fontsize=10)
ax.set_xlim(0, weekly.max() * 1.25)
ax.xaxis.set_major_formatter(dollars)
ax.grid(axis="y", visible=False)
ax.set_title(f"Median weekly pay, full-time workers 25 and older, {quarter.year} quarter {quarter.quarter}", loc="left", fontweight="bold", fontsize=11)
plt.tight_layout()
plt.show()
""")
nb.md(r"""
**Investigate:** "Some college or associate" mixes people who finished a two-year degree with people who left without one. Why does that make the bar hard to interpret? How does it connect to the dashed line in Part 3?

### New and used car prices
""")
nb.code(r"""
new_cpi, used_cpi = edu_data.fred("CUSR0000SETA01").loc["2015":], edu_data.fred("CUSR0000SETA02").loc["2015":]
fig, ax = plt.subplots(figsize=(10, 4.2))
for s, name, color in [(new_cpi, "New cars", SERIES[0]), (used_cpi, "Used cars and trucks", SERIES[1])]:
    change = s / s.iloc[0] - 1
    ax.plot(change.index, change, color=color, linewidth=2.2, label=f"{name}: {change.iloc[-1]:+.0%}")
ax.yaxis.set_major_formatter(percent)
ax.legend(frameon=False)
ax.set_title("Change in car prices since January 2015", loc="left", fontweight="bold")
fig.text(0.01, -0.03, "Source: BLS consumer price index via FRED, adjusted for changes in quality.", fontsize=8, color="gray")
plt.tight_layout()
plt.show()
""")
nb.md(r"""
**Investigate:** what happened to used car prices in 2021? If you had bought a used car at the peak, how would that change "Value lost per year"?
""")
nb.code(r"""
# Notes and sources: written from the data files, so they update when the data does
lines = [
    "---",
    "**Notes and sources**",
    f"* **College prices, debt, and pay:** [{SC['source']}]({SC['url']}). Prices are for {SC['cost_year']} and aren't adjusted for inflation. Pay is for people who graduated in "
    f"{SC['graduates']}, measured in {SC['measured']}, changed from {SC['dollar_year']} to {NOW} dollars with CPI. Debt is the median federal loan total for people who graduated in "
    f"{SC['debt_graduates']} and borrowed, not adjusted for inflation.",
    "* **National figures by major:** the median of school medians, counting each school by its number of graduates. Majors need at least 10 schools and 1,000 graduates. Programs with few graduates are hidden for privacy.",
    f"* **Student loans:** [{loans['source']}]({loans['url']}); [{loans['limits_source']}]({loans['limits_url']}); "
    f"[{repay['standard_source']}]({repay['standard_url']}); [{repay['rap_source']}]({repay['rap_url']}).",
    f"* **FAFSA:** [{fafsa['source']}]({fafsa['url']}). **Free community college:** [{free['source']}]({free['url']}).",
    f"* **Pay by education:** BLS Current Population Survey via FRED, {quarter.year} quarter {quarter.quarter}. **Car loan rate:** Federal Reserve G.19 via FRED (TERMCBAUTO48NS), {car_rate.index[-1]:%B %Y}.",
    "* **Assumptions:** the RAP comparison uses a single borrower with no dependents, pay rising 3% a year, and all pay counted as income. Part 3 leaves out taxes, loan interest, and raises after year 5. "
    "Used car loans are assumed to cost 3 points more. Car values, costs, and depreciation are examples, not data.",
]
display(Markdown("\n".join(lines)))
""")
nb.write(sys.argv[1])
