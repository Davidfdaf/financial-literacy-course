"""
HIGH SCHOOL FINANCIAL LITERACY COURSE - DATA-DRIVEN EDITION
=============================================================

Course premise:
    Cover the standard financial literacy curriculum, then go one step further:
    every major claim is backed by real data and a short Jupyter notebook that
    students can read, run, and tweak (change an input, re-run, see the outcome).

This version incorporates three reviews (summarized in the REVIEW LOG at the
bottom): a CFP (topic accuracy and gaps), an adolescent education researcher
(structure and pedagogy), and an economist / data scientist (data sources and
notebook methodology). The original rough notes are preserved in
to_add_original_backup.py.

!! Dollar figures and limits below marked [verify] came from the CFP review's
!! web research (Nov 2026). Check each against IRS / SSA / StudentAid.gov
!! before putting it on a slide.

!! YEARLY MAINTENANCE: see ANNUAL_UPDATES.md for every
!! tax figure, data series, and hard-coded number to update each January.
"""

# =============================================================================
# COURSE DESIGN PRINCIPLES
# =============================================================================
#
# 1. Order: money now -> borrowing and protection -> growing money.
#    Teach each topic close to when students actually face the decision
#    ("just-in-time"; Fernandes, Lynch & Netemeyer 2014). Standalone courses
#    have small effects on behavior unless they are tied to real, near-term
#    decisions and practiced. Kaiser et al. (2022, JFE), a meta-analysis of
#    76 RCTs, and Urban et al. (2020) on state mandates are more positive.
#
# 2. Spiral organizer: introduce the MONEY STEPS in week 1 as a course map and
#    come back to them in every unit ("this unit is about step X").
#
#    MONEY STEPS                                              COVERED IN
#    1. Budget and cover essentials (housing, food,           Units 1-2
#       utilities, getting to work, minimum debt payments)
#    2. Starter emergency fund: $500-1,000, or enough to      Units 2-3
#       cover your biggest insurance deductible
#    3. Get the full employer match (an instant 50-100%       Units 1, 11
#       return)
#    4. Pay off high-interest debt (credit cards, payday,     Units 4-5
#       BNPL late fees; roughly anything above 8-10%)
#    5. Full emergency fund: 3-6 months of expenses in a      Unit 3
#       high-yield savings account or T-bills
#    6. Invest 15% for retirement: Roth IRA (custodial        Units 9-11
#       Roth for teens with a job), HSA, 401k
#    7. Other goals: college, car, home down payment,         Units 7, 12
#       extra payments on low-interest debt
#
#    Teen note: most students are at step 1 or 2, and step 3 usually doesn't
#    apply yet. A student with a job and a starter emergency fund can open a
#    small custodial Roth IRA early; contributions (not earnings) can be
#    withdrawn anytime, so it can double as a backup emergency fund.
#
#    IN NOTEBOOKS: edu_course.py holds the steps, the credit line and the
#    chart. Start each unit with edu_course.show_money_steps(highlight=[N])
#    and display(Markdown(edu_course.money_steps_table([N]))), so changing a
#    step's wording in edu_course.py updates every notebook.
#
#    CREDIT (show on every slide or handout that uses the steps):
#      "Adapted from the r/personalfinance wiki's 'How to handle $' flowchart
#       and The Money Guy Show's Financial Order of Operations."
#    - From r/personalfinance: budgeting and essentials come first (step 1),
#      and the branching for unstable income and existing debt
#    - From The Money Guy Show: the numbered, ordered-steps format; their
#      "cover your deductibles" step is folded into step 2, and their
#      hyper-accumulation and prepaid-future-expenses steps are condensed
#      into step 7
#    - TODO: link the current versions of both sources before teaching:
#      https://www.reddit.com/r/personalfinance/wiki/commontopics/
#      https://moneyguy.com/  (Financial Order of Operations)
#
# 3. One big idea per unit. Honors / "Go deeper" material is clearly
#    separated so it never blocks the core lesson.
#
# 4. Make it personal, never invasive. "Your numbers" means the student's own
#    job or goals, entered optionally. Default to PERSONAS. Never require
#    family financial information. No moralizing ("latte factor"). Treat debt
#    and bankruptcy without judgment. Show investing with small amounts
#    ($25 a month).
#
# 5. Experiential: simulations, role play, "life event" cards, branching
#    scenarios (e.g. JA Finance Park; Carlin & Robinson 2012).
#
# -----------------------------------------------------------------------------
# UNIT LESSON TEMPLATE (repeat for every unit)
# -----------------------------------------------------------------------------
#   1. Hook (5 min)      - prediction poll or short teen scenario
#   2. Concept (15 min)  - one worked example, one big idea
#   3. Notebook (20 min) - predict first, run it, enter your numbers, compare
#   4. Apply (10 min)    - decision scenario or persona task
#   5. Reflect (5 min)   - exit ticket (one misconception item) + add one
#                          section to the running capstone plan
#
# -----------------------------------------------------------------------------
# NOTEBOOK SKELETON (every notebook looks the same, which lowers cognitive load)
# -----------------------------------------------------------------------------
#   The Question -> Predict -> YOUR NUMBERS (one clearly marked input cell or
#   ipywidgets sliders) -> Run -> What did we find? (plain language, results in
#   DOLLARS, real/inflation-adjusted) -> Try this -> Go deeper (optional)
#   Helper code lives in .py modules, not in the notebook.
#
# -----------------------------------------------------------------------------
# CODING TIERS (PRIMM: Predict-Run-Investigate-Modify-Make; Use-Modify-Create)
# -----------------------------------------------------------------------------
#   Tier 1 (everyone):  run the notebook and change the inputs
#   Tier 2:             modify it - add a scenario, change a chart
#   Tier 3 (elective):  write a function
#   Assume most students have never coded. Spend one day on Jupyter
#   orientation. Consider Colab or JupyterLite so nothing needs installing.
#
# -----------------------------------------------------------------------------
# ASSESSMENT
# -----------------------------------------------------------------------------
#   Per unit: an exit ticket with a misconception item, one transfer scenario,
#   and a claim-evidence-reasoning note on the notebook ("I changed X, Y
#   happened, because..."). Spaced retrieval quizzes, especially on
#   compounding.
#   Capstone: built up one section per unit (see Unit 13).
#
# -----------------------------------------------------------------------------
# NOTEBOOK LEGEND
# -----------------------------------------------------------------------------
#   [DONE] exists   [WIP] in progress   [TODO] planned   [FIX] needs repair
#   Build difficulty: (S) small  (M) medium  (L) large
#   *** = one of the 5 highest-impact notebooks to build next


