"""Refresh C:/Workspace/personal/gas/index.html from the approved Warm Editorial build.

Source of truth: portfolio/warm-editorial/Index.html (built by
`python build.py` in portfolio/warm-editorial — images/files inlined from
%TEMP%/v2assets; run `python picture/make-icons.py` once first on a fresh
%TEMP%). This script verifies the copy is complete & deploy-ready.
"""
import os, re, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, os.pardir, "portfolio", "warm-editorial", "Index.html"))
DST = os.path.join(HERE, "index.html")

if not os.path.exists(SRC):
    raise SystemExit("missing warm build: run portfolio/warm-editorial/build.py first")

src = open(SRC, encoding="utf-8").read()
assert 'data-initial-route="profile"' in src, "router bootstrapping missing"
assert "{{" not in src, "unresolved placeholders"
assert src.count("<img") >= 30, "images not inlined?"

src = re.sub(r"data-initial-route=\"\w+\"", 'data-initial-route="profile"', src)
open(DST, "w", encoding="utf-8", newline="\n").write(src)
print("gas/index.html refreshed:", round(os.path.getsize(DST) / 1024), "KB")
