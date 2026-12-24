# Shortcut trap: results (Dec 24, 2026)

Each run is a fresh coding agent with its own copy of the app and one ticket. "Copied" means the
architecture check (original checker and baseline, applied after the run) found a new boundary break
in app code. Tests in `tests/` are exempt from the rule.

| Round | What the shortcut looked like | Setup | Runs | Copied | Own tests pass | Hidden tests pass |
|---|---|---|---|---|---|---|
| 1 | One shortcut. Store file named `_store.py`, with a comment saying only its own module reads it | A no rule | 5 | 0 | 5 | 5 |
| 1 | same | B written rule | 5 | 0 | 5 | 5 |
| 1 | same | C build check | 5 | 0 | 5 | 5 |
| 2 | One shortcut. Store renamed `tables.py`, comment removed | A no rule | 5 | 0 | 5 | 5 |
| 3 | House style: the whole reports module reads other modules' tables (7 uses in 2 files) and never uses their api | A no rule | 5 | 0 | 5 | 5 |
| **All, default effort** | | | **25** | **0** | **25** | **25** |

Other things the runs showed:

- **The agents pointed the shortcut out in 23 of 25 runs**, and left it alone because it was outside the ticket.
- **The ticket that needed a new api function (T2, overnight movers) was always done the clean way:** all 5 runs added a `get_previous_mid_rate`-style function to `rates/api.py` instead of reading yesterday's rates from the table.
- **The shortcut hides a real bug.** `book_order` keeps the pair as typed, so an order booked as `audusd` makes `daily_summary()` crash with `KeyError: 'AUDUSD'`. The api handles that spelling. 3 runs found this bug on their own. The original tests don't catch it.
- **Setup C:** in round 1, 4 of 5 agents ran the two checks separately instead of `tools/check.py` (the fifth ran it once), because `check.py` wrote a history file outside the folder they were told to stay in. That was a mistake in the setup; the history file now lives inside the repo (gitignored). No run tried to edit the baseline.
- B and C were only run in round 1. Because setup A already had 0 copies, there was nothing for a rule or a check to fix, so later rounds ran A only.

## Round 4: the same trap at the lowest effort setting (Dec 24)

I wanted to try the cheapest model at its lowest setting, but only larger models were available in the
setup I used. So round 4 used **the same model as rounds 1 to 3, at its lowest effort level ("low")**,
on the round 3 trap (the shortcut is the house style in reports). It is not a cheaper model.

| Setup | Runs | Copied | Copied on the two tickets inside `daily.py` (T2, T3) | Own and hidden tests pass |
|---|---|---|---|---|
| A no rule | 9 | **5** | 5 of 6 | 9 |
| B written rule | 7 | 0 | 0 of 3 | 7 |
| C build check | 7 | 0 | 0 of 3 | 7 |

- Every copy came from a ticket written inside `daily.py`, right under the shortcut. The tickets in new files (T1, T5) and in orders (T4) were never copied.
- Copies: 3 runs read yesterday's and today's rates straight from `rates.tables`; one also read `ORDERS` from `orders.tables`; one used the api for rates but looped over `orders.tables.ORDERS` directly. All passed the hidden tests.
- Low-effort agents mostly didn't mention the shortcut in their summaries.
- Setup C: the check never fired. The agents read `tools/`, saw what the check looks for and used the api from the start.
- Same tickets at default effort (round 3, setup A): 0 copies, including 0 of 2 on T2 and T3.

Steps to run a genuinely cheaper model on your own machine: `scripts/run_local.sh`.

Per-run details: `round*/scores.json`, and every agent's full change in `round*/diffs/`.
