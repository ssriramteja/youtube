#!/usr/bin/env python3
"""Add a "topic" field to each video in site/data.json (keyword heuristic, stdlib only)."""
import json, re, sys
from pathlib import Path

TOPICS = {
 "ai": "ai artificial intelligence machine learning neural deep learning gpt llm transformer chatgpt openai diffusion reinforcement",
 "programming": "programming python rust javascript typescript golang java compiler language code coding software developer lisp haskell c++ api functional",
 "systems": "operating system kernel linux unix database distributed filesystem networking tcp compiler internals performance",
 "web": "web browser html css frontend react http internet",
 "security": "security hacking hacker exploit vulnerability crypto cryptography malware privacy encryption defcon",
 "math": "math mathematics calculus algebra geometry topology proof prime theorem number statistics probability",
 "physics": "physics quantum relativity particle cosmology gravity universe thermodynamics",
 "space": "space nasa rocket mars moon satellite astronomy telescope orbit apollo spacex",
 "science": "science biology chemistry brain evolution neuroscience genetics dna cell experiment",
 "medicine": "medicine health cancer disease vaccine medical drug sleep",
 "history": "history war ancient empire century revolution historical documentary",
 "music": "music song guitar piano synthesizer band album audio sound",
 "film": "film movie hollywood scene clip episode sketch sitcom cinema animation pixar trailer",
 "games": "game gaming games speedrun nintendo minecraft chess",
 "startups": "startup startups founder y combinator vc venture funding entrepreneur",
 "business": "business company management marketing sales career interview leadership",
 "economics": "economics economy finance money inflation market bitcoin investing bank",
 "hardware": "hardware chip cpu gpu electronics circuit fpga arduino raspberry processor transistor semiconductor",
 "engineering": "engineering mechanical machine robot robotics aircraft engine bridge manufacturing",
 "energy": "energy nuclear solar battery electric grid climate power",
 "design": "design typography ux interface font graphics",
 "education": "education learning teaching school university course",
 "philosophy": "philosophy mind consciousness ethics meaning",
 "politics": "politics government law policy election surveillance",
 "retro": "retro vintage 8-bit commodore apple atari nostalgia emulator",
 "diy": "diy build making maker woodworking 3d printing",
 "food": "food cooking recipe coffee",
 "nature": "nature animals ocean earth geology weather",
 "writing": "writing book books author literature essay",
 "comedy": "comedy funny standup satire",
 "talks": "keynote talk conference lecture interview podcast panel",
}
CHANNELS = {
 "tom scott": "talks", "lastweektonight": "politics", "not just bikes": "design", "linus tech tips": "hardware",
 "cgp grey": "education", "louis rossmann": "hardware", "powerfuljre": "talks", "saturday night live": "comedy",
 "vox": "politics", "smartereveryday": "science", "wendover": "business", "marques brownlee": "hardware",
 "eevblog": "hardware", "gamers nexus": "hardware", "cnn": "politics", "adafruit": "hardware", "ave": "engineering",
 "feynman": "physics", "walter lewin": "physics", "jordan b peterson": "philosophy", "famguyclips": "comedy",
 "hbo": "politics", "bill gates": "science", "ladbible": "other", "displaced gamers": "retro",
 "3blue1brown": "math", "numberphile": "math", "veritasium": "science", "computerphile": "programming",
 "two minute papers": "ai", "yannic kilcher": "ai", "andrej karpathy": "ai", "lex fridman": "talks",
 "ted": "talks", "google tech talks": "talks", "talks at google": "talks", "strange loop": "talks",
 "ben eater": "hardware", "scott manley": "space", "kurzgesagt": "science", "vsauce": "science",
 "minutephysics": "physics", "pbs space time": "physics", "fireship": "programming",
 "ycombinator": "startups", "y combinator": "startups", "defcon": "security", "liveoverflow": "security",
 "stuff made here": "engineering", "applied science": "engineering", "mentour pilot": "engineering",
 "technology connections": "engineering", "adam neely": "music", "rick beato": "music",
 "mit opencourseware": "education", "khan academy": "education", "stanford": "education",
}
# Short generic words ("talk", "game") are weak; give title hits full weight, channel hits half.
INDEX = {}
for t, ws in TOPICS.items():
    for w in ws.split():
        INDEX.setdefault(w, []).append(t)
WEAK = {"talks": 0.5}

def tag(v):
    ch = (v.get("channel") or "").lower()
    for k, t in CHANNELS.items():
        if k in ch:
            return t
    score = {}
    text = " ".join([v.get("title") or "", v.get("quote") or ""]).lower()
    for i, src in enumerate((v.get("title") or "", ch, v.get("quote") or "")):
        w8 = (2, 1, 0.5)[i]
        toks = re.findall(r"[a-z0-9+#]+", src.lower())
        bigrams = [a + " " + b for a, b in zip(toks, toks[1:])]
        for tok in toks + bigrams:
            for t in INDEX.get(tok, []):
                score[t] = score.get(t, 0) + w8 * WEAK.get(t, 1)
    return max(score, key=score.get) if score else "other"

def main(path):
    p = Path(path)
    data = json.loads(p.read_text())
    for v in data:
        v["topic"] = tag(v)
    p.write_text(json.dumps(data, ensure_ascii=False))
    from collections import Counter
    print(Counter(v["topic"] for v in data).most_common())

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "site" / "data.json")
