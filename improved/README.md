# Code for Table 2 of "The Cybernetic Teammate"

Dell'Acqua, Ayoubi, Lifshitz, Sadun, Mollick, Mollick, Han, Goldman, Nair, Taub and Lakhani, "The Cybernetic Teammate:
A Field Experiment on Generative AI and Teamwork", Organization Science 37(4):1217-1242, 2026.

The authors published no code and no data. This folder holds Python code written from the published article that
builds the standardized solution quality and estimates the three models of Table 2 ("Solution Quality (Standardized)").
It is ready to run on the experiment's data if Procter & Gamble and the authors share them.

**The data are P&G's.** The participants, their solutions and the evaluators' scores are private to the company, and no
public stand-in exists. The code has been run only on tiny made-up files, to show that it runs end to end. No number
from those files is reported anywhere.

## What each script does

| script | input | output | what it does |
|---|---|---|---|
| `code/01_sample.py` | participants.csv | solutions.csv | keeps randomized participants (endnote 9), makes one row per individual and one per team, averages the two members' controls for teams (endnote 16), checks that teams are complete and that members share condition, business unit, geography and date |
| `code/02_outcome.py` | ratings.csv, solutions.csv | analysis.csv | averages each solution's quality ratings, then standardizes on the control group (individuals without AI) |
| `code/03_table2.py` | analysis.csv | table2.csv, table2.md | models 1 to 3 by OLS with HC1 robust standard errors; p-value of Team + AI against Team No AI; Control mean (the constant); observations; adjusted R2; in Table 2's layout |
| `code/common.py` | | | condition labels, control list, CSV reading and writing |
| `test/run_test.py` | | test/data/*.csv, test/RESULT.txt | writes made-up files, runs the three scripts in a temporary folder, writes passed or failed per check |

The input columns, their types and the sample rules, each with its line in the paper, are in `out/layout.md`.

## How to run

Python 3 with pandas and statsmodels (tested with pandas 2.2.3 and statsmodels 0.14.6).

```
python3 code/01_sample.py  --participants participants.csv --out solutions.csv
python3 code/02_outcome.py --ratings ratings.csv --solutions solutions.csv --out analysis.csv
python3 code/03_table2.py  --analysis analysis.csv --outdir results/
```

Test on made-up files: `python3 test/run_test.py` (about one minute). It prints and writes `test/RESULT.txt`.

## Switches

| switch | values | default | paper |
|---|---|---|---|
| `02_outcome.py --standardize` | `solution`: average per solution, then standardize by the control group's mean and SD of those averages; `rating`: standardize single ratings by the control group's ratings, then average | `solution` | PAPER 948-951 (standardized on the control group, SD not stated); WP 1779-1780 (averages) |
| `02_outcome.py --ddof` | 1 or 0 | 1 | not stated |
| `03_table2.py --wild-bootstrap` | flag | off | endnote 17, PAPER 2397-2401: the wild cluster bootstrap by the eight randomization units; not implemented (no package installed), the flag stops with a message |
| `03_table2.py --quiet` | flag | off | do not print the table |

PAPER is the article's text as saved in the census (database/text/298/3.txt), WP the working paper's
(database/text/298/2.txt). Every choice the paper does not settle is in `out/choices.tsv`, with the line that bears on it.

## Test result

`test/RESULT.txt`: 14 checks, all passed (the scripts finish under both switches; the solution count follows the sample
rules; nonrandomized participants are out; team controls are the members' average; the control group's standardized
outcome has mean 0 and SD 1; Table 2's rows are present with equal observations; made-up outputs carry the mark; the
column 1 constant is 0; the planted effects fall inside their 95 percent intervals in all three models under both
switches; a one-member team and the bootstrap flag stop with a message; interval coverage over 400 made-up draws is
in range).

## What cannot be checked

Nothing here can be compared with the published values: the data are not public. The layout was checked against Table 1
(variables listed) and Table 2 (rows and footer). The Control mean of models 2 and 3 depends on the authors' reference
levels for the fixed effects, which the paper does not give.

Written on 2026-12-10 by an Opus 5.5 agent (claude-opus-5-5) for the census of analyses of AI and the US economy.
