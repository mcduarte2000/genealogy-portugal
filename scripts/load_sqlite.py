#!/usr/bin/env python3
"""Build genealogy.db (SQLite) from the repo data:
- data/registos-paroquiais-e-civis/**/livros/*/livro.json  (books + registos + intervenientes)
- data/pessoas/*.json                                        (canonical people)
- data/eventos/eventos.csv                                   (canonical events, if any)
Usage: python3 scripts/load_sqlite.py [output.db]   (default: ./genealogy.db)
Only records already public in Portugal should ever be present in data/.
"""
import csv, glob, json, os, re, sqlite3, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'genealogy.db')


def norm(s):
    if not s:
        return ''
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]', ' ', s.lower())).strip()


def slug(s):
    return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', norm(s))).strip('-')


def get_local(cur, nome, tipo, parent_id=None):
    if not nome:
        return None
    cur.execute('SELECT id FROM locais WHERE nome=? AND tipo=? AND parent_id IS ?', (nome, tipo, parent_id))
    row = cur.fetchone()
    if row:
        return row[0]
    cur.execute('INSERT INTO locais(nome, tipo, parent_id) VALUES (?,?,?)', (nome, tipo, parent_id))
    return cur.lastrowid


def upsert_pessoa(cur, nome, ano_nasc_aprox=None, sexo=None, pessoa_id=None, url_md=None, fonte_url=None):
    if not nome:
        return None
    pid = pessoa_id or slug(nome) + (('-%d' % ano_nasc_aprox) if ano_nasc_aprox else '')
    cur.execute('SELECT id FROM pessoas WHERE pessoa_id=?', (pid,))
    row = cur.fetchone()
    if row:
        return row[0]
    cur.execute('INSERT INTO pessoas(pessoa_id, nome, nome_norm, sexo, nascimento_aprox, url_md, fonte_url) VALUES (?,?,?,?,?,?,?)',
                (pid, nome, norm(nome), sexo, ano_nasc_aprox, url_md, fonte_url))
    return cur.lastrowid


TIPO_MAP = {'batismos': 'batismo', 'casamentos': 'casamento', 'obitos': 'obito', 'divorcios': 'divorcio', 'outro': 'outro'}


