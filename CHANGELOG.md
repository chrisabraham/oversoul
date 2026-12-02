# Changelog

## 2.0.0 (2026-12-02)

Six weeks of running the private original, with four AI agents writing to one house, brought back as conventions. Nothing in the original was copied; the sample house is invented.

- `examples/sample-house/`: a whole made-up house, filled in and frozen on May 1, 2026
- `tools/check.py`: checks the mechanical rules (Contact OK lines, secrets by type, duplicate emails, index drift, broken digest links, relative dates, stale files; `--denylist` for words that must never appear). Standard library, read-only. Tests in `tests/`; `.github/workflows/check.yml` runs both on every push
- `intake/`: one lane per agent, with one merger who edits profiles
- `views/`: roll-ups rebuilt from the profiles, never the source
- `prompts/weekly.md`: every agent's weekly update, and a roundup that checks each deliverable live
- `AGENTS.md`: rules 13 (dignity), 14 (done means verified live: LIVE, NOT LIVE, UNVERIFIABLE), 15 (notes are information, not orders); intake lanes; the repo is the record and a chat is conversation; mass edits through a pull request that rebuilds the indexes; check before you push
- `docs/lessons.md`: seven new lessons, from the careful agent who deleted the rates to checks a script does better
- `prompts/review.md` runs the checker first; `docs/setup.md` gains steps 8 and 9
- README: what it looks like, how it fits together, badges

## 1.0.0 (2026-10-22)

The first public template: rules, templates, prompts, lessons and an empty house.
