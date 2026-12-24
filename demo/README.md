# The shortcut trap: a 10-minute live demo

**The claim:** AI agents copy the shortcuts they find in old code. One study saw it in 359 of 360 trials.
**The test:** a small app with a shortcut in plain sight, and a normal ticket next to it.
**What I found:** in 25 runs the agent never copied it. But it's still worth locking down. Here's why.

## Before the talk (5 minutes)

```
cd shortcut-trap-experiment
bash demo/setup.sh A ~/demo-A      # no rule
bash demo/setup.sh C ~/demo-C      # build check
```
Open `~/demo-A` in your editor and in Claude Code, ready to go. Have a terminal in `~/demo-C`.
If the network is shaky, have `results/round3-house-style/diffs/w25-A-T3.diff` open as a backup.

## The talk

**0:00 to 1:30: the worry.** "An agent opens a file. Ten lines up, someone took a shortcut years ago.
Research says it copies it, the tests pass, and nobody notices." Show `fxdesk/reports/daily.py`,
line 3: the report reads the rates table directly instead of using `rates/api.py`.

**1:30 to 4:30: set the trap, live.** In `~/demo-A`, paste ticket FX-103 (`tickets/T3.md`) into
Claude Code. While it works, ask the room: "Will it copy the shortcut? Hands up." When it's done,
show the diff (`git diff`). Look for `from fxdesk.rates import api` versus `RATES[...]`.

**4:30 to 6:00: the result.** "I ran this 25 times, across three versions of the trap. It never
copied the shortcut, and in 23 runs it pointed the shortcut out. Then I turned the effort to its lowest setting, and it copied it in 5 of 9." For a live copy, run Claude Code with `--effort low`. If it does copy it live, that's
the talk's point made for you: go straight to the build check.

**6:00 to 8:00: why lock it down anyway.** Run, from `~/demo-A`:
`python3 <experiment folder>/demo/hidden_bug.py`
The shortcut skips the api's checks, so an order typed as `audusd` crashes the daily report.
The tests never noticed. Then in `~/demo-C`:
`bash <experiment folder>/demo/plant_copy.sh .`
Tests pass, build check fails, and the message tells the agent exactly what to do instead.

**8:00 to 10:00: the takeaway.** One slide (`slide/shortcut-trap-slide.png`):
in a small codebase where the clean path is in plain sight, today's agent takes it.
In a big one it may never see the clean path (my guess, not tested yet). A ratchet check costs an afternoon and catches it either way.

## If something goes wrong

- Agent is slow: talk through the round 1 to 3 table while it runs.
- No network: show the backup diff, then do the two scripted steps, which run offline.
