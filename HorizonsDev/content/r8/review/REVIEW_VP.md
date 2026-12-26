ACCEPTED (r8-rev-civics, 2026-11-15 01:10) - no finding needs work; notes for the bench and the coordinator below.

# Review of batch VP - the new civic category "Purpose" (default + 13 civics)

Reviewer: r8-rev-civics. Read: `notes_VP.md`, `_work\gen_vp.py` (the whole table and writer), the staged option file,
civic XML and GameText, `art_VP.tsv`, `_work\table_VP.txt`, `_work\verify_out.txt`; the installed round-7 option file
(`Assets\Modules\Horizons\Horizons_TV_CIV4CivicOptionInfos.xml`) for comparison; the live Python the author cites
(`Contrib\HzTapestry.py:608-633` `civicColumns`, `KNOWN_CIVIC_OPTIONS = 15`; `CvForeignAdvisor.py:914-955`); every
named Type looked up in the live Assets XML with comments blanked (`review\_work\r8-rev-civics\findtypes.py`). Engine
lines read: `CvPlayer.cpp:9039-9098` (anarchy length), `CvArea.cpp:821-828`, `CvCity.cpp:7611-7620`,
`CvGameCoreDLL.cpp:685-696` (negative area maintenance modifier), `CvPlayerAI.cpp:17538-17560` (switch brakes).

## Tools (last lines)

- `_work\verify_vp.py`: `VP verify: OK` (one NOTE: League of Peace's technology is a round-8 plan technology).
- `tools\hz_validate.py staging\VP`: `ERRORS: 31   WARNINGS: 0` - 28 round-7 civic-plan lines, 1 "a civic option
  outside TV, TI" (round-7 rule), 1 "unknown tech TECH_HZ_INTERPLANETARY_FEDERALISM" (a `TECH_PLAN_R8.tsv` row, thread
  CD, Stellar), 1 "Endurance is already used by TXT_KEY_UNITHELP_ENDURANCE_TOTAL_SHORT" (a unit-help stat label, not
  the name of anything; the coordinator has decided that the name stays).
- `validate_r8.py staging\VP`: `ERRORS: 1   WARNINGS: 0` - the same Endurance label line.
- `names_r8.py --batch VP`: `batch VP: 0 clash(es)`.

## Checked and found sound

- **New category, engine side.** Option file: root, element and tags identical to round 7's installed Justice file
  (Type + Description only). The default `CIVIC_HZ_ENDURANCE` is the FIRST entry, `TechPrereq NONE`, no Upkeep, no
  anarchy, no effect tag at all (old saves receive it without `processCivics`, ENGINE_FACTS_R7_CIVIC 6c); it is the
  only tech-less civic of the option; every other entry names `CIVICOPTION_HZ_PURPOSE` and a technology. Texts
  `TXT_KEY_CIVICOPTION_HZ_PURPOSE` and the column title `TXT_KEY_CIVICOPTION_ABBR_HZ_PURPOSE` ("Purp.") exist.
