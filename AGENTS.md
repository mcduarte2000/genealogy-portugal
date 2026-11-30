# AGENTS.md — Genealogy in Portugal: Torre do Tombo book indexes

## Mission

Digitalize and index books held at the **Biblioteca Nacional de Portugal / Arquivo Nacional da Torre do Tombo (ANTT)** and other Portuguese archives: go through the digitized book images **folio by folio**, extract every name and vital event (batismos, casamentos, óbitos, divórcios), and publish the indexes in the GitHub repo in **three synchronized formats**: `.md` (human-readable, see person template below), `.json` (canonical, schema-validated), `.csv` (flat searchable index).

## Sources

### 1. Digitarq — DGLAB / ANTT (the digitized books)

- Platform: `https://digitarq.arquivos.pt/` — search at `/search`, advanced at `/search?isAdvancedSearch=true&objType=DOCUMENT`; help at `/help`
- Document details: `/details?id=<numericId>` or `/documentDetails/<uuid>` (EN: `/en/documentDetails/<uuid>`)
- Image viewer: `/viewer?id=<numericId>`; single files: `/fileViewer/<uuid>?isRepresentation=false&selectedFile=<fileId>&fileType=IMAGE`
- **Reference codes** follow `PT/TT/<fundo>/...`. Civil registry example: `PT/TT/RC/CRCLSB3/002/0167-C` = ANTT / Registo Civil / 3ª Conservatória do Registo Civil de Lisboa / série 002 "Livros de registo de casamentos" / livro nº. Image file names look like `PT-TT-RC-CRCLSB3-002-00176_m0001.tif`
- Image servers are **digilib / IIPImage**: fetch images programmatically via the IIIF Image API (`/iiif/{id}/full/full/0/default.jpg`, with `region/size/rotation/quality` segments) or the IIP protocol (`?FIF=<path>&WID=<px>&CVT=JPEG`). See `sources/digitarq-torre-do-tombo.md`.

### 2. tombo.pt (aggregator)

- Municipality pages `/m/<code>` (e.g. `/m/lsb` = Lisboa, `#MARR` = casamentos) with series tables; each livro row links to its Digitarq `fileViewer` URL and carries the código de referência in the link title. Useful to find the Digitarq link of any given livro.

### 3. Other references kept as project sources (see `sources/`)

- nosportugueses.pt (page types `/nome/ /apelido/ /locais/ /paroquiais/ /livro/`), repositoriohistorico.pt — kept as source references only; do not link them from the published markdown pages.

## MCP usage rules (mandatory)

1. **GitHub MCP** (`connector_github_app`) for **all** repository operations: read (`get_file_contents`, `search_code`, `list_commits`), write (`create_or_update_file`, `push_files`), branches, PRs, issues. Never use raw `git push` to a remote without explicit user approval; commits go through the MCP tools only.
2. **Context7 MCP** (`connector_context7_da44`) for up-to-date library documentation whenever a script uses a library (e.g. pandas → `/pandas-dev/pandas`; IIIF/IIPImage → `/websites/iipimage_sourceforge_io_iipsrv`; pytesseract, Pillow, requests...). Always call `resolve_library_id` first, then `query_docs`; **max 3 calls per question, one concept per query**; never put personal data in queries.
3. **`web_search` / `open_url`** to research archive pages and find Digitarq ids; **`browser.open`** to inspect the JS-heavy Digitarq viewer interactively when scraping is not enough.

## Repository layout

```
README.md                  overview
AGENTS.md                  this file — working rules for agents
schemas/
  person.schema.json       canonical person (JSON Schema 2020-12)
  livro.schema.json        canonical book + registos (JSON Schema 2020-12)
kb/                        document templates by type/locality/date (OCR+vision KB)
data/registos-paroquiais-e-civis/<distrito>/<concelho>/<freguesia-ou-conservatoria>/
  index.md                 entity page
  batismos/index.md       livro index tables: Livros | Datas | Imagens | Assent. | Digitarq
  casamentos/index.md     (one Digitarq link per livro; Imagens = nº de imagens/PDFs,
  obitos/index.md          Assent. = nº de registos — filled when the book is digitalized)
  <tipo>/livros/<slug>/    one folder per transcribed book
    livro.md               índice do livro: table of all registos (names of people in each
                           record incl. father/mother, date, location) + notes
    livro.json             canonical book (validated against schemas/livro.schema.json)
    registos.csv           one row per assento (folio-level transcription + record text/notes)
data/pessoas/<slug>.md|.json  one person per file pair
  pessoas.csv               flat index of all persons
data/eventos/eventos.csv    flat index of all events across all books
sources/                   notes on each source (Digitarq, link aggregators, ...)
scripts/                   Python helpers (index generation, OCR/validate, ...)
html/                      static website served by GitHub Pages (see html/README.md):
  index.html + js/ + assets/  app (SQLite-in-WASM, hash router, FTS5 search)
  vendor/                     vendored libs (Carbon CSS, SQLite WASM)
  data/manifest.json + data/data-<hash>.db   the committed web DB (cache-busted name)
scratch/                   local-only working area (images, OCR drafts) — NEVER committed
```

## Static website (html/)

- The site is 100% static (GitHub Pages, folder `/html`): one SQLite file
  `html/data/data-<hash>.db` (committed, gitignored elsewhere via `!html/data/*.db`)
  is loaded in the browser via the official SQLite WASM build (FTS5) and every
  page is rendered from SQL through a hash router. No backend.
- Regenerate after changing `data/`: `python3 scripts/load_sqlite.py && python3 scripts/build_web_db.py`,
  then commit `html/data/` and push (GitHub MCP) — Pages publishes it. Details: `html/README.md`.
