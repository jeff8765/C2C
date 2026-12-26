# Batch EA - round 11 "Grandeur": stories of the Sword, Powder, Saddle, Crown, Forum, Trek, Guild, Bazaar, Courier, Jewel

Author r11-ea, 2026-11-28. Twenty stories (random event triggers told as short true stories, ONE choice each, a modest
local reward), two per thread (RW RP RH RC RF RM RG RB RU RJ) and two per era for the ten eras Ancient (01) to Stellar
(10), ranks 0 and 1 in every era (DECISIONS_R11 11). Generator `_work\gen_ea.py` (the one table), checker
`_work\verify_ea.py`, fact check `_work\factcheck_EA.md`. This file is written by the generator from
`_work\notes_head_ea.md` + the generated table + `_work\notes_tail_ea.md`.

## Files

- `Modules\Horizons\Horizons_EA_CIV4EventTriggerInfos.xml` - 20 triggers
- `Modules\Horizons\Horizons_EA_CIV4EventInfos.xml` - 20 events (one choice per trigger)
- `XML\GameText\Modules\Horizons\Horizons_EA_CIV4GameText.xml` - 60 text keys (world news, popup, choice)
- `art_EA.tsv` - 20 `event` pictures, ids `hz_ea_<name>` (`Art/Event_Images/Horizons/hz_ea_<name>.dds`)
- `stories_EA.tsv` - `trigger era rank thread tech` for batch LG's pacer data file

## The 10 x 10 layout (thread x era; the cell gives the story's technology)

| thread | E01 Anc | E02 Cla | E03 Med | E04 Ren | E05 Ind | E06 Ato | E07 Inf | E08 Nan | E09 Tra | E10 Ste |
|---|---|---|---|---|---|---|---|---|---|---|
| RW Sword | | | Free Companies | | | | | Spacepower Doctrine | | |
| RP Powder | | | | Cannon Founding | | | | | | ACNP Propulsion (live) |
| RH Saddle | | | | | Ranching | | Livestock Genomics | | | |
| RC Crown | | Court Ceremonial | | | | Self-Determination | | | | |
| RF Forum | | | Thing Assemblies | | | | | | Intergenerational Representation | |
| RM Trek | Daughter Colonies | | | | | | | | Founder Populations | |
| RG Guild | | Collegia | | | | | | Telerobotics | | |
| RB Bazaar | | | | | | Consumer Protection | | | | Interstellar Laser Links (live) |
| RU Courier | | | | | Postal Reform | | Supply Chains | | | |
| RJ Jewel | Goldsmithing | | | Royal Manufactories | | | | | | |
| per era | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 |

Only the Stellar era lacks thread technologies (none of the ten threads has a Stellar `must` or `spare` row): the two
Stellar stories take fitting LIVE Stellar technologies (decision 11): `TECH_ACNP_PROPULSION` (core, antimatter-catalysed
nuclear pulse = the Powder's explosion-driven ship) and `TECH_HZ_INTERSTELLAR_LASER_LINKS` (round 8 DV, orders and
prices sent between stars = the Bazaar's interstellar trade). Both are far beyond column 24.

## Rules applied

- Shape PRIMER_R11 4.12 / model `staging\ZD` (round 8): `EVENTTRIGGER_HZ_EA_E<nn>_<NAME>` + `EVENT_HZ_EA_E<nn>_<NAME>_1`,
  `<nn>` = era of the technology (read from the plan, else the draft, else the names registry), not recurring (once per
  civilization), `bPickCity` 1, `iMinPopulation` by era (3 ... 14, as rounds 7/8), `iWeight` -1,
  `PythonCanDo hzGrandeurStoryTurn`, exactly one AND technology, `ObsoleteTechs` = the gateway two eras later (none in
  eras 9 and 10), `EventArt` per story.
- ONE choice per story, a city effect on the picked city with no cost of any kind. No `iCulture` (a culture gain can be
  refused in a city near the int32 culture ceiling; a one-choice `iWeight -1` popup would then re-fire every turn -
  memory c2c-event-authoring-gotchas), no tech, no tech percent, no food, no Properties, no BuildingExtra*, no
  pillage, no AdditionalEvents. Rewards: gold (`iGold` + `iRandomGold`, `bGameSpeedScale`), a permanent +1 happy or
  +1 health, 5 festival turns, or one free live specialist.
- Gold scale = round 8's ZD envelope per era (`GOLD_GAIN_MAX` in the generator, from `staging\ZD\_work\gen_zd.py`):
  Ancient 120, Classical 250, Medieval 350, Renaissance 1,000, Industrial 1,800, Atomic 2,500, Information 5,000,
  Nanotech 8,000, Transhuman / Stellar 12,000 (maximum of iGold + iRandomGold). The stories stay at 60-100 percent of
  it (one choice, no alternative).
- No thread building is named: a building-specific bonus needs the trigger to require exactly that building
  (memory c2c-event-authoring-gotchas), and the threads' buildings are other batches' Types; the effects are gold,
  happiness, health, festival or a specialist.
- Pacer: `hzGrandeurStoryTurn` does not exist yet (batch LG writes it). The validator did NOT object to the name (it
  printed no R11-P1 error for it).
- Freshness: every subject was searched in all Horizons GameText (installed and staged, encyclopedia texts included)
  before it was chosen. Twenty-four first candidates were dropped because a thread or an earlier round already tells
  them (Croesus at Delphi, the Kriegsspiel, Courtrai, Putney, Tartaglia, De'an, the Literary Digest poll, The Jungle,
  Gateshead, Blackett, the Ever Given, Lanuvium, the Nicomedia fire, the Watertown strike, Varna, the tomb robbers,
  Archimedes' crown, Blood's theft, Tavernier, the Peacock Throne, Verneuil, Orion, Daedalus, Starwisp). The future
  vignettes rest on the same proposals as their thread's technology text where the thread owns that era's technology
  (RW Spacepower, RG Telerobotics, RF Intergenerational Representation, RM Founder Populations) - a scene, not a retold
  episode; the RP vignette shares one sentence of basis with the round-9 Express Liner Berth.

## Table (generated)
