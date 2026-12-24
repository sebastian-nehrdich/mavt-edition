# Madhyāntavibhāgaṭīkā: a working edition with apparatus

A reading edition of Sthiramati's Madhyāntavibhāgaṭīkā with an apparatus, as HTML and TEI.

- **Read it:** `index.html` (served by GitHub Pages).
- **TEI:** `tei/mavt-edition.tei.xml`, valid against `tei_all`.
- **Plain text:** `etext/mavt-edition.txt`.

Work in progress. This edition is a pilot for a new kind of dynamic digital text that we will host on [dharmamitra.org](https://dharmamitra.org) in the future. It was made possible by the search and database system of dharmamitra.org, its multilingual parallel data and its primary-text search. Review pending: no editor has checked the entries yet.

## Base text

Susumu Yamaguchi (ed.), *Sthiramati: Madhyāntavibhāgaṭīkā*, Nagoya 1934, with his page numbers. The e-text was compared with two new OCRs of the print and corrected on the printed page wherever they disagree with it. Full references for all sources are in `sources.html`.

## Apparatus

- **Lacunae.** The only manuscript (National Archives, Kathmandu, no. 5-233, NGMPP reel A 38/10) has lost the edges of most lines. Yamaguchi prints his supplements in italics. The extent of every lacuna follows his italics, checked on the printed page and on the leaf. AI agents compared each supplement with the Tibetan translation (Derge no. 4032), Vasubandhu's Bhāṣya, the kārikās and wordings attested in the Sanskrit corpus, and kept Yamaguchi's text unless the evidence pointed elsewhere. Each note gives the Tibetan, the attestations and the argument, with links to every cited passage in DharmaNexus.
- **Readings.** Places where the leaf shows Yamaguchi's text to be wrong, checked on the leaf image.
- **Stanley.** The emendations of Richard Stanley's thesis (1988), with his notes. Those that passed a check against the wording of his note are in the text, the others are given as proposals.

The editorial principles are stated in full at the top of the HTML edition and in the TEI header (`editorialDecl`).

## Repository

| Path | Contents |
|---|---|
| `index.html`, `stats.html`, `sources.html`, `data/` | the HTML edition, its statistics and its sources with full references |
| `data/mavt_edition.json`, `data/apparatus.json` | the text segment by segment, with Yamaguchi's printed text beside it, and every note |
| `tei/`, `etext/` | the TEI file and a plain text |
| `crops/` | the manuscript crops shown in the notes |
| `sources/agents/` | the agents' reconstructions and readings, one file per two leaf sides (`thesis-sides/` = the sides of chapter 4 read from a diplomatic transcription) |
| `sources/boundaries/` | the check of every lacuna boundary against Yamaguchi's italics and the leaf |
| `sources/missed/` | reconstructions of the lacunae that the first pass had missed |
| `sources/print-check/` | every place where the e-text was checked against the printed page |
| `sources/stanley/` | Stanley's notes as located in the text |
| `pipeline/` | the scripts and the briefs the agents worked from |

The notes show small crops of the microfilm of the manuscript, at the place each note discusses, by courtesy of the National Archives, Kathmandu (NAK 5-233, NGMPP A 38/10). They are given for scholarly reference only. If you hold rights in these images and want them removed, please open an issue.

The pipeline reads local copies of the manuscript images, the print scan, the OCRs and the corpus indexes. Apart from the crops these are not part of this repository.

Made with MITRA (DharmaMitra).
