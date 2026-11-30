# Genealogia Portugal — Índices de livros da Torre do Tombo

Book indexes from the **Biblioteca Nacional de Portugal / Arquivo Nacional da Torre do Tombo (ANTT)** and other Portuguese archives, transcribed folio by folio from the digitized books on [Digitarq](https://digitarq.arquivos.pt/).

Every record is published in three synchronized formats:

| Format | Purpose | Example |
|---|---|---|
| `.md` | Human-readable person/book/index pages | [data/pessoas/alberto-cunha.md](data/pessoas/alberto-cunha.md) |
| `.json` | Canonical structured data, validated against `schemas/` | [data/pessoas/alberto-cunha.json](data/pessoas/alberto-cunha.json) |
| `.csv` | Flat indexes for search / spreadsheets | [data/eventos/eventos.csv](data/eventos/eventos.csv) |

## Layout

```
AGENTS.md                  working rules for agents (read this first)
schemas/                   JSON Schema for person and livro records
kb/                        knowledge base: document templates by type/locality/date
data/registos-paroquiais-e-civis/<distrito>/<concelho>/<freguesia-ou-conservatoria>/
  index.md                 entity page
  batismos/index.md       livro index tables: Livros | Datas | Imagens | Assent. | Digitarq
  casamentos/index.md     (one Digitarq link per livro; Imagens/Assent. filled when the
  obitos/index.md          book is digitalized)
  <tipo>/livros/<slug>/    one folder per transcribed book: livro.md (índice do livro —
                           all records with names/dates/locations), livro.json, registos.csv
data/pessoas/              one .md + .json per person, plus pessoas.csv index
data/eventos/              eventos.csv — flat index of all events across all books
sources/                   source notes (Digitarq, link aggregators, ...)
scripts/                   Python helpers (index generation, OCR/validate, ...)
scratch/                   local-only working area (images, OCR) — NEVER committed
```

## First book being transcribed

[Livro 001-C (1911), 3ª CRC Lisboa](data/registos-paroquiais-e-civis/lisboa/lisboa/03a-conservatoria-do-registo-civil-de-lisboa/casamentos/livros/001-c-1911/livro.md) — 388 imagens, 235 assentos transcritos, código de referência `PT/TT/RC/CRCLSB3/002/0001`.

## Queryable database (SQLite)

All records can be loaded into a SQLite database — see [docs/data-model.md](docs/data-model.md):

```bash
python3 scripts/load_sqlite.py    # creates ./genealogy.db (gitignored)
```

DDL in [schemas/database.sql](schemas/database.sql): tables `locais`, `livros`, `registos`, `pessoas`, `eventos`, `evento_pessoa`, plus views `v_casamentos` and `v_pessoa_timeline`.

## For agents

See [AGENTS.md](AGENTS.md) — sources (Digitarq URL patterns, reference codes), the mandatory MCP workflow (GitHub MCP for all repo writes, Context7 for library docs), the two-pass transcription workflow (OCR + vision against KB templates), and the data conventions (.md/.json/.csv kept in sync, folio + livro + Digitarq citation on every record). Downloads from the archives are throttled (≥ 60 s between files) and source images/PDFs stay local, never in git.
