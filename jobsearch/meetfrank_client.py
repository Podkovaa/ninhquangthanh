"""MeetFrank remote-jobs client — local-only research tooling (dev branch).

Reverse-engineered from the SPA (2026-12-16):
  POST https://api.meetfrank.com/public   (GraphQL, no auth, no cookies)
  operation getSearchOpenings, cursor pagination via paginationOptions.minCursor.

Introspection is disabled (400), so the query below is the SPA's own query,
hand-trimmed to the fields we consume. The list query carries no full
description — paid jobs expose `snippets { title text }`, which is what we
match against.

Note: this is the platform's public feed endpoint today; availability or
auth can change without notice (see README).
"""
import json
import urllib.request
import time

API_URL = "https://api.meetfrank.com/public"

QUERY = """query getSearchOpenings($categoryType: OpeningSearchCategoryTypeEnum!, $paginationOptions: OpeningSearchEntityPaginationOptionsInput, $searchParams: OpeningSearchEntitySearchParamsInput) {
  searchOpenings(categoryType: $categoryType, searchParams: $searchParams, paginationOptions: $paginationOptions) {
    pagination { minCursor maxCursor totalCount limit hasMoreResults sortOrder }
    result {
      ... on OpeningType { id urlHandle title publishedAt salaryRange { from to period currency { code symbol } } remote { type allowedPlaces { entity { ... on CountryType { longName shortName } } } } company { urlHandle profile { name missionStatement } reviewsOverview { totalCount ratings { total } } } }
      ... on PaidOpeningWithSnippetsType { id urlHandle title publishedAt snippets { title text } salaryRange { from to period currency { code symbol } } remote { type allowedPlaces { entity { ... on CountryType { longName shortName } } } } company { urlHandle profile { name missionStatement } reviewsOverview { totalCount ratings { total } } } }
      ... on NonPaidOpeningType { id urlHandle title publishedAt remote { type allowedPlaces { entity { ... on CountryType { longName shortName } } } } company { urlHandle profile { name missionStatement } reviewsOverview { totalCount ratings { total } } } }
    }
  }
}"""


def search_openings(limit=50, cursor=None, category="OPENINGS_LATEST", remote="FULLY", timeout=60):
    """One page: searchOpenings. Returns (result_items, pagination_dict)."""
    payload = {
        "operationName": "getSearchOpenings",
        "variables": {
            "categoryType": category,
            "paginationOptions": {"limit": limit, **({"minCursor": str(cursor)} if cursor is not None else {})},
            "searchParams": {
                "searchTagsWithAndCondition": [{"tag": "STATE", "value": "ACTIVE"}],
                "searchTagsWithOrCondition": [{"tag": "REMOTE_TYPE", "value": remote}],
            },
        },
        "query": QUERY,
    }
    req = urllib.request.Request(
        API_URL, data=json.dumps(payload).encode(),
        headers={"content-type": "application/json", "accept": "*/*"})
    data = json.loads(urllib.request.urlopen(req, timeout=timeout).read().decode())
    if "errors" in data:
        raise RuntimeError("graphql errors: " + json.dumps(data["errors"])[:500])
    so = data["data"]["searchOpenings"]
    return so["result"], so["pagination"]


def fetch_all(max_pages=10, page_size=50, remote="FULLY", sleep=1.0, verbose=True):
    """Cursor-walk until hasMoreResults is False or no NEW items appear."""
    items, seen, cursor, pages = [], set(), None, 0
    while pages < max_pages:
        page, pg = search_openings(limit=page_size, cursor=cursor, remote=remote)
        pages += 1
        new = [it for it in page if it["id"] not in seen]
        for it in new:
            seen.add(it["id"])
        items.extend(new)
        if verbose:
            print(f"page {pages}: +{len(new)} (total {len(items)} / server total {pg.get('totalCount')})")
        if not pg.get("hasMoreResults") or not new:
            break
        cursor = pg.get("maxCursor", cursor)
        time.sleep(sleep)
    return items


if __name__ == "__main__":
    import argparse, os
    p = argparse.ArgumentParser(description="Fetch MeetFrank remote openings")
    p.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "jobs.json"))
    p.add_argument("--remote", default="FULLY", help="FULLY | HYBRID | ONSITE")
    p.add_argument("--pages", type=int, default=10)
    args = p.parse_args()
    jobs = fetch_all(remote=args.remote, max_pages=args.pages)
    json.dump(jobs, open(args.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("saved", len(jobs), "openings ->", args.out)
