"""Step 2: aggregate by video, filter, fetch title/author via oEmbed, write site/data.json."""
import json, sys, re, time, urllib.request, urllib.parse, collections
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent.parent
MIN_MENTIONS = int(sys.argv[1]) if len(sys.argv) > 1 else 2
SPAM = re.compile(r"(?i)\b(buy now|casino|viagra|crypto giveaway|click here)\b")
CACHE = ROOT / "data" / "oembed_cache.json"
cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}

def oembed(vid):
    if vid in cache: return cache[vid]
    u = "https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(f"https://www.youtube.com/watch?v={vid}")
    try:
        with urllib.request.urlopen(u, timeout=15) as r:
            d = json.load(r); cache[vid] = {"title": d["title"], "channel": d["author_name"]}
    except Exception:
        cache[vid] = None  # deleted/private/embedding disabled
    return cache[vid]

def main():
    vids = collections.defaultdict(list)
    for line in (l for f in sorted((ROOT / "data").glob("raw_*.jsonl")) for l in f.open()):
        c = json.loads(line)
        if SPAM.search(c["text"]) or len(c["videos"]) > 5: continue  # link dumps
        for v in c["videos"]: vids[v].append(c)
    keep = {v: cs for v, cs in vids.items() if len({c["author"] for c in cs}) >= MIN_MENTIONS}
    print(len(vids), "videos;", len(keep), "kept", file=sys.stderr)
    with ThreadPoolExecutor(16) as ex: list(ex.map(oembed, keep))
    CACHE.write_text(json.dumps(cache))
    out = []
    for v, cs in keep.items():
        m = cache.get(v)
        if not m: continue
        cs.sort(key=lambda c: c["ts"])
        out.append({"id": v, "title": m["title"], "channel": m["channel"], "mentions": len(cs),
                    "first": cs[0]["ts"], "last": cs[-1]["ts"],
                    "quote": cs[0]["text"][:200], "hn": f"https://news.ycombinator.com/item?id={cs[0]['comment_id']}"})
    out.sort(key=lambda x: -x["mentions"])
    (ROOT / "site" / "data.json").write_text(json.dumps(out))
    print(len(out), "videos written", file=sys.stderr)

main()
