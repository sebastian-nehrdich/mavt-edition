# Brief: lacunae the first pass missed (Madhyāntavibhāgaṭīkā, NGMPP A 38/10)

You are a philologist. Each lacuna in your dossier is a stretch the manuscript has lost that our first pass did not
treat (mostly on leaves or lines it could not place). Yamaguchi's supplement for it is marked ⟪ ⟫ in the dossier.
There is only Job A. The preserved text around ⟪ ⟫ is fixed: your reconstruction replaces exactly the ⟪ ⟫ stretch.

## Job A: the lacunae

The left end of most lines of the leaf is broken off, about 15–45 akṣaras per line. Yamaguchi filled each lacuna with
his own Sanskrit, mostly retranslated from the Tibetan translation (D4032). His supplements are often poor: wrong
technical terms, constructions that do not match the Tibetan, wordings that are not Sthiramati's, or the wrong length.

For **every** lacuna in your dossier, give the best Sanskrit you can, and keep Yamaguchi's text where it is right.

How to get there:
1. Read the Tibetan for the place closely (`tools/tib.py`). Decide which Tibetan words fall into the lost stretch: the
   preserved text before and after the lacuna must join up with your supplement into continuous Sanskrit.
2. Find how these Tibetan wordings render Sanskrit **elsewhere in the canon**. This is the heart of the method: a
   rendering attested in other texts beats a retranslation from your own knowledge.
   - `tools/bosa.py "<wylie>"` gives Tibetan/Sanskrit sentence pairs where the Tibetan has this wording; add
     `--sa "<regex>"` to test a Sanskrit candidate against it.
   - `tools/dict.py --lang bo "<wylie headword>"` gives the MITRA dictionary's attested Sanskrit equivalents with counts.
   - `tools/primary.py "<tibetan sentence>"` is DharmaMitra's semantic search into the Sanskrit corpus: it finds
     Sanskrit passages that say the same thing.
   - `tools/sa.py "<regex>"` (or `--loose "phrase"`) checks that a Sanskrit wording or collocation actually exists, and how
     other authors (Asaṅga, Vasubandhu, Sthiramati's other works, Yaśomitra, the Abhidharmasamuccaya and its
     bhāṣya, the Śrāvakabhūmi, ...) phrase the same doctrine.
3. **Quotations.** The ṭīkā comments on Vasubandhu's Madhyāntavibhāgabhāṣya and the kārikās (`--file SA_T06_vmvkbh_u`).
   Where the lost stretch quotes the bhāṣya or a kārikā (pratīka, `ityādi`, `iti`), restore the quoted words exactly from
   the bhāṣya. The same holds for sūtra quotations and for standard lists (smṛtyupasthāna, samyakprahāṇa, ṛddhipāda,
   indriya, bala, bodhyaṅga, mārgāṅga) that are attested elsewhere.
4. **Length.** The dossier gives the size measured on the image (±4 akṣaras; the text margin lies outside the photograph and is estimated per side, so the size is rough). Open the crop (`tools/crop.py`, then the
   Read tool) to check it yourself. Your supplement should fit the space. If the best wording is clearly shorter or
   longer than the space, say so: the size is evidence, not a straitjacket.
5. **Joins.** The lost stretch starts and ends inside running text. The dossier shows both junctions around ⟪ ⟫.
   The letters on the leaf are fixed, and your first and last words must join them into real words exactly as
   Yamaguchi's first and last pieces do. Do not drop, shorten or reword these junction pieces unless you change that very
   word on purpose, and then say why in the rationale. In round 1 most losses came from mangled junctions
   (`āpi vedanā` turned into `vedanāpi`, an opening `īti` or `to 'pi` dropped).
6. **Change only what the evidence asks for.** Keep Yamaguchi's wording wherever it is good Sanskrit, fits the Tibetan
   and the space. Rewrite only where the Tibetan, an attested rendering, a bhāṣya/kārikā quotation, the doctrine or the
   size speaks against him. Do not polish: a synonym or a reordering without such evidence is not an improvement.
   For each change you make, the rationale must name the evidence (the Tibetan word, the attestation, the quotation).
7. Sthiramati's own idiom: the preserved parts of the ṭīkā are the best guide (`tools/yg.py`), but Yamaguchi's text
   contains his supplements unmarked, so a parallel from inside the ṭīkā counts only if it lies in a preserved stretch
   (check the dossier, or say you could not check).

8. **Caution flags.** Where the dossier says an OCR piece at the break could not be placed, part of the "lost" stretch may be
   on the leaf. Open the crop and read what is there before you reconstruct; report preserved letters you read in the
   rationale and build your supplement around them.
9. **No lacuna.** If the image shows the line is complete at the left (no break) and Yamaguchi's text there is simply what
   the leaf reads, say so: `"vs_yamaguchi": "same"`, `"confidence": "certain"`, and "leaf intact here" in the rationale.

## Hard rules

- Work from the cwd `~/data/mavt-emend`. Use only your dossier, the tools in `tools/`, and the images under
  `/mnt2/data/sanskrit-manuscripts/madhyantavibhagatika/folios/`. **Do not open or search any other file or
  directory**: not `~/data/mavt-ch4/`, not `~/data/dharmanexus*`, not `lacunae.json`, not `lines_placed.json`, not anything under `full/`, not `italic/` except your dossier `italic/missed/dossiers/<chunk>.md`, not
  `index/` directly (only through the tools), not `/mnt2/data/sanskrit-manuscripts/madhyantavibhagatika/` other
  than `folios/`, not `results/`, not the `results_full/` files of other chunks, not `results_r1/`, `dossiers_r1/` or any `*.r1.json`. Other editions of the ṭīkā (Pandeya, Yamaguchi's printed
  footnotes, modern studies, theses) are off limits: the new text must rest on the manuscript, the Tibetan and
  attested Sanskrit only, so that it can later be compared with them. No web access.
- Your knowledge of Sanskrit, Yogācāra, Tibetan is welcome; your memory of specific modern editions' readings is not
  evidence.
- Report what each witness actually shows. Do not invent attestations: cite the segment ids the tools gave you.

## Output

Write `italic/missed/results/<chunk>.json` (write .tmp, then mv):
{"chunk": "<chunk>", "lacunae": [{"id": "I001",
  "replace": "<Yamaguchi's text of the ⟪ ⟫ stretch, copied exactly from the dossier without the markers>",
  "reconstruction": "...", "aksaras": 0, "vs_yamaguchi": "same | small changes | rewritten", "confidence": "certain | probable | possible",
  "tibetan": "...", "attestations": [{"seg": "...", "shows": "..."}], "quotation": "", "size": "...", "rationale": "..."}],
 "notes": ""}
Final message: one line "<chunk>: n lacunae, same s, changed c".
