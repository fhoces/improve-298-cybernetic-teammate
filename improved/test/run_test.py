"""Execution test of the Table 2 code on made-up files.

The files written by make_data() are MADE UP, FOR EXECUTION ONLY. They are
not a stand-in for the experiment's data, which belong to P&G and are not
public. No number computed from them is written anywhere: the scripts' own
outputs go to a temporary folder that is deleted at the end, their printed
output is discarded, and RESULT.txt holds only "passed" or "failed" per check.

Usage: python3 run_test.py   (from any folder)
"""
import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
CODE = HERE.parent / "code"
DATA = HERE / "data"
SEED = 298
MARK = "MADE UP, FOR EXECUTION ONLY"

# Design counts from Table 1 of the paper (PAPER lines 784 to 786 and 827 to
# 829) and endnote 9 (35 nonrandomized). These are the paper's numbers, used
# only to give the made-up files a realistic shape.
N_IND = {"individual_no_ai": 154, "individual_ai": 155}
N_TEAM = {"team_no_ai": 115, "team_ai": 126}
N_NONRAND = 35

# Planted effects on the 1 to 10 rating scale (inputs of the made-up files).
PLANTED = {"team_no_ai": 0.4, "individual_ai": 0.6, "team_ai": 0.7}

BUS = ["baby_care", "feminine_care", "grooming", "oral_care"]
GEOS = ["europe", "americas"]
DATES = ["2024-05-14", "2024-05-21", "2024-06-04", "2024-06-18",
         "2024-07-09", "2024-07-16"]


def load(name, fname):
    spec = importlib.util.spec_from_file_location(name, CODE / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(CODE))
    spec.loader.exec_module(mod)
    return mod


def person(rng, pid, cond, bu, geo, date, team_id, function, randomized, band=None):
    return {
        "participant_id": pid, "condition": cond, "business_unit": bu,
        "geography": geo, "session_date": date,
        "band": int(band if band is not None else rng.integers(1, 4)),
        "tenure_years": round(float(rng.uniform(1, 30)), 1),
        "gender": rng.choice(["female", "male", ""], p=[0.57, 0.42, 0.01]),
        "ai_use_work": int(rng.integers(1, 6)),
        "ai_use_personal": int(rng.integers(1, 6)),
        "team_id": team_id, "function": function, "randomized": randomized,
    }


def make_frames(seed):
    """Return made-up participants and ratings frames, and the number of
    solutions the sample rules should keep (from the design, not the code)."""
    rng = np.random.default_rng(seed)
    clusters = [(b, g) for b in BUS for g in GEOS]
    cdates = {c: list(rng.choice(DATES, 2, replace=False)) for c in clusters}
    bu_eff = {b: e for b, e in zip(BUS, rng.normal(0, 0.3, len(BUS)))}
    date_eff = {d: e for d, e in zip(DATES, rng.normal(0, 0.2, len(DATES)))}

    people, units = [], []  # units: (solution_id, condition, member rows)
    k = 0

    def next_pid():
        nonlocal k
        k += 1
        return f"P{k:04d}"

    i = 0
    for cond, n in N_IND.items():
        for _ in range(n):
            bu, geo = clusters[i % 8]
            i += 1
            date = rng.choice(cdates[(bu, geo)])
            row = person(rng, next_pid(), cond, bu, geo, date, "",
                         rng.choice(["rd", "commercial"]), 1)
            people.append(row)
            units.append((row["participant_id"], cond, [row], True))
    t = 0
    for cond, n in N_TEAM.items():
        for _ in range(n):
            bu, geo = clusters[i % 8]
            i += 1
            t += 1
            tid = f"T{t:03d}"
            date = rng.choice(cdates[(bu, geo)])
            rows = [person(rng, next_pid(), cond, bu, geo, date, tid, f, 1)
                    for f in ("rd", "commercial")]
            people += rows
            units.append((tid, cond, rows, True))
    for j in range(N_NONRAND):
        bu, geo = clusters[j % 8]
        late = j % 2 == 0
        cond = "individual_no_ai" if late else "individual_ai"
        row = person(rng, next_pid(), cond, bu, geo, rng.choice(cdates[(bu, geo)]),
                     "", rng.choice(["rd", "commercial"]), 0,
                     band=None if late else 4)
        people.append(row)
        units.append((row["participant_id"], cond, [row], False))

    ev_eff = rng.normal(0, 0.5, 22)
    ratings = []
    for sid, cond, rows, _ in units:
        m = pd.DataFrame(rows)
        x = (5.0 + PLANTED.get(cond, 0.0) + bu_eff[rows[0]["business_unit"]]
             + date_eff[rows[0]["session_date"]]
             + 0.15 * m["band"].mean() + 0.01 * m["tenure_years"].mean()
             + 0.1 * (m["gender"] == "female").mean() + 0.1 * m["ai_use_work"].mean()
             + rng.normal(0, 1.0))
        n_r = int(rng.integers(3, 5))
        for e in rng.choice(22, n_r, replace=False):
            q = int(np.clip(np.rint(x + ev_eff[e] + rng.normal(0, 1.2)), 1, 10))
            ratings.append({"solution_id": sid, "evaluator_id": f"E{e + 1:02d}",
                            "quality": q})
    expected = sum(1 for u in units if u[3])
    return pd.DataFrame(people), pd.DataFrame(ratings), expected


