"""Shared data loaders for the course notebooks.

Every loader saves what it downloads to ``Datasets/cache/`` and reads that saved
copy on later runs. This means:

* class keeps working if a data website is slow or down,
* everyone in the class sees the same numbers,
* no API keys are needed.

Pass ``refresh=True`` to download a fresh copy.
"""

from __future__ import annotations

import io
import urllib.request
import warnings
from pathlib import Path

import pandas as pd

CACHE_DIR = Path(__file__).resolve().parent / "Datasets" / "cache"

# FRED's public CSV download link. No API key required.
FRED_CSV_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"


def fred(series_id: str, refresh: bool = False, timeout: int = 30) -> pd.Series:
    """Return one FRED series as a pandas Series indexed by date.

    Reads the saved copy in ``Datasets/cache/`` if there is one, otherwise
    downloads it from FRED and saves it. If a download fails but an older saved
    copy exists, the saved copy is used and a warning is shown.

    Find series IDs at https://fred.stlouisfed.org (e.g. ``"CPIAUCNS"``).
    """
    path = CACHE_DIR / f"fred_{series_id}.csv"

    if path.exists() and not refresh:
        return _parse_fred_csv(path.read_text(), series_id)

    try:
        # Use Python's default User-Agent: FRED rejected the custom ones we tried
        url = FRED_CSV_URL.format(series_id=series_id)
        with urllib.request.urlopen(url, timeout=timeout) as response:
            text = response.read().decode("utf-8")
        series = _parse_fred_csv(text, series_id)  # check it parses before saving
    except Exception as err:
        if path.exists():
            warnings.warn(
                f"Could not download {series_id} ({err}). Using the saved copy in {path}."
            )
            return _parse_fred_csv(path.read_text(), series_id)
        raise RuntimeError(
            f"Could not download FRED series '{series_id}' and there is no saved copy. "
            "Check the series ID and your internet connection."
        ) from err

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return series


def fred_many(series_ids: list[str], refresh: bool = False) -> pd.DataFrame:
    """Return several FRED series as columns of one DataFrame."""
    return pd.concat([fred(s, refresh=refresh) for s in series_ids], axis=1)


def annual_average(series: pd.Series | pd.DataFrame, include_partial_year: bool = False):
    """Average monthly data by calendar year; the index becomes the year (int).

    By default a year is dropped if it has fewer than 12 monthly values (for
    example the current year), so a half-finished year isn't compared with full
    ones. Each column is judged separately in a DataFrame.

    A single missing month between two reported months is filled with a
    straight line between its neighbors. (BLS never published October 2025
    CPI because of the federal government shutdown.)
    """
    monthly = series.resample("MS").mean()  # puts any missing months back as blanks
    gaps = monthly.isna()
    monthly = monthly.interpolate(limit=1, limit_area="inside")
    filled = gaps & monthly.notna()
    if isinstance(filled, pd.DataFrame):
        filled = filled.any(axis=1)
    grouped = monthly.groupby(monthly.index.year)
    averages = grouped.mean()
    if not include_partial_year:
        averages = averages.where(grouped.count() >= 12)
    averages.index.name = "year"
    averages = averages.dropna(how="all")
    # Months that were filled in, so notebooks can say so (e.g. "October 2025")
    averages.attrs["filled_months"] = [d.strftime("%B %Y") for d in filled[filled].index]
    return averages


def filled_months_note(*tables) -> str:
    """A sentence about any missing months that annual_average() filled in, or ''."""
    months = sorted({m for t in tables for m in t.attrs.get("filled_months", [])},
                    key=lambda m: pd.to_datetime(m))
    if not months:
        return ""
    return (f"The government did not publish data for {', '.join(months)}; "
            "each missing month is filled in halfway between the months around it.")


def course_facts() -> dict:
    """Non-tax figures quoted in the notebooks (Datasets/course_facts.json)."""
    import json
    return json.loads((CACHE_DIR.parent / "course_facts.json").read_text())


