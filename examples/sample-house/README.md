# A sample house

A made-up consultancy, two weeks into using oversoul, frozen on **May 1, 2026**. Nobody here is real. The template's own folders are empty; this one is full, so you can see what a working house looks like before you build yours.

The owner is Jo Rivera, a one-person local-SEO consultant. Two agents write here: **Claude** (chat, reads email) and **Codex** (terminal, reads the project-management tool).

Read it in this order, the way a cold agent would:

1. [decisions.md](decisions.md): Jo's standing rulings
2. [reports/](reports/): what the agents did, newest last
3. [people/INDEX.md](people/INDEX.md) and [projects/INDEX.md](projects/INDEX.md)
4. [intake/](intake/): notes each agent dropped in its own lane, and what happened to them
5. [views/at-risk.md](views/at-risk.md): a roll-up rebuilt from the profiles

Check it yourself:

```sh
python3 tools/check.py examples/sample-house --today 2026-05-01
```
