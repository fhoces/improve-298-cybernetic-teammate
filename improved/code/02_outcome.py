"""Step 2: solution quality, standardized on the control group.

Quality is scored 1 to 10 by expert evaluators, more than one evaluation per
solution (PAPER lines 941 to 951 and 964 to 966). The working paper's
Appendix B says a solution's final score is the average of all its
evaluations (WP line 1780). Scores are standardized on the control group,
individuals without AI (PAPER lines 948 to 951).

The paper does not say which standard deviation is used. Switch
--standardize:
  solution (default): average the ratings per solution, then subtract the
      mean and divide by the standard deviation of those averages over the
      control group's solutions.
  rating: standardize each single rating by the mean and standard deviation
      of the control group's single ratings, then average per solution.
--ddof sets the degrees of freedom of the standard deviation (default 1).

Usage:
  python3 02_outcome.py --ratings ratings.csv --solutions solutions.csv \
      --out analysis.csv [--standardize solution|rating] [--ddof 1]
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CONTROL, read_table, require_columns, write_table  # noqa: E402

RATING_COLUMNS = ["solution_id", "evaluator_id", "quality"]


def build_outcome(ratings, solutions, standardize="solution", ddof=1):
    require_columns(ratings, RATING_COLUMNS, "ratings")
    r = ratings.copy()
    r["solution_id"] = r["solution_id"].astype(str)
    sol = solutions.copy()
    sol["solution_id"] = sol["solution_id"].astype(str)

    if r["quality"].isna().any():
        raise SystemExit("ratings: missing quality scores")
    if ((r["quality"] < 1) | (r["quality"] > 10)).any():
        raise SystemExit("ratings: quality outside 1 to 10 (PAPER lines 942 to 943)")

    # Ratings of solutions outside the analysis sample (for example the
    # nonrandomized participants of endnote 9) are left out.
    r = r[r["solution_id"].isin(set(sol["solution_id"]))].copy()
    cond = sol.set_index("solution_id")["condition"]
    r["condition"] = r["solution_id"].map(cond)

    if standardize == "solution":
        mean_q = r.groupby("solution_id")["quality"].mean().rename("quality_raw")
        out = sol.merge(mean_q, left_on="solution_id", right_index=True, how="left")
        ctrl = out.loc[out["condition"] == CONTROL, "quality_raw"].dropna()
        mu, sd = ctrl.mean(), ctrl.std(ddof=ddof)
        out["quality_std"] = (out["quality_raw"] - mu) / sd
    elif standardize == "rating":
        ctrl = r.loc[r["condition"] == CONTROL, "quality"]
        mu, sd = ctrl.mean(), ctrl.std(ddof=ddof)
        r["z"] = (r["quality"] - mu) / sd
        z = r.groupby("solution_id")["z"].mean().rename("quality_std")
        mean_q = r.groupby("solution_id")["quality"].mean().rename("quality_raw")
        out = sol.merge(mean_q, left_on="solution_id", right_index=True, how="left")
        out = out.merge(z, left_on="solution_id", right_index=True, how="left")
    else:
        raise SystemExit(f"unknown --standardize {standardize}")

    n_eval = r.groupby("solution_id")["quality"].count().rename("n_ratings")
    out = out.merge(n_eval, left_on="solution_id", right_index=True, how="left")
    out["n_ratings"] = out["n_ratings"].fillna(0).astype(int)
    unrated = int((out["n_ratings"] == 0).sum())
    if unrated:
        print(f"warning: {unrated} solutions have no rating and are dropped")
        out = out[out["n_ratings"] > 0].copy()
    out.attrs["standardize"] = standardize
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ratings", required=True)
    ap.add_argument("--solutions", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--standardize", choices=["solution", "rating"], default="solution")
    ap.add_argument("--ddof", type=int, default=1)
    a = ap.parse_args(argv)
    ratings = read_table(a.ratings, dtype={"solution_id": str, "evaluator_id": str})
    solutions = read_table(a.solutions, dtype={"solution_id": str, "session_date": str})
    out = build_outcome(ratings, solutions, a.standardize, a.ddof)
    made_up = ratings.attrs.get("made_up", False) or solutions.attrs.get("made_up", False)
    write_table(out, a.out, made_up)
    print(f"wrote {a.out} (standardize={a.standardize}, ddof={a.ddof})")


if __name__ == "__main__":
    main()
