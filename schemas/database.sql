-- Data model (SQLite) for the genealogy-portugal project.
-- Mirrors schemas/livro.schema.json + schemas/person.schema.json into relational form.
-- Load with: python3 scripts/load_sqlite.py   (creates ./genealogy.db)
-- Privacy: only records already public in Portugal are loaded
-- (batismos >= 100 anos, casamentos >= 75 anos, obitos >= 50 anos).

PRAGMA foreign_keys = ON;

-- ---------- reference / source tables ----------

CREATE TABLE IF NOT EXISTS fontes (
    id                INTEGER PRIMARY KEY,
    tipo              TEXT NOT NULL CHECK (tipo IN ('digitarq','nosportugueses','tombo','outra')),
    nome              TEXT,
    url               TEXT,
    codigo_referencia TEXT
);

CREATE TABLE IF NOT EXISTS locais (
    id        INTEGER PRIMARY KEY,
    nome      TEXT NOT NULL,
    tipo      TEXT NOT NULL CHECK (tipo IN ('distrito','concelho','freguesia','conservatoria','cidade','outro')),
    parent_id INTEGER REFERENCES locais(id),
    url       TEXT,
    UNIQUE (nome, tipo, parent_id)
);

-- ---------- register books and records ----------

CREATE TABLE IF NOT EXISTS livros (
    id                INTEGER PRIMARY KEY,
    codigo_referencia TEXT UNIQUE,          -- e.g. PT/TT/RC/CRCLSB3/002/0001
    titulo            TEXT NOT NULL,
    tipo              TEXT NOT NULL CHECK (tipo IN ('batismos','casamentos','obitos','divorcios','outro')),
    serie             TEXT,
    anos              TEXT,                   -- e.g. '1911-1911'
    arquivo           TEXT,                   -- e.g. Arquivo Nacional da Torre do Tombo (ANTT)
    estado            TEXT CHECK (estado IN ('nao_iniciado','em_transcricao','transcrito','revisto')),
    total_folios      INTEGER,
    local_id          INTEGER REFERENCES locais(id),
    conservatoria_id  INTEGER REFERENCES locais(id),
    url_digitarq      TEXT,
    fontes_json       TEXT,                   -- JSON array of extra source links
    atualizado_em     TEXT
);

CREATE TABLE IF NOT EXISTS registos (
    id           INTEGER PRIMARY KEY,
    registo_id   TEXT UNIQUE NOT NULL,       -- e.g. CRCLSB3-002-00001-C-0001
    livro_id     INTEGER NOT NULL REFERENCES livros(id),
    numero       INTEGER,                    -- assent number in the book, if present
    folio        INTEGER,
    data         TEXT,                       -- ISO 8601 or ~YYYY approximate
    observacoes  TEXT,
    url_digitarq TEXT
);

-- ---------- people and events ----------

CREATE TABLE IF NOT EXISTS pessoas (
    id                INTEGER PRIMARY KEY,
    pessoa_id         TEXT UNIQUE NOT NULL,   -- slug, e.g. alberto-cunha
    nome              TEXT NOT NULL,
    nome_norm         TEXT NOT NULL,          -- normalized for dedup
    sexo              TEXT CHECK (sexo IN ('M','F')),
    nascimento_data   TEXT,                   -- ISO or ~YYYY
    nascimento_aprox  INTEGER,
    obito_data        TEXT,
    obito_aprox       INTEGER,
    url_md            TEXT,                   -- data/pessoas/<slug>.md
    fonte_url         TEXT
);

CREATE TABLE IF NOT EXISTS eventos (
    id          INTEGER PRIMARY KEY,
    evento_id   TEXT UNIQUE NOT NULL,        -- e.g. CRCLSB3-002-00001-C-0001
    tipo        TEXT NOT NULL CHECK (tipo IN ('batismo','casamento','obito','divorcio','outro')),
    data        TEXT,
    data_iso    TEXT,
    local_id    INTEGER REFERENCES locais(id),
    livro_id    INTEGER REFERENCES livros(id),
    registo_id  INTEGER REFERENCES registos(id),
    observacoes TEXT
);

