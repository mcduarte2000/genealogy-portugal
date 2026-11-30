# AGENTS.md — Genealogy in Portugal: Torre do Tombo book indexes

## Mission

Digitalize and index books held at the **Biblioteca Nacional de Portugal / Arquivo Nacional da Torre do Tombo (ANTT)** and other Portuguese archives: go through the digitized book images **folio by folio**, extract every name and vital event (batismos, casamentos, óbitos), and publish the indexes in the GitHub repo in **three synchronized formats**: `.md` (human-readable, mirrors the nosportugueses.pt style), `.json` (canonical, schema-validated), `.csv` (flat searchable index).

## Sources

### 1. Digitarq — DGLAB / ANTT (the digitized books)

- Platform: `https://digitarq.arquivos.pt/` — search at `/search`, advanced at `/search?isAdvancedSearch=true&objType=DOCUMENT`; help at `/help`
- Document details: `/details?id=<numericId>` or `/documentDetails/<uuid>` (EN: `/en/documentDetails/<uuid>`)
- Image viewer: `/viewer?id=<numericId>`; single files: `/fileViewer/<uuid>?isRepresentation=false&selectedFile=<fileId>&fileType=IMAGE`
- **Reference codes** follow `PT/TT/<fundo>/...`. Civil registry example: `PT/TT/RC/CRCLSB3/002/0167-C` = ANTT / Registo Civil / 3ª Conservatória do Registo Civil de Lisboa / série 002 "Livros de registo de casamentos" / livro nº. Image file names look like `PT-TT-RC-CRCLSB3-002-00176_m0001.tif`
- Image servers are **digilib / IIPImage**: fetch images programmatically via the IIIF Image API (`/iiif/{id}/full/full/0/default.jpg`, with `region/size/rotation/quality` segments) or the IIP protocol (`?FIF=<path>&WID=<px>&CVT=JPEG`). See `sources/digitarq-torre-do-tombo.md`.

### 2. NÓS Portugueses (index / cross-reference)

- `https://nosportugueses.pt/pt/...` page types: `/nome/<id>/` (person), `/apelido/<id>/` (surname), `/locais/<id>/` (civil places), `/paroquiais/<id>/` (parish places), `/livro/<id>/` (book index — e.g. livro `518223` = Livro de Casamentos nº 167-C, 3ª CRC Lisboa, 1943)

### 3. Aggregators

- `tombo.pt` (navigation by territory to all online parish/civil books), `repositoriohistorico.pt`

## MCP usage rules (mandatory)

1. **GitHub MCP** (`connector_github_app`) for **all** repository operations: read (`get_file_contents`, `search_code`, `list_commits`), write (`create_or_update_file`, `push_files`), branches, PRs, issues. Never use raw `git push` to a remote without explicit user approval; commits go through the MCP tools only.
2. **Context7 MCP** (`connector_context7_da44`) for up-to-date library documentation whenever a script uses a library (e.g. pandas → `/pandas-dev/pandas`; IIIF/IIPImage → `/websites/iipimage_sourceforge_io_iipsrv`; pytesseract, Pillow, requests...). Always call `resolve_library_id` first, then `query_docs`; **max 3 calls per question, one concept per query**; never put personal data in queries.
3. **`web_search` / `open_url`** to research archive pages and find Digitarq ids; **`browser.open`** to inspect the JS-heavy Digitarq viewer interactively when scraping is not enough.

## Repository layout

```
README.md                  overview (EN)
AGENTS.md                  this file — working rules for agents
schemas/
  person.schema.json       canonical person (JSON Schema 2020-12)
  livro.schema.json        canonical book + registos (JSON Schema 2020-12)
data/
  livros/<slug>/           one folder per book
    livro.md               human-readable book page + table of registos
    livro.json             canonical book (validated against schemas/livro.schema.json)
    registos.csv           one row per assento (folio-level transcription)
  pessoas/<slug>.md|.json  one person per file pair
    pessoas.csv            flat index of all persons
  eventos/eventos.csv      flat index of all events across all books
sources/                   notes on each source (Digitarq, nosportugueses, aggregators)
scripts/                   Python helpers (fetch images, OCR assist, csv/json sync)
```

## Data model — every record exists in 3 formats, kept in sync

