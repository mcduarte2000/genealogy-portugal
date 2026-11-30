# Source: Digitarq (DGLAB / ANTT) — digitized books of the Torre do Tombo

Main platform for the digitized books of the **Arquivo Nacional da Torre do Tombo (ANTT)** and the whole DGLAB archive network.

## URLs and patterns

| What | URL pattern | Example |
|---|---|---|
| Search | `https://digitarq.arquivos.pt/search?isAdvancedSearch=true&objType=DOCUMENT` | — |
| Help | `https://digitarq.arquivos.pt/help` | — |
| Document details (numeric id) | `/details?id=<id>` | `https://digitarq.arquivos.pt/details?id=7657035` |
| Document details (uuid) | `/documentDetails/<uuid>` (EN: `/en/documentDetails/<uuid>`) | 3ª CRC Lisboa: `https://digitarq.arquivos.pt/documentDetails/b5e5d7429a5842abb0d777330b96d51b` |
| Image viewer | `/viewer?id=<id>` | `https://digitarq.arquivos.pt/viewer?id=7657097` |
| Single image | `/fileViewer/<uuid>?isRepresentation=false&selectedFile=<fileId>&fileType=IMAGE` | — |

## Reference codes (código de referência)

Format `PT/TT/<fundo>/<subfundo>/...`:

- Civil registry of Lisbon, 3rd office: `PT/TT/RC/CRCLSB3/002/0167-C`
  - `PT/TT` = Portugal / Torre do Tombo (ANTT)
  - `RC` = Registo Civil
  - `CRCLSB3` = Conservatória do Registo Civil de Lisboa, 3ª
  - `002` = série "Livros de registo de casamentos"
  - last segment = livro nº
- Image file names mirror the code: `PT-TT-RC-CRCLSB3-002-00176_m0001.tif`

## Fetching images programmatically (digilib / IIPImage)

Digitarq viewers are served by digilib/IIPImage. Verified via Context7 (IIPImage docs):

- **IIIF Image API:** `{server}/iiif/{identifier}/full/full/0/default.jpg` — segments: `region / size / rotation / quality / format` (e.g. `.../full/1024,/0/default.jpg`, `.../pct:10,10,50,50/full/0/gray.jpg`)
- **IIP protocol:** `{server}/?FIF=<path>&WID=<width>&CVT=JPEG` (add `&ROT=`, `&SPC=`, etc.); `MET` command returns image metadata (width/height per resolution)
- digilib also exposes a `Manifester` servlet generating IIIF Presentation API v2/v3 manifests for a whole directory of images (usable with Mirador/UV)

## Workflow tip

Search by código de referência or by conservatória → open the document → the viewer lists the image files (`_m0001.tif`, `_m0002.tif`, … = folios) → read folio by folio.
