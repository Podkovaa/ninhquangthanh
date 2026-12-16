"""Part-time pipeline: Jobicy (official MCP server) x CV profile.

Local-only. Talk to https://jobicy.com/mcp (Streamable HTTP, no auth,
stateless POSTs), search jobType=part-time with cursor pagination,
normalize to the shared job shape used by match_jobs.match() and reuse the
LLM stage helper from llm_score to give part-time jobs the same
keyword-prefilter + LLM-verdict treatment as MeetFrank full-time jobs.

Output: parttime-scored.md + parttime-scored.json + jobs-jobicy.json (raw dump)

Usage:
  python jobsearch/parttime.py --top 20 [--model glm-5.3-flash:cloud]
"""
import argparse
import json
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # isolated mode (-I) drops the script dir from sys.path
import match_jobs  # keyword scoring against cv-profile.json
import llm_score    # ask_ollama / parse_verdicts / SYSTEM

MCP_URL = "https://jobicy.com/mcp"


def mcp_call(name, arguments, timeout=90, id_counter=[100]):
    """One stateless tools/call against the Jobicy MCP server."""
    payload = {"jsonrpc": "2.0", "id": id_counter[0], "method": "tools/call",
               "params": {"name": name, "arguments": arguments}}
    id_counter[0] += 1
    req = urllib.request.Request(MCP_URL, data=json.dumps(payload).encode(),
                                 headers={"content-type": "application/json",
                                          "accept": "application/json, text/event-stream"})
    raw = urllib.request.urlopen(req, timeout=timeout).read().decode()
    m = re.search(r'data: (\{[\s\S]*\})', raw)
    if not m:
        raise RuntimeError("MCP: no data block in response: " + raw[:200])
    resp = json.loads(m.group(1))
    if resp.get("error"):
        raise RuntimeError("MCP error: " + json.dumps(resp["error"])[:300])
    return json.loads(resp["result"]["content"][0]["text"])


def strip_html(text):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text or "")).strip()


def fetch_parttime(max_pages=10, verbose=True):
    jobs, cursor, page, seen = [], None, 0, set()
    while page < max_pages:
        data = mcp_call("search_jobs", {"jobType": "part-time", "limit": 50,
                                        **({"cursor": cursor} if cursor else {})})
        page += 1
        new = 0
        for j in data.get("jobs", []):
            if j["id"] in seen:
                continue
            seen.add(j["id"])
            jobs.append(j)
            new += 1
        if verbose:
            print(f"page {page}: +{new} (total {len(jobs)} / jobCount {data.get('jobCount')})")
        if not data.get("hasMore"):
            break
        cursor = data.get("nextCursor")
        if not cursor:
            break
    return jobs


def normalize(j):
    """Map a Jobicy MCP job to the shared shape match_jobs/llm_score expect."""
    desc = (strip_html(j.get("jobDescription")) or "")[:2200]
    excerpt = strip_html(j.get("jobExcerpt") or "")
    text = (excerpt + " / " + desc).strip(" /")
    sal_min, sal_max = j.get("salaryMin"), j.get("salaryMax")
    salary = ({"from": sal_min, "to": sal_max,
               "period": "ANN", "currency": {"code": j.get("salaryCurrency")}}
              if sal_min or sal_max else None)
    return {
        "id": f"jobicy-{j['id']}",
        "source": "jobicy",
        "title": j.get("jobTitle"),
        "url": j.get("url"),
        "company": {"urlHandle": (j.get("companySlug") or "").lower().replace(" ", "-"),
                    "profile": {"name": j.get("companyName")}},
        "snippets": [{"title": "Description", "text": text}] if text else [],
        "salaryRange": salary,
        "remote": {"type": j.get("jobGeo") or "", "allowedPlaces":
                   [{"entity": {"longName": j.get("jobGeo")}}] if j.get("jobGeo") else []},
        "jobLevel": j.get("jobLevel"),
        "industry": j.get("jobIndustry"),
        "publishedAt": j.get("pubDate"),
    }