# =============================================================================
# UNIT 0 - ORIENTATION: THE COURSE MAP AND JUPYTER DAY
# =============================================================================
#
# GOAL: Know where the course is going (order of operations) and be able to
#       open a notebook, change an input, and re-run it.
#
# KEY POINTS
#   - The Money Steps as the course map (credit r/personalfinance and The
#     Money Guy Show - see Course Design Principles #2)
#   - Nominal vs real (inflation-adjusted) dollars - every chart in the course
#     uses real dollars, so introduce the idea once here
#   - How to read a chart: axes, log scale, sources
#   - Jupyter basics: run a cell, edit the YOUR NUMBERS cell, re-run
#
# DATA NOTEBOOK [DONE] unit_00_what_did_20_dollars_buy.ipynb
#   - Low-stakes first notebook to practice running cells and changing inputs
#   - Course map: the Money Steps staircase chart + table with credits, why
#     the order, teen note, and a 4-person "which step are they on?" check
#     (answers in a click-to-open box). Big ideas ties inflation back to
#     steps 2, 5 and 6
#   - Part 1: an old price in today's dollars + CPI since 1913 (CPIAUCNS)
#   - Part 2: buying power of $100 kept as cash
#   - Part 3: price change since 2000 by category vs average prices and
#     wages: tuition & childcare (CUUR0000SEEB), medical (CPIMEDSL), rent
#     (CUSR0000SEHA), food (CPIUFDSL), new cars (CUSR0000SETA01), computers
#     (CUUR0000SEEE01), wages (AHETPI)
#   - Uses the shared edu_data.py / edu_finance.py modules; data cached in
#     Datasets/cache/
#
# CAPSTONE PIECE: pick or receive a persona


# =============================================================================
# UNIT 1 - EARNING MONEY (two lessons: 1A working for someone, 1B working for
#          yourself; 2-3 class days)
# =============================================================================
# Why two lessons: about half of US workers are hourly employees, ~40% are
# salaried, and ~10% are self-employed (7.4% are independent contractors on
# their main job; side gigs aren't counted). Many teens' FIRST income is
# informal self-employment (babysitting, lawn care, reselling), so both belong
# up front. Sources: BLS Characteristics of Minimum Wage Workers 2024 (55.6%
# of wage & salary workers paid hourly); FRED LNS12027714 / LNU02048984
# (unincorporated / incorporated self-employed); BLS Contingent and
# Alternative Employment Arrangements, July 2023.
#
# Tax figures for both notebooks live in Datasets/tax_params_2026.json with
# sources and [verify] flags. State modeled: MAINE, compared with NEW
# HAMPSHIRE (no income tax on wages).
#
# -----------------------------------------------------------------------------
# 1A - WORKING FOR SOMEONE: YOUR PAYCHECK
# -----------------------------------------------------------------------------
# DECISION ANCHOR: your first (or next) job, filling out a W-4
#
# GOAL: Read a pay stub, explain why a $41,600 salary does not mean $41,600
#       in your bank account, and explain why a raise never lowers take-home
#       pay.
#
# KEY POINTS
#   Gross vs net (take-home) pay; hourly vs salaried; overtime
#   What comes out of a paycheck:
#     - Federal income tax withholding, state income tax (Maine; no local)
#     - FICA: Social Security 6.2% (up to the wage base, $184,500 in 2026)
#       and Medicare 1.45% (+0.9% above $200k)
#     - Pre-tax deductions. Traditional 401k avoids income tax but STILL pays
#       FICA; HSA and health premiums through a cafeteria plan avoid both
#     - Post-tax deductions (Roth 401k)
#   Brackets are marginal: a raise only taxes the NEW dollars at the higher
#   rate. Marginal vs effective rate.
#   The W-4, and how withholding relates to the return you file later
#   Why a teen with a summer job should file: get withheld tax refunded
#   Benefits are part of pay: employer 401k match, health insurance (shown in
#   the 1B employee side-by-side instead of a separate notebook)
#   Teacher notes / footnote only: dependent standard deduction formula
#   (earned income + $450, capped); 2025-2028 "no tax on tips" (up to $25k)
#   and "no tax on overtime" (premium portion, up to $12.5k single) - both
#   without itemizing, do NOT reduce FICA [verify]
#
# MISCONCEPTION CHECK: "Can a raise put me in a higher bracket and lower my
#   take-home pay?"
#
# DATA NOTEBOOK *** [DONE] unit_01a_your_paycheck.ipynb  (sliders)
#   - Part 1: your pay stub + gross-to-take-home waterfall
#   - Part 2: brackets as buckets; marginal vs average rate curves
#   - Part 3: can a raise hurt you? take-home vs gross never falls
#   - Part 4: your summer job: withheld vs owed -> refund (one short part)
#   - Go deeper: Maine vs New Hampshire
#   - Sliders: wage, hours, pay frequency, state, 401k %, health premium
#
# CAPSTONE PIECE: persona's take-home pay
#
# -----------------------------------------------------------------------------
# 1B - WORKING FOR YOURSELF
# -----------------------------------------------------------------------------
# DECISION ANCHOR: getting paid in cash/Venmo for babysitting, lawn care,
#   reselling, or a gig app
#
# PERSONAS (example numbers, presented respectfully - for some families gig
#   work is the livelihood, not a side hustle):
#   1. LEAD: 16-year-old babysitter / lawn care, paid in cash or Venmo
#   2. Gig delivery driver (mileage = clearest expense example)
#   3. Booth-renting tattoo artist (or hair braider / barber)
#   4. Reseller / content creator on the side of a W-2 job (hybrid), with a
#      reality check on typical creator earnings
#
# THREE CORE IDEAS
#   1. Nobody withholds for you: set aside a share of EVERY PAYMENT. The
#      notebook calculates it from the student's numbers; a flat 25-30% is
#      only a cushion (a low earner may need ~14%, mostly SE tax)
#   2. You're taxed on PROFIT, not revenue: deduct booth rent, supplies,
#      mileage; keep receipts; separate account. Income is taxable with or
#      without a 1099, cash included (1099-NEC threshold $2,000 from 2026;
#      1099-K $20k / 200 transactions)
#   3. Fair side-by-side with an employee: same gross pay AND same total
#      compensation (employer pays half of FICA + benefits)
#
# KEY FACTS
#   - Self-employment tax: 15.3% on 92.35% of net profit (12.4% Social
#     Security up to the wage base, shared with any W-2 wages; 2.9% Medicare);
#     due once net profit reaches $400, even if income tax is $0. Half is
#     deductible for income tax only
#   - Estimated taxes: Apr 15, Jun 15, Sep 15, Jan 15. No penalty if you owe
#     under $1,000, or owed $0 last year (most first-year teen earners), or
#     paid 100% of last year's tax (110% if AGI > $150k) / 90% of this year's.
#     W-2 + side gig: raise W-4 withholding instead
#   - SE tax earns Social Security credits; unreported cash = lower future
#     benefits
#
# SIDEBARS (one line each): booth renter vs commission artist and
#   misclassification (IRS Form SS-8); licenses (state body-art license) and
#   "check your state" on sales tax; you don't need an LLC to start
#
# DATA NOTEBOOK *** [DONE] unit_01b_working_for_yourself.ipynb  (sliders)
#   - Opening chart: how Americans are paid (FRED CE16OV, LNS12027714,
#     LNU02048984 + BLS hourly share, hand-entered with citation)
#   - Part 1: where a self-employed dollar goes + "set aside X% of every
#     payment"
#   - Part 2: set-aside % vs income (average and marginal) vs the 25-30% rule
#   - Part 3: employee vs self-employed side-by-side (two comparisons)
#   - Part 4: profit, not revenue - what each $100 of expenses saves
#   - Go deeper: quarterly calendar + safe harbor; hourly rate needed to match
#     a salary (utilization slider - an assumption, not data); QBI
#
# GO DEEPER (honors): QBI deduction (20%, permanent; included in the math),
#   SEP vs Solo 401k, S-corp election, hobby vs business, home office
#
# CAPSTONE PIECE: persona's income type (W-2, side gig, or self-employed)
#
# RESOURCES
#   https://math.dartmouth.edu/~mqed/FinancialLiteracyProject/FLTakeHome.php
#   https://www.irs.gov/businesses/small-businesses-self-employed
#   https://www.irs.gov/node/158061  (OBBBA: what gig workers should know)


