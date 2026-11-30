# Source: NÓS Portugueses (nosportugueses.pt)

Community index of Portuguese parish and civil records. Used here as the **reference style** for person pages and as cross-reference links on every record.

## Page types

| Type | URL pattern | Example |
|---|---|---|
| Person (nome) | `https://nosportugueses.pt/pt/nome/<id>/<slug>` | [Liberdade das Dores Paulo](https://nosportugueses.pt/pt/nome/3330101/liberdade-das-dores-paulo) |
| Surname (apelido) | `/pt/apelido/<id>/<slug>` | [Cunha](https://nosportugueses.pt/pt/apelido/16/cunha) |
| Place — civil (locais) | `/pt/locais/<id>/<slug>` | [Lisboa](https://nosportugueses.pt/pt/locais/174/lisboa) |
| Place — parish (paroquiais) | `/pt/paroquiais/<id>/<slug>` | [3ª CRC Lisboa](https://nosportugueses.pt/pt/paroquiais/15003/3a-conservatoria-do-registo-civil-de-lisboa) |
| Book index (livro) | `/pt/livro/<id>` | [Livro 167-C = Casamentos 1943, 3ª CRC Lisboa](https://nosportugueses.pt/pt/livro/518223) |

Note: full book contents on nosportugueses.pt are exclusive to AATT members; the metadata (book title, conservatória, year range) is public. The **images** themselves are read on Digitarq.

## Person page style (template used in this repo)

```markdown
# Alberto Cunha

* c. 1918

* [Apelido](https://nosportugueses.pt/pt/apelido/16/cunha)

## Casamentos

1. [Lisboa](...), [3ª Conservatória do Registo Civil de Lisboa](...), 26.12.1943, com c. 26 anos

   [Liberdade das Dores Paulo c. 1918](...)

## Informação sobre Casamentos

1. [Lisboa](paroquiais), [3ª Conservatória...](paroquiais), 26.12.1943, [Livro 167-C](https://nosportugueses.pt/pt/livro/518223), Folio 1051
```
