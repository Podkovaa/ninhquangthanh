"""One-shot smoke test for the public GAS portfolio.

Usage:  python infrastructure/verify-gas.py

Checks (each against the fixed /exec URL in gas/.clasp-deploy-id.txt):
  1. Anonymous access — HTTP 200, no Google sign-in redirect, full-size page.
  2. Server-side route resolution — every whitelisted route serves the right
     data-initial-route marker, bogus params fall back to profile.
  3. Header logo sigil present.
  4. Tab favicon: only reported when FAVICON_URL is set in gas/Code.gs.
Prints a PASS/FAIL table; exit code 0 = all pass. Anonymous throttling is
handled with a backoff retry.
"""
import json
import os
import re
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
GAS = os.path.join(HERE, os.pardir, "gas")

DEPLOYMENT_ID = open(os.path.join(GAS, ".clasp-deploy-id.txt"), encoding="utf-8").read().strip()
EXEC = f"https://script.google.com/macros/s/{DEPLOYMENT_ID}/exec"

ROUTES = {
    "": "profile",
    "?page=experience": "experience",
    "?page=projects": "projects",
    "?page=pm-delivery": "pm-delivery",
    "?case=ibm-bpm": "ibm-bpm",
    "?case=fund-product": "fund-product",
    "?case=larklink": "larklink",
    "?case=minipos": "minipos",
    "?case=nftify": "nftify",
    "?case=future-engine": "future-engine",
    "?page=bogus": "profile",
}
ROUTE_RE = re.compile(r"data-initial-route.*?x22([\w-]+)")
SIGNIN_TOKENS = ("ServiceLogin", "accounts.google.com")

results = []


def fetch(url, tries=3, pause=25):
    """GET with redirect following; retry (backoff) on throttled/blocked bodies."""
    for attempt in range(1, tries + 1):
        with urllib.request.urlopen(url, timeout=90) as r:
            body = r.read().decode("utf-8", "replace")
        too_small = len(body) < 200_000
        is_login = any(t in body for t in SIGNIN_TOKENS)
        if not (too_small or is_login) or attempt == tries:
            return body
        print(f"    (attempt {attempt}: small/login page — anonymous throttle, retry in {pause}s)")
        time.sleep(pause)
    return body


def add(name, ok, detail):
    results.append((name, ok, detail))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}: {detail}")


def main():
    code_gs = open(os.path.join(GAS, "Code.gs"), encoding="utf-8").read()
    favicon = re.search(r'var FAVICON_URL = "([^"]*)"', code_gs).group(1)

    print(f"Deployment: {DEPLOYMENT_ID}")
    print(f"URL: {EXEC}\n")

    body = fetch(EXEC)
    add("anonymous access", not any(t in body for t in SIGNIN_TOKENS),
        f"{round(len(body)/1024)} KB served")

    print()
    for qs, expected in ROUTES.items():
        page = body if not qs else fetch(EXEC + qs)
        m = ROUTE_RE.search(page)
        got = m.group(1) if m else "(none)"
        add(f"route {qs or '/exec'}", got == expected, f"initial={got}")

    print()
    add("header logo sigil", "x22sigil" in body, "NQT mark present in served page" if "x22sigil" in body else "missing")
    if favicon:
        fid = re.search(r"id=([\w-]+)", favicon).group(1)
        add("tab favicon", fid in body, "wrapper links favicon id " + fid)
    else:
        print("  [SKIP] tab favicon: FAVICON_URL rỗng trong gas/Code.gs (chưa host icon)")

    failed = [n for n, ok, _ in results if not ok]
    print(f"\n{len(results) - len(failed)}/{len(results)} checks passed" + ("" if not failed else f"; FAILED: {', '.join(failed)}"))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
