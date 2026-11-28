"""Add recent AI videos from the channels already in ai.json, via public channel RSS feeds (no key)."""
import datetime, json, re, sys, urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
ROOT = Path(__file__).parent.parent
import importlib.util
src = (Path(__file__).parent / "enrich_ai.py").read_text().rsplit("main()", 1)[0]
ns = {"__file__": str(Path(__file__).parent / "enrich_ai.py")}; exec(src, ns)
AIRE, BAD, LEARN, BADCH = ns["AIRE"], ns["BAD"], ns["LEARN"], ns["BADCH"]
H = {"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US"}
NS = {"a": "http://www.w3.org/2005/Atom", "m": "http://search.yahoo.com/mrss/", "y": "http://www.youtube.com/xml/schemas/2015"}
def fetch(u): return urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=20).read().decode("utf8", "ignore")

def channel_id(item):
    try: return re.search(r'"channelId":"(UC[\w-]{22})"', fetch(f"https://www.youtube.com/watch?v={item['id']}")).group(1)
    except Exception: return None

def feed(cid):
    out = []
    try:
        for e in ET.fromstring(fetch(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}")).findall("a:entry", NS):
            g = e.find("m:group", NS); c = g.find("m:community", NS)
            out.append({"id": e.find("y:videoId", NS).text, "title": e.find("a:title", NS).text, "channel": e.find("a:author/a:name", NS).text,
                        "date": e.find("a:published", NS).text[:10], "views": int(c.find("m:statistics", NS).get("views")),
                        "likes": int(c.find("m:starRating", NS).get("count")), "mentions": 0, "hn": "", "quote": ""})
    except Exception: pass
    return out

def main():
    p = ROOT / "site" / "ai.json"; cur = json.load(open(p))
    byc = {}
    for v in cur: byc.setdefault(v["channel"], v)
    cf = Path(__file__).parent / "channels.json"
    known = json.loads(cf.read_text()) if cf.exists() else {}
    todo = [v for ch, v in byc.items() if ch not in known]
    # also keep channels that were added to the list over time
    with ThreadPoolExecutor(8) as ex:
        for v, c in zip(todo, ex.map(channel_id, todo)):
            if c: known[v["channel"]] = c
    cf.write_text(json.dumps(known, indent=0))
    cids = sorted(set(known.values()))
    cutoff = (datetime.date.today() - datetime.timedelta(days=365)).isoformat(); print(len(cids), "channels", file=sys.stderr)
    with ThreadPoolExecutor(8) as ex: feeds = list(ex.map(feed, cids))
    have = {v["id"] for v in cur}; add = []
    for v in (x for f in feeds for x in f):
        if v["id"] in have or v["channel"] in BADCH or v["date"] < cutoff or v["views"] < 10000: continue
        if AIRE.search(v["title"]) and not BAD.search(v["title"]): add.append({**v, "len": 0})
    print(len(add), "new recent videos", file=sys.stderr)
    cur += add; cur.sort(key=lambda x: x["date"], reverse=True)
    p.write_text(json.dumps(cur))
main()
