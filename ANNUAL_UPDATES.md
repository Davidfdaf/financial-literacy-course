# Annual update checklist

Tax figures, limits and data change every year. This file lists everything in the course materials that needs updating, where to get the new numbers, and when they're usually published.

**How it's set up:** the notebooks don't contain typed-in tax figures. Every figure, source link and year comes from three data files:

| File | Holds |
|---|---|
| `Datasets/tax_params_<year>.json` | All tax figures, plus source links (`references`) and each item's verification `status` |
| `Datasets/course_facts.json` | Non-tax figures quoted in the notebooks (BLS hourly share, contractor share) |
| `Datasets/cache/*.csv` | Saved copies of FRED data series |

The code always uses the **newest** `tax_params_<year>.json` it finds, and the **newest complete year** of data. So the yearly update is mostly editing data files.

**When:** do it in **January**, before second semester. By then the IRS, SSA and Maine have announced the new year's figures, and the previous year's data is complete.

---

## 0. Still to check for 2026 (do this first)

These are flagged `verify` in `Datasets/tax_params_2026.json`. They came from secondary sources and haven't been confirmed against the primary source yet.

- [ ] **Maine brackets, standard deduction, personal exemption.** Currently 5.8% / 6.75% / 7.15%, cut-offs at $27,400 and $64,850, a $15,700 standard deduction and a $5,300 exemption. Check against the [MRS 2026 rate schedule](https://www.maine.gov/revenue/sites/maine.gov.revenue/files/2026-05/ind_tax_rate_sched_2026_rev.pdf) in a browser; Maine's site blocks automated downloads. **Once confirmed, replace Maine's `status` with something like "verified against the MRS PDF on <date>"**. The notebooks show a "Teacher: confirm" line whenever the status contains the word "verify", so leave that word out ("verified" is fine).
- [ ] **Maine: does a dependent get the personal exemption?** Currently assumed no.
- [ ] **Federal dependent standard deduction minimum.** Currently $1,350, the 2025 value. Check that the earned-income add-on is still $450. Both are in [Rev. Proc. 2025-32](https://www.irs.gov/pub/irs-drop/rp-25-32.pdf), section 4.
- [ ] **Tips and overtime deduction amounts.** Currently $25,000 and $12,500 (`temporary_deductions`).

---

## 1. When things are published

| Usually published | What | Source |
|---|---|---|
| Mid-October | Social Security wage base and COLA | [SSA](https://www.ssa.gov/oact/cola/cbb.html) |
| October–November | Federal brackets, standard deduction, dependent deduction, other indexed amounts | IRS Revenue Procedure (IRS newsroom: "inflation adjustments for tax year ____") |
| November | 401k / IRA contribution limits (later units) | IRS newsroom |
| Late in the year; **can be revised mid-year** (the 2026 schedule was revised in May 2026) | Maine brackets, standard deduction, exemption, phase-outs | [Maine Revenue Services](https://www.maine.gov/revenue/) individual income tax rate schedule |
| Mid-January | December CPI, so the previous year is complete | BLS, via FRED |
| Early January | December employment, so the previous year's averages are complete | BLS CPS, via FRED |
| Spring | Share of workers paid hourly | BLS *Characteristics of Minimum Wage Workers* |
| Irregular (2017, 2023, ...) | Share who are independent contractors | BLS *Contingent and Alternative Employment Arrangements* |
| Early May | Share of adults who'd cover a \$400 expense with cash | Federal Reserve *Economic Well-Being of U.S. Households* (SHED) |
| September | Household spending by category (previous year) | BLS Consumer Expenditure Survey, via FRED |
| Every two years (2025, 2027, ...), report the following fall | Share of households with no bank account | FDIC *National Survey of Unbanked and Underbanked Households* |

---

## 2. The yearly process

1. **Copy the tax file.** Duplicate `Datasets/tax_params_2026.json` as `tax_params_2027.json` (next year's number), and **keep the old file**: the hand-worked tests use the 2026 one.
2. **Update every figure in the new file** (section 3), including `year`, the estimated-tax `due_dates`, and the `references` links. Set each `status` to "verified ..." only after checking the primary source.
3. **Update `Datasets/course_facts.json`** if BLS has published a new edition (section 4).
4. **Run the tests:** `python tests/test_edu_tax.py`. The rule tests run against the new file automatically. A test fails if the file's `year` or due dates don't match its file name, or if the brackets are out of order.
5. **Refresh cached data** (section 5).
6. **Run every notebook top to bottom in Colab** and look at every chart.
7. **Check scheduled law changes** (section 6). If a law ends or changes, the notebook *text* may need a real edit.
8. Commit and merge to `main`. Colab loads the notebooks and data from `main`.

Nothing in the notebooks or code needs the year changed by hand.

---

## 3. `tax_params_<year>.json`: every figure

"Indexed" means it changes every year with inflation. "Fixed by law" changes only if Congress or the legislature acts, but confirm it anyway.

### Federal income tax (`federal`)
| Field | 2026 value | Changes | Source |
|---|---|---|---|
| `brackets_single` thresholds | 12,400 / 50,400 / 105,700 / 201,775 / 256,225 / 640,600 | Indexed | IRS Rev. Proc. |
| Bracket rates | 10/12/22/24/32/35/37% | Fixed by law (permanent since 2025) | IRS Rev. Proc. |
| `standard_deduction_single` | 16,100 | Indexed | IRS Rev. Proc. |
| `dependent_standard_deduction_min` | 1,350 | Indexed | IRS Rev. Proc. |
| `dependent_standard_deduction_earned_addon` | 450 | Indexed | IRS Rev. Proc. |
| `capital_gains_single` thresholds | 49,450 / 545,500 (0 / 15 / 20%) | Indexed | IRS Rev. Proc. |
| `kiddie_tax_unearned_threshold` | 2,700 (twice the dependent minimum) | Indexed | IRS Rev. Proc. |

**2027 federal figures, ready to use** ([Rev. Proc. 2026-35](https://www.irs.gov/pub/irs-drop/rp-26-35.pdf), read January 2027): brackets 12,800 / 52,025 / 109,125 / 208,325 / 264,550 / 661,375; standard deduction 16,600; dependent minimum 1,400 and add-on 500; capital gains 51,050 / 563,200; kiddie tax 2,800. Still needed for a 2027 file: the Social Security wage base, Maine's figures, estimated tax dates, and the 1099-NEC threshold.

### Social Security and Medicare (`fica`)
| Field | 2026 value | Changes | Source |
|---|---|---|---|
| `social_security_wage_base` | 184,500 | Indexed (wages) | SSA, mid-October |
| Employee rates 6.2% / 1.45% | fixed | Fixed by law | |
| `additional_medicare_threshold_single` | 200,000 | Fixed by law (**not** indexed) | |

### Self-employment (`self_employment`)
| Field | 2026 value | Changes | Source |
|---|---|---|---|
| 15.3%, 92.35%, $400 minimum | fixed | Fixed by law | IRS Schedule SE |
| `qbi_rate` | 20% | Fixed by law (permanent since 2025) | IRS |
| `form_1099_nec_threshold` | 2,000 | **Indexed starting 2027** | IRS |
| `form_1099_k_threshold` / `form_1099_k_transactions` | 20,000 / 200 | Fixed by law | IRS |

### Estimated taxes (`estimated_tax`)
| Field | Changes |
|---|---|
| `due_dates` | **Every year.** Usually Apr 15, Jun 15 and Sep 15, then Jan 15 of the next year. A date on a weekend or holiday moves to the next business day; check [Form 1040-ES](https://www.irs.gov/forms-pubs/about-form-1040-es). The tests check the years. |
| $1,000 / 100% / 110% / $150,000 / 90% safe-harbor rules | Fixed by law |

### Temporary deductions (`temporary_deductions`)
| Field | 2026 value | Changes |
|---|---|---|
| `tips_max` / `overtime_max_single` | 25,000 / 12,500 | Check yearly |
| `last_year` | 2028 | The Unit 1A teacher note disappears automatically after this year |

### Maine (`states.ME`)
| Field | 2026 value | Changes |
|---|---|---|
| `brackets_single` | 27,400 / 64,850 cut-offs; 5.8 / 6.75 / 7.15% | Thresholds indexed |
| 2% surcharge row (9.15% over $1M) | 1,000,000 | Check that it's still in law |
| `standard_deduction_single` | 15,700 | Indexed |
| `personal_exemption` | 5,300 | Indexed |
| `phase_out_start_single` (noted, not modeled) | 102,250 | Indexed |
| `schedule_url` | MRS PDF link | **New URL every year** |
| `status` | "verify ..." | Change to "verified ..." once checked |

### New Hampshire (`states.NH`)
- No income tax on wages. Confirm nothing has changed.

### Links (`references`)
| Field | Changes |
|---|---|
| `irs_rev_proc`, `irs_inflation_release` | New Revenue Procedure number and newsroom link every year |
| `ssa_wage_base`, `irs_se_tax`, `irs_gig_workers`, `irs_1040es` | Usually stay the same; click to confirm they still work |

---

## 4. `course_facts.json`

| Field | Current | Update when |
|---|---|---|
| `hourly_share` | 55.6% (2024 report) | BLS publishes a new *Characteristics of Minimum Wage Workers* (spring). Update `value`, `year`, `source`, `url` |
| `independent_contractor_share` | 7.4% (July 2023) | BLS runs the contingent worker survey again (irregular) |
| `cover_400_with_cash_share` | 63% (2025 survey, May 2026 report) | The Fed publishes the next SHED report (May). Update `value`, `year`, `source`, `url` |
| `maine_security_deposit_max_months` | 2 months (14 M.R.S. §6032) | Only if the law changes; check the statute link |
| `rent_burden_threshold` | 30% (HUD) | Rarely changes |
| `unbanked_share` | 4.1% (2025 survey) | The FDIC publishes the next survey (every two years) |
| `fdic_no_insured_loss` | FDIC's quoted record | Confirm the quote is still on the FDIC page |
| `deposit_insurance_limit` | \$250,000 | Only if Congress changes it |
| `sipc_limit` | \$500,000 incl. \$250,000 cash | Only if SIPC's limits change |
| `fico_weights` | 35 / 30 / 15 / 10 / 10% | Rarely changes; check the myFICO page |
| `free_weekly_credit_reports` | Weekly, permanent | Only if the FTC page changes |
| `payday_loan_example` | \$15 per \$100, 14 days (CFPB) | Only if the CFPB changes its example |
| `maine_payday_minimum_charge` | \$25 on \$250 or more (9-A M.R.S. §2-401) | Check the statute link each year |
| `bnpl_multiple_loans_share` | 63% / 33% (January 2025 report) | The CFPB publishes a newer study |
| `credit_report_years` | 7 / 7 / 10 years | Rarely changes |
| `student_loans` | 6.52% for 2026-27; limits \$5,500 / 6,500 / 7,500, \$31,000 total | **Every year:** the new rate is announced in May or June |
| `student_loan_repayment` | Tiered Standard plan and RAP | If the rules change. The RAP formula is in `edu_finance.rap_payment` |
| `fafsa` | 2027-28 form | **Every October**, when the next form opens |
| `maine_free_college` | Tuition-free community college | **Every year:** check the MCCS page |
| `college_scorecard` | Graduating years and dollar year of the college data | Whenever you run `tools/refresh_scorecard.py`. Copy the years from the "Cohort Map" tabs of the Scorecard data dictionary |
| `fund_fees` | 0.05% index, 0.64% active (2025) | **Every March,** when ICI publishes its fee report |
| `active_funds_lag` | 79% over 1 year, 89% over 5 (2025) | **Every March,** when S&P publishes the year-end SPIVA report. Confirm the 5-year figure against Report 1a |
| `stocks_vs_tbills`, `frequent_traders` | Published studies | No updates needed |
| `sec_fee_bulletin` | Link only | If the link breaks |
| `account_limits` | 2027: IRA \$7,500, 401(k) \$25,500, HSA \$4,500 / \$9,000, Roth phase-out \$158,000-173,000 | **Every year:** the HSA limit comes out in May, the others in November |
| `savers_match` | 2027: 50% of \$2,000; income \$20,500 to \$35,500 (single) | **Every year:** income limits are indexed after 2027 |
| `trump_accounts` | \$5,000 a year; \$1,000 for births 2025-28 | **Every year:** the limit is indexed after 2027 |
| `child_tax_credit` | \$2,300 (2027) | **Every year** |
| `education_credit`, `roth_ira_rules` | \$2,500, 40% refundable; \$10,000 first home, 5 years, age 59½ | Only if the law changes |
| `itemized_share` | 30.6% (2017), 9.5% (2022) | When newer IRS data is out |
| `social_security` | 2027: bend points \$1,340 / \$8,077, wage base \$192,300, credit \$1,970 | **Every October,** when SSA announces next year's figures. Keep all of them from the same year |
| `trust_fund` | 2032 and 78% (retirement fund); 2034 and 83% (combined) | **Every year,** when the Trustees Report comes out (June in 2026). Reread Unit 12 Part 2 afterward |
| `life_table` and `Datasets/us_life_table_2024.csv` | 2024 | When the CDC publishes a new table (usually summer). Update the file, `edu_data.life_table()` and its test |
| `home_buying` | Closing costs 2-5%; property tax 0.91% ME, 1.35% NH | Check yearly. Property tax estimates differ by source |
| `net_worth_by_age` | 2025 survey: \$33,000 under 35 | **Every three years.** The next Survey of Consumer Finances should come out in late 2029 |
| `withdrawal_rate` | Morningstar 3.9% for 2026 | **Every December.** News reports say 4.1% for 2027; confirm on Morningstar's site first |
| `fraud` | 2024 Data Book (pages 4, 8, 11, 12, 13) | **Every March,** when the FTC publishes a new Data Book. We couldn't find a 2025 edition as of January 2027. A test checks that the copied numbers add up to the printed totals (update those too) |
| `social_media_scams` | 2025: \$2.1 billion; 40% of ages 18-29 | When the FTC publishes a newer Data Spotlight |
| `card_protection` | \$50 credit; \$50 / \$500 debit; 2 and 60 days | Only if the law changes |
| `scam_help` | Links and phone numbers | **Every year before teaching:** open every link in Unit 6 Part 5 and confirm the phone numbers, especially NCMEC and 988 |
| `auto_minimums`, `auto_claims`, `teen_drivers` | Maine and New Hampshire insurance rules, average claims, teen costs | Check both state websites for new limits; update claims and teen costs when new reports come out |
| `car_insurance_prices` | Car insurance prices vs. all prices | Each January. FRED doesn't carry this series: get CUUR0000SETE and CUUR0000SA0 from bls.gov and update the end month and both end values |
| `health_spending`, `job_health_plan`, `marketplace` | Spending shares, average job plan costs, yearly out-of-pocket limit | AHRQ when a new brief comes out; KFF survey each fall; HealthCare.gov for the limit |
| `life_insurance`, `renters_insurance`, `disability_chance` | Typical prices and SSA's disability estimate | Check each year; they change slowly |
| `job_benefits`, `self_employed_cover` | BLS benefit access; Maine paid leave rate (0.5% through 2027); workers' comp, leave and disability policy links | BLS each September. **Before 2028:** get Maine's new rate. Open the maine.gov and nh.gov links before teaching |
| `selective_service` | How registration works | **Before teaching:** check sss.gov, because automatic registration had just begun in December 2026 |
| `maine_sports_betting_age` | 21 (8 M.R.S. §1213) | Only if the law changes. Also confirm the helpline numbers in Unit 9 Part 5 |

---

## 5. Cached data (`Datasets/cache/`)

The notebooks read saved copies so class works offline, and automatically use the newest complete year. Refresh once a year, in mid-January or later:

```python
import edu_data
for s in ["CPIAUCNS", "CUUR0000SEEB", "CPIMEDSL", "CPIUFDSL", "CUSR0000SETA01",
          "CUSR0000SEHA", "CUUR0000SEEE01", "AHETPI",              # Unit 0
          "CE16OV", "LNS12027714", "LNU02048984",                   # Unit 1B
          "TERMCBCCINTNS",                                          # Unit 2
          "SAVNRNJ", "SNDR", "NDR12MCD", "TB3MS",                   # Unit 3
          "TERMCBAUTO48NS", "MORTGAGE30US",                         # Unit 4 (Units 4, 5 and 13 also use TERMCBCCINTNS)
          "LEU0252916700Q", "LEU0252917300Q", "LEU0254929400Q", "LEU0252919100Q", "CUSR0000SETA02",   # Unit 7
          "CBBTCUSD",                                               # Unit 9 (also uses TB3MS, CPIAUCNS)
          "CSUSHPINSA",                                             # Unit 12 (also uses MORTGAGE30US, CUSR0000SEHA)
          "POPTHM"]:                                                # Unit 6
    edu_data.fred(s, refresh=True)

# Unit 2: household spending (all groups and categories) and Zillow rents
for group in edu_data.CE_GROUPS:
    for code in [*edu_data.CE_CATEGORIES, edu_data.CE_PAYROLL, "TOTALEXP"]:
        edu_data.fred(f"CXU{code}LB{group}M", refresh=True)
edu_data.zillow_rent(refresh=True)
edu_data.zillow_home_value(refresh=True)                            # Unit 12

# Unit 3: every FDIC bank failure since 1934
edu_data.fdic_bank_failures(refresh=True)
```

The household spending survey comes out each September, so a January refresh picks up the year before last (for example, 2025 data in January 2027). Unit 2 automatically uses the newest year.

**College costs, debt, and pay (Unit 7):** run `python tools/refresh_scorecard.py` (about a 100 MB download). It rebuilds the three `scorecard_*.csv` files. Then update `college_scorecard` in `course_facts.json`.

**Stock prices by country (Unit 10):** run `edu_data.world_stock_prices(refresh=True)`.

**Stock and bond history (Units 4, 9, 10, 11, and 12)** is not downloaded automatically. `Datasets/shiller_stock_data.csv` was saved by hand from [Robert Shiller's data page](http://www.econ.yale.edu/~shiller/data.htm) and currently ends in November 2024. To update it, export the data sheet to CSV with the same column names, then run `python tests/test_edu_finance.py`: `edu_data.stock_history()` stops with an error if months are missing. Replace the **whole** file instead of adding rows at the bottom: the saved file was joined from two downloads in different years' dollars, which created a false 13% jump in January 2022. `stock_history()` corrects this, and a test checks it. Afterward, reread the text that describes results in words: "Reading the chart" in Unit 4 Part 3, and the notes after each chart in Units 9 and 10.

Then check:
- **A year with missing months.** `annual_average()` fills only a **single** missing month and drops years with bigger gaps, so the notebooks fall back to the last complete year. The notebooks automatically mention any filled month (currently October 2025, which BLS skipped because of the government shutdown).
- **FRED series IDs still exist.** BLS occasionally renames or discontinues series. If a download fails, `edu_data.fred` keeps using the old saved copy, so check that the newest date in each file actually moved forward.

---

## 6. Scheduled law changes to watch

These are written into law with an end date, or are known to change. When one happens, the notebook **text** about it may need a real edit:

| Item | What happens | Affects |
|---|---|---|
| "No tax on tips" / "no tax on overtime" deductions | Scheduled to **end after 2028** (automatic: the note disappears after `last_year`) | Unit 1A teacher note |
| Car loan interest deduction (new US-assembled cars) | Scheduled to end after 2028 | Unit 7 Part 5 mentions it |
| SALT deduction cap | $40,000 in 2025, rising 1%/yr, **back to $10,000 in 2030** | Not in the Unit 11 notebook (outline only) |
| 1099-NEC threshold | Indexed for inflation from 2027 | Unit 1B (reads the tax file) |
| Student loan rules (RAP, Parent PLUS caps) | Took effect for new loans July 1, 2026; rules may still be adjusted | Unit 7 Part 4, `edu_finance.rap_payment` |
| ACA enhanced premium subsidies | Ended after 2025; check whether Congress has changed this before teaching | Unit 8 |
| Social Security trust fund | Trustees Report (usually spring) updates the projected depletion year (now 2032 for the retirement fund, 2034 combined) | Unit 12 Part 2, `trust_fund` in `course_facts.json` |
| New Hampshire | Would need a model change only if NH adds an income tax | Units 1A, 1B |

---

## 7. What still has fixed numbers (on purpose)

- **Example scenarios:** the $20/hour job, Maya's $3,000, Jordan's $65,000, the $17/hour summer job. These are made-up examples. Raise them if wages rise a lot.
- **Tax rules that are fixed by law and explained in words:** "brackets are buckets", the 25–30% rule of thumb, the booth renter vs employee sidebar, the LLC note. Edit only if the law changes.
- **Tests pinned to 2026** (`test_federal_brackets_by_hand`, `test_full_time_20_an_hour_in_maine`, `test_social_security_stops_at_wage_base`, and others): amounts worked by hand from `tax_params_2026.json`. They load that file directly, so **keep it** and they never need updating.

---

## 8. Figures in the outline for units not built yet

`Topics/to_add.py` mentions 2026 figures for future notebooks, marked `[verify]`. When you build each unit, **add the figures to `tax_params_<year>.json` (or `course_facts.json`) and have the notebook read them**, then add a row to this file:

- 529-to-Roth rollover ($35,000 lifetime). Unit 11 mentions the rollover without this number, because it wasn't confirmed
- I bond limit ($10,000/yr electronic)
- FDIC ($250,000) and SIPC ($500,000 including $250,000 cash) coverage. These rarely change.
