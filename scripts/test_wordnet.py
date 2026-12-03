# Reference morphy (WordNet's algorithm) over wordnet.sqlite — same logic the app should port.
import sqlite3, sys, json
db = sqlite3.connect(sys.argv[1])
RULES = {"n": [("s", ""), ("ses", "s"), ("xes", "x"), ("zes", "z"), ("ches", "ch"), ("shes", "sh"), ("men", "man"), ("ies", "y")],
         "v": [("s", ""), ("ies", "y"), ("es", "e"), ("es", ""), ("ed", "e"), ("ed", ""), ("ing", "e"), ("ing", "")],
         "a": [("er", ""), ("est", ""), ("er", "e"), ("est", "e")], "r": []}
def exists(l, p): return db.execute("select 1 from words where lemma=? and pos=? limit 1", (l, p)).fetchone() is not None
def morphy(w):
    w = w.lower().strip(); out = []
    for p in "nvar":
        c = [r[0] for r in db.execute("select lemma from exc where form=? and pos=?", (w, p))]
        if exists(w, p): c.insert(0, w)
        for suf, rep in RULES[p]:
            if w.endswith(suf) and len(w) > len(suf):
                b = w[: len(w) - len(suf)] + rep
                if exists(b, p): c.append(b)
        for x in dict.fromkeys(c):
            if exists(x, p): out.append((x, p))
    return out
for w in sys.argv[2:]:
    r = morphy(w)
    print(f"{w}: {r}")
    for lemma, p in r[:2]:
        s = db.execute("select s.gloss,s.examples,s.lemmas from words w join synsets s on s.id=w.synset where w.lemma=? and w.pos=? order by w.sense limit 1", (lemma, p)).fetchone()
        print("   ", p, lemma, "->", s[0][:80], "| ex:", json.loads(s[1])[:1], "| syn:", json.loads(s[2])[:4])
