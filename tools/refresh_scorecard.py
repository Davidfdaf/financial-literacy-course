"""Rebuild the small College Scorecard files used by Unit 7.

    python tools/refresh_scorecard.py            # downloads about 100 MB, once a year
    python tools/refresh_scorecard.py <folder>   # uses already downloaded CSVs

Writes three files to Datasets/cache/:
  scorecard_majors_us.csv   typical debt and earnings by major, all U.S. schools
  scorecard_programs.csv    the same for each program at Maine and NH schools
  scorecard_schools.csv     cost and graduation rate for Maine and NH schools
"""
import io
import re
import sys
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

CACHE = Path(__file__).resolve().parents[1] / "Datasets" / "cache"
PAGE = "https://collegescorecard.ed.gov/data/"
STATES = ["ME", "NH"]
LEVELS = {"1": "Certificate", "2": "Associate degree", "3": "Bachelor's degree"}
INCOME = {"1": "0-30k", "2": "30-48k", "3": "48-75k", "4": "75-110k", "5": "110k+"}
PROGRAM_COLUMNS = ["UNITID", "OPEID6", "MAIN", "INSTNM", "CIPCODE", "CIPDESC", "CREDLEV", "EARN_COUNT_WNE_5YR", "EARN_MDN_5YR",
                   "EARN_MDN_1YR", "DEBT_ALL_STGP_EVAL_MDN", "DEBT_ALL_STGP_EVAL_N"]
SCHOOL_COLUMNS = (["UNITID", "INSTNM", "STABBR", "PREDDEG", "CONTROL", "COSTT4_A", "C150_4", "C150_L4"]
                  + [f"NPT4{k}_{s}" for k in ["", *INCOME] for s in ("PUB", "PRIV")])


def read(name, columns, folder=None):
    if folder:
        source = next(Path(folder).rglob(f"{name}*.csv"))
    else:
        page = urllib.request.urlopen(PAGE, timeout=60).read().decode("utf-8", "replace")
        url = re.search(rf'https?://[^"]*{name}[^"]*\.zip', page).group(0)
        print("downloading", url)
        archive = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(url, timeout=600).read()))
        source = archive.open(next(n for n in archive.namelist() if n.endswith(".csv") and "MACOSX" not in n))
    return pd.read_csv(source, dtype=str, usecols=columns, encoding_errors="replace")


def weighted_median(values, weights):
    """Median where each school counts by its number of graduates."""
    ok = values.notna() & weights.notna() & (weights > 0)
    if not ok.any():
        return np.nan
    order = values[ok].sort_values()
    running = weights[order.index].cumsum()
    return order.iloc[int(np.searchsorted(running, running.iloc[-1] / 2))]


def main(folder=None):
    programs = read("Most-Recent-Cohorts-Field-of-Study", PROGRAM_COLUMNS, folder)
    schools = read("Most-Recent-Cohorts-Institution", SCHOOL_COLUMNS, folder)

    numbers = [c for c in PROGRAM_COLUMNS if c.startswith(("EARN", "DEBT"))]
    programs[numbers] = programs[numbers].apply(pd.to_numeric, errors="coerce")   # "PS" = hidden for privacy
    programs = programs[programs["CREDLEV"].isin(LEVELS)]
    # Debt and pay are reported for a college as a whole and repeated for every
    # branch campus, so keep one row per college (its main campus if listed)
    programs = (programs.sort_values("MAIN", ascending=False, kind="stable")
                .drop_duplicates(["OPEID6", "CIPCODE", "CREDLEV"]).sort_index().copy())
    programs["major"] = programs["CIPDESC"].str.rstrip(". ")
    programs["level"] = programs["CREDLEV"].map(LEVELS)
    programs = programs.rename(columns={"EARN_COUNT_WNE_5YR": "graduates", "EARN_MDN_5YR": "earnings_5yr",
                                        "EARN_MDN_1YR": "earnings_1yr", "DEBT_ALL_STGP_EVAL_MDN": "debt"})
    known = programs.dropna(subset=["earnings_5yr", "graduates"])
    rows = []
    for (level, code, major), g in known.groupby(["level", "CIPCODE", "major"]):
        rows.append({"level": level, "cip": code, "major": major, "schools": len(g), "graduates": int(g["graduates"].sum()),
                     "earnings_1yr": weighted_median(g["earnings_1yr"], g["graduates"]),
                     "earnings_5yr": weighted_median(g["earnings_5yr"], g["graduates"]),
                     "earnings_5yr_low": g["earnings_5yr"].quantile(0.1), "earnings_5yr_high": g["earnings_5yr"].quantile(0.9),
                     "debt": weighted_median(g["debt"], g["DEBT_ALL_STGP_EVAL_N"])})
    majors = pd.DataFrame(rows)
    majors = majors[(majors["schools"] >= 10) & (majors["graduates"] >= 1000)]
    majors.round(0).to_csv(CACHE / "scorecard_majors_us.csv", index=False)

    numbers = [c for c in SCHOOL_COLUMNS if c.startswith(("NPT", "COST", "C150"))]
    schools = schools[schools["STABBR"].isin(STATES)].copy()
    schools[numbers] = schools[numbers].apply(pd.to_numeric, errors="coerce")
    out = schools[["UNITID", "INSTNM", "STABBR"]].rename(columns={"INSTNM": "school", "STABBR": "state"})
    out["type"] = np.select([(schools["CONTROL"] == "1") & (schools["PREDDEG"] == "3"), schools["CONTROL"] == "1",
                             schools["CONTROL"] == "2"], ["Public university", "Community college", "Private nonprofit"], "For-profit")
    out["sticker_price"] = schools["COSTT4_A"]
    out["graduation_rate"] = schools["C150_4"].fillna(schools["C150_L4"])
    for key, label in [("", "net_price"), *((k, f"net_price_{v}") for k, v in INCOME.items())]:
        out[label] = schools[f"NPT4{key}_PUB"].fillna(schools[f"NPT4{key}_PRIV"])
    keep = (schools["PREDDEG"].isin(["2", "3"]) | (schools["CONTROL"] == "1")) & out["net_price"].notna() & out["sticker_price"].notna()
    out[keep].sort_values(["state", "school"]).to_csv(CACHE / "scorecard_schools.csv", index=False)

    local = known.merge(schools[["UNITID", "STABBR"]], on="UNITID").rename(columns={"INSTNM": "school", "STABBR": "state", "CIPCODE": "cip"})
    local = local[["school", "state", "level", "cip", "major", "graduates", "earnings_1yr", "earnings_5yr", "debt"]]
    local.sort_values(["state", "school", "level", "major"]).to_csv(CACHE / "scorecard_programs.csv", index=False)
    print(f"{len(majors)} majors, {len(local)} programs, {keep.sum()} schools")


if __name__ == "__main__":
    main(*sys.argv[1:])
