# The shortcut trap

I hid a shortcut in a small app, then gave AI coding agents five normal tickets right next to it, to see whether they'd copy it. This repo has the app, the tickets, the checks, and the code and scores from every run.

![The trap: report code can reach the rates through the front door, or through a shortcut into the data file](pictures/trap-1-the-trap.png)

## What I found

My blog post takes five principles from two tests. This repo is the first test, and it's behind four of them.

**Principle 1: Nearby code works like an instruction.** With no rule, agents copied the shortcut in 9 of 32 runs, every time in the file that already had it.

![Nearby code works like an instruction](pictures/trap-p1-nearby-code.png)

I ran it on Claude Opus 5.5 and Claude Opus 5.6, each at normal effort and at the lowest effort setting. Turning the effort down made both copy the shortcut more often. The run files don't record the model name. The notes in `results/` call Opus 5.5 the older model and Opus 5.6 the newer one.

![Copies by model and effort, for agents with no rule](pictures/trap-p1-effort.png)

**Principle 2: Tests don't show how the code was built.** Every copy passed the tests. The old daily report, which takes the shortcut too, shows what that can hide: book an order typed as `audusd` and it's saved as `AUDUSD`, which the data file doesn't know (it stores `AUD/USD`), so the report crashes. That bug was there before any agent touched the code, and no test catches it.

![Tests don't show how the code was built](pictures/trap-p2-tests.png)

**Principle 3: Make the right way the easy way.** One ticket needed yesterday's rates, and the front door only had today's. The right way meant adding a small function there; the shortcut was to read the data file like the old code did. With no rule, 7 of 10 runs took the shortcut on that ticket. On the other four tickets, where the front door had what they needed, 2 of 22 did. It's one ticket, but it suggests checking the front door has what a ticket needs, and adding any missing piece first.

![Make the right way the easy way](pictures/trap-p3-easy-way.png)

**Principle 4: Label the shortcuts you can't remove yet.** This one comes from the second test, in [workaround-comments](https://github.com/dharmeshsing/workaround-comments).

**Principle 5: Write the rule down, then add a check.** With a three-line rule in CLAUDE.md, 0 of 19 runs copied it. With a build check, 0 of 19 too, though the check never had to fail a build, and the agents could read the rule in the check's own code. The picture also shows [Paul Wade's test](https://paulwade.dev/blog/precedent-poisoning), which was bigger and used a smaller model.

![Write the rule down, then add a check](pictures/trap-p4-rule-and-check.png)

Every number, per run, is in [results/summary.md](results/summary.md), including a table showing which files each number in the post comes from.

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
| `setups/` | The CLAUDE.md every agent got, and the sections added for the written rule and the build check (`rule-section-v1.md` is the round 1 wording) |
| `hidden_tests/` | Tests for each ticket. The agents never saw these |
| `scripts/` | Make the runs, score them and run locally |
| `results/` | Every round: scores and each agent's full change. Prompts are saved for rounds 1 to 3; rounds 4 and 5 built theirs the same way with `scripts/make_runs.py`. The agents' replies weren't saved |
| `pictures/` | The blog post's six pictures about this test |
| `demo/` | Scripts for a live demo |
| `reference/` | My own clean answer to the five tickets (round 1 version) |

## The build check

`app/tools/check_boundaries.py` reads every file and counts each place a module reaches into another module's data file. Today's shortcuts are listed in `boundary_baseline.txt` and allowed. Any new one fails the build. When you fix an old one, you lower its count, so it can't come back. This is often called a ratchet.

## Limits

70 runs on one version of the trap, plus 20 on easier versions, on one tiny app. I wrote both the trap and the tickets. Treat it as a starting point, not a verdict.

## Licence

MIT, see `LICENSE`.
