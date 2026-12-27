"""Course-wide content shared by every notebook: the Money Steps course map.

Usage in a notebook:
    import edu_course
    edu_course.show_money_steps()               # the whole map
    edu_course.show_money_steps(highlight=[4])  # "this unit is about step 4"
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class MoneyStep:
    number: int
    title: str
    detail: str
    units: str  # where the course covers it


MONEY_STEPS = [
    MoneyStep(1, "Budget and cover essentials",
              "housing, food, utilities, getting to work, minimum debt payments", "Units 1–2"),
    MoneyStep(2, "Starter emergency fund",
              "\\$500–1,000, or enough to cover your biggest insurance deductible", "Units 2–3"),
    MoneyStep(3, "Get the full employer match",
              "free money: an instant 50–100% return", "Units 1, 11"),
    MoneyStep(4, "Pay off high-interest debt",
              "credit cards, payday loans, buy-now-pay-later late fees; roughly anything above 8–10%",
              "Units 4–5"),
    MoneyStep(5, "Full emergency fund",
              "3–6 months of expenses in a high-yield savings account", "Unit 3"),
    MoneyStep(6, "Invest 15% for retirement",
              "Roth IRA, HSA, 401k", "Units 9–11"),
    MoneyStep(7, "Other goals",
              "college, a car, a home down payment, extra payments on low-interest debt",
              "Units 7, 12"),
]

RPF_URL = "https://www.reddit.com/r/personalfinance/wiki/commontopics/"
MONEY_GUY_URL = "https://moneyguy.com/"

CREDIT = ("Adapted from the r/personalfinance wiki's \"How to handle \\$\" flowchart "
          "and The Money Guy Show's Financial Order of Operations.")
CREDIT_MARKDOWN = (f"*Adapted from the [r/personalfinance wiki's \"How to handle \\$\" flowchart]({RPF_URL}) "
                   f"and [The Money Guy Show's Financial Order of Operations]({MONEY_GUY_URL}).*")


def money_steps_table(highlight=None):
    """Markdown table of the steps; highlighted steps are bold and marked."""
    highlight = set(highlight or [])
    rows = ["| Step | What to do | Examples | In this course |", "|---|---|---|---|"]
    for s in MONEY_STEPS:
        title = f"**{s.title}** ⬅ this unit" if s.number in highlight else s.title
        rows.append(f"| {s.number} | {title} | {s.detail} | {s.units} |")
    return "\n".join(rows) + "\n\n" + CREDIT_MARKDOWN


def show_money_steps(highlight=None, ax=None):
    """Draw the steps as a staircase. Highlighted steps are colored, the rest gray."""
    import textwrap
    import matplotlib.pyplot as plt

    highlight = set(highlight or [])
    if ax is None:
        _, ax = plt.subplots(figsize=(11, 5.5))
    for s in MONEY_STEPS:
        on = not highlight or s.number in highlight
        color = "#1f4e79" if on else "#c9d3dd"
        ax.bar(s.number, s.number, width=0.92, color=color, edgecolor="white")
        ax.text(s.number, s.number - 0.25, str(s.number), ha="center", va="top",
                color="white", fontsize=16, fontweight="bold")
        ax.text(s.number, s.number + 0.12, textwrap.fill(s.title, 15, break_on_hyphens=False),
                ha="center", va="bottom", fontsize=10,
                fontweight="bold" if s.number in highlight else "normal",
                color="#222" if on else "#888")
        ax.text(s.number, -0.15, s.units, ha="center", va="top",
                fontsize=9, color="#444" if on else "#999")
    ax.set_xlim(0.4, 7.6)
    ax.set_ylim(-0.7, 8.4)
    ax.axis("off")
    title = "The Money Steps: what to do with each dollar, in order"
    if highlight:
        nums = [str(n) for n in sorted(highlight)]
        title += ("  (this unit: step " + nums[0] + ")" if len(nums) == 1
                  else "  (this unit: steps " + ", ".join(nums[:-1]) + " and " + nums[-1] + ")")
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold")
    ax.figure.text(0.01, 0.01, CREDIT,  # "\\$" keeps matplotlib from reading $ as math
                   fontsize=8, color="#555", ha="left")
    plt.tight_layout(rect=(0, 0.04, 1, 1))
    plt.show()
