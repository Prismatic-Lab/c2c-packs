# dict-wordnet31 (v1) — Princeton WordNet 3.1 as SQLite

`wordnet.sqlite` (built by packs/build_wordnet.py from wn3.1.dict.tar.gz):
- `synsets(id INTEGER PRIMARY KEY, pos TEXT, gloss TEXT, examples TEXT /*JSON array*/, lemmas TEXT /*JSON array*/)` — 117,791 rows.
  `gloss` = definition only; quoted example sentences moved to `examples`. `lemmas` = synonyms (original case, spaces).
  `pos`: n, v, a, s (adjective satellite), r. `id` = posnum*100000000 + WordNet byte offset (n=1, v=2, a/s=3, r=4).
- `words(lemma TEXT, pos TEXT, synset INTEGER, sense INTEGER)` — 207,235 rows. lemma lowercase, spaces not underscores;
  pos in n/v/a/r (satellites are under `a`); `sense` = 1-based WordNet frequency rank → `ORDER BY sense`.
- `exc(pos TEXT, form TEXT, lemma TEXT)` — morphy exception lists (noun/verb/adj/adv.exc), 6,053 rows (went→go, geese→goose, better→good/well).
- Indexes: `words_lemma` on words(lemma), `exc_form` on exc(form). `meta(key,value)` describes the encoding.

Lemmatizing (morphy) per POS: candidates = exc rows for (form,pos) + the form itself + detachment rules, kept if present in `words`:
noun: s→, ses→s, xes→x, zes→z, ches→ch, shes→sh, men→man, ies→y; verb: s→, ies→y, es→e, es→, ed→e, ed→, ing→e, ing→;
adj: er→, est→, er→e, est→e. Reference implementation: packs/test_wordnet.py.

Senses query:
`SELECT w.pos, s.gloss, s.examples, s.lemmas FROM words w JOIN synsets s ON s.id=w.synset WHERE w.lemma=? ORDER BY w.pos, w.sense`

License: WordNet 3.1 license (LICENSE.txt), Copyright 2011 Princeton University.