def write_made_up(df, path):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(MARK + "\n")
        df.to_csv(fh, index=False)


def run(args):
    r = subprocess.run([sys.executable] + [str(a) for a in args],
                       capture_output=True, text=True)
    return r.returncode, r.stderr


def main():
    checks = []

    def check(name, ok):
        checks.append((name, "passed" if ok else "failed"))

    DATA.mkdir(exist_ok=True)
    part, rat, expected = make_frames(SEED)
    write_made_up(part, DATA / "participants.csv")
    write_made_up(rat, DATA / "ratings.csv")

    s1 = load("s1", "01_sample.py")
    s2 = load("s2", "02_outcome.py")
    s3 = load("s3", "03_table2.py")

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        rc1, _ = run([CODE / "01_sample.py", "--participants", DATA / "participants.csv",
                      "--out", td / "solutions.csv"])
        rc2, _ = run([CODE / "02_outcome.py", "--ratings", DATA / "ratings.csv",
                      "--solutions", td / "solutions.csv", "--out", td / "analysis.csv"])
        rc3, _ = run([CODE / "03_table2.py", "--analysis", td / "analysis.csv",
                      "--outdir", td / "t2", "--quiet"])
        check("1. the three scripts finish (default switch)", rc1 == rc2 == rc3 == 0)

        rc2b, _ = run([CODE / "02_outcome.py", "--ratings", DATA / "ratings.csv",
                       "--solutions", td / "solutions.csv", "--out", td / "analysis_r.csv",
                       "--standardize", "rating"])
        rc3b, _ = run([CODE / "03_table2.py", "--analysis", td / "analysis_r.csv",
                       "--outdir", td / "t2r", "--quiet"])
        check("1b. scripts 02 and 03 finish with --standardize rating", rc2b == rc3b == 0)

        sol = s1.read_table(td / "solutions.csv", dtype={"solution_id": str})
        check("2. solution count follows the sample rules (one per individual, "
              "one per team, nonrandomized out)", len(sol) == expected)
        nonrand = set(part.loc[part["randomized"] == 0, "participant_id"])
        check("2b. no nonrandomized participant's solution is in the sample",
              not (set(sol["solution_id"]) & nonrand))
        # Team controls are the members' average (endnote 16).
        tp = part[part["team_id"] != ""].copy()
        tp["female"] = (tp["gender"] == "female").astype(float)
        avg = tp.groupby("team_id")[s1.CONTROLS].mean()
        got = sol.set_index("solution_id").loc[avg.index, s1.CONTROLS]
        check("2c. team controls equal the two members' average",
              np.allclose(avg.values, got.values.astype(float)))

        ana = s2.read_table(td / "analysis.csv", dtype={"solution_id": str})
        c = ana.loc[ana["condition"] == "individual_no_ai", "quality_std"]
        check("3. control group's standardized mean is 0 and SD is 1 (default)",
              abs(c.mean()) < 1e-9 and abs(c.std(ddof=1) - 1) < 1e-9)

        tab = s1.read_table(td / "t2" / "table2.csv", dtype=str, keep_default_na=False)
        labels = list(tab["row"])
        need = ["Team No AI", "Individual + AI", "Team + AI", "Team + AI = Team No AI",
                "Fixed effects", "Controls", "Control mean", "Observations", "Adjusted R2"]
        obs = tab.loc[tab["row"] == "Observations"].iloc[0, 1:].tolist()
        check("3b. Table 2 file has Table 2's rows and the same observations in "
              "all three models", all(n in labels for n in need) and len(set(obs)) == 1)
        md = (td / "t2" / "table2.md").read_text()
        csv_first = (td / "t2" / "table2.csv").read_text().splitlines()[0]
        check("3c. the table files of a made-up run carry the MADE UP mark",
              md.startswith("MADE UP INPUT") and csv_first.startswith("MADE UP"))

        res = s3.fit_models(ana)
        check("3d. column 1 constant is 0 under the default switch",
              abs(res[1].params["Intercept"]) < 1e-9)

        # Planted effects: the standardized outcome is the solution mean minus
        # a constant, divided by a scale, so the expected coefficient is the
        # planted effect divided by that scale.
        ctrl_raw = ana.loc[ana["condition"] == "individual_no_ai", "quality_raw"]
        scale = ctrl_raw.std(ddof=1)
        inside = []
        for m, r in res.items():
            ci = r.conf_int(alpha=0.05)
            for t, eff in PLANTED.items():
                inside.append(ci.loc[t, 0] <= eff / scale <= ci.loc[t, 1])
        check("4. planted effects inside their 95 percent intervals, models 1 to 3 "
              "(fixed seed)", all(inside))

        ana_r = s2.read_table(td / "analysis_r.csv", dtype={"solution_id": str})
        rat_in = rat[rat["solution_id"].isin(set(sol["solution_id"]))]
        cond_map = sol.set_index("solution_id")["condition"]
        scale_r = rat_in.loc[rat_in["solution_id"].map(cond_map) == "individual_no_ai",
                             "quality"].std(ddof=1)
        res_r = s3.fit_models(ana_r)
        inside_r = []
        for m, r in res_r.items():
            ci = r.conf_int(alpha=0.05)
            for t, eff in PLANTED.items():
                inside_r.append(ci.loc[t, 0] <= eff / scale_r <= ci.loc[t, 1])
        check("4b. planted effects inside their 95 percent intervals under "
              "--standardize rating (fixed seed)", all(inside_r))

        # Negative checks: a one-member team, and the bootstrap option.
        bad = part.copy()
        drop = bad.index[bad["team_id"] == "T001"][0]
        write_made_up(bad.drop(index=drop), td / "bad.csv")
        rc_bad, err = run([CODE / "01_sample.py", "--participants", td / "bad.csv",
                           "--out", td / "bad_out.csv"])
        check("5. a team with one member stops script 01 with a message",
              rc_bad != 0 and "exactly two" in err)
        rc_wb, err = run([CODE / "03_table2.py", "--analysis", td / "analysis.csv",
                          "--outdir", td / "wb", "--wild-bootstrap"])
        check("5b. --wild-bootstrap stops with a message (no package installed)",
              rc_wb != 0 and "not available" in err)

    # Coverage over many made-up draws, model 1, default switch: the share of
    # 95 percent intervals that contain the planted effect lies in 0.92 to 0.98.
    reps = 400
    hits = {t: 0 for t in PLANTED}
    for s in range(1000, 1000 + reps):
        p_, r_, _ = make_frames(s)
        so = s1.build_solutions(p_)
        an = s2.build_outcome(r_, so)
        sc = an.loc[an["condition"] == "individual_no_ai", "quality_raw"].std(ddof=1)
        fit = s3.smf.ols(s3.formula(1), data=an).fit(cov_type="HC1", use_t=True)
        ci = fit.conf_int(alpha=0.05)
        for t, eff in PLANTED.items():
            hits[t] += ci.loc[t, 0] <= eff / sc <= ci.loc[t, 1]
    check(f"6. coverage of the 95 percent intervals over {reps} made-up draws "
          "(model 1) lies in 0.92 to 0.98 for each treatment",
          all(0.92 <= h / reps <= 0.98 for h in hits.values()))

    lines = ["Execution test on MADE UP files (FOR EXECUTION ONLY). No number from "
             "them is recorded.", ""]
    lines += [f"{name}: {res}" for name, res in checks]
    (HERE / "RESULT.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0 if all(r == "passed" for _, r in checks) else 1


if __name__ == "__main__":
    sys.exit(main())
