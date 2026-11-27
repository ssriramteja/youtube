"""Step 1: pull HN comments that link to YouTube (Algolia API, no key), window by month."""
import html, json, re, sys, time, datetime as dt, urllib.request, urllib.parse
from pathlib import Path

DATA = Path(__file__).parent.parent / "data"
ID_RE = re.compile(r"(?:youtube\.com/(?:watch\?[^\s\"'<>]*?v=|embed/|shorts/)|youtu\.be/)([A-Za-z0-9_-]{11})")

def get(params):
    url = "https://hn.algolia.com/api/v1/search_by_date?" + urllib.parse.urlencode(params)
    for i in range(5):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return json.load(r)
        except Exception:
            time.sleep(2 * (i + 1))
    return {"hits": [], "nbPages": 0}

def months(start_year, end_year):
    d = dt.datetime(start_year, 1, 1, tzinfo=dt.timezone.utc)
    now = min(dt.datetime.now(dt.timezone.utc), dt.datetime(end_year + 1, 1, 1, tzinfo=dt.timezone.utc))
    while d < now:
        n = dt.datetime(d.year + (d.month == 12), d.month % 12 + 1, 1, tzinfo=dt.timezone.utc)
        yield int(d.timestamp()), int(n.timestamp())
        d = n

def main(start_year, end_year):
    seen = set()
    with (DATA / f"raw_{start_year}_{end_year}.jsonl").open("w") as f:
        for lo, hi in months(start_year, end_year):
            for q in ("youtube.com", "youtu.be"):
                page = 0
                while True:
                    r = get({"query": q, "tags": "comment", "hitsPerPage": 1000, "page": page,
                             "numericFilters": f"created_at_i>={lo},created_at_i<{hi}"})
                    for h in r["hits"]:
                        if h["objectID"] in seen: continue
                        raw = html.unescape(h.get("comment_text") or "")
                        ids = list(dict.fromkeys(ID_RE.findall(raw)))
                        if not ids: continue
                        seen.add(h["objectID"])
                        f.write(json.dumps({"comment_id": h["objectID"], "story_id": h.get("story_id"),
                                            "author": h.get("author"), "ts": h["created_at_i"],
                                            "text": re.sub(r"<[^>]+>", " ", raw)[:600],
                                            "videos": ids}) + "\n")
                    page += 1
                    if page >= r.get("nbPages", 0): break
            print(dt.datetime.fromtimestamp(lo, dt.timezone.utc).strftime("%Y-%m"), len(seen), file=sys.stderr, flush=True)

if __name__ == "__main__":
    a = int(sys.argv[1]); main(a, int(sys.argv[2]) if len(sys.argv) > 2 else a)
