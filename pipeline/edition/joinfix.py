"""Repairs at junctions where an MS-reading note (Job B) and a lacuna supplement were made independently
(found 2026-12-25 before the DharmaNexus update): the reading quoted the leaf diplomatically, with the lost part in
brackets or parentheses ('kecid vi[...]', '[sarvaśū]nyatā', '(grā)hyagrāhaka'), or ran past its Yamaguchi span, so that
letters came out twice or an editorial aside got into the text. Each entry: segment, marked text as built (# = a note
marker), repaired text. exec'd by build_edition.py after the text is assembled."""
JOINFIX = [
 (84,  "⟦dṛṣṭabhūminiḥśaṅkāśvadhā(vanavan nānyatheti)⟧#ha⟨navan nānyatheti", "⟦dṛṣṭabhūminiḥśaṅkāśvadhā⟧#⟨vanavan nānyatheti"),
 (85,  "śāstraśarīraṃ⟩# samāp⟦(śāstraśarīra)samāptyarthaḥ |⟧", "śāstraśarīra⟩#⟦samāptyarthaḥ |⟧"),
 (161, "⟦kecid vi[...]⟧#⟨d vipratipannā", "⟦kecid vi⟧#⟨pratipannā"),
 (286, "āviṣkṛtā (= °abhiprāyatā āviṣkṛtā) bhavati⟧", "āviṣkṛtā bhavati⟧"),
 (290, "⟦vāsyārambhaḥ (vā 'syārambhaḥ)⟧", "⟦vāsyārambhaḥ⟧"),
 (328, "⟦[na jñā]yate⟧", "⟦yate⟧"),
 (744, "[ahetupratyayatvāt |] upabhogo", "ahetupratyayatvāt | upabhogo"),
 (999, "#yatāyāḥ sa⟦[sarvaśū]nyatāprabhedavyāpakatvāt⟧#", "#⟦yatāprabhedavyāpakatvāt⟧#"),
 (1171, "⟦mārgo nirvāṇa(ṃ ca)⟧", "⟦mārgo nirvāṇaṃ ca⟧"),
 (1177, "sattva(rthaṃ)⟧", "sattvārthaṃ⟧"),
 (1183, "a⟩#⟦(ity a)to nirupadhiśeṣe", "a⟩#⟦to nirupadhiśeṣe"),
 (1204, "⟦tasmāc chūnya[...]⟧#nocyate |", "tasmād vibhāva#nocyate |"),
 (1496, "uccheda⟩#⟦[ucchedadṛ]ṣṭir", "uccheda⟩#⟦dṛṣṭir"),
 (1725, "⟦bodhiḥ (?)⟧#rmalatathatā |", "⟦bodhiḥ⟧# |"),
 (1888, "anyatama⟩# vaikalyād⟦vaikalyād bhāvanayā", "anyatama⟩# ⟦vaikalyād bhāvanayā"),
 (2081, "anena pra⟩#tivedhaḥ pra⟦[pra]tivedhaḥ", "anena pra⟩#⟦tivedhaḥ"),
 (2086, "daśabal[atvāya]⟧#pariśodhitatvād yāvad daśabala⟨tvāya", "daśabala⟧#⟨tvāya"),
 (2136, "⟦sarvabodhipākṣikadha[rmottarottara...]⟧#adharm⟨ottarottara", "⟦sarvabodhipākṣikadharm⟧#⟨ottarottara"),
 (2322, "pravartate | [3-4 illegible akṣaras] sa svarūpābhāvāt", "pravartate | sa svarūpābhāvāt"),
 (2467, "viśeṣa⟧#yor viśeṣa ⟨ity eke", "viśeṣa⟧# ⟨ity eke"),
 (2521, "grā⟩#hyagrāha⟦(grā)hyagrāhakarūpābhyām", "grā⟩#⟦hyagrāhakarūpābhyām"),
 (2532, "malaśāntis tath(atety ucyate)⟧#atety ucyate |", "malaśāntis tath⟧#atety ucyate |"),
 (2551, "āśrayapari(vṛttitaś ca)⟧#yapari⟨vṛttitaś ca |⟩", "āśrayapari⟧#⟨vṛttitaś ca |⟩"),
 (2566, "⟦audārika(sūkṣmatattvaṃ punar iti)⟧#sūkṣmatattvam", "⟦audārikasūkṣmatattvaṃ punar iti⟧#"),
 (2657, "pramāṇatrayāvirodhena<ity arthaḥ> |", "pramāṇatrayāvirodhenety arthaḥ |"),
 (3046, "hetutvakalpa(nād hetusamāropaḥ)⟧#⟨nād hetusamāropaḥ", "hetutvakalpa⟧#⟨nād hetusamāropaḥ"),
 (3091, "eva ga⟦[gantā]ro bhavanti", "eva ⟦gantāro bhavanti"),
 (3173, "saty api gandharvā⟧# gandharvādīnāṃ tatrādhipatyam | saty api gandharvādau ⟨", "saty api gandharvā⟧#dau ⟨"),
 (3855, "⟨sakaraṇīyāva⟩#⟦(sakaraṇīyāva)stheti", "⟨sakaraṇīyāva⟩#⟦stheti"),
 (3949, "⟦kuśala<mūla>pu-⟧#śalamūlapu⟨ṣṭir", "⟦kuśalamūlapu⟧#⟨ṣṭir"),
 (4074, "nāsmā[d uttaram astīty]⟧#⟨d uttaram", "nāsmā⟧#⟨d uttaram"),
 (4197, "prārthanātmakatvā(t)⟧#t ⟨|", "prārthanātmakatvā⟧#t ⟨|"),
 (4314, "⟦kliṣṭasamādhipratyupasthānāt⟧#⟨pasthānāt |⟩", "⟦kliṣṭasamādhipratyu⟧#⟨pasthānāt |⟩"),
 (3538, "'saṃmoṣa i⟧# i⟨ti vistaraḥ", "'saṃmoṣa i⟧#⟨ti vistaraḥ"),
 (4456, "iti gṛ⟧# gṛ⟨hyate", "iti gṛ⟧#⟨hyate"),
 (4589, "śiṣṭāni va[jrapadāni]⟧", "śiṣṭāni vajrapadāni⟧"),
 (4873, "bhrām⟦[bh]rāmyante", "⟦bhrāmyante"),
]
# readings whose leaf text is not put in the text (the continuation is lost): lemma = Yamaguchi, note says why
JF_KEEP_YG = {1204: "Not in the text: the leaf reads 'tasmāc chūnya-' before it breaks off, and the lost continuation is not known, so Yamaguchi's wording is kept."}
def jf_apply(segs, YG):
    import re as _re
    idx = {s["segmentnr"]: i for i, s in enumerate(YG)}; touched = set(); keep_yg = set()
    for k, old, new in JOINFIX:
        i = idx[f"SA_T06_sthmavtyg:{k}"]
        pat = _re.escape(old).replace("\\#", "#").replace("#", r"(\[\^\d+\])")
        m = list(_re.finditer(pat, segs[i])); assert len(m) == 1, (k, old, len(m), segs[i][:300])
        g = iter(m[0].groups()); rep = _re.sub("#", lambda _: next(g), new)
        segs[i] = segs[i][:m[0].start()] + rep + segs[i][m[0].end():]
        ns = [int(x) for x in _re.findall(r"\[\^(\d+)\]", rep)]; touched.update(ns)
        if k in JF_KEEP_YG: keep_yg.update((n, k) for n in ns)
    return touched, keep_yg
def jf_clean_lem(s):
    import re as _re
    s = _re.sub(r"\s*\(=[^)]*\)|\s*\(\?\)|\[\.\.\.\]|\.\.\.|\s*\[\d+-\d+ illegible akṣaras\]|\s*\(vā 'syārambhaḥ\)", "", s)
    s = s.replace("sattva(rthaṃ)", "sattvārthaṃ").replace("virodhena<ity", "virodhenety")
    s = _re.sub(r"[\[\]()<>]", "", s)
    return _re.sub(r"-$", "", s.strip())
