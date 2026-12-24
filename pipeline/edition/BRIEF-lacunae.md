# Brief: a better text of Sthiramati's Madhyāntavibhāgaṭīkā from the manuscript and the Tibetan

You are a philologist working on two manuscript sides of the Madhyāntavibhāgaṭīkā (NGMPP A 38/10, the only
manuscript). The standard text is Yamaguchi's edition (1934). You have two jobs.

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
5. **Joins.** The lost stretch starts and ends inside running text. The dossier shows both junctions ("Joins (fixed)").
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

## Job B: Yamaguchi's readings of the preserved text

Yamaguchi also prints readings that contradict the manuscript, or that the manuscript and the Tibetan show to be wrong.
**The MS text in your dossier is machine OCR, not a transcription**: two models, about 10% of letters wrong, both trained
on Yamaguchi's text for most sides, so they lean towards him. The dossier lists only the places where both OCR readings
agree with each other against Yamaguchi. Many of these are still OCR errors, or orthography that does not count
(gemination rmm/rm, ddh/dh, ttv/tv, anusvāra vs class nasal, b/v, ś/s, ṣ/s scribal slips, sandhi spelling, punctuation and
spacing). **Record a reading only after you have looked at the image** (`tools/crop.py <side> <line> --at <x>`, a 1000 px
window at full resolution) and say what you see. Record a place when:
- Yamaguchi's reading is a misreading of the manuscript and the manuscript's reading is better or equally good
  (prefer the manuscript then);
- the manuscript and Yamaguchi agree, or differ, but both are wrong and an emendation is needed (Tibetan, grammar,
  the bhāṣya, a parallel);
- Yamaguchi adds words that are not on the leaf and are not needed, or leaves out words that the leaf has;
- Yamaguchi's word division or punctuation gives the wrong sense.
You need not check every line of the leaf against the image: concentrate on the listed places that make a difference in
sense, and on places where the Tibetan disagrees with Yamaguchi's text.

## Hard rules

- Work from the cwd `~/data/mavt-emend`. Use only your dossier, the tools in `tools/`, and the images under
  `/mnt2/data/sanskrit-manuscripts/madhyantavibhagatika/folios/`. **Do not open or search any other file or
  directory**: not `~/data/mavt-ch4/`, not `~/data/dharmanexus*`, not `lacunae.json`, not `lines_placed.json`, not anything under `full/` except your dossier `full/dossiers/<chunk>.md`, not
  `index/` directly (only through the tools), not `/mnt2/data/sanskrit-manuscripts/madhyantavibhagatika/` other
  than `folios/`, not `results/`, not the `results_full/` files of other chunks, not `results_r1/`, `dossiers_r1/` or any `*.r1.json`. Other editions of the ṭīkā (Pandeya, Yamaguchi's printed
  footnotes, modern studies, theses) are off limits: the new text must rest on the manuscript, the Tibetan and
  attested Sanskrit only, so that it can later be compared with them. No web access.
- Your knowledge of Sanskrit, Yogācāra, Tibetan is welcome; your memory of specific modern editions' readings is not
  evidence.
- Report what each witness actually shows. Do not invent attestations: cite the segment ids the tools gave you.

## Output

Write `results_full/<chunk>.json`:

```json
{
  "chunk": "<chunk>",
  "lacunae": [
    {
      "id": "F0001",
      "reconstruction": "your Sanskrit for the whole lost stretch (IAST, normal spacing), so that before + it + after reads on",
      "aksaras": 30,
      "vs_yamaguchi": "same | small changes | rewritten",
      "confidence": "certain | probable | possible",
      "tibetan": "the Tibetan words this stretch renders (Wylie, with D4032 segment id)",
      "attestations": [{"seg": "SA_…:123 or BO_…<>SA_…", "shows": "e.g. 'mngon par yid ches pa' = abhisaṃpratyaya"}],
      "quotation": "bhāṣya/kārikā/sūtra source if the stretch quotes one, else ''",
      "size": "image says ~N; mine N; comment if it does not fit",
      "rationale": "2-4 sentences: what is wrong with Yamaguchi (if anything) and why yours is better"
    }
  ],
  "readings": [
    {
      "line": "MAVT_e030_1_l3",
      "yamaguchi": "exact string from Yamaguchi's text in the dossier (enough words to be unique)",
      "ms": "what the leaf shows (say if you looked at the image)",
      "proposed": "the improved text for the same stretch",
      "basis": "manuscript | emendation | manuscript+emendation",
      "type": "misreading | wrong word | form | omission | addition | word division | punctuation",
      "confidence": "certain | probable | possible",
      "tibetan": "...",
      "rationale": "1-3 sentences"
    }
  ],
  "notes": "anything the editor should know (illegible places, alignment problems of the Tibetan)"
}
```

Before you finish, run `python3 tools/check.py --full <chunk>`. It prints every reconstruction between the two
fixed junctions, the akṣara count against the image, and warnings where your first or last piece differs from
Yamaguchi's or the size is far off. Fix each warning, or justify it in the rationale.

Then reply with one line: number of lacunae rewritten / changed / kept, and number of readings.
