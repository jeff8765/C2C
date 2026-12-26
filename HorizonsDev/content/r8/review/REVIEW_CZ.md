ACCEPTED (after fixes, 2026-11-15) - 5 text fixes applied by the reviewer through `_work\gen_cz.py`; no engine or balance change needed

# Review of batch CZ (the Beast: 7 technologies, 9 ordinary buildings incl. 2 Mars / Moon, 4 World Wonders, capstone)

Reviewer: r8-rev-threads-4, 2026-11-15 (lean rules of `DECISIONS_R8.md`: fixes applied by the reviewer, one pass).
Read: `notes_CZ.md`, `_work\gen_cz.py` (the whole table), the generated XML, `rehome_CZ.tsv`, `gp_names_CZ.tsv`, hints.
Generator re-run against the final plan (08:50): costs unchanged. Tools at the end: `verify_cz.py` 0 problems;
`validate_r8.py` 0 errors / 0 warnings; `names_r8.py --batch CZ` 0 clashes. (`tools\hz_validate.py` alone reports 14
"unknown tech TECH_HZ_*" errors - the old tool does not know the plan; validate_r8 does.)
Scratch: `content\r8\review\_work\r8-rev-threads-4\peers_CZ.txt` (each building against live ones of its column).

## Findings

1. FIX (applied) - `TXT_KEY_BUILDING_HZ_GOMBE_STREAM_RESEARCH_CENTRE_PEDIA`: Leakey's famous reply was given in the
   wrong order ("redefine man, redefine tool"). Now "now we must redefine tool, redefine man, or accept chimpanzees as
   humans" (Goodall's own account, as every reference gives it).
2. FIX (applied, story rule) - `TXT_KEY_TECH_HZ_MENAGERIES_PEDIA` told the Ptolemaic grand procession, which story
   `EVENTTRIGGER_HZ_ZG_E01_GIRAFFE_PARADE` tells; it also repeated two anecdotes the batch tells again in its own
   buildings (Ashurbanipal's lion crates - Royal Hunting Park; Henry III's polar bear and elephant - Tower Menagerie).
   All three dropped; added King Wen's spirit park from the Book of Songs (ode "Ling Tai", does at rest, leaping fish)
   and one linking sentence. 137 words.
3. FIX (applied) - `TXT_KEY_BUILDING_HZ_ROYAL_HUNTING_PARK_PEDIA` repeated Ashurnasirpal's fifteen lions and fifty
   cubs word for word from the Menageries pedia: the building now starts with Ashurbanipal's reliefs (kept there).
4. FIX (applied, story rule) - `TXT_KEY_TECH_HZ_ASSISTED_MIGRATION_PEDIA`: the 2016 release of western swamp tortoises
   is the anecdote of story `ZG_E09_COOL_SWAMPS`; dropped (the Torreya Guardians remain the example).
5. FIX (applied) - `TXT_KEY_BUILDING_HZ_REINTRODUCTION_CENTRE_PEDIA`: Przewalski's horse (last wild 1969, released
   1992) repeated the Zoological Gardens pedia and sits next to story `ZG_E06_FROZEN_STALLION`; dropped (wolves and
   the Arabian oryx remain).
6. NOTE - engine: capstone `BUILDING_HZ_CAPSTONE_BEAST` is a National Wonder with `bNeverCapture`, no ObsoleteTech, no
   replacement, the tradition block directly before `<MapCategoryTypes>`, `PrereqAmountBuildings` on two buildings
   that never obsolete (Zoological Station, Royal Hunting Park). Per-city pay through the capstone is at most +3
   (Station +2 research, Park +1 culture) - the live National Wonder ceiling round 7 settled on. Mars / Moon buildings:
   map categories MARTIAN / LUNAR, hurry 10000, `PrereqOrTerrain` (vicinity, construction only) as WT.
7. NOTE - play: every ordinary building sits inside its column's live envelope (peers file). The Honey Hunters' Camp
   (+1 food +1 happiness, 25 hammers, never obsolete) is generous but woods-gated; kept. The Reintroduction Centre's
   -25 air / -25 water pollution equals the live Ecoscraper / Sea Tree (c90); State Park gives -50. The two Assisted
   Migration buildings pay +1 food / +1 commerce per worked green plot, the same size as WT's Topsoil Composting Yards
   and Biocrust Inoculum Works; different subjects (animals vs soil), so they stack rather than duplicate; nothing in
   DG covers fauna. Tower Menagerie / Schoenbrunn / Gombe keep a continuous `iPrereqPopulation` (5 / 8 / 10): none of
   them feeds or heals, so the round-7 rule does not apply.
8. NOTE - re-homes checked by hand: Farm - Animal (Oxen) Trade (c25) -> Draught Animals (c21) is earlier, cow-gated,
   nothing depends on it; Rewilderness Gaia Ecology (c116) -> Rewilding (c88) is earlier and still waits for its
   Chemosynthesis Plant Farm (c106), harmless; Governor's Menagerie Monarchy -> Menageries (same column, adds Falconry):
   the three live buildings that name it (zAnimals file, lines 272, 318, 3241) all accept a Carnival or a Zoo instead,
   the Bird Enclosure condition is an Or, and the subdued animals that build it simply wait for Falconry - nothing
   stranded, no Python names it.
9. NOTE - quotations: the three KJV verses (Matthew 3:4, Proverbs 14:4, 1 Kings 10:22), Darwin's letter of 1 April 1838
   on the orangutan, the 1973 Nobel motivation, Leopold's "Thinking Like a Mountain" and Origin chapter VI are genuine
   and correctly attributed. Facts spot-checked: Przewalski's horse (11 founders, last wild 1969, 16 released 1992) and
   the Arabian oryx (extinct in the wild 1972, herd of 1962, Oman from 1980, vulnerable 2011) against Wikipedia;
   Jane Goodall died 1 October 2025.
