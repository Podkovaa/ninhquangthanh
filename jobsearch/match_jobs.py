"""Score MeetFrank openings against the CV profile from this portfolio.

Local-only. Reads jobs.json (meetfrank_client.py) + cv-profile.json and
writes jobs-matched.md + jobs-matched.json.

Scoring (transparent, keyword-based — no LLM dependency yet):
  role target hit        +34 (strong) / +18 (alsoOk)
  skill hit (strong)     +9  capped 5 hits
  skill hit (nice)       +5  capped 6 hits
  industry hit           +6  capped 4 hits
  seniority word in title +4 (once)
  excluded keyword        disqualify (-999)
Salary transparency bonus +6, company reviews bonus +6.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

def job_text(job):
    parts = [job.get("title") or ""]
    comp = (job.get("company") or {}).get("profile") or {}
    parts.append(comp.get("name") or "")
    parts.append(comp.get("missionStatement") or "")
    for snip in job.get("snippets") or []:
        parts.append(snip.get("title") or "")
        parts.append(snip.get("text") or "")
    return " ".join(parts).lower()

def hits(text, words):
    """Whole-token matching: short tokens (ai, bpm, pos, nft) must not hit
    mid-word or noise like 'Video Presenters' via substring."""
    found = []
    for w in words:
        if re.search(r"\b" + re.escape(w) + r"\b", text):
            found.append(w)
    return found

def match(job, profile):
    text = job_text(job)
    reasons, score = [], 0.0
    excluded = hits(text, [e.lower() for e in profile.get("excluded", [])])
    if excluded:
        return 0.0, ["DISQUALIFIED: " + ", ".join(excluded)]
    roleStrong = hits(text, [r.lower() for r in profile["roleTargets"]["strong"]])
    roleAlso = hits(text, [r.lower() for r in profile["roleTargets"]["alsoOk"]])
    if roleStrong:
        score += 34
        reasons.append("role: " + roleStrong[0] + (" (+" + str(34) + ")"))
    elif roleAlso:
        score += 18
        reasons.append("role-adjacent: " + roleAlso[0])
    sk = hits(text, [s.lower() for s in profile["skills"]["strong"]])[:5]
    if sk:
        score += 9 * len(sk)
        reasons.append("skills: " + ", ".join(sk))
    nk = hits(text, [s.lower() for s in profile["skills"]["nice"]])[:6]
    if nk:
        score += 5 * len(nk)
        reasons.append("nice-to-have: " + ", ".join(nk))
    ind = hits(text, [i.lower() for i in profile["industries"]])[:4]
    if ind:
        score += 6 * len(ind)
        reasons.append("industry: " + ", ".join(ind))
    title = (job.get("title") or "").lower()
    sen = [w for w in profile["seniority"] if w in title]
    if sen:
        score += 4
        reasons.append("seniority: " + sen[0])
    if (job.get("salaryRange") or {}).get("from") is not None:
        score += 6
        reasons.append("salary shown")
    ro = ((job.get("company") or {}).get("reviewsOverview") or {})
    if ro.get("totalCount"):
        score += 6
        reasons.append("company reviews ({} total, avg {})".format(ro.get("totalCount"), ro.get("ratings", {}).get("total")))
    return round(min(score, 160) / 1.6, 1), reasons

def fmt_salary(job):
    sr = job.get("salaryRange") or {}
    if sr.get("from") is None:
        return ""
    cur = ((sr.get("currency") or {}).get("code")) or ""
    per = {"MONTH": "mo", "HOUR": "hr", "YEAR": "yr", "WEEK": "wk"}.get(sr.get("period"), "")
    if per:
        return f"{sr['from']:,}-{sr['to']:,} {cur}/{per}"
    return f"{sr['from']:,}-{sr['to']:,} {cur}"

def places(job):
    out = []
    for p in (job.get("remote") or {}).get("allowedPlaces") or []:
        e = p.get("entity") or {}
        out.append(e.get("shortName") or e.get("longName") or "?")
    return ", ".join(dict.fromkeys(o for o in out if o))[:60]

def main():
    profile = json.load(open(os.path.join(HERE, "cv-profile.json"), encoding="utf-8"))
    jobs = json.load(open(os.path.join(HERE, "jobs.json"), encoding="utf-8"))
    scored = []
    for j in jobs:
        s, why = match(j, profile)
        scored.append((s, j, why))
    scored.sort(key=lambda t: -t[0])
    comp = lambda j: ((j.get("company") or {}).get("profile") or {}).get("name", "?")
    url = lambda j: "https://meetfrank.com/jobs/" + ((j.get("company") or {}).get("urlHandle") or "?") + "/" + (j.get("urlHandle") or "")
    lines = [f"# MeetFrank x CV — {len([s for s, _, _ in scored if s > 0])} relevant of {len(jobs)} remote jobs",
             "", f"Generated from portfolio CV profile ({profile['headline']}). Scale 0-100.",
             "",
             "| Score | Job | Company | Salary | Places | Why |",
             "|---|---|---|---|---|---|"]
    for s, j, why in scored:
        if s <= 0:
            continue
        lines.append(f"| {s} | [{(j.get('title') or '')[:70]}]({url(j)}) | {comp(j)[:26]} | {fmt_salary(j)} | {places(j)} | {' · '.join(why[:3])} |")
    out_md = os.path.join(HERE, "jobs-matched.md")
    open(out_md, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    json.dump([{"score": s, "title": j.get("title"), "company": comp(j), "url": url(j),
                "salaryRange": j.get("salaryRange"), "reasons": why, "publishedAt": j.get("publishedAt")}
               for s, j, why in scored if s > 0],
              open(os.path.join(HERE, "jobs-matched.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("matched:", len([1 for s, _, _ in scored if s > 0]), "/", len(jobs))
    print("written:", out_md)
    for s, j, why in scored[:8]:
        print(f"  {s:5.1f}  {comp(j)[:22]:22s} | {(j.get('title') or '')[:56]}")

if __name__ == "__main__":
    main()
