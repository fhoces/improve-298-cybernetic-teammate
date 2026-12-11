# Input layout for the Table 2 code of "The Cybernetic Teammate"

Line numbers: PAPER is the published article's text (Organization Science 37(4):1217-1242, 2026), saved in the census as
database/text/298/3.txt; WP is the working paper's text, database/text/298/2.txt. The data belong to Procter & Gamble
and are not public. This layout says what the code expects, not what P&G's files look like.

Both inputs are CSV files with a header row. A first line that starts with `MADE UP` marks a made-up test file: the
code skips it, says so, and carries the mark into every file it writes.

## participants.csv (one row per workshop participant, 826 in the paper, PAPER lines 695 to 697)

| column | type | meaning | paper |
|---|---|---|---|
| participant_id | text | unique id; also the solution id of an individual | |
| condition | text | `individual_no_ai`, `team_no_ai`, `individual_ai` or `team_ai` (condition as worked) | PAPER 699 to 705 |
| business_unit | text | Baby Care, Feminine Care, Grooming or Oral Care; fixed effect in models 2 and 3 | PAPER 707 to 710, 909 to 914 |
| geography | text | Europe or Americas; with business unit, the randomization cluster | PAPER 706 to 711, 2360 to 2362 |
| session_date | text (YYYY-MM-DD) | date of the workshop session; fixed effect in models 2 and 3 | PAPER 599, 909 to 914 |
| band | integer | band level (Table 1 reports means near 2) | PAPER 756 to 759, 914 |
| tenure_years | number | years of experience inside the company | PAPER 760 to 763, 915 |
| gender | text | `female`, `male`, or other or empty | PAPER 748 to 755, 915 |
| ai_use_work | integer 1 to 5 | use of ChatGPT at work, Likert | PAPER 768 to 771, 915 to 916 |
| ai_use_personal | integer 1 to 5 | use of ChatGPT for personal purposes, Likert | PAPER 772 to 775, 915 to 916 |
| team_id | text, empty for individuals | the team's id; also the team's solution id | PAPER 734 to 742 |
| function | text | `rd` or `commercial`; a team is one of each | PAPER 734 to 736, 764 to 767 |
| randomized | 0 or 1 | 0 for the 35 participants not randomly assigned | PAPER 2351 to 2359 |

Not used by Table 2 but listed in Table 1: access to ChatGPT at work, expectation of AI use (PAPER 776 to 783). They are
not among the model 3 controls (PAPER 914 to 916), so the code does not ask for them.

## ratings.csv (one row per evaluation, 1,595 in the working paper, WP line 1750)

| column | type | meaning | paper |
|---|---|---|---|
| solution_id | text | participant_id of an individual or team_id of a team | |
| evaluator_id | text | the expert evaluator (22 in the working paper, WP lines 1749 to 1750) | |
| quality | number 1 to 10 | overall quality score | PAPER 941 to 947; WP 1767 |

## Sample rules (applied by code/01_sample.py)

1. Keep randomized participants only: the 35 who joined late or were above band 3 are out (endnote 9, PAPER 2351 to
   2359). 826 minus 35 is 791, the analysed sample (PAPER 697 to 699).
2. Keep the 15 participants with incomplete post-surveys (endnote 8, PAPER 2346 to 2350): Table 1's counts (154, 155,
   230 and 252, PAPER 784 to 786 and 827 to 829) sum to 791, and its solutions (154 + 155 + 115 + 126) to the 550 of
   Table 2 (PAPER 1130 to 1133).
3. One solution per individual and one per team; a team counts once (PAPER 734 to 742, 836 to 838).
4. A team has exactly two randomized members who share condition, business unit, geography and date; incomplete teams
   were reassigned to individual work before the task (endnote 11, PAPER 2363 to 2369), so a team of one stops the code.
5. Team controls are the average of the two members (endnote 16, PAPER 2393 to 2396); gender becomes the share female.
6. Quality per solution is the average of its ratings (WP 1779 to 1780), standardized on the control group, individuals
   without AI (PAPER 948 to 951). Switch in code/02_outcome.py.

## Outputs

- `01_sample.py`: solutions.csv, one row per solution: solution_id, condition, n_members, business_unit, geography,
  session_date, the five controls, the three treatment indicators, cluster (business unit by geography).
- `02_outcome.py`: analysis.csv, the same plus quality_raw (mean rating), quality_std, n_ratings.
- `03_table2.py`: table2.csv and table2.md in Table 2's layout (PAPER 1089 to 1140).