# =============================================================================
# UNIT 2 - TRACKING, BUDGETING, AND SPENDING BEHAVIOR
# =============================================================================
#
# DECISION ANCHOR: spending your paycheck; planning a first apartment
#
# GOAL: Build a realistic monthly budget from take-home pay (Unit 1), track
#       actual spending against it, and recognize the behavioral traps.
#
# KEY POINTS
#   - Constructing a budget: track actual spending first (budgeting app,
#     bank's built-in tools, or a spreadsheet template), then update the plan
#     (Mint shut down in 2024: use a Google Sheets template or the bank's app)
#   - Fixed vs variable expenses; needs vs wants
#   - Rules of thumb (e.g. 50/30/20) as a starting point, not a law
#   - "Pay yourself first": automate savings before spending
#   - Emergency fund: start with $500-1,000; build to 3-6 months of expenses
#     after the first full-time job
#   - First apartment costs: rent burden, security deposit, utilities, reading
#     a lease, renters insurance
#   - Behavioral finance: lifestyle creep, social-media spending pressure,
#     loss aversion, present bias - and how automation beats willpower
#   - Supporting family / remittances are real budget lines for many students
#   SELF-EMPLOYED PERSONA (10 min): budget an irregular income from your
#     lowest typical month; pay yourself a steady "salary" from a business
#     account; pricing - the hourly rate needed to match a salaried job
#
# MISCONCEPTION CHECK: "A budget means I can't spend money on fun."
#
# SENSITIVITY: present household spending data as information, not as a
#   benchmark students' families are judged against.
#
# DATA NOTEBOOK [DONE] unit_02_where_does_the_money_go.ipynb
#   - Sliders: example dropdown (full-time $20/hr with a roommate / teen
#     part-time living at home), wage, hours, ME/NH, 10 budget lines
#   - Part 1: your budget vs 50/30/20 (take-home from edu_tax, same as 1A)
#   - Part 2: BLS Consumer Expenditure Survey via FRED (CXU...LB0402M under
#     25, LB0101M all, LB0102M-LB0106M income quintiles): category shares,
#     housing share by income group vs your plan
#   - Part 3: Fed SHED $400 question (course_facts.json) + simulated year of
#     surprise expenses with vs without a starter fund, card rate from FRED
#     TERMCBCCINTNS (edu_finance.simulate_surprises)
#   - Part 4: Zillow Observed Rent Index for Portland/Lewiston/Bangor/Augusta
#     ME, Manchester NH, US vs 30% of pay; roommates slider; upfront cash and
#     Maine's 2-month security deposit cap (14 M.R.S. 6032); lease checklist
#   - Go deeper: lifestyle creep; Jordan's seasonal income smoothed with a
#     business account (self-employed persona thread)
#   - Budgeting tool: Google Sheets template or the bank's app (Mint is gone)
#   [TODO] (M) Rent burden by Maine county - ACS B25070/B25064 (needs a free
#       Census API key; cache the result so students don't need one)
#
# CAPSTONE PIECE: persona's monthly budget and starter emergency fund
#
# RESOURCES
#   https://math.dartmouth.edu/~mqed/FinancialLiteracyProject/FLhouseholdbudget.html


