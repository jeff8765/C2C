ACCEPTED (after fixes, 2026-11-15) - 5 fixes applied by the reviewer through `_work\gen_cn.py` (two numbers, one population gate, two story overlaps) and one line of `_work\verify_cn.py`

# Review of batch CN (the Mind: 9 technologies, 12 ordinary buildings incl. 2 space, 5 World Wonders, 2 National Wonders)

Reviewer: r8-rev-threads-4, 2026-11-15 (lean rules of `DECISIONS_R8.md`). Read: `notes_CN.md` (sources), the
generator's table, the generated XML, `rehome_CN.tsv`; every text on asylums, deafness, blindness and machine minds.
Generator re-run against the final plan (Neurology in the Renaissance, Memory Arts cost column 40: author had
followed). Tools at the end: `verify_cn.py` 0 problems; `validate_r8.py` 0 errors / 0 warnings; `names_r8.py --batch
CN` 0 clashes. Scratch: `content\r8\review\_work\r8-rev-threads-4\peers_CN.txt`.

## Findings

1. FIX (applied) - capstone `BUILDING_HZ_CAPSTONE_MIND` (Montreal Neurological Institute) paid up to +4 per city
   (Neurological Clinic +2 research, Cognitive Therapy Clinic +1 gold +1 research); the live National Wonder ceiling
   is +3. Neurological Clinic now +1 research; summary changed (the strategy says only "earns more").
2. FIX (applied) - `BUILDING_HZ_MODEL_TRAINING_CLUSTER` (ordinary, c98, never obsolete) had +10 percent research: the
   highest live ordinary non-auto Earth building gives +5 percent (Photonic Backbone c109, Unified Field Institute c111,
   Healthcare Megacomplex); the auto-built education levels aside, nothing reaches 10. Now +5 percent (+8 flat, -10 gold
   unchanged).
3. FIX (applied, round-7 finding 9) - York Retreat (+2 health) carried a continuous `iPrereqPopulation 6`; now the
   one-time `ConstructCondition` Greater ATTRIBUTE_POPULATION 5. `verify_cn.py` demanded `iPrereqPopulation` on every
   World Wonder; it now also accepts that form (the change round 7 made to `verify_tm.py`).
4. FIX (applied, story rule) - `TECH_HZ_LANGUAGE_MODELS_PEDIA`: "from 2016 the large translation services moved to
   neural networks" is the anecdote of story `ZG_E07_OVERNIGHT_FLUENT`, one step among several here; dropped.
5. FIX (applied, story rule) - the 2018 trial on human volunteers is story `ZG_E08_MEMORY_CODE`; dropped from
   `TECH_HZ_MEMORY_PROSTHESES_PEDIA` (rats 2011, monkeys 2012-13 and the military programme stay - the prosthesis
   itself is the technology's subject) and from `BUILDING_HZ_MEMORY_CLINIC_PEDIA`.
6. NOTE - tone (brief's close look): the Psychiatry pedia, York Retreat, School for the Deaf, Institut National de Jeunes
   Sourds, Braille Press and Child Guidance Clinic speak of patients, deaf and blind people with respect ("Deaf children
   are not ill"; Milan 1880 and the 2010 apology; Braille's adoption pressed by blind pupils), and the Dix quotation
   indicts the conditions, not the people. AI texts (AI, Language Models, Machine Ethics, Crew Companion, AI Safety
   Institute, Algorithm Audit Office) are sober and dated; facts checked: Bletchley Declaration 1 November 2023 (28
   countries and the EU), US institute within NIST the same month, the UK body renamed AI Security Institute in 2025,
   CIMON on the ISS June 2018 and its successor December 2019.
7. NOTE - names: "AI Safety Institute" is the generic name of a class of public bodies (Japan, Singapore, Canada, Korea
   ...), not one organisation's brand - the British one has since been renamed - so it passes DECISIONS item 2; the
   Montreal Neurological Institute (1934) is a public academic body of long standing. Batch DA may name the AI Safety
   Institute for the machine-mind Filter (`DA_STAGE2_NOTES.md` item 5); its Type is unchanged.
8. NOTE - engine: capstone has `bNeverCapture`, no ObsoleteTech, no replacement, tradition block directly before
   `<MapCategoryTypes>`, counts on Neurological Clinic (3) and Cognitive Therapy Clinic (2), neither obsolete; on
   Cognitive Science, 6th of 9 technologies. Second National Wonder (AI Safety Institute) within the quota.
9. NOTE - re-homes, all earlier and checked: Insane Asylum c69 -> c60 (its dependant, the Psychology Lab, stays later),
   Artificial Intelligence Lab c91 -> c85 (still needs a Computer Network), Natural Language Algorithms c100 -> c98
   (its AND technology keeps it at c100 in practice).
10. NOTE - quotations genuine and correctly attributed: Rhetorica ad Herennium III.16.28 (Caplan), Sherrington's
    "enchanted loom" (Man on His Nature, 1940), Dix's Memorial of 1843, Freud's "royal road" (The Interpretation of
    Dreams), the Dartmouth proposal (1955), Miller's "persecuted by an integer" (1956), Firth (1957), the Bletchley
    Declaration (2023), Berger et al.'s paper title (2011). The AI pedia does not derive AI from its arrow source
    Robotics ("Joined to Robotics, the field made machines that plan" - Shakey). Simonides' fallen hall (ZG E02),
    Anna O. (ZG E05) and Hannah Mills (ZG E04) are not told; Breuer, Tuke and ELIZA appear only as names.
