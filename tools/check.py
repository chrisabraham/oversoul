#!/usr/bin/env python3
"""Check an oversoul house against the mechanical rules in AGENTS.md.

    python3 tools/check.py                    # this repo
    python3 tools/check.py examples/sample-house --today 2026-05-01
    python3 tools/check.py --denylist ~/.config/oversoul/denylist.txt

Standard library only. It reads; it never changes a file. Errors exit 1, so CI fails on them; warnings
are printed and pass. It catches what a script can catch (a missing Contact OK line, a secret, a
duplicate email, an index that drifted, a digest pointing at nobody) so the review prompt in
prompts/review.md can spend its attention on judgment: stale deals, invented-looking facts, tone.

A secret is reported by path, line and type only. The value is never printed, so the check's own
output is safe to paste into a chat or a CI log.
"""

import argparse
import re
import sys
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

CONTACT_OK = re.compile(r"^- \*\*Contact OK \((\d{4}-\d{2}-\d{2})\):\*\* (yes|no|ask owner)\b", re.M)
FIELDS = ("Status", "Last contact", "Next step")
EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")
# Each pattern names a kind of secret. Lesson: "The email thread had a password in it."
SECRETS = [
    ("password", re.compile(r"\b(?:password|passwd|pwd|passcode|pin)\s*[:=]\s*\S", re.I)),
    ("recovery code", re.compile(r"\b(?:backup|recovery)\s+codes?\s*[:=]", re.I)),
    ("API key or token", re.compile(r"\b(?:sk-[A-Za-z0-9_-]{16,}|ghp_[A-Za-z0-9]{20,}|xox[abp]-[A-Za-z0-9-]{10,}|"
                                    r"AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,})")),
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("card number", re.compile(r"\b(?:\d{4}[ -]){3}\d{4}\b")),
]
RELATIVE = re.compile(r"\b(?:yesterday|tomorrow|last (?:week|month|monday|tuesday|wednesday|thursday|friday)|"
                      r"next (?:week|month|monday|tuesday|wednesday|thursday|friday))\b", re.I)
MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()
DATES = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b|\b(" + "|".join(m.title() for m in MONTHS) +
                   r")[a-z]*\.? (\d{1,2}), (\d{4})\b")
CLOSED = re.compile(r"^- \*\*Status:\*\*\s*(?:former|done|closed|declined|lost)", re.I | re.M)
STALE_DAYS = 30
BIG_LINES = 400


def strip_comments(text):
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def dates_in(text):
    found = []
    for m in DATES.finditer(text):
        try:
            if m.group(1):
                found.append(date(int(m.group(1)), int(m.group(2)), int(m.group(3))))
            else:
                found.append(date(int(m.group(6)), MONTHS.index(m.group(4)[:3].lower()) + 1, int(m.group(5))))
        except ValueError:
            pass
    return found


def records(folder):
    return sorted(p for p in folder.glob("*.md") if p.name not in ("README.md", "INDEX.md")) if folder.is_dir() else []


def index_drift(folder, problems):
    """INDEX.md must list exactly the files in its folder (lesson: "The index the merge forgot")."""
    index = folder / "INDEX.md"
    if not folder.is_dir():
        return
    files = {p.name for p in records(folder)}
    if not index.exists():
        if files:
            problems.append(("error", f"{folder.name}/INDEX.md", "missing, and the folder has records"))
        return
    text = re.sub(r"`[^`\n]*`", "", strip_comments(index.read_text(encoding="utf-8")))   # the format line is an example
    listed = set(re.findall(r"\]\(([^)/]+\.md)\)", text))
    for name in sorted(files - listed):
        problems.append(("error", f"{folder.name}/INDEX.md", f"doesn't list {name}"))
    for name in sorted(listed - files):
        problems.append(("error", f"{folder.name}/INDEX.md", f"lists {name}, which doesn't exist"))


def check(root, today, denylist):
    problems = []
    every = [p for p in root.rglob("*.md") if ".git" not in p.parts]
    for path in every:
        rel = path.relative_to(root).as_posix()
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            for kind, pattern in SECRETS:
                if pattern.search(line):
                    problems.append(("error", f"{rel}:{number}", f"looks like a {kind} (value not shown)"))
            for word in denylist:
                if re.search(rf"(?<!\w){re.escape(word)}(?!\w)", line, re.I):
                    problems.append(("error", f"{rel}:{number}", "a denylisted word (not shown)"))

    owners = defaultdict(set)
    people = root / "people"
    for path in records(people):
        rel = f"people/{path.name}"
        text = strip_comments(path.read_text(encoding="utf-8"))
        if not CONTACT_OK.search(text):
            problems.append(("error", rel, "no Contact OK line in the exact form; treat it as 'ask owner'"))
        for field in FIELDS:
            if not re.search(rf"^- \*\*{field}:\*\*", text, re.M):
                problems.append(("warning", rel, f"no {field} line"))
        for address in set(EMAIL.findall(text)):
            owners[address.lower()].add(rel)
        for number, line in enumerate(text.splitlines(), start=1):
            if RELATIVE.search(line):
                problems.append(("warning", f"{rel}:{number}", f'relative date "{RELATIVE.search(line).group(0)}"'))
        seen = dates_in(text)
        if seen and not CLOSED.search(text) and (today - max(seen)).days > STALE_DAYS:
            problems.append(("warning", rel, f"newest date is {max(seen).isoformat()}, over {STALE_DAYS} days old"))
        if len(text.splitlines()) > BIG_LINES:
            problems.append(("warning", rel, f"over {BIG_LINES} lines; consider a digest in projects/"))
    for address, files in sorted(owners.items()):
        if len(files) > 1:
            problems.append(("error", ", ".join(sorted(files)), f"share one email address: possible duplicate"))

    projects = root / "projects"
    for path in records(projects):
        rel = f"projects/{path.name}"
        text = strip_comments(path.read_text(encoding="utf-8"))
        link = re.search(r"\]\(\.\./people/([^)]+\.md)\)", text)
        if not link:
            problems.append(("error", rel, "no link to a people/ profile"))
        elif not (people / link.group(1)).exists():
            problems.append(("error", rel, f"links to people/{link.group(1)}, which doesn't exist"))
        for number, line in enumerate(text.splitlines(), start=1):
            if RELATIVE.search(line):
                problems.append(("warning", f"{rel}:{number}", f'relative date "{RELATIVE.search(line).group(0)}"'))

    index_drift(people, problems)
    index_drift(projects, problems)
    return problems


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check an oversoul house against AGENTS.md.")
    parser.add_argument("root", nargs="?", default=".", help="the house to check (default: here)")
    parser.add_argument("--today", help="YYYY-MM-DD to judge staleness against (default: today)")
    parser.add_argument("--denylist", help="a file of words that must never appear, one per line")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    today = datetime.strptime(args.today, "%Y-%m-%d").date() if args.today else date.today()
    words = []
    if args.denylist:
        words = [w.strip() for w in Path(args.denylist).expanduser().read_text(encoding="utf-8").splitlines()
                 if w.strip() and not w.startswith("#")]
    problems = check(root, today, words)
    people = len(records(root / "people"))
    digests = len(records(root / "projects"))
    print(f"Checked {root.name}: {people} profiles, {digests} digests" + (f", {len(words)} denylisted words" if words else ""))
    for level in ("error", "warning"):
        for _, where, what in (p for p in problems if p[0] == level):
            print(f"  {level.upper():7} {where}: {what}")
    errors = sum(1 for p in problems if p[0] == "error")
    warnings = len(problems) - errors
    print("All clear." if not problems else f"{errors} error(s), {warnings} warning(s).")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