# =============================================================================
# UNIT 3 - BANKING, SAVING, AND INFLATION
# =============================================================================
#
# DECISION ANCHOR: opening your own checking and savings accounts
#
# GOAL: Choose the right place to keep money for a given goal and time frame,
#       and explain why cash loses value to inflation.
#
# KEY POINTS
#   Why do we save? (emergencies, short-term goals, long-term goals)
#   Checking vs savings / money market accounts; high-yield vs big-bank rates
#   Banking pitfalls and protections:
#     - Overdraft fees and how to avoid them
#     - Fintech apps are often NOT banks; FDIC coverage depends on the partner
#       bank (Synapse collapse, 2024)
#     - Being unbanked; costs of check cashers and prepaid cards
#     - FDIC: $250k per depositor, per bank, per ownership category
#     - SIPC at a brokerage: $500k incl. $250k cash; protects against broker
#       failure, NOT investment losses
#   CDs vs US Treasuries
#     - T-bills and new Treasuries can be bought at any brokerage (easier than
#       TreasuryDirect)
#     - I bonds: $10k/yr electronic; paper I bonds via tax refund ended 2025
#       [verify]
#     - Tax treatment: Treasury interest is exempt from state income tax, bank
#       interest is not
#   Differences between savings accounts, CDs, bonds, and stocks:
#     FDIC vs non-FDIC; price risk vs no price risk; bank vs brokerage
#   Inflation: money in a 0.01% account loses purchasing power
#   SELF-EMPLOYED PERSONA (10 min): a bigger emergency fund for irregular
#     income; a separate high-yield savings account for tax set-asides
#
# MISCONCEPTION CHECK: "Money in the bank is safe, so it can't lose value."
#
# DATA NOTEBOOK [DONE] unit_03_is_your_savings_keeping_up.ipynb
#   - Sliders: amount, start year (1934+; default 2009), big-bank rate
#   - Part 1: comparison table (checking / savings / CD / T-bill / stocks) and
#     today's rates vs past-12-month inflation: FDIC national savings (SNDR),
#     12-month CD (NDR12MCD), 3-month T-bill (TB3MS)
#   - Part 2: buying power of savings since the start year: mattress, big
#     bank, national average (SAVNRNJ 2009-21 joined to SNDR), T-bills
#     (edu_finance.grow_savings). T-bills roughly match inflation over long
#     stretches but have lagged since 2000
#   - Part 3: every FDIC bank failure since 1934 (FDIC BankFind API) + the
#     FDIC no-loss record; $250k coverage, NCUA, apps aren't banks (Synapse
#     2024), SIPC $500k/$250k cash
#   - Part 4: FDIC unbanked survey (4.1% of households, 2025) + fee
#     calculator (overdrafts, check cashing); how to avoid overdrafts
#   - Go deeper: CD vs T-bill after Maine tax (edu_tax.interest_tax_rates);
#     Jordan's tax set-aside in a high-yield account; I bonds (text + link,
#     TreasuryDirect blocks automated downloads)
#
# CAPSTONE PIECE: where the persona keeps each pot of money
#
# RESOURCES
#   https://math.dartmouth.edu/~mqed/FinancialLiteracyProject/investingsavings4.html
#   Historical savings rates:
#   https://www.fdic.gov/resources/bankers/national-rates/previous-rates.html


# =============================================================================
# UNIT 4 - COMPOUNDING, BOTH DIRECTIONS (+ THE "START EARLY" HOOK)
# =============================================================================
#
# DECISION ANCHOR: "Is it worth starting to invest at 16-18 with small
#   amounts?" (moved up from the old retirement unit - this is the course's
#   big motivational hook)
#
# GOAL: Explain how compound interest works for you when saving and against
#       you when borrowing, and read an amortization schedule.
#
# KEY POINTS
#   - Simple vs compound interest; Rule of 72; APR vs APY
#   - Starting early: an 18-year-old who invests for 10 years and stops vs a
#     28-year-old who starts and never stops
#   - Loans: cars, houses, school, healthcare, business
#   - Bonds and savings accounts are the lender's side of the same math
#   - Amortizing loans (mortgage, auto, federal student loans) charge interest
#     on the outstanding balance; each payment splits between interest and
#     principal
#   - Credit cards are the true compounding-against-you example (daily
#     compounding). Student loans "compound" only when unpaid interest is
#     capitalized (e.g. in-school accrual)
#   - Total cost of a loan: term and rate (36 vs 72 vs 84-month car loan)
#
# MISCONCEPTION CHECK: "Starting 10 years later just means 10 years less
#   growth." (It costs far more than that.)
#
# DATA NOTEBOOKS
#   *** [DONE] unit_04_start_early.ipynb  (sliders)
#       - Simple vs compound, Rule of 72; APR vs APY in Go deeper
#       - Early (18-28) vs Late (28-65), at a steady return and for every
#         January start in Shiller's data (1871-1977 starts). FINDING: Early
#         wins only 42% of starts, but gets close with ~1/4 of the money.
#         Teach that, not "the early starter always wins"
#       - Car loan amortization and 36-84 month total cost; mortgage with
#         extra payments and student loan accrual in Go deeper
#       - Engine: edu_finance.replay_history (any monthly plan through every
#         stretch of history) + edu_data.stock_history. Reuse in Units 9-13
#   [FIX]  growth rate and expense ratio-Copy1.ipynb
#       - The cell labelled "compound interest loan - student loan" actually
#         calculates SIMPLE interest with no payments. Reframe as above
#       - Compounding and loans are now covered by unit_04_start_early.ipynb;
#         the expense-ratio part duplicates the Unit 10 notebook. Can be
#         deleted once nothing else in it is wanted
#
# CAPSTONE PIECE: persona's first-year investing contribution and 40-year
#   projection
#
# RESOURCES
#   https://math.dartmouth.edu/~mqed/FinancialLiteracyProject/carpurchase1.php


# =============================================================================
# UNIT 5 - CREDIT SCORES, CREDIT CARDS, AND ALTERNATIVE CREDIT
# =============================================================================
#
# DECISION ANCHOR: your first credit card (or being added as an authorized
#   user); a BNPL checkout button
#
# GOAL: Explain what drives a credit score and use credit in a way that builds
#       history without paying interest.
#
# KEY POINTS
#   The importance of a good credit score
#     - Affects renting, some job applications, loan rates, insurance premiums
#     - What goes into a score: payment history, utilization, length of
#       history, new credit, credit mix
#     - Credit reports vs scores; reports are free WEEKLY at
#       AnnualCreditReport.com
#   First card
#     - CARD Act: under 21 needs independent income or a cosigner
#     - Student or secured cards are typical first cards
#     - Goal of a first card = building credit history. Rewards are a bonus
#       and worth something ONLY if you pay in full every month
#     - Authorized user: builds history but ties your credit to someone
#       else's habits
#   The risks
#     - Average APR is now ~20%+; minimum payment trap
#     - Rule: only charge what you can pay in full every month
#   Alternative credit (matters most to lower-income students)
#     - Buy-now-pay-later: easy to stack hidden debt; FICO now has scores that
#       include BNPL
#     - Payday loans, rent-to-own: effective APRs
#   Bankruptcy: brief - what it is and what it does to credit (no judgment)
#
# MISCONCEPTION CHECK: "If I make the minimum payment, I'm fine."
#
# DATA NOTEBOOKS
#   *** [DONE] unit_05_minimum_payment_trap.ipynb  (sliders)
#       - $3k balance: minimum only vs freezing the first minimum vs a fixed
#         payment; card APR vs savings rate since 2009
#       - Credit score weights, utilization, first card, "who is building
#         credit?" check; payday / late fee APRs, rollovers, BNPL
#       - Go deeper: avalanche vs snowball, what a better score is worth
#         (example rates), bankruptcy
#       - Engine: edu_finance.card_payoff, minimum_payment, fee_as_apr
#   [TODO] (M) Serious delinquency, ages 18-29 vs others - NY Fed Household
#       Debt and Credit Report (xlsx)
#   [TODO] (S) Total interest on a car loan / mortgage by FICO band - myFICO
#       rate table, entered by hand with a citation
#   [DONE] (S) Effective APR of a payday loan or late fee vs a credit card
#       (in the unit 5 notebook)
#
# CAPSTONE PIECE: persona's credit-building plan
#
# RESOURCES
#   https://www.bankrate.com/finance/credit-cards/credit-card-payoff-calculator/
#   https://www.annualcreditreport.com


