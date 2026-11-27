"""Build site/ai.json: AI-learning videos with real views/likes/upload date scraped from public watch pages."""
import json, re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).parent.parent
AIRE = re.compile(r"\b(ai|a\.i\.|llms?|gpt-?\d*|chatgpt|claude|gemini|openai|anthropic|deepmind|neural|deep learning|machine learning|transformers?|diffusion|rag|agents?|agentic|fine-?tun\w*|prompt\w*|karpathy|backprop\w*|reinforcement|embeddings?|pytorch|tensorflow|hugging ?face|mcp|copilot|cursor|mlops|nlp|computer vision|data science|generative|attention|tokeni[sz]\w*|lora|mixture of experts|alphago|alphafold)\b", re.I)
BADCH = {"Gamers Nexus", "JetBrains"}
BAD = re.compile(r"(?i)(slaughterbots|marble|drone|reaction|trailer|full movie|\bnews\b|rap |song|music video|gameplay|podcast clip)")
LEARN = re.compile(r"(?i)(tutorial|course|lecture|explained|from scratch|introduction|intro to|build|learn|how .* works|deep dive|guide|workshop|crash course|roadmap|fundamentals|handbook|lesson|walkthrough|spelled)")
CACHE = ROOT / "data" / "yt_stats.json"
cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}

def stats(vid):
    if vid in cache: return
    for _ in range(3):
        try:
            req = urllib.request.Request(f"https://www.youtube.com/watch?v={vid}", headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US"})
            h = urllib.request.urlopen(req, timeout=20).read().decode("utf8", "ignore")
            g = lambda p: (re.search(p, h) or [None, None])[1]
            cache[vid] = {"views": int(g(r'"viewCount":"(\d+)"') or 0), "likes": int(g(r'"likeCount":"(\d+)"') or 0),
                          "date": (g(r'"uploadDate":"(\d{4}-\d\d-\d\d)') or ""), "len": int(g(r'"lengthSeconds":"(\d+)"') or 0)}
            return
        except Exception: time.sleep(2)
    cache[vid] = None

def main():
    d = json.load(open(ROOT / "site" / "data.json"))
    c = [v for v in d if AIRE.search(v["title"]) and not BAD.search(v["title"])]
    print(len(c), "candidates", file=sys.stderr)
    with ThreadPoolExecutor(8) as ex: list(ex.map(stats, [v["id"] for v in c]))
    CACHE.write_text(json.dumps(cache))
    out = []
    for v in c:
        s = cache.get(v["id"])
        if v["channel"] in BADCH or not s or not s["date"] or s["date"] < "2023-01-01" or s["len"] < 480 or s["views"] < 10000: continue
        if not (LEARN.search(v["title"]) or s["len"] >= 1800): continue
        out.append({**{k: v[k] for k in ("id", "title", "channel", "mentions", "hn", "quote")}, **s})
    out.sort(key=lambda x: x["date"], reverse=True)
    (ROOT / "site" / "ai.json").write_text(json.dumps(out))
    print(len(out), "AI learning videos", file=sys.stderr)
main()
