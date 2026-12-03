# dict-enfa (v1) — English→Persian dictionary as SQLite

`enfa.sqlite` from hossein1376/English-Persian-Kindle-Custom-Dictionary (StarDict "English Persian Dictionary (en-fa)",
the one KOReader users install; MIT). Built by packs/build_enfa.py.
- `entries(word TEXT COLLATE NOCASE, meaning TEXT)` — 145,072 rows, index `entries_word`. meaning = plain text
  (HTML stripped, newlines between blocks). A few words have >1 row (133) — show all.
- `syn(word TEXT COLLATE NOCASE, target TEXT)` — 106,803 StarDict alternate forms (index `syn_word`); if no entries row,
  look up `entries.word = syn.target`. Also try the WordNet morphy lemma.
- `meta(key,value)`.
License: MIT (LICENSE.txt), Copyright (c) 2022 hossein1376.
