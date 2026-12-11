# Improvement of "The Cybernetic Teammate: A Field Experiment on Generative AI and Teamwork" (Dell'Acqua and others)

Organization Science 37(4):1217-1242, 2026.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It was carried out on 10 December 2026. It holds code and no data (the two files in `improved/test/data/` are made up
for the test and say so on their first line).

## What is original and what is improved

| Folder | What it holds | Who wrote it |
|---|---|---|
| `original/` | A README: the authors published no code and no data, and where we looked | (nothing of the authors' to copy) |
| `improved/` | Python code for Table 2 of the article (standardized solution quality in the four conditions, three models), its input layout, every choice the article leaves open, and a test on made-up files | the census project |

## How to get the data

The experiment's data (participants, solutions, expert scores) belong to Procter and Gamble and the authors, and are
not public. The code expects two files laid out as in `improved/out/layout.md`.

## Running

Python 3 with pandas and statsmodels. See `improved/README.md` for the commands and switches. The test on made-up
files: `python3 improved/test/run_test.py` (writes passed or failed to `improved/test/RESULT.txt`).
