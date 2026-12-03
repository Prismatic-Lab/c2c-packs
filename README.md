# c2c-packs — downloadable packs for the Cover to Cover player

The Cover to Cover app is a small player; dictionaries and engines are downloaded once as packs from this repo's
GitHub Releases and kept across app updates.

- Catalog: https://github.com/Prismatic-Lab/c2c-packs/releases/download/catalog/catalog.json
  (`{"packs":[{"id","title_fa","kind","version","url","sha256","size","required","private"}]}`; book packs live in a private repo)
- Each pack: release tag `<id>-v<version>`, asset `<id>.zip`; files at zip root + `pack.json` {"id","version","kind","files"}.

| Pack | Contents | Docs |
|---|---|---|
| `dict-wordnet31` | `wordnet.sqlite` — Princeton WordNet 3.1 (senses, definitions, examples, synonyms, morphy exceptions) | [docs/dict-wordnet31.md](docs/dict-wordnet31.md) |
| `dict-enfa` | `enfa.sqlite` — English→Persian dictionary, 145k entries, plain text | [docs/dict-enfa.md](docs/dict-enfa.md) |
| `engine-bergamot-enfa` | Firefox Translations en→fa model v1.1 + `libbergamot_jni.so` (arm64-v8a) | [docs/engine-bergamot-enfa.md](docs/engine-bergamot-enfa.md) (JNI API) |
| `engine-tinyasr-enfa` | tinyasr en-fa model (`en-fa.tzf.gz`) + Silero VAD (`silero_vad.onnx.gz`) | [docs/engine-tinyasr-enfa.md](docs/engine-tinyasr-enfa.md) (JNI API of libgoya.so) |

Build scripts: `scripts/` (build_wordnet.py, build_enfa.py, test_wordnet.py, mkzip.py).

## Licenses
Each pack carries its own license; nothing here is relicensed.

- **dict-wordnet31** — WordNet 3.1 License (Princeton University). "WordNet 3.1 Copyright 2011 by Princeton University.
  All rights reserved." Full text: [licenses/WORDNET-LICENSE.txt](licenses/WORDNET-LICENSE.txt). Princeton's name may not be
  used in advertising.
- **dict-enfa** — MIT License, Copyright (c) 2022 hossein1376
  ([English-Persian-Kindle-Custom-Dictionary](https://github.com/hossein1376/English-Persian-Kindle-Custom-Dictionary)).
  Full text: [licenses/ENFA-MIT-LICENSE.txt](licenses/ENFA-MIT-LICENSE.txt).
- **engine-bergamot-enfa** — en→fa model from Firefox Translations (Mozilla), **MPL-2.0**; Bergamot translator / Marian
  (mozilla/translations `inference/`), MPL-2.0 / MIT; JNI bridge adapted from DictateKeyboard (Apache-2.0).
  MPL-2.0: https://www.mozilla.org/MPL/2.0/
- **engine-tinyasr-enfa** — tinyasr model by dkaraush/tinyasr, **GPL-3.0** (https://www.gnu.org/licenses/gpl-3.0.html);
  Silero VAD, MIT. libgoya.so (shipped in the app, not here) is GPL-3.0-or-later.
- Scripts and docs in this repo: MIT.