# =============================================================================
# UNIT 6 - PROTECTING YOUR MONEY: SCAMS, FRAUD, AND IDENTITY THEFT
# =============================================================================
#
# DECISION ANCHOR: a DM offering a "job", an investment tip, or a Venmo
#   request
#
# GOAL: Recognize common scams aimed at young people and know what to do if
#       one happens.
#
# KEY POINTS
#   - Common scams: fake jobs / check overpayment, Zelle/Venmo/CashApp
#     payment scams, crypto "pig butchering" and romance scams, sextortion,
#     fake tech support, phishing
#   - Identity theft; credit freezes are free (also available for minors)
#   - Products to be skeptical of: "guaranteed" returns, MLMs, whole life /
#     IUL "be your own bank" pitches on social media, high-commission
#     annuities, structured products (folded in here)
#   - Consumer protection: where to report (FTC, CFPB, IC3); disputing charges
#
# MISCONCEPTION CHECK: "Only old people fall for scams." (Young adults report
#   losing money to fraud at high rates.)
#
# DATA NOTEBOOK *** [DONE] unit_06_scams_and_fraud.ipynb  (sliders)
#   fraud reports and losses by age and payment
#   method - FTC Consumer Sentinel Network data book
#
# CAPSTONE PIECE: persona's "protect yourself" checklist (freeze, 2FA, etc.)


# =============================================================================
# UNIT 7 - BIG DECISIONS NOW: PAYING FOR COLLEGE AND CARS
# =============================================================================
#
# DECISION ANCHOR: FAFSA, college aid offers, a first car
#   (moved up from the old "large debt" unit - seniors face these now)
#
# GOAL: Compare the true cost of post-secondary options against expected
#       earnings and borrow responsibly for school and cars.
#
# KEY POINTS
#   Paying for college
#     - FAFSA (2027-28) and why to file even if you think you won't qualify
#     - Reading an aid offer: grants vs loans vs work-study; net price
#     - Community college, trade programs, apprenticeships, military as
#       alternatives
#     - How much to borrow: total borrowing less than expected first-year
#       salary (rule of thumb)
#     - Federal vs private student loans. Rules changed for new loans from
#       July 1, 2026 [verify]: Grad PLUS eliminated, Parent PLUS capped,
#       income-driven plans replaced by the Repayment Assistance Plan (RAP),
#       SAVE gone. Teach the current rules
#   Cars
#     - New vs used; depreciation; total cost of ownership incl. insurance
#     - Loan term and rate (links back to Unit 4 amortization)
#     - The new car-loan interest deduction (2025-28, new US-assembled cars
#       only) should NOT drive the decision [verify]
#
# MISCONCEPTION CHECK: "The sticker price is what college costs." /
#   "All college debt is good debt."
#
# DATA NOTEBOOKS
#   *** [DONE] unit_07_college_and_cars.ipynb  (sliders)
#       - Sticker vs net price for 45 ME/NH schools, debt vs pay by major
#         (US, plus each ME/NH program), paths after high school including not
#         finishing, loan plans, cost of owning a new vs used car
#       - FINDING: for families under $30k, Bates, Bowdoin, and Colby had lower
#         net prices than UMaine; debt varies little by major, pay a lot
#       - Data: tools/refresh_scorecard.py (bulk files, no key needed)
#       - Original plan:
#       - Median debt vs earnings by school and field of study
#       - Data: College Scorecard field-of-study API
#         (api.data.gov/ed/collegescorecard/v1); NY Fed "Labor Market for
#         Recent College Graduates". Widget: pick a school and major
#   [DONE] (S) Student loan repayment: Tiered Standard vs RAP (in unit 7)
#   [DONE] (S) New vs used cars (in unit 7; depreciation is a slider, not data)
#
# CAPSTONE PIECE: persona's post-high-school path and how it's paid for; car
#   decision


# =============================================================================
# UNIT 8 - INSURANCE AND TURNING 18
# =============================================================================
#
# DECISION ANCHOR: getting added to (or buying) auto insurance; turning 18
#
# GOAL: Identify which insurance a young adult needs and why, and know what
#       legal paperwork matters at 18.
#
# KEY POINTS
#   - Why insurance exists: protecting against rare, expensive events
#   - Auto insurance (lead with this - teens deal with it now)
#   - Health insurance: staying on a parent's plan to 26, premiums,
#     deductibles, out-of-pocket max. From 2026, bronze/catastrophic
#     marketplace plans are HSA-eligible [verify]. Check the current status
#     of ACA enhanced subsidies before teaching marketplace costs
#   - Renters insurance
#   - Employer benefits at a first job: choosing a health plan (HSA vs PPO),
#     disability coverage
#   - Life insurance: term vs whole life (most young people without
#     dependents need none)
#   - Turning 18: healthcare proxy / power of attorney (HIPAA locks parents
#     out), beneficiary designations on accounts
#   SELF-EMPLOYED PERSONA (10 min): no employer coverage - buying your own
#     health insurance (marketplace, self-employed health insurance
#     deduction) and disability insurance (a tattoo artist's hands are their
#     income)
#
# MISCONCEPTION CHECK: "Insurance is a waste if I never file a claim."
#
# DATA NOTEBOOKS (built: Topics/unit_08_insurance_and_turning_18.ipynb)
#   [DONE] (M) "Why insure?" - medical spending is highly concentrated (top 5%
#       of people account for about half of spending). Monte Carlo of
#       out-of-pocket cost with and without a plan. Data: MEPS; KFF Employer
#       Health Benefits Survey. Widget: deductible
#   [DONE] (S) Car insurance costs and teen crash risk - BLS CUUR0000SETE (not on FRED);
#       IIHS / FARS crash rates by age
#   [DONE] (S) Term life premium vs mortality by age - SSA period life table
#
# GO DEEPER (honors): annuities - insurance against outliving your money;
#   annuity payout vs the 4% rule using the longevity distribution (M)
#
# CAPSTONE PIECE: persona's insurance checklist


