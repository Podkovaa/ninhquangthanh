"""LLM scoring of pre-filtered MeetFrank openings vs the CV profile.

Local-only, step 1 of the jobsearch plan. Keyword matching (match_jobs.py)
pre-filters and ranks; this script re-scores the TOP N with a local LLM via
Ollama (default glm-5.3-flash:cloud — a "cloud" model routed through the
local ollama daemon). The CV evidence block (cv-profile.json evidence/)
carries the domain depth the keyword pass can't read.

Output: llm-scored.md + llm-scored.json

Usage:
  python jobsearch/match_jobs.py                (refresh keyword ranking first)
  python jobsearch/llm_score.py --top 25 [--model glm-5.3-flash:cloud]
"""
import argparse
import json
import os
import re
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OLLAMA = "http://localhost:11434/api/chat"

SYSTEM = (
    "You are a career-fit evaluator. You score how well a job opening fits a "
    "candidate, using only the profile facts given. Be strict about role type: "
    "'product engineer' or 'analytics engineer' is NOT a product manager or "
    "business analyst — score it 'partial' at most. Pure UI/graphic design and "
    "pure marketing roles are not fits. Score 0 (irrelevant) to 100 (strong "
    "fit: right role, right seniority, industry or domain overlap with the "
    "candidate's evidence). Output STRICT JSON only, one array where every "
    "element is {\"id\": \"<JOB id as given>\", \"score\": <0-100>, \"verdict\": "
    "\"strong|partial|skip\", \"reason\": \"<max 30 words, name the single "
    "biggest fit and the biggest gap>\"}."
)


def profile_text(profile):
    lines = [
        f"{profile['name']} — {profile['headline']}. {profile['location']}.",
        "Role targets (strong): " + "; ".join(profile["roleTargets"]["strong"]),
        "Role targets (adjacent): " + "; ".join(profile["roleTargets"]["alsoOk"]),
        "Seniority: " + ", ".join(profile["seniority"]),
        "Certifications: " + "; ".join(profile["certifications"]),
        "Highlights: " + " | ".join(profile["highlights"]),
        "Evidence by domain:",
    ]
    for k, v in profile["evidence"].items():
        lines.append(f"  - {k}: {v}")
    return "\n".join(lines)


def job_text(job):
    comp = ((job.get("company") or {}).get("profile") or {})
    sn = " / ".join(
        (s.get("title") or "") + ": " + (s.get("text") or "")
        for s in (job.get("snippets") or [])) or "(no description available)"
    sal = job.get("salaryRange") or {}
    places = ", ".join(dict.fromkeys(
        p["entity"].get("longName", "") for p in (job.get("remote") or {}).get("allowedPlaces") or []))
    return (f"{job.get('title')} @ {comp.get('name')} ({places}); "
            f"salary: {sal.get('from', '')}-{sal.get('to', '')} {(sal.get('currency') or {}).get('code', '')}/{sal.get('period', '')}\n"
            f"snippets: {sn}")


def ask_ollama(model, user_prompt, timeout=600):
    body = json.dumps({
        "model": model,
        "stream": False,
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": user_prompt},
        ],
        "options": {"temperature": 0.2},
    }).encode()
    req = urllib.request.Request(OLLAMA, data=body, headers={"content-type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read().decode())


def parse_verdicts(text):
    text = re.sub(r"```(?:json)?|```", "", text).strip()
    m = re.search(r"\[[\s\S]*\]", text)
    if not m:
        raise ValueError("no JSON array in model output: " + text[:200])
    return json.loads(m.group(0))


def build_chunks(rank, jobs, batch):
    """rank (from jobs-matched.json) carries title+company; map back to full job records."""
    def key(j):
        return (j.get("title"), ((j.get("company") or {}).get("profile") or {}).get("name"))
    pool = {key(j): j for j in jobs}
    chunks, id2job = [], {}
    uid = 0
    for i in range(0, len(rank), batch):
        block = []
        for r in rank[i:i + batch]:
            j = pool.get((r["title"], r["company"]))
            if j is None:
                continue
            uid += 1
            sid = f"J{uid:02d}"
            id2job[sid] = j
            block.append(f"JOB {sid}\n{job_text(j)}")
        if block:
            chunks.append("\n\n".join(block))
    return chunks, id2job


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--top", type=int, default=25, help="re-score the top N keyword-ranked jobs")
    p.add_argument("--model", default="glm-5.3-flash:cloud")
    p.add_argument("--batch", type=int, default=8, help="jobs per LLM call")
    a = p.parse_args()

    profile = json.load(open(os.path.join(HERE, "cv-profile.json"), encoding="utf-8"))
    jobs = json.load(open(os.path.join(HERE, "jobs.json"), encoding="utf-8"))
    ranked = json.load(open(os.path.join(HERE, "jobs-matched.json"), encoding="utf-8"))

    chunks, id2job = build_chunks(ranked[: a.top], jobs, a.batch)
    if not chunks:
        raise SystemExit("no chunk assembled — run python jobsearch/match_jobs.py first")
    ptext = profile_text(profile)
    out = []
    for ci, chunk in enumerate(chunks, 1):
        prompt = f"CANDIDATE PROFILE:\n{ptext}\n\nJOBS:\n{chunk}\n\nScore every JOB id above. JSON array only."
        resp = ask_ollama(a.model, prompt)
        content = resp.get("message", {}).get("content", "")
        try:
            verdicts = parse_verdicts(content)
        except ValueError as e:
            print(f"chunk {ci}: {e}")
            continue
        kept = 0
        for v in verdicts:
            j = id2job.get(v.get("id"))
            if j is None:
                continue
            kept += 1
            out.append({
                "id": v.get("id"),
                "title": j.get("title"),
                "company": ((j.get("company") or {}).get("profile") or {}).get("name"),
                "url": "https://meetfrank.com/jobs/" + ((j.get("company") or {}).get("urlHandle") or "?") + "/" + (j.get("urlHandle") or ""),
                "score": v.get("score"),
                "verdict": v.get("verdict"),
                "reason": v.get("reason"),
            })
        print(f"chunk {ci}/{len(chunks)}: {kept} verdicts kept (model {a.model})")

    out.sort(key=lambda r: -(r.get("score") or 0))
    json.dump(out, open(os.path.join(HERE, "llm-scored.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    lines = ["# LLM-scored job fit (MeetFrank x CV)",
             "",
             f"Model: {a.model} via local Ollama · re-scored: {len(out)} of {len(ranked)} keyword-matched · "
             f"strong verdicts: {len([r for r in out if r.get('verdict') == 'strong'])}",
             "",
             "| Score | Verdict | Job | Company | Why |",
             "|---|---|---|---|---|"]
    for r in out:
        lines.append(f"| {r.get('score')} | {r.get('verdict')} | [{str(r.get('title'))[:70]}]({r['url']}) | {r.get('company')} | {r.get('reason')} |")
    open(os.path.join(HERE, "llm-scored.md"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    print("written llm-scored.md / llm-scored.json")


if __name__ == "__main__":
    main()
