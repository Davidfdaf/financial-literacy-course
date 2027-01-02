# Data-Driven Financial Literacy

A high school personal finance course that backs up each lesson with real public data. Students
open a notebook in Google Colab, move sliders to enter their own numbers, and see the charts change.

The tax examples use **Maine**, with New Hampshire as a state with no income tax for comparison.
*This is educational material, not financial advice.*

## Units

| Unit | Notebook | Open |
|---|---|---|
| 0. What did $20 buy? (inflation, and the Money Steps course map) | `Topics/unit_00_what_did_20_dollars_buy.ipynb` | [Colab](https://colab.research.google.com/github/Davidfdaf/financial-literacy-course/blob/main/Topics/unit_00_what_did_20_dollars_buy.ipynb) |
| 1A. Your paycheck | `Topics/unit_01a_your_paycheck.ipynb` | [Colab](https://colab.research.google.com/github/Davidfdaf/financial-literacy-course/blob/main/Topics/unit_01a_your_paycheck.ipynb) |
| 1B. Working for yourself | `Topics/unit_01b_working_for_yourself.ipynb` | [Colab](https://colab.research.google.com/github/Davidfdaf/financial-literacy-course/blob/main/Topics/unit_01b_working_for_yourself.ipynb) |
| 2. Where does the money go? (budgeting) | `Topics/unit_02_where_does_the_money_go.ipynb` | [Colab](https://colab.research.google.com/github/Davidfdaf/financial-literacy-course/blob/main/Topics/unit_02_where_does_the_money_go.ipynb) |
| 3. Is your savings keeping up? (banking and saving) | `Topics/unit_03_is_your_savings_keeping_up.ipynb` | [Colab](https://colab.research.google.com/github/Davidfdaf/financial-literacy-course/blob/main/Topics/unit_03_is_your_savings_keeping_up.ipynb) |
| 4. Is it worth starting early? (compounding and loans) | `Topics/unit_04_start_early.ipynb` | [Colab](https://colab.research.google.com/github/Davidfdaf/financial-literacy-course/blob/main/Topics/unit_04_start_early.ipynb) |
| 5. What does "just pay the minimum" cost? (credit cards and credit scores) | `Topics/unit_05_minimum_payment_trap.ipynb` | [Colab](https://colab.research.google.com/github/Davidfdaf/financial-literacy-course/blob/main/Topics/unit_05_minimum_payment_trap.ipynb) |
| 6. Could you get scammed? (scams, fraud, and identity theft) | `Topics/unit_06_scams_and_fraud.ipynb` | [Colab](https://colab.research.google.com/github/Davidfdaf/financial-literacy-course/blob/main/Topics/unit_06_scams_and_fraud.ipynb) |
| 7. Is it worth the price? (college and cars) | `Topics/unit_07_college_and_cars.ipynb` | [Colab](https://colab.research.google.com/github/Davidfdaf/financial-literacy-course/blob/main/Topics/unit_07_college_and_cars.ipynb) |
| 8. Is insurance a waste if you never use it? (insurance and turning 18) | `Topics/unit_08_insurance_and_turning_18.ipynb` | [Colab](https://colab.research.google.com/github/Davidfdaf/financial-literacy-course/blob/main/Topics/unit_08_insurance_and_turning_18.ipynb) |
| 9. Is investing just gambling? (risk and reward) | `Topics/unit_09_replay_history.ipynb` | [Colab](https://colab.research.google.com/github/Davidfdaf/financial-literacy-course/blob/main/Topics/unit_09_replay_history.ipynb) |
| 10. Is a 1% fee small? (diversification, funds, and fees) | `Topics/unit_10_diversification_and_fees.ipynb` | [Colab](https://colab.research.google.com/github/Davidfdaf/financial-literacy-course/blob/main/Topics/unit_10_diversification_and_fees.ipynb) |
| 11. Where should your investments live? (accounts and taxes) | `Topics/unit_11_accounts_and_taxes.ipynb` | [Colab](https://colab.research.google.com/github/Davidfdaf/financial-literacy-course/blob/main/Topics/unit_11_accounts_and_taxes.ipynb) |
| 12. Decisions that last for decades (housing, Social Security, and retirement) | `Topics/unit_12_the_long_horizon.ipynb` | [Colab](https://colab.research.google.com/github/Davidfdaf/financial-literacy-course/blob/main/Topics/unit_12_the_long_horizon.ipynb) |
| 13. What happens if you follow a plan? (capstone) | `Topics/unit_13_your_financial_plan.ipynb` | [Colab](https://colab.research.google.com/github/Davidfdaf/financial-literacy-course/blob/main/Topics/unit_13_your_financial_plan.ipynb) |

The full course plan is in `Topics/to_add.py`. Earlier notebooks (expense ratios, spending rules in
retirement, deferring capital gains) are in `Topics/` and are planned as later or honors material.

The **Money Steps** framework used throughout is adapted from the
[r/personalfinance wiki](https://www.reddit.com/r/personalfinance/wiki/commontopics/) and
[The Money Guy Show's Financial Order of Operations](https://moneyguy.com/).

## Layout

- `edu_data.py`, `edu_tax.py`, `edu_finance.py`, `edu_course.py`: shared code the notebooks import
- `Datasets/`: yearly tax figures (`tax_params_YYYY.json`), other cited facts (`course_facts.json`),
  and `cache/`, saved copies of every downloaded data series so class works offline
- `tests/`: run `python tests/test_edu_tax.py` and `python tests/test_edu_finance.py`
- `tools/`: the scripts that generate the unit notebooks (see `tools/README.md`)
- `ANNUAL_UPDATES.md`: what to update each year when tax rules and data change

## Running locally

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt jupyter
jupyter notebook Topics/
```

The spending-rules notebook uses the FRED API: set a `FRED_API_KEY` environment variable
(free key at https://fred.stlouisfed.org/docs/api/api_key.html). The unit notebooks need no key.

## License

MIT