# =============================================================================
# UNIT 9 - RISK AND REWARD
# =============================================================================
#
# DECISION ANCHOR: friends talking about crypto, meme stocks, or a
#   sports-betting app
#
# GOAL: Describe the risk/return tradeoff between cash, bonds, and stocks,
#       match an investment to a goal's time horizon, and tell investing apart
#       from gambling using expected value.
#
# KEY POINTS
#   - Stocks, bonds, cash/CDs: what you actually own with each
#   - Higher expected return comes with more uncertainty
#   - Time horizon: money needed in 1 year vs 40 years
#   - Look at a distribution of outcomes, not a single number
#   - Expected value: why the house always wins (sports betting, prediction
#     markets, sweepstakes casinos, lottery) vs positive expected return of a
#     diversified stock portfolio
#   - Crypto and meme stocks: speculation vs investing; volatility
#
# MISCONCEPTION CHECK: "Stocks are just gambling."
#
# DATA NOTEBOOKS
#   *** [DONE] unit_09_replay_history.ipynb  (sliders)
#       - FINDING: after inflation, stocks lost in ~31% of 1-year holds and
#         ~0% of 20-year holds; bonds lost in ~24% of 20-year holds
#       - Also covers crashes and recovery times, sports betting expected
#         value, Bitcoin falls, and stock/bond mixes (Go deeper)
#       - Original plan:
#       - Real outcomes for 1, 5, 10, 20, 30 years for stocks, bonds, and
#         bills: fan or box chart plus probability of loss
#       - Teach: the spread of annualized returns shrinks with time while the
#         spread of ending wealth grows. Frame as "replay history", don't
#         teach bootstrapping. Widgets: horizon, stock/bond mix
#       - Data: Shiller 1871+ (already in Datasets/), JST Macrohistory
#       - Builds the rolling-window / bootstrap engine reused in Units 4, 10,
#         11, 12 and 13
#   [TODO] (S) Risk vs return scatter, 1928+ for stocks, T-bills, T-bonds, Baa
#       corporates, real estate - Damodaran histretSP.xls
#   [DONE] (S) Expected value of a sports bet vs the same money invested (in
#       the unit 9 notebook). Lottery ticket version still possible
#
# CAPSTONE PIECE: persona's goals sorted by time horizon


# =============================================================================
# UNIT 10 - INVESTING: DIVERSIFICATION, PRODUCTS, AND COSTS
# =============================================================================
# (merges the old Diversification and Products & Costs units - four separate
#  investing units was too many for this age group)
#
# GOAL: Explain why holding many investments across asset classes and
#       countries reduces risk, and compare investment products by what they
#       hold and what they cost.
#
# KEY POINTS - train of logic:
#   1. Frequent trading hurts returns: most active traders underperform
#      (Barber & Odean 2000; Morningstar "Mind the Gap"). Name what teens
#      actually see: options, leverage, day-trading apps, prop-firm
#      "challenges"
#   2. Picking stocks to hold for a long time is hard - most stocks
#      underperform the index; about 4% of stocks created all net wealth
#      (Bessembinder 2018). 1st level of diversification: hold hundreds or
#      thousands of stocks
#   3. Asset class diversification
#   4. Global diversification
#   Products: individual stocks and bonds; mutual funds vs ETFs; allocation /
#     target date funds; I bonds and T-bills
#   Costs: expense ratios and advisor fees
#   Active vs passive: most active funds underperform their index after fees
#   Types of advisors and how they're paid (fee-only fiduciary, commission,
#     robo)
#   (tie-in: the Flask app's Allocation Plot shows an allocation over time)
#
# MISCONCEPTION CHECK: "A 1% fee is small."
#
# DATA NOTEBOOKS
#   [DONE] unit_10_diversification_and_fees.ipynb  (sliders)
#       - Fees over 5-50 years across every start month since 1871, in real
#         dollars; picking stocks in a made-up market; longest recovery by
#         country (OECD); missing the best AND worst months; choosing a fund
#       - Country data is OECD, not msci_world_*.xls: MSCI's files say they
#         can't be used without written permission
#   [DONE/REPLACED by unit 10] (S) Impact of expense ratios.ipynb
#       - Convert to real terms; show the result as a function of years and
#         across many start dates (currently one 1990-2022 window, which
#         flatters the result); add monthly contributions, a horizon slider,
#         and a 1% advisor AUM fee over 40 years; report in dollars
#       - yf.download(['^SP500TR'])['Adj Close'] breaks on newer yfinance
#         (auto_adjust now defaults to True and a list returns MultiIndex
#         columns). Use a string ticker with auto_adjust=False; note that
#         `end` is exclusive
#   [DONE, with months] (S) "Missing the best 10 days" - ^SP500TR; also show the worst days
#       to be fair; cite Barber & Odean and Mind the Gap
#   [DONE, simulated] (M) Single stocks vs the index - portfolio volatility vs number of
#       stocks; label any current-constituents universe as survivorship-biased
#   [TODO - move into repo] (M) asset class diversification.ipynb (currently
#       only at localhost .../Financial Literacy Class/diversification/):
#       correlations and a simple frontier using JST and Damodaran
#   [TODO - move into repo] (M) international.ipynb ("stock data too hard"):
#       real cumulative equity return by country from JST eq_tr (Japan after
#       1990, Italy, US as an outlier); Ken French country portfolios; local
#       msci_world_*.xls
#   [TODO] (S) Share of active funds underperforming at 1/5/10/15/20 years +
#       persistence scorecard - S&P SPIVA US Scorecard, entered by hand
#   [TODO] (S) Asset-weighted expense ratio trend - ICI Fact Book
#
# GO DEEPER (honors)
#   - Glide path vs static allocation: present as a TRADEOFF, not a proven
#     improvement (see Cederburg et al. 2023). Bootstrap from Shiller/JST (L)
#   - Portfolio factor analysis - Portfolio Visualizer
#
# CAPSTONE PIECE: persona's investment allocation
#
# RESOURCES
#   https://www.investopedia.com/terms/e/expenseratio.asp