# ---------------------------------------------------------------------------
# BLS Consumer Expenditure Survey (yearly), through FRED
# Series IDs look like CXU<category>LB<group>M, e.g. CXUHOUSINGLB0402M
# ---------------------------------------------------------------------------
CE_CATEGORIES = {
    "HOUSING": "Housing & utilities",
    "FOODTOTL": "Food",
    "TRANS": "Transportation",
    "HEALTH": "Healthcare",
    "ENTRTAIN": "Entertainment",
    "APPAREL": "Clothing",
    "EDUCATN": "Education",
    "CASHCONT": "Giving & family support",
}
CE_PAYROLL = "INSPENSN"  # personal insurance & pensions: mostly Social Security tax and retirement savings
CE_GROUPS = {
    "0402": "Under 25",
    "0101": "All households",
    "0102": "Lowest 20% of income",
    "0103": "Second 20%",
    "0104": "Middle 20%",
    "0105": "Fourth 20%",
    "0106": "Highest 20% of income",
}


def consumer_expenditures(group: str = "0101", year: int | None = None, refresh: bool = False) -> pd.Series:
    """Average yearly spending by category for one household group (BLS CE Survey).

    ``group`` is a key of CE_GROUPS. Returns dollars per year with an "Other"
    line (personal care, reading, alcohol, tobacco, miscellaneous)
    so the categories add up to total spending. Social Security tax and
    retirement savings (CE_PAYROLL) are left out: they come out of a paycheck
    before you can spend it, so they're not part of a take-home-pay budget.
    The year used is in ``.attrs["year"]`` (default: the newest year with data).
    """
    def get(code):
        return fred(f"CXU{code}LB{group}M", refresh=refresh)

    total = get("TOTALEXP")
    year = year or int(total.index.year.max())
    pick = lambda s: float(s[s.index.year == year].iloc[0])
    out = pd.Series({label: pick(get(code)) for code, label in CE_CATEGORIES.items()})
    out["Other"] = pick(total) - pick(get(CE_PAYROLL)) - out.sum()
    out.name = CE_GROUPS[group]
    out.attrs["year"] = year
    return out


# ---------------------------------------------------------------------------
# Zillow Observed Rent Index (ZORI): typical asking rent, all home types,
# smoothed, by metro area. Free public download, no key.
# ---------------------------------------------------------------------------
ZORI_URL = "https://files.zillowstatic.com/research/public_csvs/zori/Metro_zori_uc_sfrcondomfr_sm_month.csv"
ZORI_STATES = ["ME", "NH", "VT", "MA", "RI", "CT"]  # saved copy keeps New England + the US


ZHVI_URL = "https://files.zillowstatic.com/research/public_csvs/zhvi/Metro_zhvi_uc_sfrcondo_tier_0.33_0.67_sm_sa_month.csv"


def _zillow_metro(url, filename, what, regions, refresh, timeout) -> pd.DataFrame:
    """Monthly Zillow data, one column per metro area; keeps New England + the US."""
    path = CACHE_DIR / filename
    if refresh or not path.exists():
        try:
            with urllib.request.urlopen(url, timeout=timeout) as response:
                raw = pd.read_csv(io.BytesIO(response.read()))
            keep = raw[raw["StateName"].isin(ZORI_STATES) | (raw["RegionName"] == "United States")]
            CACHE_DIR.mkdir(parents=True, exist_ok=True)
            keep.to_csv(path, index=False)
        except Exception as err:
            if not path.exists():
                raise RuntimeError(f"Could not download Zillow {what} data and there is no saved copy.") from err
            warnings.warn(f"Could not download Zillow {what} data ({err}). Using the saved copy in {path}.")
    df = pd.read_csv(path)
    wide = df.set_index("RegionName").drop(columns=["RegionID", "SizeRank", "RegionType", "StateName"]).T
    wide.index = pd.to_datetime(wide.index)
    wide.index.name = "date"
    wide.columns.name = None
    if regions:
        missing = [r for r in regions if r not in wide.columns]
        if missing:
            raise ValueError(f"No Zillow {what} data for {missing}. Areas available: {sorted(wide.columns)}")
        wide = wide[regions]
    return wide