- **Screens: no patch needed** (the coordinator's question). `HzTapestry.civicColumns` loops from
  `KNOWN_CIVIC_OPTIONS` (15) to `GC.getNumCivicOptionInfos()` and reads `TXT_KEY_CIVICOPTION_ABBR_<Type>` for each
  further category, so the 18th gets its title with no code change; the civics screen sorts every category list
  generically; no Python file under `Assets\Python` names a category count or a `CIVICOPTION_HZ_` Type. The Foreign
  Advisor row grows to `23*dx + 32` and runs 78 px past the panel at 1,440 wide (54 at 1,280): cosmetic, accepted.
- **Upkeep LOW on all thirteen** (the coordinator's question). The author's reasoning holds against
  ENGINE_FACTS_R7_CIVIC 3-4: `AI_civicValue` starts every civic at 6 per city and deducts 0.8 x upkeep; Endurance is an
  effect-free, upkeep-free default rated at exactly 6 per city, unlike the live categories' penalty defaults
  (Anarchism -175 at 40 x 30). HIGH upkeep for a 24-city x 50 AI is about 300 gold before the AI's handicap (24 x 1,192
  / 100 + 60 x 23 / 100), i.e. about -240 in the rating, more than any Purpose civic's lines are worth - the AI would
  never leave the default. LOW (about -61) leaves each civic within reach and the trade-off lines carry the price.
  At the player's scale LOW is about 690 gold a turn: nothing.
- **Anarchy 1 / 2, no `iAIWeight`**: accepted. The weight is added (x 100 x game speed) beside the per-city share
  (`getNumCities() x NumCitiesAnarchyPercent`), so for a large empire the city share dominates either value. No civic's
  point is a property (Workshop's air pollution is an AI-invisible cost), so no weight is due.
- **Destiny civics help their roads with LIVE Types only** (all looked up, all buildable, none obsolete): Harvest of
  the Sun - Swarm Collector, Swarm Relay, Deep Space McKendree Cylinder, Solar Dyson Sphere, Solar Matrioshka Brain,
  Dyson Swarm Coordinator (Pepper2000) +20 percent, the only lever on space buildings with `iHurryCostModifier 10000`,
  plus production +5; Beyond the Cradle - Worldship Yard (AX), Starshade Flotilla, Sailbeam Array, Solar
  Gravitational Lens (AO) and the six round-6 worldships +20 (station 3 counts departed worldships); Biophilia -
  Terraformed Mars / Venus / Luna (station 4), Biosphere Restoration Agency, Rewilderness +20 and workers +25 (station 3
  is made by worker builds); League of Peace - +1 attitude between holders (the First Speaker needs goodwill) and war
  weariness +50 (Open Skies needs peace); Keepers of Memory - culture +10 (the victory's legendary-culture cities) and
  the 10,000 Year Clock, Encyclopedia Galactica, Total History Archive, Museum of Humanity, Universal Library +20.
  The era civics name only live units, unit combats and buildings (Missionary combat, Settler / Colonist / Pioneer,
  the six Pepper2000 space settlers).
- **Choices.** Inside a new category the neighbours are the other Purpose civics within two eras; none is stronger
  than both of its neighbours at everything, none is empty: each has a profile (culture / capital / faith / trade /
  frontier / industry / rivalry / space settlement / swarm / voyage / garden / concord / memory) and a price in its own
  lines. Early civics are kept modest (the author's estimate puts Ancestral Glory and Eternal City at the default's
  level, so leader flavour decides - the round-7 lesson F5).
- **Negative `iOtherAreaMaintenanceModifier`** (The High Frontier, -15, no live use): safe by the source - the area
  modifier joins the city's maintenance modifier, and `getModifiedIntValue` divides for a negative sum, so maintenance
  can fall but never turn negative. Game test G3 should still include it (the author lists it).
- **Texts**: ASCII, no `%` / `<` / `>` / `&`, 90-150 words. The one quotation, O'Sullivan's "our manifest destiny to
  overspread the continent allotted by Providence" (United States Magazine and Democratic Review, July-August 1845), is
  real and correctly attributed; Suetonius (Augustus 28), Tibullus (2.5.23, "eternal city" within Augustus' reign, not
  claimed as first), Polybius 6.53-54, Tsiolkovsky's letter of 1911 and Kant's second definitive article are
  paraphrased, not quoted, and correctly placed. Manifest Destiny states plainly what the displaced peoples lost
  (Removal Act 1830, the Cherokee march of 1838-39, Circassians 1864). Facts spot-checked (more than a third): Hesiod
  about 700 BC with the Pleiades and the fifty days after midsummer; Sahlins 1966; Shang at Anyang 1250-1046 BC and the
  king's toothache; Persepolis about 518 BC and its ration tablets; Chang'an's walled wards and about a million people;
  Ashoka's Rock Edict XIII and Mahinda; Columba / Iona 563, Columbanus 590 and Bobbio; Cyril and Methodius 863; four
  Venetian-Genoese wars 1256-1381; VOC 1602, exchange 1611, Navigation Act 1651, three Anglo-Dutch wars in 22 years;
  railroad 1869, Amur 1858, Tashkent 1865; Great Exhibition 1851 and six million visits, cholera 1848-49 about 52,000,
  China passing the United States in 2010; Sputnik 4 October 1957, NASA within ten months, Soviet stock near 40,000 in
  the mid-1980s; O'Neill, Physics Today September 1974, Ames studies 1975-77; Dyson 1960, Kardashev 1964, Earth's one
  part in about two billion (my check: pi x 6,371^2 / (4 pi x 149.6e6^2) = 4.5e-10); Daedalus 1973-78, Barnard's Star
  about six light years, twelve percent of c, about fifty years; Fromm 1964, Wilson 1984, the 1984 window study in
  Science; Peace of Basel 1795; World Heritage Convention 1972, Memory of the World 1992 / 1997, Voyager 1977. All correct.

## Notes (no action required of the author)

1. NOTE for the bench (G5) - `CapitalYieldModifiers` is rated by the AI at the capital's own yield (ENGINE_FACTS_R7_CIVIC
   4, the Feudal example): Eternal City's +5 capital production grows with a late AI's capital, so late AIs with large
   capitals may stay in this Classical civic instead of a destiny civic (the round-7 F5 pattern, here in the AI's own
   favour). Same watch for Workshop of the World's +4 production at LOW upkeep, which the author names. Harmless to the
   player; measure before changing.
2. NOTE for the coordinator - Beyond the Cradle can name batch DV's six seedships once DV is accepted (author's doubt
   3); worth doing then, since station 3 counts their Departure Halls too.
3. NOTE for the install (trap 3) - League of Peace depends on `TECH_HZ_INTERPLANETARY_FEDERALISM`; if the weave does
   not emit it, the civic is free from turn 0.
4. NOTE for G2 on the player's save: every AI starts in Endurance and will weigh a Purpose civic at its next civic
   check (up to 25 turns or the next technology) - one revolution with anarchy per AI that switches, as with round 7's
   two categories; no popup for the player (new civics on owned technologies appear without one).

## Sync pass addition (r8-tools-val, 2026-11-15) - INSTALL_CHECKLIST_R8 item 9 closed

* Beyond the Cradle now gives batch DV's six seedships (`UNIT_HZ_SEEDSHIP_LALANDE_21185`, `_GLIESE_1061`,
  `_LUYTENS_STAR`, `_WOLF_1061`, `_GLIESE_1002`, `_TRAPPIST_1`) the same +20 production as round 6's worldships, and
  their dock `BUILDING_HZ_SEEDSHIP_FITTING_DOCK` the same +20 as the Worldship Yard (the civic names no Departure
  Halls, so none were added). Strategy text: "worldships and seedships, their yard and dock". Edit in
  `_work\gen_vp.py` (list SEEDSHIPS); `verify_vp.py` accepts exactly these DV Types (staged in DV) as the agreed
  exception to "LIVE Types only". Generator, checker (OK) and `tools\validate_r8.py` re-run: 0 errors, 7 WARN R8-C3
  (the civic resolves only if batch DV is installed with VP - it is, round 8 installs as one).