# =============================================================================
# UNIT 11 - ACCOUNTS AND TAXES ON INVESTING
# =============================================================================
#
# DECISION ANCHOR: opening a custodial Roth IRA with summer-job earnings;
#   enrolling in a first employer's 401k
#
# GOAL: Choose the right account type for a goal and explain how each one is
#       taxed.
#
# KEY POINTS
#   Accounts vs investment products: an account (IRA, 401k, brokerage) is a
#   container; a fund is what goes inside it
#   Account types and limits [verify]:
#     - 401k/403b: $24,500 (2026) / $25,500 (2027)
#     - Traditional vs Roth IRA: $7,500 (2026 and 2027)
#     - Custodial Roth IRA for teens: contributions capped at the lesser of
#       earned income or the IRA limit; earnings must be real and documented;
#       contributions (not earnings) can be withdrawn anytime
#     - HSA: $4,400 self-only (2026)
#     - 529: 529-to-Roth rollover ($35k lifetime, account open 15+ years);
#       now also covers credential / trade programs
#     - Trump Accounts: any child under 18 with an SSN; up to $5k/yr from
#       July 4, 2026; $1,000 federal seed for births 2025-28. Many students
#       are eligible
#     - Taxable brokerage
#   Employer match: contribute at least enough to get the full match; vesting
#     schedules
#   Investment management: index investing, auto rebalancing, discipline,
#     consistent investing with each paycheck (tie-in: the Flask app's
#     Rebalance page)
#   Tax detail that now has context (moved from the old tax unit):
#     - AGI and deductions. Above-the-line: traditional IRA, HSA contributions
#       made directly, student loan interest, half of SE tax. (401k money is
#       excluded from W-2 wages, not deducted)
#     - Standard deduction vs itemizing: $16,100 single / $32,200 MFJ (2026)
#       [verify]; most filers take the standard deduction
#     - Deductions vs credits (a $1 credit beats a $1 deduction): AOTC, EITC,
#       child tax credit ($2,200 [verify])
#     - Capital gains: short-term taxed as income vs long-term at lower rates
#       (incl. the 0% bracket); dividends; kiddie tax for a minor's
#       investment income
#     - Tax drag of trading and the value of deferring capital gains
#   Teen-level tax planning: Roth while your bracket is low, hold investments
#   for long-term gains, the withholding / refund tradeoff
#   SELF-EMPLOYED PERSONA (10 min): Roth IRA from self-employment income;
#     SEP vs Solo 401k as honors (a SEP is limited to ~20% of net earnings)
#
# MISCONCEPTION CHECK: "A Roth IRA is an investment." (It's an account.)
#
# DATA NOTEBOOKS
#   *** [DONE] unit_11_accounts_and_taxes.ipynb  (sliders)
#   [DONE] (M) Roth vs Traditional vs taxable after 40 years - show the
#       equivalence result when tax rates are equal, then vary them. Widgets:
#       tax rate now and in retirement, dividend yield, turnover
#   [DONE] (S) Employer match as an instant 50-100% return
#   [DONE] (S) Custodial Roth: $2k a year from 15 to 18, value at 65 across
#       historical paths (reuses the Unit 9 engine)
#   [DONE] (S) $1,000 deduction vs $1,000 credit by bracket
#   [DONE, as text] (S) Share of filers taking the standard deduction before and after
#       TCJA (about 70% -> about 90%) - IRS SOI Publication 1304, Table 1.2
#   [REPLACED by edu_finance.taxable_account and unit 11 "Go deeper"] (M)
#       impact_of_defering_capital_gainz.ipynb (old file kept). Its problems:
#       - Three models give different answers; replace with one lot-level (or
#         average-cost) model
#       - Off-by-one: range(1, periods) skips the final year's growth
#       - Cost basis tracked inconsistently between the traded and untraded
#         slices
#       - Taxes a 6% REAL return; taxes apply to nominal gains, so the drag is
#         understated. Use ~6% real + ~2.5% inflation, report in real terms
#       - Ignores annual dividend tax, the 0% capital-gains bracket, and
#         step-up in basis at death
#
# GO DEEPER (honors): itemized deduction detail (medical over 7.5% of AGI,
#   mortgage interest, SALT cap $40,000 in 2025 rising 1%/yr, phasing down
#   above $500k MAGI, back to $10k in 2030 [verify]); cash-flow tax planning
#
# CAPSTONE PIECE: which accounts the persona uses, in what order


# =============================================================================
# UNIT 12 - THE LONG HORIZON: HOUSING, SOCIAL SECURITY, AND RETIREMENT
# =============================================================================
#
# GOAL: Think through the decisions that play out over decades: where to live,
#       how Social Security works, and how retirement savings are drawn down.
#
# KEY POINTS
#   - Renting vs buying a home: price-to-rent, maintenance, taxes, opportunity
#     cost, flexibility
#   - Social Security: how benefits are earned, what share of income it
#     replaces, claiming at 62 vs 67 vs 70. The trust fund is projected to run
#     short in 2032 (retirement fund) or 2034 (combined), after which about
#     78-83% of benefits could be paid unless Congress acts - not "it won't exist," not silence
#   - Longevity: planning for a long life
#   SELF-EMPLOYED PERSONA (10 min): self-employment tax earns Social Security
#     credits - unreported cash income means lower future retirement and
#     disability benefits
#
# DATA NOTEBOOKS
#   *** [DONE] unit_12_the_long_horizon.ipynb  (sliders)
#   [DONE] (L) Rent vs buy calculator - CSUSHPINSA vs CPI rent CUSR0000SEHA,
#       price-to-rent ratio, MORTGAGE30US, Zillow ZHVI / ZORI for local metros
#   [DONE] (M) Social Security - SSA OCACT replacement rates by earnings
#       level; AWI and bend points; claiming ages; Trustees Report trust fund
#       ratio and depletion year
#   [DONE, CDC table] (S) Probability a 65-year-old reaches 90
#
# GO DEEPER (honors)
#   [REPLACED by unit 12 Part 4 and "Go deeper"; old file kept, still not
#       runnable] (M-L) spending_rules_in_retirement.ipynb - 4% rule vs Yale
#       rule. Its loader now uses the corrected stock history. Its problems:
#       - !! Hard-coded FRED API key (already pushed to GitHub): rotate it,
#         read from an environment variable, or use FRED's keyless CSV
#         endpoint
#       - Not runnable top to bottom: variables used before defined; dt, yf,
#         cut_off_after_phrase not imported; a pd.read_csv("") call
#       - JSTdatasetR6.xlsx missing from Datasets/
#       - Shiller columns 9/18 are real indices; converting back to nominal by
#         ADDING monthly CPIAUCSL change mixes deflators and should be
#         multiplicative - better to rebuild from Shiller nominal price,
#         dividend and GS10 columns
#       - "Long Bonds" is a GS10-based 10-year proxy, not long bonds
#       - One ~37-year path (1987+, limited by BTOP50) that includes the CTA
#         strategy's best years; "60/40/40 dominates" is period selection.
#         Use rolling 30-year windows (Shiller 1871+) and JST cross-country
#       - Yale rule starts at 5.25% vs 4%, so higher spending is partly built
#         in; spending charts are nominal
#       - Use TB3MS not FEDFUNDS as risk-free; resample('A') and .last("D")
#         are deprecated
#   - Home equity loans
#
# CAPSTONE PIECE: persona's 10-year projection