1. **`.md`** — human-readable, mirrors the nosportugueses.pt style (see person template below). Dates as `DD.MM.YYYY`, approximate dates as `c. YYYY`.
2. **`.json`** — canonical structured record, validated against `schemas/*.schema.json`. Dates ISO 8601 (`YYYY-MM-DD`), approximate as `~YYYY`.
3. **`.csv`** — flat index rows: `data/pessoas/pessoas.csv`, `data/eventos/eventos.csv`, and per-book `data/livros/<slug>/registos.csv`.

## Person template (`.md`) — mirrors nosportugueses.pt

```markdown
# Alberto Cunha

* c. 1918

* [Apelido](https://nosportugueses.pt/pt/apelido/16/cunha)

## Casamentos

1. [Lisboa](https://nosportugueses.pt/pt/locais/174/lisboa), [3ª Conservatória do Registo Civil de Lisboa](https://nosportugueses.pt/pt/locais/15003/3a-conservatoria-do-registo-civil-de-lisboa), 26.12.1943, com c. 26 anos

   [Liberdade das Dores Paulo c. 1918](https://nosportugueses.pt/pt/nome/3330101/liberdade-das-dores-paulo)

## Informação sobre Casamentos

1. [Lisboa](https://nosportugueses.pt/pt/paroquiais/174/lisboa), [3ª Conservatória do Registo Civil de Lisboa](https://nosportugueses.pt/pt/paroquiais/15003/3a-conservatoria-do-registo-civil-de-lisboa), 26.12.1943, [Livro 167-C](https://nosportugueses.pt/pt/livro/518223), Folio 1051
```

## Transcription workflow (per book)

1. Receive a book pointer: a nosportugueses `/pt/livro/<id>` link or a Digitarq `details`/`viewer` id.
2. Identify the book: conservatória/paróquia, série (batismos / casamentos / óbitos), livro nº, year range, código de referência (`PT/TT/...`), Digitarq viewer URL, nosportugueses livro URL.
3. Create `data/livros/<slug>/` with `livro.md`, `livro.json`, `registos.csv` (slug e.g. `livro-167-c-3a-crc-lisboa-1943`).
4. Open the Digitarq viewer and go **folio by folio** through the images. For each assento record: folio, data, tipo, every name with its role (noivo/noiva, batizando/pai/mãe, falecido/...), idade, naturalidade, residência, profissão, estado civil, pais, padrinhos, observações. Mark uncertain readings with `?` — **never invent data**; preserve original spelling (`[sic]` if needed).
5. For each person named, create/update `data/pessoas/<slug>.md` + `.json` following the template; link nosportugueses pages when they exist.
6. Append one row per event to `data/eventos/eventos.csv` and one row per person to `data/pessoas/pessoas.csv`.
7. Validate all `.json` against the schemas before pushing.
8. Push with the **GitHub MCP** (`push_files`), commit message like: `livro 167-C 3ª CRC Lisboa 1943: folios 1000–1100 (42 registos)`.
9. Report: book, folios covered, nº of registos, nº of new/updated persons, repo links.

## Conventions

- ids: lowercase ASCII slugs, e.g. `alberto-cunha`, `livro-167-c-3a-crc-lisboa-1943`
- dates: `DD.MM.YYYY` in `.md` (as in the source), ISO 8601 in `.json`/`.csv`; approximate: `c. ` in md, `~` in json/csv
- language: data in Portuguese; docs (README/AGENTS) in English with PT terms
- every event must cite: **livro nº + folio + source URL** (nosportugueses livro page and/or Digitarq viewer/details URL)
- privacy/legality: publish only records already public in Portugal (batismos ≥ 100 anos, casamentos ≥ 75 anos, óbitos ≥ 50 anos) or already public on the source site — never publish restricted records
- branches: small batches straight to `main`; large books (> 500 folios) on a feature branch + PR

## Tooling notes

- Scripts live in `scripts/` (Python). Use **Context7** to check library APIs before writing code (resolve_library_id → query_docs).
- OCR (pytesseract) may assist reading folio images, but **every field must be human-verified against the image** before committing.
- Image fetching from Digitarq: IIIF Image API or IIP `FIF/WID/CVT` parameters on the digilib server (details in `sources/digitarq-torre-do-tombo.md`, verified via Context7/IIPImage docs).