def main():
    if os.path.exists(DB):
        os.remove(DB)
    conn = sqlite3.connect(DB)
    conn.executescript(open(os.path.join(ROOT, 'schemas', 'database.sql'), encoding='utf-8').read())
    cur = conn.cursor()

    # ---- livros + registos + intervenientes
    for path in sorted(glob.glob(os.path.join(ROOT, 'data', 'registos-paroquiais-e-civis', '**', 'livros', '*', 'livro.json'), recursive=True)):
        d = json.load(open(path, encoding='utf-8'))
        local_id = get_local(cur, (d.get('local') or {}).get('nome'), 'cidade')
        cons_id = get_local(cur, (d.get('conservatoria') or {}).get('nome'), 'conservatoria', local_id)
        fontes = d.get('fontes') or {}
        cur.execute('''INSERT OR REPLACE INTO livros
            (codigo_referencia, titulo, tipo, serie, anos, arquivo, estado, total_folios,
             local_id, conservatoria_id, url_digitarq, fontes_json, atualizado_em)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)''',
            (d.get('codigo_referencia'), d.get('titulo'), d.get('tipo'), d.get('serie'), d.get('anos'),
             d.get('arquivo'), d.get('estado'), d.get('total_folios'),
             local_id, cons_id, fontes.get('digitarq_viewer_url'),
             json.dumps(fontes, ensure_ascii=False), d.get('atualizado_em')))
        livro_id = cur.lastrowid
        for r in d.get('registos', []):
            m = re.search(r'-C-(\d+)$', r.get('registo_id') or '')
            numero = int(m.group(1)) if m else None
            cur.execute('''INSERT OR REPLACE INTO registos
                (registo_id, livro_id, numero, folio, data, observacoes, url_digitarq)
                VALUES (?,?,?,?,?,?,?)''',
                (r['registo_id'], livro_id, numero, r.get('folio'), r.get('data'),
                 r.get('observacoes'), fontes.get('digitarq_viewer_url')))
            registo_pk = cur.lastrowid
            cur.execute('''INSERT OR REPLACE INTO eventos (evento_id, tipo, data, data_iso, livro_id, registo_id, observacoes)
                VALUES (?,?,?,?,?,?,?)''',
                (r['registo_id'], TIPO_MAP.get(d.get('tipo'), 'outro'), r.get('data'), r.get('data'),
                 livro_id, registo_pk, r.get('observacoes')))
            evento_pk = cur.lastrowid
            # averbamento de divórcio na margem => evento extra do tipo 'divorcio'
            obs_txt = (r.get('observacoes') or '').lower()
            if 'divorcio' in obs_txt or 'divórcio' in obs_txt:
                div_id = r['registo_id'] + '-DIV'
                m = re.search(r'senten[çc]a de (\d{1,2}) de ([a-zçãõéá]+) de (\d{4})', obs_txt)
                div_data = None
                if m:
                    meses = {'janeiro':'01','fevereiro':'02','fevereiro':'02','março':'03','marco':'03','abril':'04','maio':'05','junho':'06','julho':'07','agosto':'08','setembro':'09','outubro':'10','novembro':'11','dezembro':'12'}
                    mm = meses.get(m.group(2))
                    if mm:
                        div_data = '%s-%s-%02d' % (m.group(3), mm, int(m.group(1)))
                cur.execute('INSERT OR IGNORE INTO eventos(evento_id, tipo, data, data_iso, livro_id, registo_id, observacoes) VALUES (?,?,?,?,?,?,?)',
                            (div_id, 'divorcio', div_data, div_data, livro_id, registo_pk, r.get('observacoes')))
                div_pk = cur.execute('SELECT id FROM eventos WHERE evento_id=?', (div_id,)).fetchone()[0]
                for iv in r.get('intervenientes', []):
                    if iv.get('papel') in ('noivo', 'noiva'):
                        pid = upsert_pessoa(cur, iv.get('nome'), pessoa_id=iv.get('pessoa_id'))
                        cur.execute('INSERT INTO evento_pessoa(evento_id, pessoa_id, papel, nome) VALUES (?,?,?,?)',
                                    (div_pk, pid, 'divorciado/a: ' + iv['papel'], iv.get('nome')))
            for iv in r.get('intervenientes', []):
                ano = None
                try:
                    if isinstance(iv.get('idade'), int) and r.get('data'):
                        ano = int(str(r['data'])[:4]) - int(iv['idade'])
                except (ValueError, TypeError):
                    ano = None
                pid = upsert_pessoa(cur, iv.get('nome'), pessoa_id=iv.get('pessoa_id'))
                cur.execute('''INSERT INTO evento_pessoa
                    (evento_id, pessoa_id, papel, nome, idade, estado_civil, profissao, naturalidade, residencia, ano_nasc_aprox)
                    VALUES (?,?,?,?,?,?,?,?,?,?)''',
                    (evento_pk, pid, iv.get('papel'), iv.get('nome'), iv.get('idade'),
                     iv.get('estado_civil'), iv.get('profissao'), iv.get('naturalidade'),
                     iv.get('residencia'), ano))

    # ---- canonical pessoas (data/pessoas/*.json)
    for path in sorted(glob.glob(os.path.join(ROOT, 'data', 'pessoas', '*.json'))):
        d = json.load(open(path, encoding='utf-8'))
        nasc = d.get('nascimento') or {}
        pid = d.get('id') or slug(d.get('nome'))
        pk = upsert_pessoa(cur, d.get('nome'), ano_nasc_aprox=nasc.get('ano_aproximado'),
                           pessoa_id=pid, url_md='data/pessoas/%s.md' % pid)
        if nasc.get('data'):
            cur.execute('UPDATE pessoas SET nascimento_data=? WHERE id=?', (nasc['data'], pk))
        for ev in d.get('eventos', []):
            ev_id = '%s-%s-%s' % (pid, ev.get('tipo'), ev.get('data'))
            lid = get_local(cur, (ev.get('local') or {}).get('nome'), 'cidade')
            cid = get_local(cur, (ev.get('conservatoria') or {}).get('nome'), 'conservatoria', lid)
            cur.execute('INSERT OR IGNORE INTO eventos(evento_id, tipo, data, data_iso, local_id, observacoes) VALUES (?,?,?,?,?,?)',
                        (ev_id, ev.get('tipo'), ev.get('data'), ev.get('data'), lid, json.dumps(ev.get('detalhes'), ensure_ascii=False)))
            ev_pk = cur.execute('SELECT id FROM eventos WHERE evento_id=?', (ev_id,)).fetchone()[0]
            cur.execute('INSERT INTO evento_pessoa(evento_id, pessoa_id, papel, nome) VALUES (?,?,?,?)',
                        (ev_pk, pk, ev.get('tipo'), d.get('nome')))
            det = ev.get('detalhes') or {}
            for key, papel in (('conjuge', 'conjuge'),):
                ref = det.get(key)
                if ref and ref.get('nome'):
                    cp = upsert_pessoa(cur, ref['nome'])
                    cur.execute('INSERT INTO evento_pessoa(evento_id, pessoa_id, papel, nome) VALUES (?,?,?,?)',
                                (ev_pk, cp, papel, ref['nome']))
            for ref in (det.get('pais') or []) + (det.get('padrinhos') or []):
                if ref.get('nome'):
                    pp = upsert_pessoa(cur, ref['nome'])
                    papel = 'pai/mae' if ref in (det.get('pais') or []) else 'padrinho'
                    cur.execute('INSERT INTO evento_pessoa(evento_id, pessoa_id, papel, nome) VALUES (?,?,?,?)',
                                (ev_pk, pp, papel, ref['nome']))

    # ---- canonical eventos.csv (flat)
    ev_csv = os.path.join(ROOT, 'data', 'eventos', 'eventos.csv')
    if os.path.exists(ev_csv):
        with open(ev_csv, encoding='utf-8') as fh:
            for row in csv.DictReader(fh):
                cur.execute('INSERT OR IGNORE INTO eventos(evento_id, tipo, data, data_iso, observacoes) VALUES (?,?,?,?,?)',
                            (row['evento_id'], row['tipo'], row.get('data'), row.get('data_iso'), row.get('notas')))
                ev_pk = cur.execute('SELECT id FROM eventos WHERE evento_id=?', (row['evento_id'],)).fetchone()
                if ev_pk:
                    pk = upsert_pessoa(cur, row.get('pessoa_nome'), pessoa_id=row.get('pessoa_id'))
                    cur.execute('INSERT INTO evento_pessoa(evento_id, pessoa_id, papel, nome, idade) VALUES (?,?,?,?,?)',
                                (ev_pk[0], pk, row['tipo'], row.get('pessoa_nome'), row.get('idade_no_evento')))
                    if row.get('outra_parte'):
                        op = upsert_pessoa(cur, row['outra_parte'])
                        cur.execute('INSERT INTO evento_pessoa(evento_id, pessoa_id, papel, nome) VALUES (?,?,?,?)',
                                    (ev_pk[0], op, 'conjuge', row['outra_parte']))

    for t in ('locais', 'livros', 'registos', 'eventos', 'pessoas', 'evento_pessoa'):
        print(t, cur.execute('SELECT COUNT(*) FROM ' + t).fetchone()[0])
    conn.commit()
    conn.close()
    print('DB written to', DB)


if __name__ == '__main__':
    main()