# =============================================================================
# UNIT 13 - CAPSTONE: A FINANCIAL PLAN FOR A PERSONA
# =============================================================================
#
# Built one section per unit, not as a single final project.
#
# PERSONAS: span incomes, gig work, community college, straight into a trade,
#   four-year college, military. Default = a W-2 job plus a side gig (the most
#   common real situation); about 1 in 4 personas fully self-employed. The
#   capstone dashboard needs a "1099 mode" (irregular monthly income, SE tax,
#   set-aside %) - built on edu_tax.py.
#
# RUNNING PLAN SECTIONS: take-home pay -> budget -> emergency fund -> where
#   money is kept -> investing start -> credit plan -> protection checklist ->
#   college/car decision -> insurance -> goals by horizon -> allocation ->
#   accounts -> 10-year projection
#
# FINAL DELIVERABLE
#   1. The plan
#   2. One sensitivity analysis in a notebook (what if returns are lower,
#      rent is higher, income drops)
#   3. An "advise a friend" letter or presentation defending the tradeoffs
#   Rubric: accuracy, use of evidence, reasoning about tradeoffs, reflection
#
# OPTIONAL REAL-WORLD ACTIONS (never graded on real money): file a return for
#   a refund, set a savings goal, run a FAFSA estimate, freeze your credit
#
# DATA NOTEBOOKS (built: Topics/unit_13_your_financial_plan.ipynb)
#   [DONE] (L) One widget dashboard that chains course modules: salary ->
#       take-home -> budget -> emergency fund -> 401k with match -> 10-year
#       fan chart (replays every 10-year stretch of history instead of a
#       bootstrap, to match Unit 9)
#   [PARTLY DONE] (S) Context charts: median net worth by age (DONE, Fed SCF
#       2025). Not built:
#       bankruptcy filings per year (US Courts Table F-2); tuition vs CPI
#       (CUSR0000SEEB01) for 529 planning


# =============================================================================
# SHARED NOTEBOOK INFRASTRUCTURE (build before the next wave of notebooks)
# =============================================================================
#
# 1. edu_data.py - one loader per source, every loader caches to
#    Datasets/cache/*.csv and reads the cache first, so class runs offline
#    and doesn't depend on live APIs or keys:
#      fred(id)       FRED keyless CSV endpoint
#                     https://fred.stlouisfed.org/graph/fredgraph.csv?id=<ID>
#      yahoo(ticker)  auto_adjust=False, one ticker at a time, flat columns
#      shiller(), jst(), damodaran()
#    Replace the cwd-string path hack (cut_off_after_phrase) with
#    pathlib.Path(__file__).parent; remove hard-coded slices (BTOP50
#    iloc[:38], MSCI iloc[4:-19]) and chained assignment in the JST loader
# 2. DATA_SOURCES.csv manifest - source, URL, series ID, retrieval date,
#    real/nominal flag for each dataset
# 3. edu_finance.py - amortize, fv, bracket-driven tax_owed, fica, lot-level
#    capital-gains tax model, rolling/bootstrap engine; pytest tests for the
#    tax and amortization math
# 4. edu_plot.py - one style, dollar and percent axis formatters, log-scale
#    helper, "real 20XX $" label, source footnote
# 5. Reproducibility - add ipywidgets and python-dotenv, pin versions; run
#    nbmake or papermill in CI so every notebook runs top to bottom;
#    nbstripout to keep outputs out of git
#
# BUILD ORDER (highest impact first, marked *** above):
#   1. Marginal vs effective tax + paycheck waterfall (Unit 1)        S
#   2. [DONE] Minimum payment trap + APR vs savings rate (Unit 5)     S
#   3. Replay history: outcomes by holding period (Unit 9)            M
#      (engine DONE: edu_finance.replay_history; unit_09 notebook DONE)
#   4. [DONE] Start early: 18 vs 28 (Unit 4)                          S
#   5. [DONE] College debt vs earnings by major (Unit 7)              M


# =============================================================================
# REVIEW LOG - WHAT CHANGED AND WHY (Dec 2026)
# =============================================================================
#
# Education researcher (structure):
#   - Reordered to money now -> borrowing/protection -> growing money; tax
#     detail moved from Unit 2 to the accounts unit where it has context
#   - "Start early" moved from retirement to the compounding unit as the hook
#   - College and cars moved up; insurance moved up and leads with auto/health
#   - Merged diversification + products/costs; demoted advanced material to
#     honors
#   - Added the unit template, notebook skeleton, coding tiers, assessment,
#     incremental capstone, and equity guidelines
#
# CFP (topics):
#   - Added: scams/identity theft (new Unit 6), FAFSA/paying for college,
#     gambling/crypto/meme stocks with expected value, BNPL and payday loans,
#     gig income taxes, behavioral finance, benefits enrollment, overdraft /
#     fintech-not-a-bank, first apartment, turning-18 paperwork
#   - Updated for 2026: OBBBA tips/overtime, SALT cap, standard deduction,
#     contribution limits, Trump Accounts, 529-to-Roth, student loan changes,
#     weekly free credit reports, SS wage base and trust fund outlook
#   - Corrected: 401k is excluded from wages (not deducted) and still pays
#     FICA; Treasuries can be bought at any brokerage
#   - Reframed: "2% back" -> first card is for building history; trading ->
#     evidence; glide path -> tradeoff
#   - Demoted: structured products (folded into "be skeptical"), annuities,
#     home equity, factor analysis, itemized detail, EE bonds
#
# Economist (data):
#   - Data source, chart, widget, and difficulty for every unit
#   - Methodology fixes for all existing notebooks (see [FIX] entries)
#   - Shared infrastructure and build order
#   - Security: FRED API key committed in e8a008c and pushed to
#     origin/retirement_spending_rules - rotate the key
