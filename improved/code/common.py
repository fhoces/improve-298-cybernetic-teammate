"""Shared helpers for the Table 2 code of "The Cybernetic Teammate".

Written from the published article (Organization Science 37(4), 2026). The
experiment's data belong to Procter & Gamble and are not public.
"""
import pandas as pd

CONDITIONS = ["individual_no_ai", "team_no_ai", "individual_ai", "team_ai"]
CONTROL = "individual_no_ai"
TEAM_CONDITIONS = {"team_no_ai", "team_ai"}

# Treatment indicators of the paper's equation (PAPER lines 897 to 898);
# the baseline is individuals without AI (PAPER line 905).
TREATMENTS = {"team_no_ai": "team_no_ai", "individual_ai": "individual_ai",
              "team_ai": "team_ai"}

# Controls of model 3 (PAPER lines 914 to 916).
CONTROLS = ["band", "tenure_years", "female", "ai_use_work", "ai_use_personal"]

MADE_UP_MARK = "MADE UP"


def read_table(path, **kw):
    """Read a CSV. A first line that starts with 'MADE UP' is skipped and
    reported, so made-up test files can never be mistaken for real data."""
    with open(path, encoding="utf-8") as fh:
        first = fh.readline()
    skip = 1 if first.startswith(MADE_UP_MARK) else 0
    if skip:
        print(f"note: {path} is a made-up file, for execution only")
    df = pd.read_csv(path, skiprows=skip, **kw)
    df.attrs["made_up"] = bool(skip)
    return df


def write_table(df, path, made_up=False):
    """Write a CSV; a made-up input keeps its 'MADE UP' first line."""
    with open(path, "w", encoding="utf-8", newline="") as fh:
        if made_up:
            fh.write(MADE_UP_MARK + ", FOR EXECUTION ONLY\n")
        df.to_csv(fh, index=False)


def require_columns(df, cols, name):
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise SystemExit(f"{name}: missing columns {missing}")
