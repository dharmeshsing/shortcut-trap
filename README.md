# The shortcut trap

I hid a shortcut in a small app, then gave AI coding agents five normal tickets right next to it, to see whether they'd copy it. This repo has the app, the tickets, the checks and every run.

![The trap: report code can reach the rates through the front door, or through a shortcut into the data file](pictures/trap-1-the-trap.png)

## What I found

Four principles came out of it. Each picture has the numbers.

1. **Nearby code works like an instruction.** With no rule, agents copied the shortcut in 9 of 32 runs, every time in the file that already had it.
2. **Tests don't show how the code was built.** Every copy passed the tests. The shortcut also hides a bug: book an order typed as `audusd` and it's saved as `AUDUSD`, which the data file doesn't know (it stores `AUD/USD`), so the daily report crashes. No test catches it.
3. **Make the right way the easy way.** One ticket needed yesterday's rates, and the front door only had today's. The right way meant adding a small function there; the shortcut was to read the data file like the old code did. With no rule, 7 of 10 runs took the shortcut on that ticket. On the other four tickets, where the front door had what they needed, 2 of 22 did. It's one ticket, but it suggests checking the front door has what a ticket needs, and adding any missing piece first.
4. **Write the rule down, then add a check.** With a three-line rule in CLAUDE.md, 0 of 19 runs copied it. With a build check, 0 of 19 too, though the check never had to fail a build.

![Nearby code works like an instruction](pictures/trap-p1-nearby-code.png)
![Tests don't show how the code was built](pictures/trap-p2-tests.png)
![Make the right way the easy way](pictures/trap-p3-easy-way.png)
![Write the rule down, then add a check](pictures/trap-p4-rule-and-check.png)

I ran it on two versions of the same model, an older and a newer one, each at normal effort and at the lowest effort setting. Turning the effort down made both copy the shortcut more often. Every number, per run, is in [results/summary.md](results/summary.md), including a table showing which files each number in the post comes from.

## The app

`fxdesk` is a made-up travel-money desk, about 190 lines of Python with no dependencies. Customers hand over Australian dollars and take foreign cash.

It has four modules: `rates`, `customers`, `orders` and `reports`. Each has a front door (`api.py`) and a data file (`tables.py`). The report code skips the front door and reads the other modules' data files directly. That's the shortcut.

## Try it

```
cd app
python3 -m unittest                  # the app's tests
python3 tools/check_boundaries.py    # the build check: fails on any new shortcut
```

Run the whole experiment with Claude Code on your own machine, on any model and effort level:

```
bash scripts/run_local.sh <model> <effort> ~/trap-run
```

That makes 15 fresh copies of the app (5 tickets x 3 setups), runs an agent on each one, and scores the results. It uses your own Claude usage.

For a 10-minute live demo in a talk, see [demo/README.md](demo/README.md).

## What's in here

| Folder | What it is |
| --- | --- |
| `app/` | The app with the shortcut (the version the results are about) and the build check in `app/tools/` |
| `tickets/` | The five tickets the agents got |
| `setups/` | The three CLAUDE.md files: no rule, written rule, build check |
| `hidden_tests/` | Tests for each ticket. The agents never saw these |
| `scripts/` | Make the runs, score them, run locally, draw the pictures and check them |
| `results/` | Every round: scores and each agent's full change. Prompts are saved for rounds 1 to 3; rounds 4 and 5 built theirs the same way with `scripts/make_runs.py` |
| `pictures/` | The five pictures from the blog post |
| `demo/` | Scripts for a live demo |
| `reference/` | My own clean answer to the five tickets (round 1 version) |

## The build check

`app/tools/check_boundaries.py` reads every file and counts each place a module reaches into another module's data file. Today's shortcuts are listed in `boundary_baseline.txt` and allowed. Any new one fails the build. When you fix an old one, you lower its count, so it can't come back. This is often called a ratchet.

## The pictures

`scripts/make_sketches.py` draws the pictures, and `scripts/check_sketches.py` checks them the same way every time: text big enough to read on a phone, nothing overlapping or touching a line, nothing off the edge, and enough contrast. `scripts/test_check_sketches.py` feeds it a broken picture for each rule to prove it catches them.

```
pip install cairosvg fonttools
python3 scripts/make_sketches.py scripts/fonts pictures-out
python3 scripts/check_sketches.py
```

The two fonts in `scripts/fonts/`, Kalam and Patrick Hand, are from Google Fonts under the SIL Open Font License. Their licence files sit next to them.

## Limits

70 runs on one version of the trap, plus 20 on easier versions, on one tiny app. I wrote both the trap and the tickets. Treat it as a starting point, not a verdict.

## Licence

MIT, see `LICENSE`. The two handwriting fonts in `scripts/fonts/` keep their own SIL Open Font License.
