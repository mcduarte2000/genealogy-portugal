# KB — Averbamentos de divórcio (1911, 3ª CRC Lisboa)

Os divórcios não têm livro próprio: aparecem como **averbamentos na margem direita** dos assentos de casamento ("Averbamento: Por sentenced de <dia> de <mês> de <ano>, proferida no juizo de direito da <vara> vara cível da comarca de Lisboa, cartório do <nº> ofício, foi decretado o divorcio definitivo... transitada em <data>... Documento: uma sentence. flaco nº X / Lisboa <data> / O conservador|ajudante").

Variáveis a extrair: data da sentença, vara/juízo, fundamento (artigo do decreto de 3.11.1910), data do trânsito em julgado, nº do flaco, conservador. No modelo de dados estes averbamentos geram um evento do tipo `divorcio` (registo_id + "-DIV") ligado ao mesmo livro/folio.
