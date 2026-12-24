# Italic boundary pass (MAVṬ re-edition)

Work dir: ~/data/mavt-emend. You check one batch file `italic/batches/bNN.md` and write `italic/results/bNN.json`.

## Background
Yamaguchi's 1934 edition of the Madhyāntavibhāgaṭīkā prints his own supplements (text lost in the palm-leaf manuscript,
restored mostly from the Tibetan) in ITALIC type, and what he read on the leaf in UPRIGHT type. The type often changes
inside a word (sāmānyala*kṣaṇaṃ*). The print uses the old transliteration (ç = ś, ṁ = ṃ, ṛi = ṛ, āi = ai, āu = au).
A reader's pencil underlines on the scan mean nothing: ignore them.

Our edition replaces Yamaguchi's supplement in each lacuna by our own reconstruction. Our lacuna spans (the stretch of
Yamaguchi's text that our reconstruction replaces) were found automatically, by placing OCR of each manuscript line in
Yamaguchi's text. They are often a few letters off: they eat letters Yamaguchi read on the leaf, or leave out the first
or last letters of his supplement. When the edition is built, the [[ ]] span is cut out and our reconstruction put in, so
a wrong edge either loses manuscript text or duplicates it.

Each dossier item shows Yamaguchi's text with the italics as an OCR model (Argon) read them, marked ⟪ ⟫, and our span
marked [[ ]]. ¶ is only a segment break of the e-text. The Argon italics are usually right but not always (it sometimes
splits a stretch into pieces or misses a word); THE PRINT DECIDES.

## For each lacuna item
1. Open the edition page: `python3 tools/ypage.py <pdf page>` (whole page) and, to see the type change letter by
   letter, `python3 tools/ypage.py <pdf page> --band <y0> <y1>` (fractions of the page height, e.g. 0.30 0.45). Find the
   place and read exactly where italic begins and ends. If the item is not on that page, try the page before or after.
2. Open the manuscript: the end of the previous line (`crop.py <side> <row> --full`, or `--at <x>` to zoom) and the left
   end of the line (`crop.py <side> <row>`). To read single akṣaras use `crop.py <side> <row> --zoom <x>` (tight,
   enlarged 500 px window of that line only; x from the plain crop's coordinates). Check whether the letters at both edges are on the leaf.
3. Decide the lost stretch. Default: Yamaguchi's italic stretch, since he saw the same leaves; upright letters are
   manuscript text and must stay as Yamaguchi prints them (unless the leaf image clearly shows other letters: then say so
   in `ms_reading`). Depart from his italics only when the manuscript image shows it: letters he italicised that are
   plainly on the leaf (shrink the span) or letters he printed upright that are plainly lost (rare; say why).
   Upright islands inside one lost stretch (Yamaguchi read a few letters between two damaged places) stay as he prints
   them: then give the stretch as two or more pieces.
4. Re-cut our reconstruction to that stretch. Do NOT rewrite its wording inside: only remove what now falls outside the
   stretch, and, where the stretch now begins earlier or ends later than ours, add the missing letters (take
   Yamaguchi's italic letters unless our reconstruction already says something else for that place). Make the junctions
   read as Sanskrit: no doubled or lost letters at the edges, sandhi as in Yamaguchi's upright neighbours.
   Always cut exactly at the established boundary, even when our current span eats a few upright letters that our
   reconstruction happens to restore with the same letters: the edition marks our supplement ⟨ ⟩, so manuscript
   letters must not sit inside it. Then use decision "recut" (built text unchanged, boundary moved). "keep" only when
   our span already matches the established boundary letter for letter.

## For free items (I001...): an italic stretch outside every lacuna of ours
Check on the print that it is italic. Then find the manuscript place (tools/seg.py <segmentnr>, tools/internal.py,
full/lines.json maps MS lines to the Yamaguchi stream: field yg = [start, end) in the letter stream, pieces = OCR) and
say what the leaf shows: lost there (a lacuna our pipeline missed: give side/row and an akṣara estimate), or text on
the leaf (Yamaguchi conjectured against the MS, or emended), or no manuscript leaf for this part, or Argon error.

## Output: italic/results/bNN.json (write atomically: write bNN.json.tmp, then mv)
{"batch": "bNN", "items": [ ... one per dossier item, in order ... ]}
Lacuna item:
{"id": "F0157", "italic_ok": true|false,               // Argon's ⟪ ⟫ match the print?
 "italic_print": "...",                                 // the italic stretch(es) as printed, in modern IAST, " … " between pieces
 "decision": "keep"|"recut"|"trim"|"extend"|"shift"|"split"|"not_lost"|"unclear",
 "pieces": [{"replace": "<exact Yamaguchi text this piece replaces, copied from the dossier without markers>",
             "reconstruction": "<our reconstruction for this piece>"}],
 "ms_reading": "",                                      // only if the leaf shows other letters than Yamaguchi's upright text at an edge
 "basis": "<one or two sentences: what the print and the leaf show at both edges>"}
- "replace" must be an exact substring of the Yamaguchi text in the dossier (copy spaces and daṇḍas too, leave out ¶,
  [[ ]] and ⟪ ⟫), long enough to be unique within ±200 letters. For "keep" give the current [[ ]] text and our current
  reconstruction. For "not_lost" (the whole span is on the leaf / printed upright and readable): pieces = [], and say in
  basis what the leaf shows.
Free item:
{"id": "I001", "italic_ok": true|false, "italic_print": "...", "status": "missed_lacuna"|"ms_text"|"no_leaf"|"argon_error"|"unclear",
 "ms_place": "MAVT_e0xx_y_lz or ''", "aksaras": 0, "basis": "..."}

## The dossier text is not always Yamaguchi's print
The Yamaguchi text in the dossiers is our e-text of his edition, which also contains about 750 emendations by Stanley
(1988) and a few OCR errors. Where the PRINTED wording of the stretch or its edges differs from the dossier text, add
"print_text": "<the printed wording, modern IAST>" to the item (still copy "replace" from the dossier, since that is
what the edition build finds). Otherwise leave print_text out.

Work through every item. Look at the images: a decision without opening the print is not acceptable. Be brief in basis.
Your final message: one line "bNN: n items, keep k, changed c, not_lost x, unclear u".
