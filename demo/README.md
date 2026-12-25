# The shortcut trap: a 10-minute live demo

**The claim:** AI agents copy the shortcuts they find in old code. One study saw it in 359 of 360 trials.
**The test:** a small app with a shortcut in plain sight, and a normal ticket next to it.
**What I found:** with no rule, agents copied it in 9 of 32 runs, more often at low effort. Every copy passed the tests. A written rule or a build check took it to 0.

## Before the talk (5 minutes)

```
cd shortcut-trap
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

**4:30 to 6:00: the result.** "With no rule, two versions of the model copied it in 9 of 32 runs on this
trap, and turning the effort down made both copy it more often. Most copies came from the overnight ticket, where the
front door had no way to get yesterday's rates." Show `pictures/trap-p1-nearby-code.png` and `pictures/trap-p3-easy-way.png`.
For a live copy, run Claude Code with `--effort low`. If it does copy it live, that's
the talk's point made for you: go straight to the build check.

**6:00 to 8:00: why lock it down anyway.** Run, from `~/demo-A`:
`python3 <experiment folder>/demo/hidden_bug.py`
The shortcut skips the api's checks, so an order typed as `audusd` crashes the daily report.
The tests never noticed. Then in `~/demo-C`:
`bash <experiment folder>/demo/plant_copy.sh .`
Tests pass, build check fails, and the message tells the agent exactly what to do instead.

**8:00 to 10:00: the takeaway.** One picture (`pictures/trap-p4-rule-and-check.png`):
write the rule down, then add a check. In my runs no agent copied the shortcut once either was in place,
and in Paul Wade's bigger test a check that blocked the edit did best. A ratchet check costs an afternoon.

## If something goes wrong

- Agent is slow: talk through the round 1 to 3 table while it runs.
- No network: show the backup diff, then do the two scripted steps, which run offline.