def run(top_n, model, batch):
    raw = fetch_parttime()
    jobs = [normalize(j) for j in raw]
    json.dump(jobs, open(os.path.join(HERE, "jobs-jobicy.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    profile = json.load(open(os.path.join(HERE, "cv-profile.json"), encoding="utf-8"))

    scored = sorted(((match_jobs.match(j, profile)[0], j) for j in jobs), key=lambda t: -t[0])
    live = [(s, j) for s, j in scored if s > 0]
    print(f"keyword prefilter: {len(live)}/{len(jobs)} relevant")

    top = [(s, j) for s, j in live[:top_n]]
    id2job, chunks, uid = {}, [], 0
    for i in range(0, len(top), batch):
        block = []
        for s, j in top[i:i + batch]:
            uid += 1
            sid = f"J{uid:02d}"
            id2job[sid] = j
            block.append(f"JOB {sid} (keyword score {s})\n{llm_score.job_text(j)}")
        chunks.append("\n\n".join(block))

    ptext = llm_score.profile_text(profile)
    verdicts = {}
    for ci, chunk in enumerate(chunks, 1):
        prompt = (f"CANDIDATE PROFILE:\n{ptext}\n\nJOBS (these are PART-TIME roles):\n{chunk}\n\n"
                  "Score every JOB id above. JSON array only.")
        resp = llm_score.ask_ollama(model, prompt)
        for v in llm_score.parse_verdicts(resp.get("message", {}).get("content", "")):
            j = id2job.get(v.get("id"))
            if j:
                verdicts[j["id"]] = v
        print(f"llm chunk {ci}/{len(chunks)}")

    kw = {j["id"]: s for s, j in scored}
    rows = []
    for j in jobs:
        v = verdicts.get(j["id"])
        rows.append({
            "keywordScore": kw.get(j["id"], 0),
            "llmScore": (v or {}).get("score"),
            "verdict": (v or {}).get("verdict"),
            "reason": (v or {}).get("reason"),
            "title": j["title"], "company": j["company"]["profile"]["name"],
            "url": j["url"], "geo": j["remote"]["type"],
            "level": j.get("jobLevel"), "source": "jobicy",
        })
    # LLM-verdict rows first (by llmScore desc), unresolved rows after (by keywordScore desc)
    rows.sort(key=lambda r: (0 if r["llmScore"] is not None else 1,
                             -(r["llmScore"] if r["llmScore"] is not None else 0),
                             -r["keywordScore"]))
    json.dump(rows, open(os.path.join(HERE, "parttime-scored.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    lines = ["# Part-time remote jobs (Jobicy MCP x CV)",
             "",
             f"Fetch via official MCP (jobType=part-time) · {len(jobs)} jobs · "
             f"LLM ({model}) re-scored top {len(top)} · strong: "
             f"{len([r for r in rows if r.get('verdict') == 'strong'])}",
             "",
             "| LLM | Verdict | Kw | Job | Company | Geo | Why |",
             "|---|---|---|---|---|---|---|"]
    for r in rows:
        line = (f"| {r['llmScore'] if r['llmScore'] is not None else '—'} "
                f"| {r['verdict'] or '—'} | {r['keywordScore'] or '—'} "
                f"| [{str(r['title'])[:68]}]({r['url']}) | {r['company']} | {r['geo'] or ''} "
                f"| {r['reason'] or ''} |")
        lines.append(line)
    open(os.path.join(HERE, "parttime-scored.md"), "w", encoding="utf-8",
         newline="\n").write("\n".join(lines) + "\n")
    print("written parttime-scored.md / parttime-scored.json")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--top", type=int, default=20)
    p.add_argument("--model", default="glm-5.3-flash:cloud")
    p.add_argument("--batch", type=int, default=8)
    a = p.parse_args()
    run(a.top, a.model, a.batch)
