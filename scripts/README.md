# scripts/

Python helpers for the transcription workflow. Before writing code that uses any library, check its current API via **Context7** (`resolve_library_id` → `query_docs`, max 3 calls per question, one concept per query).

Planned helpers:

- `fetch_digitarq_images.py` — given a Digitarq viewer/details id or código de referência, list and download folio images (IIIF Image API `{id}/full/full/0/default.jpg` or IIP `?FIF=...&WID=...&CVT=JPEG` — see `sources/digitarq-torre-do-tombo.md`; IIPImage API verified via Context7 `/websites/iipimage_sourceforge_io_iipsrv`)
- `ocr_assist.py` — pytesseract-based draft transcription of a folio image; **every field must be human-verified against the image**
- `sync_indexes.py` — regenerate `data/pessoas/pessoas.csv` and `data/eventos/eventos.csv` from the `.json` records (pandas → `/pandas-dev/pandas`)
- `validate.py` — validate all `data/**/*.json` against `schemas/*.schema.json`