def zillow_rent(regions: list[str] | None = None, refresh: bool = False, timeout: int = 60) -> pd.DataFrame:
    """Monthly typical asking rent (dollars) by metro area; one column per area.

    Region names look like "Portland, ME" or "United States". With no
    ``regions`` every saved area is returned.
    """
    return _zillow_metro(ZORI_URL, "zillow_zori_metro_new_england.csv", "rent", regions, refresh, timeout)


def zillow_home_value(regions: list[str] | None = None, refresh: bool = False, timeout: int = 60) -> pd.DataFrame:
    """Monthly typical home value (dollars) by metro area, like ``zillow_rent``.
    Houses and condos in the middle third of prices, smoothed."""
    return _zillow_metro(ZHVI_URL, "zillow_zhvi_metro_new_england.csv", "home value", regions, refresh, timeout)


def life_table() -> pd.DataFrame:
    """Out of 100,000 people born, how many reach each age (0-100).

    Columns: all, male, female. A "period" table: it uses one year's death
    rates at every age, so it doesn't include future medical progress.
    Source: CDC, United States Life Tables, 2024 (NVSR 75-5)."""
    return pd.read_csv(CACHE_DIR.parent / "us_life_table_2024.csv", index_col="age")


# ---------------------------------------------------------------------------
# Savings rates and bank failures (Unit 3)
# ---------------------------------------------------------------------------
def national_savings_rate(refresh: bool = False) -> pd.Series:
    """FDIC national average savings account rate (percent), monthly, 2009 on.

    FRED has it in two pieces: SAVNRNJ (weekly, May 2009 - March 2021) and
    SNDR (monthly, April 2021 on, after the FDIC changed its method). This
    joins them into one monthly series.
    """
    old = fred("SAVNRNJ", refresh=refresh).resample("MS").mean()
    new = fred("SNDR", refresh=refresh)
    joined = pd.concat([old[old.index < new.index.min()], new]).sort_index()
    joined.name = "National average savings rate"
    return joined


FDIC_FAILURES_URL = ("https://banks.data.fdic.gov/api/failures?fields=NAME,CITYST,FAILDATE,QBFASSET,QBFDEP,COST"
                     "&sort_by=FAILDATE&sort_order=ASC&limit=10000&format=csv")


def fdic_bank_failures(refresh: bool = False, timeout: int = 60) -> pd.DataFrame:
    """Every FDIC-insured bank failure since 1934 (FDIC BankFind API, no key).

    Columns: name, city_state, date, assets and deposits (thousands of dollars),
    and the estimated cost to the deposit insurance fund (thousands)."""
    path = CACHE_DIR / "fdic_bank_failures.csv"
    if refresh or not path.exists():
        try:
            with urllib.request.urlopen(FDIC_FAILURES_URL, timeout=timeout) as response:
                text = response.read().decode("utf-8")
            if not text.startswith('"'):
                raise ValueError("FDIC returned something other than CSV data")
            CACHE_DIR.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        except Exception as err:
            if not path.exists():
                raise RuntimeError("Could not download the FDIC bank failure list and there is no saved copy.") from err
            warnings.warn(f"Could not download FDIC failures ({err}). Using the saved copy in {path}.")
    df = pd.read_csv(path)
    df = df.rename(columns={"NAME": "name", "CITYST": "city_state", "FAILDATE": "date", "QBFASSET": "assets",
                            "QBFDEP": "deposits", "COST": "cost"})
    df["date"] = pd.to_datetime(df["date"], format="%m/%d/%Y")
    return df.drop(columns=[c for c in ["ID"] if c in df.columns]).sort_values("date").reset_index(drop=True)


# ---------------------------------------------------------------------------
# Stock market history (Unit 4; reused by the investing units)
# ---------------------------------------------------------------------------
def _shiller_column(position: int, name: str) -> pd.Series:
    """One column of Shiller's monthly file, with dates rebuilt and checked."""
    raw = pd.read_csv(CACHE_DIR.parent / "shiller_stock_data.csv", dtype=str)
    raw = raw[raw["Date"].notna() & raw["Total  Return  Price"].notna()]
    # The file's Date labels lose October's zero ("1996-1") and one October is
    # mislabeled as January, so number the months in order and check the years.
    months = pd.date_range("1871-01-01", periods=len(raw), freq="MS", name="date")
    if (raw["Date"].str[:4].astype(int).to_numpy() != months.year).any():
        raise ValueError("shiller_stock_data.csv has missing or extra months")
    values = raw.iloc[:, position].str.replace(",", "", regex=False).astype(float)
    if values.isna().any():
        raise ValueError(f"shiller_stock_data.csv has blanks in the {name} column")
    return pd.Series(values.to_numpy(), index=months, name=name)


