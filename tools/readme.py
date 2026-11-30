#!/usr/bin/env python3
"""Regenerate the "## Topics" table in README.md from problems/."""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine import core

ts = core.list_topics()
total = sum(len(t["problems"]) for t in ts)
rows = ["| Topic | Problems |", "|---|---|"]
for t in ts:
    rows.append(f"| **{t['name']}** | " + ", ".join(p["title"] for p in t["problems"]) + " |")
body = f"{total} problems across {len(ts)} topics.\n\n" + "\n".join(rows) + "\n"
path = os.path.join(ROOT, "README.md")
s = open(path).read()
s, n = re.subn(r"## Topics\n.*?\n## Reading list", lambda m: "## Topics\n" + body + "\n## Reading list", s, flags=re.S)
if not n:
    sys.exit("README.md has no '## Topics' ... '## Reading list' section")
open(path, "w").write(s)
print(f"README updated: {total} problems, {len(ts)} topics")
