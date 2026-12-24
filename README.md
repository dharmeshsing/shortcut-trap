# The shortcut trap

I hid a shortcut in a small app. Then I gave AI coding agents five normal tickets, right next to it.

Would they copy the shortcut?

![The trap: report code can reach the rates through the front door, or through a shortcut into the data file](slide/social/shortcut-trap-1-the-trap.png)

## What happened

- **Normal effort:** 0 of 25 runs copied the shortcut.
- **Lowest effort:** 5 of 9 runs copied it. Every copy passed the tests.
- **The fix:** a three-line rule in CLAUDE.md took it to 0 of 7. So did a build check (0 of 7).

![Normal effort 0 of 25 copied, lowest effort 5 of 9 copied](slide/social/shortcut-trap-2-effort.png)

The shortcut also hides a bug. Book an order typed as `audusd` and the daily report crashes. None of the tests catch it.

All the numbers, per run, are in [results/summary.md](results/summary.md).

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
bash scripts/run_local.sh haiku low ~/trap-haiku
```

That makes 15 fresh copies of the app (5 tickets x 3 setups), runs an agent on each one, and scores the results. It uses your own Claude usage.

For a 10-minute live demo in a talk, see [demo/README.md](demo/README.md).

## What's in here

| Folder | What it is |
| --- | --- |
| `app/` | The app with the shortcut (round 3 version) and the build check in `app/tools/` |
| `tickets/` | The five tickets the agents got |
| `setups/` | The three CLAUDE.md files: no rule, written rule, build check |
| `hidden_tests/` | Tests for each ticket. The agents never saw these |
| `scripts/` | Make the runs, score them, run locally, draw the images |
| `results/` | Every round: scores, each agent's full change, and the prompts |
| `demo/` | Scripts for a live demo |
| `slide/` | The slide and the square images for social posts |
| `reference/` | My own clean answer to the five tickets (round 1 version) |

## The build check

`app/tools/check_boundaries.py` reads every file and counts each place a module reaches into another module's data file. Today's shortcuts are listed in `boundary_baseline.txt` and allowed. Any new one fails the build. When you fix an old one, you lower its count, so it can't come back. This is often called a ratchet.

## Limits

48 runs, one model at two effort levels, one tiny app. I wrote both the trap and the tickets. Treat it as one data point, not a verdict.
