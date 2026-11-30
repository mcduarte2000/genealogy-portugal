# Genealogia Portugal — Índices de livros da Torre do Tombo

Book indexes from the **Biblioteca Nacional de Portugal / Arquivo Nacional da Torre do Tombo (ANTT)** and other Portuguese archives, transcribed folio by folio from the digitized books on [Digitarq](https://digitarq.arquivos.pt/) and cross-referenced with [NÓS Portugueses](https://nosportugueses.pt).

Every record is published in three synchronized formats:

| Format | Purpose | Example |
|---|---|---|
| `.md` | Human-readable person/book pages (nosportugueses.pt style) | [data/pessoas/alberto-cunha.md](data/pessoas/alberto-cunha.md) |
| `.json` | Canonical structured data, validated against `schemas/` | [data/pessoas/alberto-cunha.json](data/pessoas/alberto-cunha.json) |
| `.csv` | Flat indexes for search / spreadsheets | [data/eventos/eventos.csv](data/eventos/eventos.csv) |

## Layout

```
AGENTS.md                  working rules for agents (read this first)
schemas/                   JSON Schema for person and livro records
data/livros/<slug>/        one folder per transcribed book (livro.md/.json + registos.csv)
data/pessoas/              one .md + .json per person, plus pessoas.csv index
data/eventos/              eventos.csv — flat index of all events across all books
sources/                   notes on Digitarq / nosportugueses.pt / aggregators
scripts/                   Python helpers (image fetch, OCR assist, csv/json sync)
```

## First book

`data/livros/livro-167-c-3a-crc-lisboa-1943/` — Livro de Casamentos nº 167-C (1943), 3ª Conservatória do Registo Civil de Lisboa ([NÓS Portugueses livro 518223](https://nosportugueses.pt/pt/livro/518223)).

## For agents

See [AGENTS.md](AGENTS.md) — it defines sources (Digitarq URL patterns, reference codes), the mandatory MCP workflow (GitHub MCP for all repo writes, Context7 for library docs), the transcription workflow per book, and the data conventions (.md/.json/.csv kept in sync, folio + livro citation required on every record).