- Icons for the site come from iconsatlas.com (MIT); refresh with `python3 scripts/build_icon_sprite.py`.

## Data model — every record exists in 3 formats, kept in sync

1. **`.md`** — human-readable (see person template below). Dates as `DD.MM.YYYY`, approximate dates as `c. YYYY`.
2. **`.json`** — canonical structured record, validated against `schemas/*.schema.json`. Dates ISO 8601 (`YYYY-MM-DD`), approximate as `~YYYY`.
3. **`.csv`** — flat index rows: `data/pessoas/pessoas.csv`, `data/eventos/eventos.csv`, and per-book `data/livros/<slug>/registos.csv`.

A **SQLite database** is the queryable form of all of the above: `schemas/database.sql` (DDL: `locais`, `livros`, `registos`, `pessoas`, `eventos`, `evento_pessoa`, views `v_casamentos` / `v_divorcios` / `v_pessoa_timeline`), built by `python3 scripts/load_sqlite.py` into `./genealogy.db` (gitignored). See `docs/data-model.md`. When adding records, keep .md/.json/.csv in sync and reload the DB with the script.

## Person template (`.md`)

```markdown
# Alberto Cunha

* c. 1918

* Apelido: Cunha

## Casamentos

1. Lisboa, 3ª Conservatória do Registo Civil de Lisboa, 26.12.1943, com c. 26 anos

   Liberdade das Dores Paulo c. 1918

## Informação sobre Casamentos

1. Lisboa, 3ª Conservatória do Registo Civil de Lisboa, 26.12.1943, Livro 167-C, Folio 1051
   - [Digitarq](https://digitarq.arquivos.pt/documentDetails/b5e5d7429a5842abb0d777330b96d51b)
```

Note: published markdown pages must not link to nosportugueses.pt — that site stays a project *source* only (see `sources/`). Every event cites livro + folio + Digitarq URL.

## Transcription workflow (per book)

1. Receive a book pointer: a Digitarq `details`/`fileViewer`/`viewer` id (from the user or from a section index page).
2. Identify the book: conservatória/paróquia, série (nascimentos / casamentos / óbitos), livro nº, date range, código de referência (`PT/TT/...`), Digitarq fileViewer URL (tombo.pt gives it per livro).
3. Create `data/registos-paroquiais-e-civis/<distrito>/<concelho>/<entidade>/<tipo>/livros/<slug>/` with `livro.md` (índice do livro), `livro.json`, `registos.csv` (slug e.g. `001-c-1911`).
4. Open the Digitarq viewer and go **folio by folio** through the images. For each assento record: folio, data, tipo, every name with its role (noivo/noiva, batizando/pai/mãe, falecido/...), idade, naturalidade, residência, profissão, estado civil, pais, padrinhos, observações. Mark uncertain readings with `?` — **never invent data**; preserve original spelling (`[sic]` if needed).
5. For each person named, create/update `data/pessoas/<slug>.md` + `.json` following the template.
6. Append one row per event to `data/eventos/eventos.csv` and one row per person to `data/pessoas/pessoas.csv`.
7. Validate all `.json` against the schemas before pushing.
8. Push with the **GitHub MCP** (`push_files`), commit message like: `livro 167-C 3ª CRC Lisboa 1943: folios 1000–1100 (42 registos)`.
9. Report: book, folios covered, nº of registos, nº of new/updated persons, repo links.

## Conventions

- ids: lowercase ASCII slugs, e.g. `alberto-cunha`; book slug `001-c-1911` under `data/registos-paroquiais-e-civis/<distrito>/<concelho>/<entidade>/<tipo>/livros/`
- dates: `DD.MM.YYYY` in `.md` (as in the source), ISO 8601 in `.json`/`.csv`; approximate: `c. ` in md, `~` in json/csv
- language: data in Portuguese; docs (README/AGENTS) in English with PT terms
- every event must cite: **livro nº + folio + Digitarq URL** (fileViewer/viewer/details)
- privacy/legality: publish only records already public in Portugal (batismos ≥ 100 anos, casamentos ≥ 75 anos, óbitos ≥ 50 anos) or already public on the source site — never publish restricted records
- branches: small batches straight to `main`; large books (> 500 folios) on a feature branch + PR

## Tooling notes

- Scripts live in `scripts/` (Python). Use **Context7** to check library APIs before writing code (resolve_library_id → query_docs).
- **Two-pass transcription (MVP architecture):** (1) OCR pre-pass (tesseract `-l por`) on every folio image → draft text; (2) vision pass: feed the image + OCR draft + the KB template (`kb/<tipo>/<ano>-<local>.md`) to the model and have it correct the OCR against the image ("transcribe exactly what is written"). The KB holds the fixed boilerplate of each document type (casamentos/nascimentos/óbitos) by locality+date, so the model only has to resolve the variable fields (names, dates, places, ages). OCR output is a hint only — **every published field comes from the vision pass reading the image**.
- Image fetching from Digitarq: page list via `GET /rdigital/{documentId}?fromIndex=N&max=M`; images via `GET /api/rdigital/dissemination?fileId=<id>&download=true` (details in `sources/digitarq-torre-do-tombo.md`).
- **Download etiquette (MVP):** wait **at least 60 seconds between each file download** from the archive servers (sequential, throttled — never parallel bursts). After a book is processed, move its downloaded files to a separate local **archive folder** (outside the repo). **PDFs/images are stored only locally on the user's computer and are NEVER committed to git** (see `.gitignore`). Only transcribed data (.md/.json/.csv) goes to the repo.
