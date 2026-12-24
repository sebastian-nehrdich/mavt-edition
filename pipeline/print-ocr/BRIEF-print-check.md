# Letter check of our Yamaguchi e-text against the print

Work dir ~/data/mavt-emend. You check one batch `lettercheck/batches/cNN.md` and write `lettercheck/results/cNN.json`.

Our base text is an e-text of Yamaguchi's 1934 edition of the Madhyāntavibhāgaṭīkā (modern IAST: ś for his ç, ṃ for ṁ, ṛ for
ṛi, ai/au for āi/āu). Two new OCRs of the print (Argon, MITRA) disagree with it at each place listed. Places explained by
Stanley's emendations or Yamaguchi's corrigenda were already removed: every place here should be the plain question
"what does the print say?".

For each place: open the page (`python3 tools/ypage.py <pdf page>`, and `--band <y0> <y1>` enlarged to read single letters),
find the words of the context, and read the letters at «» as PRINTED. Ignore the reader's pencil marks. Printed misprints
are kept as printed (say so in note): we record the print, we do not correct Yamaguchi here.
Word-final ṃ against m (yam indriya / yaṃ indriya) and anusvāra against a nasal (chaṃda / chanda) count: give what is printed.

Output `lettercheck/results/cNN.json` (write .tmp, then mv):
{"batch": "cNN", "items": [{"id": "P0076", "print": "<the printed word(s) around «», modern IAST, spaced as printed>",
  "base_words": "<the same words as in our base text>", "verdict": "base_ok"|"base_wrong"|"unclear",
  "note": "<short; e.g. 'misprint in the print', 'pencil mark', 'Argon read the line below'>"}]}
"print" and "base_words" must cover the same stretch (the whole word or words containing «»), so that base_words can
be replaced by print in our text. Copy base_words exactly from the dossier (without « »).
Final message: one line "cNN: n places, base_ok a, base_wrong b, unclear u".
