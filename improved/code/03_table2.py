"""Step 3: Table 2, solution quality (standardized), models 1 to 3.

Equation (PAPER lines 895 to 898):
  Y_i = b0 + b1 TeamNoAI_i + b2 AloneAI_i + b3 TeamAI_i + g Controls_i + d FE_i + e_i
Model 1: treatment indicators only. Model 2: adds business unit and date
fixed effects. Model 3: adds band level, years in the company, gender, and
prior AI use at work and personally (PAPER lines 911 to 916). Robust
standard errors, here HC1 (PAPER lines 917 to 918).

Rows, as in Table 2 (PAPER lines 1089 to 1140): the three treatment
coefficients with standard errors, the p-value of the t-test of Team + AI
against Team No AI, fixed effects and controls marks, "Control mean"
(read here as the regression constant with its standard error; see
choices.tsv), observations, adjusted R2.

The wild cluster bootstrap by the eight randomization units (endnote 17,
PAPER lines 2397 to 2401) is not implemented: no package for it is installed.
--wild-bootstrap stops with a message.

Usage:
  python3 03_table2.py --analysis analysis.csv --outdir out/ [--quiet]
Writes table2.csv and table2.md in --outdir.
"""
import argparse
import sys
from pathlib import Path

import pandas as pd
import statsmodels.formula.api as smf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CONTROLS, read_table, write_table  # noqa: E402

TREAT = ["team_no_ai", "individual_ai", "team_ai"]
LABELS = {"team_no_ai": "Team No AI", "individual_ai": "Individual + AI",
          "team_ai": "Team + AI"}


def formula(model):
    rhs = list(TREAT)
    if model >= 2:
        rhs += ["C(business_unit)", "C(session_date)"]
    if model >= 3:
        rhs += CONTROLS
    return "quality_std ~ " + " + ".join(rhs)


def fit_models(df):
    df = df.copy()
    df["session_date"] = df["session_date"].astype(str)
    needed = ["quality_std"] + TREAT + ["business_unit", "session_date"] + CONTROLS
    n_complete = len(df.dropna(subset=needed))
    if n_complete != len(df):
        print(f"warning: {len(df) - n_complete} solutions have missing values; "
              "Table 2 shows the same number of observations in all three models")
    res = {}
    for m in (1, 2, 3):
        # use_t: t-based p-values and intervals, as Stata's "regress, robust".
        res[m] = smf.ols(formula(m), data=df).fit(cov_type="HC1", use_t=True)
    return res


def stars(p):
    return "***" if p < 0.01 else "**" if p < 0.05 else ""


def table(res):
    """Long table: one row per printed cell line, one column per model."""
    rows = []
    for t in TREAT:
        rows.append([LABELS[t]] + [f"{r.params[t]:.3f}{stars(r.pvalues[t])}" for r in res.values()])
        rows.append([""] + [f"({r.bse[t]:.3f})" for r in res.values()])
    pv = [float(r.t_test("team_ai - team_no_ai = 0").pvalue) for r in res.values()]
    rows.append(["Team + AI = Team No AI"] + [f"p = {p:.3f}" for p in pv])
    rows.append(["Fixed effects", "", "X", "X"])
    rows.append(["Controls", "", "", "X"])
    rows.append(["Control mean"] + [f"{r.params['Intercept']:.3f}" for r in res.values()])
    rows.append([""] + [f"({r.bse['Intercept']:.3f})" for r in res.values()])
    rows.append(["Observations"] + [f"{int(r.nobs)}" for r in res.values()])
    rows.append(["Adjusted R2"] + [f"{r.rsquared_adj:.3f}" for r in res.values()])
    return pd.DataFrame(rows, columns=["row", "(1) Quality", "(2) Quality", "(3) Quality"])


def to_markdown(tab, note):
    lines = ["| " + " | ".join(tab.columns) + " |",
             "|" + "---|" * len(tab.columns)]
    for _, r in tab.iterrows():
        lines.append("| " + " | ".join(str(v) for v in r.values) + " |")
    lines += ["", note]
    return "\n".join(lines) + "\n"


NOTE = ("Robust (HC1) standard errors in parentheses. The p-values are for the "
        "t-test comparing Team + AI and Team No AI. Control mean is the "
        "regression constant. ** p < 0.05, *** p < 0.01.")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--analysis", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--wild-bootstrap", action="store_true")
    ap.add_argument("--quiet", action="store_true", help="do not print the table")
    a = ap.parse_args(argv)
    if a.wild_bootstrap:
        raise SystemExit("wild cluster bootstrap not available: no package for it "
                         "(such as wildboottest) is installed; see out/choices.tsv")
    df = read_table(a.analysis, dtype={"solution_id": str, "session_date": str})
    res = fit_models(df)
    tab = table(res)
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    made_up = df.attrs.get("made_up", False)
    write_table(tab, out / "table2.csv", made_up)
    md = to_markdown(tab, NOTE)
    if made_up:
        md = "MADE UP INPUT, FOR EXECUTION ONLY\n\n" + md
    (out / "table2.md").write_text(md, encoding="utf-8")
    if not a.quiet:
        print(tab.to_string(index=False))
    print(f"wrote {out / 'table2.csv'} and {out / 'table2.md'}")


if __name__ == "__main__":
    main()