def stock_history() -> pd.Series:
    """Large U.S. stocks since 1871: monthly, dividends reinvested, inflation removed.

    Robert Shiller's real total return price (S&P Composite). Only changes
    matter, not the level. Prices are averages for each month, and no fees or
    taxes are taken out. Reads ``Datasets/shiller_stock_data.csv``.
    """
    total = _shiller_column(9, "Real total return")
    # The file was joined from two downloads stated in different years' dollars,
    # which shows up as a false 13% jump (January 2022). Work out which dollars
    # each row uses, and put every row in the newest ones.
    price, cpi, real_price = (_shiller_column(c, n) for c, n in [(1, "price"), (4, "CPI"), (7, "real price")])
    base = real_price * cpi / price
    jumps = (base / base.shift()).where(lambda x: (x - 1).abs() > 0.01, 1.0).fillna(1.0).cumprod()
    return (total * jumps.iloc[-1] / jumps).rename("Real total return")


def bond_history() -> pd.Series:
    """10-year U.S. Treasury bonds since 1871: monthly, interest reinvested,
    inflation removed (Shiller's real total bond returns). Rounded to two
    decimals in the file, so very early single months are approximate."""
    return _shiller_column(18, "Real bond return")


def cash_history() -> pd.Series:
    """3-month Treasury bills since 1934, rolled over, inflation removed."""
    from edu_finance import grow_savings

    cpi = fred("CPIAUCNS").resample("MS").mean().interpolate(limit=1, limit_area="inside")
    tbill = fred("TB3MS")
    cpi = cpi.loc[tbill.index[0]:tbill.index[-1]]
    return grow_savings(1.0, {"Real cash return": tbill}, cpi)["Real cash return"]


# ---------------------------------------------------------------------------
# College Scorecard (Unit 7): saved by tools/refresh_scorecard.py
# ---------------------------------------------------------------------------
def scorecard(table: str) -> pd.DataFrame:
    """One of three small College Scorecard tables (U.S. Department of Education).

    "majors"    typical debt and earnings by major, all U.S. schools
    "programs"  the same for each program at Maine and New Hampshire schools
    "schools"   yearly cost and graduation rate for Maine and New Hampshire
    """
    files = {"majors": "scorecard_majors_us.csv", "programs": "scorecard_programs.csv", "schools": "scorecard_schools.csv"}
    if table not in files:
        raise ValueError(f"Pick one of {list(files)}")
    return pd.read_csv(CACHE_DIR / files[table])


OECD_COUNTRIES = {"US": "United States", "JP": "Japan", "DE": "Germany", "GB": "United Kingdom", "FR": "France",
                  "IT": "Italy", "ES": "Spain", "CA": "Canada", "AU": "Australia", "SE": "Sweden"}


def world_stock_prices(refresh: bool = False) -> pd.DataFrame:
    """Monthly stock price index for ten countries (OECD, through FRED).

    Each country's own currency. Prices only: no dividends, and not adjusted
    for inflation, so only compare the ups and downs."""
    return pd.DataFrame({name: fred(f"SPASTT01{code}M661N", refresh=refresh) for code, name in OECD_COUNTRIES.items()})


def _parse_fred_csv(text: str, series_id: str) -> pd.Series:
    if text.lstrip().startswith("<"):
        raise ValueError(
            f"FRED returned a web page instead of data for '{series_id}'. "
            "The series ID is probably wrong."
        )
    df = pd.read_csv(io.StringIO(text), na_values=".")
    dates = pd.to_datetime(df.iloc[:, 0])
    series = pd.Series(df[series_id].astype(float).to_numpy(), index=dates, name=series_id)
    series.index.name = "date"
    return series.dropna()
