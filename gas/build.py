"""Refresh C:/Workspace/personal/gas/index.html from the approved PROD build.

Source of truth (2026-12-30, user-approved for golive): the dual-theme warm
edition WITH the pm-delivery view and the ADLC illustration —
proposal-full-ui-2026-12-30.html at repo root. The proposal build is
self-contained (all images inlined as data URIs); this script verifies the
copy is complete & deploy-ready before clasp push.
"""
import os, re, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, os.pardir, "proposal-full-ui-2026-12-30.html"))
DST = os.path.join(HERE, "index.html")

if not os.path.exists(SRC):
    raise SystemExit("missing approved PROD build: proposal-full-ui-2026-12-30.html at repo root")

src = open(SRC, encoding="utf-8").read()
assert 'data-initial-route="profile"' in src, "router bootstrapping missing"
assert "{{" not in src, "unresolved placeholders"
assert src.count("<img") >= 30, "images not inlined?"
assert 'id="pm-delivery"' in src, "pm-delivery view missing"

src = re.sub(r"data-initial-route=\"\w+\"", 'data-initial-route="profile"', src)
open(DST, "w", encoding="utf-8", newline="\n").write(src)
print("gas/index.html refreshed:", round(os.path.getsize(DST) / 1024), "KB")
