# Build wordnet.sqlite (dict-wordnet31) from Princeton WordNet 3.1 dict files.
# Schema (SPEC contract): words(lemma, pos, synset [+ sense rank]), synsets(id PK, pos, gloss, examples JSON, lemmas JSON),
# exc(pos, form, lemma); indexes on words.lemma, exc.form. Lemmas lowercase with spaces (WordNet '_' -> ' ').
import json, os, re, sqlite3, sys
D = sys.argv[1]; OUT = sys.argv[2]
POSNUM = {"n": 1, "v": 2, "a": 3, "s": 3, "r": 4}
FILES = {"n": "noun", "v": "verb", "a": "adj", "r": "adv"}
def sid(pos, off): return POSNUM[pos] * 100000000 + int(off)
QUOTE = re.compile(r'"([^"]*)"')
def split_gloss(g):
    ex = [e.strip() for e in QUOTE.findall(g) if e.strip()]
    d = QUOTE.sub("", g)
    parts = [p.strip() for p in d.split(";")]
    d = "; ".join(p for p in parts if p)
    return d.strip(" ;:,"), ex
if os.path.exists(OUT): os.remove(OUT)
db = sqlite3.connect(OUT)
db.executescript("""
CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE synsets(id INTEGER PRIMARY KEY, pos TEXT, gloss TEXT, examples TEXT, lemmas TEXT);
CREATE TABLE words(lemma TEXT, pos TEXT, synset INTEGER, sense INTEGER);
CREATE TABLE exc(pos TEXT, form TEXT, lemma TEXT);
""")
ns = 0
for p, f in FILES.items():
    rows = []
    for line in open(os.path.join(D, "data." + f), encoding="utf-8", errors="replace"):
        if line.startswith("  "): continue
        head, _, gloss = line.partition("|")
        t = head.split()
        off, sst, wc = t[0], t[2], int(t[3], 16)
        lem = []
        for i in range(wc):
            w = t[4 + 2 * i]
            w = re.sub(r"\((a|p|ip)\)$", "", w).replace("_", " ")
            lem.append(w)
        d, ex = split_gloss(gloss.strip())
        rows.append((sid(sst, off), sst, d, json.dumps(ex, ensure_ascii=False), json.dumps(lem, ensure_ascii=False)))
    db.executemany("INSERT INTO synsets VALUES(?,?,?,?,?)", rows); ns += len(rows)
    # index.<pos>: lemma pos synset_cnt p_cnt [ptr...] sense_cnt tagsense_cnt offsets... (ordered by frequency)
    sst_of = {r[0] for r in rows}
    wrows = []
    for line in open(os.path.join(D, "index." + f), encoding="utf-8", errors="replace"):
        if line.startswith("  "): continue
        t = line.split()
        lemma, cnt, pc = t[0], int(t[2]), int(t[3])
        offs = t[4 + pc + 2:]
        assert len(offs) == cnt, line
        for k, o in enumerate(offs):
            i = sid(p, o)
            assert i in sst_of, (lemma, o)
            wrows.append((lemma.replace("_", " "), p, i, k + 1))
    db.executemany("INSERT INTO words VALUES(?,?,?,?)", wrows)
    erows = []
    for line in open(os.path.join(D, f + ".exc"), encoding="utf-8"):
        t = line.split()
        for base in t[1:]:
            erows.append((p, t[0].replace("_", " "), base.replace("_", " ")))
    db.executemany("INSERT INTO exc VALUES(?,?,?)", erows)
db.executemany("INSERT INTO meta VALUES(?,?)", [
    ("source", "Princeton WordNet 3.1 (wn3.1.dict.tar.gz)"),
    ("pos", "n=noun v=verb a=adjective s=adjective satellite (synsets.pos only; words.pos uses a) r=adverb"),
    ("synset_id", "posnum*100000000 + data-file byte offset; posnum n=1 v=2 a/s=3 r=4"),
    ("lemma_format", "lowercase, spaces instead of underscores (WordNet collocations)"),
    ("sense", "words.sense = 1-based sense rank of the lemma in that POS (WordNet frequency order)"),
])
db.executescript("""
CREATE INDEX words_lemma ON words(lemma);
CREATE INDEX exc_form ON exc(form);
""")
db.commit()
db.execute("VACUUM"); db.close()
print("synsets", ns)
