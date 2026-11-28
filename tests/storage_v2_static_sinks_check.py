#!/usr/bin/env python3
"""Forge: corrected static check for HTML-parsing sinks in the served app JS (replaces check T8-static of
tests/storage_v2_runtime_check.py, whose regex also matched words inside comments).

Usage: python3 -I tests/storage_v2_static_sinks_check.py
Reads files under public/js only. No server, no browser, no network. Prints every raw match with its line and says whether
the match is inside a comment (// line comment or /* block */) or in code. PASS only if there is no match in code.
Forge cannot verify its own test code: the comment detection is approximate (it does not parse strings), so every raw
match is printed for a human to read.
"""
import os, re, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.join(REPO, "public", "js")
SINK = re.compile(r"\b(?:innerHTML|outerHTML|insertAdjacentHTML|document\.write|new Function)\b|\beval\(")

code_hits, comment_hits, files = [], [], 0
for dp, _, fns in sorted(os.walk(ROOT)):
    for fn in sorted(fns):
        if not fn.endswith(".js"):
            continue
        files += 1
        path = os.path.join(dp, fn)
        rel = os.path.relpath(path, REPO)
        in_block = False
        for no, line in enumerate(open(path, encoding="utf-8").read().split("\n"), 1):
            start_in_block = in_block
            # position where a comment starts on this line (approximate: ignores strings)
            cstart = None
            if in_block:
                cstart = 0
                if "*/" in line:
                    in_block = False
            else:
                i1, i2 = line.find("//"), line.find("/*")
                cands = [i for i in (i1, i2) if i >= 0]
                if cands:
                    cstart = min(cands)
                    if cstart == i2 and "*/" not in line[i2 + 2:]:
                        in_block = True
            for m in SINK.finditer(line):
                in_comment = cstart is not None and m.start() >= cstart
                (comment_hits if in_comment else code_hits).append((rel, no, m.group(0), line.strip()[:160]))

print(f"files scanned: {files}")
print(f"matches inside comments: {len(comment_hits)}")
for h in comment_hits:
    print(f"  COMMENT {h[0]}:{h[1]} [{h[2]}]  {h[3]}")
print(f"matches in code: {len(code_hits)}")
for h in code_hits:
    print(f"  CODE    {h[0]}:{h[1]} [{h[2]}]  {h[3]}")
print("RESULT:", "PASS" if not code_hits else "FAIL")
sys.exit(0 if not code_hits else 1)