-- One row per participant per event (noivo, noiva, batizando, falecido,
-- pai, mae, padrinho, testemunha...). nome is denormalized so that
-- unidentified people still appear in queries before canonicalization.
CREATE TABLE IF NOT EXISTS evento_pessoa (
    id            INTEGER PRIMARY KEY,
    evento_id     INTEGER NOT NULL REFERENCES eventos(id),
    pessoa_id     INTEGER REFERENCES pessoas(id),
    papel         TEXT NOT NULL,
    nome          TEXT NOT NULL,
    idade         TEXT,
    estado_civil  TEXT,
    profissao     TEXT,
    naturalidade  TEXT,
    residencia    TEXT,
    ano_nasc_aprox INTEGER
);

-- ---------- indexes ----------

CREATE INDEX IF NOT EXISTS idx_registos_livro   ON registos(livro_id);
CREATE INDEX IF NOT EXISTS idx_registos_data    ON registos(data);
CREATE INDEX IF NOT EXISTS idx_eventos_tipo_data ON eventos(tipo, data_iso);
CREATE INDEX IF NOT EXISTS idx_eventos_livro   ON eventos(livro_id);
CREATE INDEX IF NOT EXISTS idx_evento_pessoa_evento ON evento_pessoa(evento_id);
CREATE INDEX IF NOT EXISTS idx_evento_pessoa_pessoa ON evento_pessoa(pessoa_id);
CREATE INDEX IF NOT EXISTS idx_evento_pessoa_nome   ON evento_pessoa(nome);
CREATE INDEX IF NOT EXISTS idx_pessoas_nome_norm ON pessoas(nome_norm);
CREATE INDEX IF NOT EXISTS idx_locais_nome       ON locais(nome);

-- ---------- convenience views ----------

-- All marriage events with noivo/noiva names side by side.
CREATE VIEW IF NOT EXISTS v_casamentos AS
SELECT e.evento_id, e.data_iso, e.data,
       MAX(CASE WHEN ep.papel = 'noivo' THEN ep.nome END)  AS noivo,
       MAX(CASE WHEN ep.papel = 'noiva' THEN ep.nome END)  AS noiva,
       l.nome AS local, lb.codigo_referencia AS livro, r.folio, r.url_digitarq
FROM eventos e
JOIN registos r  ON r.id = e.registo_id
JOIN livros lb   ON lb.id = e.livro_id
LEFT JOIN locais l ON l.id = e.local_id
LEFT JOIN evento_pessoa ep ON ep.evento_id = e.id AND ep.papel IN ('noivo','noiva')
WHERE e.tipo = 'casamento'
GROUP BY e.id;

-- Divorce sentences / averbamentos de divórcio (recorded as events linked to the
-- casamento registo where the averbamento was written, or as standalone registos).
CREATE VIEW IF NOT EXISTS v_divorcios AS
SELECT e.evento_id, e.data_iso, e.data,
       l.nome AS local, lb.codigo_referencia AS livro, r.folio, r.url_digitarq, r.observacoes
FROM eventos e
JOIN registos r ON r.id = e.registo_id
JOIN livros lb  ON lb.id = e.livro_id
LEFT JOIN locais l ON l.id = e.local_id
WHERE e.tipo = 'divorcio';

-- A person's full timeline.
CREATE VIEW IF NOT EXISTS v_pessoa_timeline AS
SELECT p.pessoa_id, p.nome, e.tipo, e.data_iso, ep.papel,
       l.nome AS local, lb.codigo_referencia AS livro, r.folio
FROM pessoas p
JOIN evento_pessoa ep ON ep.pessoa_id = p.id
JOIN eventos e        ON e.id = ep.evento_id
LEFT JOIN registos r  ON r.id = e.registo_id
LEFT JOIN livros lb   ON lb.id = e.livro_id
LEFT JOIN locais l    ON l.id = e.local_id
ORDER BY p.pessoa_id, e.data_iso;
