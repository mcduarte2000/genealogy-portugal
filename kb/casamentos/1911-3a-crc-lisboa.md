# KB — Modelo de assento de casamento (1911, 3ª CRC de Lisboa, registo civil)

Fonte: Livro de Casamentos nº 001-C (1911), PT/TT/RC/CRCLSB3/002/00001 — páginas iniciais lidas (m0005, m0010).

## Abertura do livro (pág. inicial)

> "Este livro, de que numerator e rubricqui com o meu apelido as primeiras dez folhas e de que numerarei e rubricarei as subsequentes, há de servir para se lavrarem os registos de casamentos na repartição a cargo do conservador do registo civil da [X] bairro da cidade de Lisboa e respetivas peste. Lisboa, 31 de março de 1911." —assinado pelo conservador.

## Fórmula padrão do assento de casamento (1911)

Os campos entre <> são as variáveis; o resto é texto≈fixo que se repete em todos os assentos:

> "Aos <dia> dias de <mês por extenso> de mil <ano por extenso>, nesta Conservatória de Lisboa, <bairro>, perante mim <nome do conservador>, conservador do registo civil de <bairro> bairro da cidade de Lisboa e respetivas peste, compareceram <NOME NOIVO>, de <idade> anos de idade, <estado civil: solteiro/casado/viúvo>, <profissão>, residente no <morada noivo>, filho legítimo de <pai do noivo> e de <mãe do noivo>, natural da freguesia de <naturalidade noivo>, e <NOME NOIVA>, de <idade> anos de idade, <estado civil>, residente <com o nubente / morada da noiva>, filha legítima de <pai da noiva> e de <mãe da noiva>, natural da freguesia de <naturalidade noiva>, e residente na <morada>. Os nubentes afirmaram, perante a lei, ... que de sua livre vontade pretendiam receber o seu casamento segundo o regime de comunhão de bens, fez a leitura dos artigos primeiro, tercero, trigésimo sétimo e trigésimo oitavo do Código de Registo Civil... É para constar lavrei o presente assento que vai ser assinado por todos com excepção da testemunha <X> que não sabe escrever."

Margem esquerda do assento: "Número <número por extenso> — <NOME NOIVO> (<profissão abreviada>) e <NOME NOIVA> (<naturalidade abreviada>)" e, por vezes, menção a documentos: "Filho legítimo de ...; documentos: certidão de batismo de ..., de <data>, ...".

## Variáveis a extrair (prioridade do projeto)

1. número do assento (margem)
2. data do casamento (dia, mês, ano — no início do texto)
3. noivo: nome completo, idade, estado civil, profissão, naturalidade (freguesia/concelho), residência, pais
4. noiva: os mesmos campos
5. padrinhos/testemunhas (assinaturas no fim)
6. ano de nascimento aproximado = ano do casamento − idade

## Notas de leitura

- Anos por extenso: "mil novecentos e onze" = 1911; "mil novecentos e dez" = 1910, etc.
- Meses por extenso: janeiro, fevereiro, março, abril, maio, junho, julho, agosto, setembro, outubro, novembro, dezembro.
- Idades: "vinte e três anos", "dezoito anos", etc.
- Profissões comuns na época: Engenheiro, Comerciante, Proprietário, Carpinteiro, Ourives, Guarda-livros, Militar, Professor, Negociante, Torneiro, etc.
- "natural da freguesia de X" = naturalidade (local de nascimento); quando é só "natural de Lisboa", a naturalidade é Lisboa.

## Variantes de documento dentro do mesmo livro (verificadas no 001-C, 1911)

Nem todas as páginas seguem a fórmula padrão de assento civil. Há 3 tipos intercalados:

1. **Assento de casamento civil (fórmula padrão)** — a maioria (~180 dos 235 assentos do 001-C).
2. **Transcrição de assento paroquial/católico** (~22 no 001-C) — marginal "Nº N — <noivo> e <noiva>" + "Documento: certidão..."; corpo começa "Transcrição de assento de casamento catholico em face da certidão..." ou "Aos ... dias do mez de ... mandei transcrever...". Extrair: nubentes, data do casamento original, paróquia/concelho, pais.
3. **Averbamento / sentenced de divórcio** (~31 + 33 no 001-C) — marginal "Nº N — <nome>" + menção "Visto de folhas...", "Sentença de divórcio"; corpo com o teor do averbamento (ex.: dissolução do casamento por óbito/sentença). Extrair: nomes, data, tipo de averbamento.

Regra de transcrição: identificar o tipo pela marginal e pelo início do texto; não forçar a fórmula civil nos tipos 2–3.
