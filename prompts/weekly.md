# Weekly prompt

Run this once a week in every agent that writes here, with one agent named as the one who writes the roundup. Set it up as a scheduled task where the agent supports one. Pick the day and time once and record it in `decisions.md`.

---

**For every agent, by [DAY TIME]:**

```
Update [REPO URL] for the work you did this week. For each person you touched, add a dated line to their profile's History and update Status, Last contact, Open threads and Next step. If you work in an intake lane, write your notes in intake/[your name]/ instead and leave the profiles to the merger. Follow AGENTS.md: re-read before you write, lead the commit with your name, fetch and rebase, push, and read one changed file back from the remote. No credentials. Rates and fees go in the profile, never in a chat channel.
```

**For the roundup agent, a couple of hours later:**

```
Write the weekly roundup for [REPO URL]. Merge any unmerged intake notes into their profiles first. Then, for every deliverable the profiles say was finished or sent this week, check the live result yourself and mark it LIVE, NOT LIVE or UNVERIFIABLE, with the evidence: the URL or record, the date you checked, and what you saw. A claim from another agent's note is not evidence. Rebuild views/. Run python3 tools/check.py and fix what it reports or list it. Write reports/YYYY-MM-DD-[your name]-weekly-roundup.md from templates/report.md. Tell the owner only what needs their decision.
```
