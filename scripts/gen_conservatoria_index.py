#!/usr/bin/env python3
"""gen_conservatoria_index.py — Generate the per-conservatória section index pages
(casamentos.md / nascimentos.md / obitos.md) from the tombo.pt crawl data.

Columns: Livros | Datas | Imagens | Assent. | Digitarq
- Livros links to livros/<slug>/livro.md when that book has been transcribed
  (folder exists), otherwise plain text.
- Imagens/Assent. are filled from scratch/stats.json when the book was digitalized.
- Digitarq column links to the fileViewer URL captured from tombo.pt.

Usage:
  python3 scripts/gen_conservatoria_index.py --tombo-raw /tmp/tombo-raw/lsb.json \
      --ref-prefix PT/TT/RC/CRCLSB3 --slug-prefix 3a-crc-lisboa \
      --outdir data/paroquiais/lisboa/03a-conservatoria-do-registo-civil-de-lisboa
"""
import argparse, json, os, re

SERIES = [  # (tipo folder, tombo serie, main série code, transcr. série code, suffix)
    ("casamentos", "casamentos", "002", "005", "C"),
    ("batismos", "nascimentos", "001", "004", "N"),
    ("obitos", "óbitos", "003", "006", "O"),
]


def livro_label(num, suffix):
    return f"{int(num):03d}-{suffix}"


def slug_for(label, year, slug_prefix):
    return f"{label.lower()}-{slug_prefix}-{year}"


# Notas ao nível do livro (coluna Observações do índice), em português.
OBSERVACOES = {
    "001-C": "A numeração dos assentos de casamento civil tem saltos (ex.: ao nº 50 segue-se o nº 61); pelo meio há páginas com transcrições de assentos paroquiais e certidões (numeração de página própria), integradas na secção Transcrições do livro.",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tombo-raw", required=True, help="raw JSON of one /m/ page (e.g. /tmp/tombo-raw/lsb.json)")
    ap.add_argument("--ref-prefix", required=True, help="e.g. PT/TT/RC/CRCLSB3")
    ap.add_argument("--slug-prefix", required=True, help="e.g. 3a-crc-lisboa")
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--stats", default="scratch/stats.json", help="optional {livro_label: {imagens, assentamentos}}")
    args = ap.parse_args()

    data = json.load(open(args.tombo_raw, encoding="utf-8"))
    stats = {}
    if os.path.exists(args.stats):
        stats = json.load(open(args.stats, encoding="utf-8"))
    os.makedirs(args.outdir, exist_ok=True)

    books = [b for b in data["livros"] if b["codigo_referencia"].startswith(args.ref_prefix + "/")]

    for tipo, serie, main_code, transc_code, suffix in SERIES:
        fname = os.path.join(tipo, "index.md")
        rows = [b for b in books if b["serie"] == serie]
        main_rows = sorted([b for b in rows if b["codigo_referencia"].split("/")[4] == main_code],
                           key=lambda b: int(b["codigo_referencia"].split("/")[5]))
        transc_rows = sorted([b for b in rows if b["codigo_referencia"].split("/")[4] == transc_code],
                             key=lambda b: int(b["codigo_referencia"].split("/")[5]))

        def emit(bs, transcr=False):
            out = []
            for b in bs:
                parts = b["codigo_referencia"].split("/")
                num = parts[5]
                label = livro_label(num, suffix)
                year = (b["datas"] or "").split("–")[0].strip()[:4] or ""
                slug = slug_for(label, year, args.slug_prefix)
                livro_path = f"livros/{slug}/livro.md"
                cell = f"[{label}]({livro_path})" if os.path.exists(os.path.join(args.outdir, livro_path)) else label
                st = stats.get(label, {})
                obs = OBSERVACOES.get(label, "")
                out.append(f"| {cell} | {b['datas']} | {st.get('imagens','')} | {st.get('assentamentos','')} | [Digitarq]({b['url_digitarq']}) | {obs} |")
            return out

        lines = [f"# {serie.capitalize()} — {data['concelho']} — página da entidade (conservatória/freguesia)",
                 "",
                 "Livros com link Digitarq, Datas, Imagens (nº de imagens/PDFs) e Assent. (nº de registos). Livros já transcritos têm pasta em `livros/<slug>/` com o índice do livro.",
                 "",
                 "| Livros | Datas | Imagens | Assent. | Digitarq | Observações |",
                 "|---|---|---|---|---|---|"]
        lines += emit(main_rows)
        if transc_rows:
            lines += ["", f"## Transcrições ({serie})", "",
                      "| Livros | Datas | Imagens | Assent. | Digitarq | Observações |",
                      "|---|---|---|---|---|---|"]
            lines += emit(transc_rows, transcr=True)
        outpath = os.path.join(args.outdir, fname)
        os.makedirs(os.path.dirname(outpath), exist_ok=True)
        with open(outpath, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        print(f"{fname}: {len(main_rows)} livros principais, {len(transc_rows)} transcrições")


if __name__ == "__main__":
    main()
