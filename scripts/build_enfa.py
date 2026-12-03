# Build enfa.sqlite (dict-enfa) from the StarDict files of hossein1376/English-Persian-Kindle-Custom-Dictionary.
import gzip, struct, sqlite3, sys, os, re, html
S = sys.argv[1]; OUT = sys.argv[2]
base = os.path.join(S, "English Persian Dictionary")
data = gzip.open(base + ".dict.dz").read()
idx = open(base + ".idx", "rb").read()
ents = []; p = 0
while p < len(idx):
    e = idx.index(b"\0", p); w = idx[p:e].decode("utf-8"); off, sz = struct.unpack(">II", idx[e+1:e+9]); p = e + 9
    ents.append((w, data[off:off+sz].decode("utf-8")))
syn = []; sb = open(base + ".syn", "rb").read(); p = 0
while p < len(sb):
    e = sb.index(b"\0", p); w = sb[p:e].decode("utf-8"); (i,) = struct.unpack(">I", sb[e+1:e+5]); p = e + 5
    syn.append((w, ents[i][0]))
if len(sys.argv) > 3:
    import random; random.seed(1)
    for w, m in random.sample(ents, 8) + [x for x in ents if x[0] in ("go", "book")]: print(repr(w), repr(m[:300]))
    print(syn[:10]); print(len(ents), len(syn)); sys.exit()
TAG = re.compile(r"<[^>]+>")
def plain(m):
    m = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</li>|<hr\s*/?>", "\n", m)
    m = html.unescape(TAG.sub("", m))
    lines = [re.sub(r"[ \t]+", " ", l).strip() for l in m.replace("\r", "").split("\n")]
    return "\n".join(l for l in lines if l)
if os.path.exists(OUT): os.remove(OUT)
db = sqlite3.connect(OUT)
db.executescript("""CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE entries(word TEXT COLLATE NOCASE, meaning TEXT);
CREATE TABLE syn(word TEXT COLLATE NOCASE, target TEXT);""")
db.executemany("INSERT INTO entries VALUES(?,?)", [(w, plain(m)) for w, m in ents])
db.executemany("INSERT INTO syn VALUES(?,?)", syn)
db.executemany("INSERT INTO meta VALUES(?,?)", [
  ("source", "hossein1376/English-Persian-Kindle-Custom-Dictionary (StarDict, MIT)"),
  ("syn", "syn(word -> target): StarDict .syn alternate forms; look up entries.word = target when entries has no row")])
db.executescript("CREATE INDEX entries_word ON entries(word); CREATE INDEX syn_word ON syn(word);")
db.commit(); db.execute("VACUUM"); db.close(); print(len(ents), len(syn))
