# Data model (SQLite)

The canonical, queryable form of all records is a SQLite database built from the
markdown/JSON/CSV files in `data/`:

```bash
python3 scripts/load_sqlite.py          # creates ./genealogy.db (gitignored)
```

DDL lives in [schemas/database.sql](../schemas/database.sql). It mirrors
`schemas/livro.schema.json` and `schemas/person.schema.json` into tables:

```
fontes  locais  livros  registos  pessoas  eventos  evento_pessoa
```

- **livros** — one row per register book (codigo_referencia, tipo, anos, estado, Digitarq URL).
- **registos** — one row per assentamento (numero, folio, data, observacoes, Digitarq link).
- **eventos** — one row per event (batismo / casamento / obito / **divorcio**) linked to its livro+registo. Averbamentos de divórcio written in the margin of a casamento registo are loaded as extra `divorcio` events (`<registo_id>-DIV`).
- **pessoas** — canonical people, deduplicated by `nome_norm` (+ approximate birth year).
- **evento_pessoa** — participants per event with `papel` (noivo, noiva, pai do noivo,
  mae da noiva, padrinho, ...), plus idade, profissao, naturalidade, residencia.

Useful views:

- `v_casamentos` — each marriage with noivo/noiva side by side, livro, folio, Digitarq link.
- `v_divorcios` — divorce sentences/averbamentos with date, livro, folio.
- `v_pessoa_timeline` — full event timeline of a person.

Example queries:

```sql
SELECT * FROM v_casamentos WHERE data_iso BETWEEN '1911-01-01' AND '1911-12-31';
SELECT * FROM v_pessoa_timeline WHERE pessoa_id = 'alberto-cunha';
SELECT nome, COUNT(*) FROM evento_pessoa WHERE papel='noivo' GROUP BY nome ORDER BY 2 DESC LIMIT 20;
```

Privacy rule: only records already public in Portugal are ever loaded
(batismos ≥ 100 anos, casamentos ≥ 75 anos, óbitos ≥ 50 anos).
