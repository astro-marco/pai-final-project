# The code and the saved results

Which file does what, and how each run is saved. Part of the plan: the index is in [MODEL.md](../MODEL.md).

## Where the code is

Split on 2026-12-13 at the student's request, so that each file does one
thing (moving the code changed no number: checked on the contest scores and
on SIMULATED pollution):

| File | What it holds |
|---|---|
| `analysis/download.py` | downloads the raw data, of training and of the test year |
| `analysis/table.py` | builds the table of the training years, one row for each station and day |
| `analysis/main_model.py` | the main model, the one that answers the question: its columns, the formula for the parameters, the score, the contest |
| `analysis/uncertainty.py` | how sure we are of *b*: the block bootstrap, the window length, and the comparison of two *b* |
| `analysis/results.py` | the commands: `contest`, `weather`, `fit` (computes and saves *b* and every check) and `show` |
| `analysis/check_network.py` | the check with the small neural network: tried, replaced on 2026-12-19, not run on the real pollution |
| `analysis/check_forecasts.py` | the check with the forecasts of Copernicus: `files`, `fit` (saved without printing it) and `show` |
| `analysis/final_table.py` | the table of the locked test year, and `rehearse`, which rebuilds 2024-25 to check it |
| `analysis/agency_air.py` | the agencies' own pollution values for the days the EEA misses in the test year, and which of their sensors is which instrument |
| `analysis/final_test.py` | the final test: `simulate` (on SIMULATED pollution), `run` (opens the test, once) and `show` |
| `analysis/figures.py` | the two figures of the PDF and the numbers of its results, read from the saved runs |
| `analysis/number_lines.py` | a copy of the PDF with line numbers in the margins, for the corrections |
| `analysis/test_main_model.py` | the test of the main model on SIMULATED pollution |
| `analysis/test_forecasts.py` | the test of the check with the forecasts, on SIMULATED pollution and forecasts |
| `analysis/test_squares.py` | the test of the check with the squares of the weather, on SIMULATED pollution |
| `analysis/test_fake_restrictions.py` | the test with fake restrictions, which says how wide the ranges must be |
| `analysis/test_fake_day_before.py` | the same test for the check of the day before |
| `analysis/test_check_network.py` | the test of the network check on SIMULATED pollution |

## Saving the result

Decided by the student on 2026-12-12 (finding 5 of the audit of 2026-12-11).
`results.py fit` computes *b* and all the checks and **saves them without
printing them**, so the student chooses when to look (`results.py show`). Each
run gets its own file in `analysis/results/`, named by date and time and by
the commit of the code, for example `fit-2026-12-13-0930-abc1234.json`; the
name ends in `-changed` if the code had changes not yet committed. The file
also holds the number of repeats and the seed, so the run can be repeated
exactly. The PDF and its figure read the numbers from this file.

**Which run goes in the PDF** (decided by the student on 2026-12-12, before
any run): the first run made with committed code (a name without
`-changed`). The model is run again only if an error is found in the
program; then the PDF gives both runs and the reason. No run is deleted.

**Changed after the audit of 2026-12-16, before any run** (findings 1 to 5;
the same for `check_network.py run`):

- The saved results do not count as changes to the code, so a run after the
  first one is not named `-changed` only because the first file exists.
- Each file also holds what the run was made with: a fingerprint (sha256)
  of each data file (`data/` is not in git, so the commit alone does not say
  which table was used) and the versions of Python, numpy, pandas and
  pyarrow.
- A file is never overwritten; two runs in the same minute get `-2`, `-3`.
- If a run is already saved, a new one starts only with its reason, as in
  `results.py fit "the error found"`, and the reason is saved in the file.
  This holds even when the only earlier run was made with code not
  committed, which does not count: the first run with committed code then
  asks for a reason too, and the reason written is "the earlier run was made
  with code not committed" (kept stricter by the student on 2026-12-17,
  finding 2 of the review of the changes after the audit).
- `show` lists every run, oldest first, marks the one that counts and prints
  it; `show NAME` prints another one.
- The fit also saves *N* found the second way (all stations together),
  whether *N* is over 56, and how many rows the floor of 1 µg/m³ touched.
- Until a result file is committed, the app's view of the changes shows it
  as a new file, with *b* inside. So **each result file is committed right
  after its run, without opening it** (decided by the student on
  2026-12-17; not chosen: committing it after looking with `show`). `show`
  still prints it whenever the student chooses; the commit's own view of
  changes is not opened before that.
