"""Step 1: participants to solutions.

Sample rules (line numbers refer to the published article's text):
- Only randomized participants (endnote 9, PAPER lines 2351 to 2359).
  Participants with an incomplete post-survey stay in (endnote 8, PAPER lines
  2346 to 2350): Table 1 counts 791 people and Table 2 has 550 solutions.
- One solution per team and one per individual: a team counts once
  (PAPER lines 734 to 742 and 836 to 838).
- Team controls are the average of the two members (endnote 16, PAPER lines
  2393 to 2396).

Usage:
  python3 01_sample.py --participants participants.csv --out solutions.csv
"""
import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (CONDITIONS, TEAM_CONDITIONS, CONTROLS, read_table,  # noqa: E402
                    require_columns, write_table)

PARTICIPANT_COLUMNS = [
    "participant_id", "condition", "business_unit", "geography",
    "session_date", "band", "tenure_years", "gender", "ai_use_work",
    "ai_use_personal", "team_id", "function", "randomized",
]


def build_solutions(p):
    """Return one row per solution from a participants table."""
    require_columns(p, PARTICIPANT_COLUMNS, "participants")
    p = p.copy()
    p["participant_id"] = p["participant_id"].astype(str)
    p["team_id"] = p["team_id"].astype("string").str.strip()
    p.loc[p["team_id"] == "", "team_id"] = pd.NA

    bad = set(p["condition"].unique()) - set(CONDITIONS)
    if bad:
        raise SystemExit(f"participants: unknown condition labels {sorted(bad)}")
    if p["participant_id"].duplicated().any():
        raise SystemExit("participants: duplicated participant_id")

    # Rule 1: randomized participants only (endnote 9).
    p = p[p["randomized"].astype(int) == 1].copy()

    # Gender as a female indicator; any other or missing value counts 0
    # (Table 1 shares of female and male do not always sum to one,
    # PAPER lines 748 to 755). See choices.tsv.
    p["female"] = (p["gender"].astype("string").fillna("").str.lower()
                   == "female").astype(float)

    is_team = p["condition"].isin(TEAM_CONDITIONS)
    if p.loc[is_team, "team_id"].isna().any():
        raise SystemExit("participants: a team-condition participant has no team_id")
    if p.loc[~is_team, "team_id"].notna().any():
        raise SystemExit("participants: an individual-condition participant has a team_id")

    # Individuals: the solution id is the participant id.
    ind = p[~is_team].copy()
    ind["solution_id"] = ind["participant_id"]
    ind["n_members"] = 1

    # Teams: the solution id is the team id; members must match on design
    # variables, and controls are averaged (endnote 16).
    tm = p[is_team].copy()
    size = tm.groupby("team_id")["participant_id"].count()
    if (size != 2).any():
        bad_teams = list(size[size != 2].index[:5])
        raise SystemExit(
            "participants: teams must have exactly two randomized members "
            f"(endnote 11, incomplete teams were reassigned); see {bad_teams}")
    for col in ["condition", "business_unit", "geography", "session_date"]:
        n = tm.groupby("team_id")[col].nunique()
        if (n != 1).any():
            raise SystemExit(f"participants: team members differ on {col}")
    mixed = tm.groupby("team_id")["function"].agg(lambda s: set(s.str.lower()))
    not_mixed = mixed[mixed.apply(lambda s: s != {"rd", "commercial"})]
    if len(not_mixed):
        print(f"warning: {len(not_mixed)} teams are not one R&D and one "
              "commercial member (PAPER lines 734 to 736)")
    agg = {c: "mean" for c in CONTROLS}
    agg.update({c: "first" for c in ["condition", "business_unit",
                                     "geography", "session_date"]})
    agg["participant_id"] = "count"
    teams = tm.groupby("team_id").agg(agg).reset_index()
    teams = teams.rename(columns={"team_id": "solution_id",
                                  "participant_id": "n_members"})

    keep = ["solution_id", "condition", "n_members", "business_unit",
            "geography", "session_date"] + CONTROLS
    sol = pd.concat([ind[keep], teams[keep]], ignore_index=True)
    sol["solution_id"] = sol["solution_id"].astype(str)
    if sol["solution_id"].duplicated().any():
        raise SystemExit("solution ids collide between individuals and teams")

    for c in ["team_no_ai", "individual_ai", "team_ai"]:
        sol[c] = (sol["condition"] == c).astype(int)
    # Randomization cluster: business unit by geography (PAPER lines 706 to 711).
    sol["cluster"] = sol["business_unit"].astype(str) + "|" + sol["geography"].astype(str)
    return sol


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--participants", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    p = read_table(a.participants, dtype={"participant_id": str, "team_id": str,
                                          "session_date": str})
    sol = build_solutions(p)
    write_table(sol, a.out, p.attrs.get("made_up", False))
    print(f"wrote {a.out}: {len(sol)} solutions")


if __name__ == "__main__":
    main()
