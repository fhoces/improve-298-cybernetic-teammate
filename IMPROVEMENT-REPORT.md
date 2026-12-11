# Improvement report: The Cybernetic Teammate

| | |
|---|---|
| Study | The Cybernetic Teammate: A Field Experiment on Generative AI and Teamwork |
| Authors | Fabrizio Dell'Acqua, Charles Ayoubi, Hila Lifshitz, Raffaella Sadun, Ethan Mollick, Lilach Mollick, Yi Han, Jeff Goldman, Hari Nair, Stew Taub and Karim R. Lakhani, 2026 |
| Version used | Organization Science 37(4):1217-1242, 2026 (https://doi.org/10.1287/orsc.2025.20702); the census scored the working paper, whose Table 2 prints the same values |
| Census score before | 3 of 7: method described in detail; no code or data published |
| Census score after | 4 of 7: code written by the census project, not run on the authors' data; mark "our code" |
| Date | 10 December 2026 |
| Done by | Claude Opus 5.5 (search, plan and code), under the census project's improvement protocol |
| Cost | 8.45 dollars at list prices (search and plan 5.06, code 3.39) |

## 1. Summary
In a field experiment with 791 Procter and Gamble professionals, an individual working with AI produced solutions
0.37 standard deviations better than an individual without AI, about as good as a two-person team without AI (Table 2,
column 1). The authors published no code, and the data are the company's. This repository adds Python code, written
from the article, that would produce Table 2 from the experiment's data; it raises the census score from 3 to 4 of 7,
because code now exists, while the result itself still cannot be re-run without the data.

## 2. What the authors published
The article and an online appendix (one PDF in the journal's supplemental material). No code, no data. The trial
registry entry (AEARCTR-0013603) says no public data are available. Searched on 3 and 10 December 2026: the journal's
supplemental material page, the trial registry, Raffaella Sadun's research page, GitHub, Harvard Dataverse and Zenodo.

## 3. What was improved
`improved/code/` holds three scripts. The first builds the sample: randomized participants only, one solution per
individual or team, team controls as the two members' average. The second averages each solution's expert quality
ratings and standardizes them on the control group (individuals without AI). The third estimates the three models of
Table 2 by OLS with robust standard errors, the test of Team + AI against Team No AI, the control mean row, the number
of observations and the adjusted R-squared, in the table's layout. `improved/out/layout.md` gives the two input files'
columns, and `improved/out/choices.tsv` lists 24 choices.

## 4. How it was checked
On made-up files with planted effects (first line "MADE UP, FOR EXECUTION ONLY"), 14 checks passed. Among them: the
scripts finish under both standardizations, the sample follows the article's rules, the control group's standardized
mean is 0 and its standard deviation 1, the table has Table 2's rows, the planted effects fall inside their 95 percent
intervals, and over 400 made-up draws the intervals cover the planted values at the expected rate. The census project
ran the test again from this repository's copy, with the same result. No number from the made-up files is kept.

## 5. What it does not do
It does not reproduce the article's numbers: that needs the experiment's data. The made-up test shows that the code
runs, not that it matches the authors' code. The wild cluster bootstrap of the article's robustness check (endnote 17)
is not written: no package for it was installed, and the switch stops with a message.

## 6. Choices the paper does not state
The main ones: how each solution's several ratings become one score (averaged, then standardized on the control
group's solution averages, as the working paper describes; single ratings as a switch); the "Control mean" row, read
as the regression constant with its robust standard error, since the article prints 0.000, 0.173 and 0.306 with
standard errors; the reference levels of the fixed effects; gender coded as a female indicator. All 24 are in
`improved/out/choices.tsv`, each with its line in the article.

## 7. How to get the data
The participants, solutions and expert ratings belong to Procter and Gamble and the authors. They are not public, and
there is no public stand-in. Nothing was obtained in this improvement. The repository holds no data; the two files in
`improved/test/data/` are made up.

## 8. How to run it
Python 3 with pandas and statsmodels. The commands and switches are in `improved/README.md`.

## 9. Files
`original/README.md`: what the authors published and where we looked. `improved/`: the code, the input layout, the
choices, the test, its made-up files and its result.
