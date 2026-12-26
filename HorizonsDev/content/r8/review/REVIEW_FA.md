ACCEPTED (after fixes, 2026-11-15 00:55)

Re-check 00:55: findings 3-8 applied in the generated text and XML - Murujuga now has the 1868 massacre with the
Yaburara as the traditional owners, the Dreamtime / The Dreaming sentence, Bon recognised by the Tibetan government
in exile, "the two monasteries in exile"; no "1869" left. Mithraism costs follow the plan's column 40 (four
buildings 280, Carnuntum 1680); Carnuntum's PrereqTech moved from Citizenship to the live `TECH_PAVED_ROADS`
(Classical, enabled) so the two cost checks agree - fine. `verify_fa.py` 0 / 0; `hz_validate.py` the same 66
tool-unknown errors; `names_r8.py` 0 clashes.

First verdict: ACCEPTED WITH FIXES (2026-11-15 00:20; engine clean; one false date and four text corrections; costs to regenerate)

# Review of batch FA - the Dreaming, Bon, Mithraism (reviewer `r8-rev-society`)

Read: `staging\FA\` (religion, building, unit, art-define and Prophet-merge XML, game text, `gen_fa.py`, `verify_fa.py`,
`notes_FA.md`, `techs_FA.tsv`), facts `ENGINE_FACTS_R8_FAITH.md` 1-3, 6.1, 6.3; DLL source; live Shamanism / Shinto /
Tengri entries for comparison (`review\_work\r8-rev-society\relbld.py`, `dumpstaged.py`).

Runs (00:05): `verify_fa.py` -> `verify_fa: 4 errors` - all "iCost 243, rule gives 280" on the Mithraism buildings:
the architect placed the founding techs in `TECH_PLAN_R8.tsv` at 23:43 (Mithraism cost_col 40, not the estimated
36), so this is a stale generation, not a rule break (finding 6). `hz_validate.py` -> `ERRORS: 66` = 63 x
`RELIGION_HZ_*` unknown (the tool has no ReligionInfo kind) + 3 x "no iCost" on the shrines (live shrines have none;
the Great Prophet builds them) - all explained. `validate_r8.py` crashed with a RecursionError in the tool itself (r8-tools-val's file,
not the batch). `names_r8.py --batch FA` -> 0 clashes. My own scan: game text parses, ASCII only, no `%`, no stray
`&`, no double dashes.

## Findings

1. NOTE - engine: correct. File root `_CIV4ReligionInfo.xml` and path `/Civ4ReligionInfo/ReligionInfos/ReligionInfo`
   = the loader (`CvXMLLoadUtilitySet.cpp` 801); TGA 29 / 30 / 31 unique and contiguous with live 0-28 and FB's
   32-34, so the TGA sort (804-807) keeps live indices and nothing is erased by `RemoveTGAFiller`; religions load
   before buildings and units, so every `PrereqReligion` / `ReligionType` resolves after the re-index. Tag order =
   live Shinto. Movie / sound IDs exist (`AS2D_BUILD_SHAMAN(_MOVIE)`, `_SIBERIAN(_MOVIE)`, `_OLYMP(_MOVIE)` all in
   `Audio2DScripts.xml`). Tiers follow the live patterns exactly (Dreaming = Shamanism's base / MONASTERY_II /
   CATHEDRAL_II; Bon and Mithraism = Shinto's TEMPLE / MONASTERY / CATHEDRAL). Missionaries = `UNIT_TENGRI_MISSIONARY`
   copies (UNITAI_MISSIONARY, own religion only, monastery-class prerequisite, FreeUnit). Prophet merge restates
   `FormationType`, the only merge-lost tag `UNIT_PROPHET` has; three installed files (AG, PJ, TY) already merge
   `UNIT_PROPHET`, so several merge files on one unit are a proven case, and FA + FB add two more.
2. NOTE - play: commerces, spread factors and building effects sit inside the live Prehistoric / Ancient / Classical
   range (Bora Ground ~ Shamanistic Temple, Painted Rock Shelter a little weaker than Spirits' Alliance, Bon and
   Mithraic tiers ~ Shinto's). Nothing stronger than its neighbours, nothing invisible to the AI. Old save: the three
   founding techs are new leaves, unknown to everyone, so the religions are foundable; DA's catch-up never grants
   them (PYTHON_SPEC_R8 143). For the coordinator: at 34 / 348 / 970 beakers against the player's 3.25 million a turn,
   whoever researches them first after the install founds them - AIs with overflow research will likely take most of
   the six new religions on the first turn unless the player queues them.
3. BLOCKER (false date) - `TXT_KEY_BUILDING_HZ_MURUJUGA_PEDIA`: the Flying Foam Massacre was February-May **1868**,
   not 1869 (Wikipedia "Flying Foam massacre": "a series of atrocities between February and May 1868"; the 150th
   anniversary was commemorated by the Traditional Owners in 2018, SBS / NITV). Wikipedia's "Murujuga" article has the
   wrong year, which is where 1869 came from.
4. FIX (fact, a living people) - same text: "Five peoples keep the place today: the Yaburara, Ngarluma, Mardudhunera,
   Yindjibarndi and Wong-Goo-Tt-Oo, who took up its care after the Flying Foam Massacre" makes the Yaburara newcomers.
   They are the traditional owners, and they were the people killed in the massacre. Write e.g.: "Its traditional owners
   are the Yaburara, who were killed in great numbers in the Flying Foam Massacre of 1868; since then five peoples,
   the Yaburara, Ngarluma, Mardudhunera, Yindjibarndi and Wong-Goo-Tt-Oo, have cared for it together." The rest of
   Murujuga is right: over a million petroglyphs, some thought older than 45,000 years (hedged as it should be);
   2022 statement at the UN in Geneva, speaker unnamed (a living person); National Heritage List 2007; World Heritage
   July 2025 (47th session).
5. FIX (fact) - `TXT_KEY_TECH_HZ_THE_DREAMING_PEDIA`: "The English words Dreaming and Dreamtime were coined in the 1890s
   by ... Spencer and Gillen" is not accurate for "Dreaming". Gillen first wrote "dream times" in 1896 and Spencer
   took it up (Wikipedia "Dreamtime"). Stanner's own 1953 essay, the source of the quote, says he calls it "what many
   Aborigines call it in English: The Dreaming". Write e.g. "The English word Dreamtime goes back to the
   ethnographer Francis Gillen in 1896 and his colleague Baldwin Spencer; Stanner preferred The Dreaming, the word
   many Aboriginal people themselves used in English, and many today use the words of their own languages." The
   Stanner quotation is verified word for word against the essay's text ("The Dreaming (1953)", Matheson Trust PDF,
   p. 2).
6. FIX (costs) - re-run `gen_fa.py` and `verify_fa.py` now that `TECH_PLAN_R8.tsv` holds the FA rows (Dreaming cost_col
   14, Bon 31, Mithraism 40). The four Mithraism costs move (243 -> 280, Carnuntum 1566 -> 1680).
7. FIX (clarity) - `TXT_KEY_TECH_HZ_BON_PEDIA`: "Bon has had official recognition as a religious tradition of Tibet
   since 1979" does not say who recognised it, and a reader will think of China. It was the Central Tibetan
   Administration in exile (Wikipedia "Bon": representatives went to Dharamshala in 1979, the Dalai Lama advised the
   exile parliament to accept them, and restated their equality in 1987). Write "Since 1979 the Tibetan government in
   exile has recognised Bon with the same rights as the Buddhist schools, which the Dalai Lama restated in 1987".
   The rest checked and right: Olmo Lungring / Tazig, Zhangzhung, the two persecutions as told by Bon sources, Shenchen
   Luga, the Nine Ways, counterclockwise circumambulation, the left-turning yungdrung, about 400,000 followers (2019).
8. FIX (overstated) - `TXT_KEY_BUILDING_HZ_BON_DIALECTIC_SCHOOL_PEDIA`: "they are today the two places in the world
   where it can be earned" is stronger than the source supports (it names them as the two Bon geshe programmes in
   exile). Write "the two monasteries in exile where it can be earned".
9. NOTE - other facts checked and right: corroboree from Dharug garaabara, the 1885 Grand Corroboree at Adelaide Oval;
   bora layout as public sources give it, nothing secret-sacred, no deceased person named; Ubirr and Wandjina;
   fire-stick farming (Jones 1969, the Noongar "cold fire" and the 2019 Darwin Centre data as Wikipedia states them);
   Baiame's Ngunnhu (400 m, Ngemba custodians, SHR 2000, NHL 2005); Menri (1405, Nyamme Sherab Gyaltsen, Dolanji 1967),
   Yeru Wensakha (1072, flood 1386); Mithraism (grades and planets, 15-30 members, Cumont's view rejected since the
   1970s); Carnuntum (11 November 308, Licinius, Constantine as Caesar, altar KHM AS III 123, CIL III 4413 wording);
   San Clemente (c. 200, Arrius Claudianus, found 1867, drained 1914); Capua and Dura-Europos paintings.
   Housesteads and Rudchester both had excavated mithraea (Housesteads 1822 / 1898, Rudchester 1844 / 1953) - the
   notes' UNVERIFIED mark can go. Quotes: Stanner verified (finding 5); the Ma Tri mantra is a liturgical epigraph,
   correctly labelled; the Carnuntum dedication matches the inscription and is labelled "translation ours".
10. NOTE - the Bon glyph (mountain and sun instead of the yungdrung) is the coordinator's decision and the pedia
    explains the real emblem - good.

## What the author must do

Findings 3 (BLOCKER), 4, 5, 7, 8 (texts in `gen_fa.py`), 6 (regenerate against the plan); add the corrected sources to
`notes_FA.md`; re-run `verify_fa.py` to 0 errors.
