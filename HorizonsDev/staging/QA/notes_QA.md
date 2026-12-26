# Horizons batch QA - happy accidents (round 4 "Curiosities")

16 event triggers, 50 events (48 button choices + 2 chance follow-ups), 84 text keys, 16 event pictures requested.
Pure XML, no Python hook. Every trigger picks a city (`bPickCity`), fires at most once per player per game (not
recurring) and offers three choices in the same order: **throw it away** (always free), **look closer**, **cash in**.
One serendipitous real discovery per trigger (two invented ones for Nanotech-Stellar, as the guide asks); 8 of the 16
sit in the Prehistoric, Ancient and Classical eras.

## Files

| file | content |
|---|---|
| `Modules\Horizons\Horizons_QA_CIV4EventTriggerInfos.xml` | 16 triggers, grouped by era |
| `Modules\Horizons\Horizons_QA_CIV4EventInfos.xml` | their 50 events |
| `XML\GameText\Modules\Horizons\Horizons_QA_CIV4GameText.xml` | 84 keys (English) |
| `art_requests_QA.tsv` | 16 rows of kind `event` (256x256), one per trigger, id = `hz_qa_<name>` = the `EventArt` file name |
| `_work\gen_qa.py` | **single source of truth** (derived from `EE\_work\gen_ee.py` and `OE\_work\gen_oe.py`). All four files above are generated from its data block; each trigger also carries its real-history note and the table row below. Edit there and run `python gen_qa.py` (`--table` prints the table). It refuses to finish if a batch rule is broken. Do not hand-edit the XML. |
| `_work\verify_qa.py` | independent post-emit check against the live mod (see its docstring): schema order, every Type live and every tech enabled, tech windows, named-tech research windows, the int32 guard (mandatory ancestors of Kardashev Ascension computed from the tech tree), resource placement against `CvPlot::canHaveBonus`, the free choice, building bonuses, follow-ups, unsafe tags, text keys / placeholders / word counts / collisions with every staged batch and the mod's GameText, the art table |
| `_work\survey_qa.py`, `pool.py`, `techs_all.txt`, `blds.txt`, `early_core_out.txt` | look-up and calibration helpers (tech tree, buildings, resource placement, early-era trigger pool) |

Integration: the two info files go to `Assets\Modules\Horizons\`, the text file to
`Assets\XML\GameText\Modules\Horizons\`, the pictures to `Assets\Art\Event_Images\Horizons\<id>.dds`. No core file
changes. **No new game is needed**: `CvGame` saves only the list of *inactive* triggers (rolled in `initEvents` at game
start, `m_aeInactiveTriggers`), so a trigger that a save does not know is active, and these are `iPercentGamesActive`
100 anyway. The Ancient and Classical triggers can therefore appear in the player's current Ancient-era game, as the
guide intends.

## Trigger table

"festival" = `iHappyTurns`, "anger" = `iHurryAnger`; "research" = `iTechPercent` (current research unless a tech is
named, then `Tech` + `iTechPercent`); "+N culture on X" = `BuildingExtraCommerces` on X in the picked city only;
"resource appears" = `BonusType` + `iBonusChange` 1 on the plot the trigger picked; gold always `bGameSpeedScale` 1.
Window = grid column of the latest prerequisite (gate building's tech included) .. first obsolete tech, from
`verify_qa.py`.

| Trigger (EVENTTRIGGER_HZ_...) | Era / technologies (window) | Conditions | Choices: effects | How often |
|---|---|---|---|---|
| QA_FOOLS_GOLD | Prehistoric, x3 (Fire Pit) or x8 (Flint Knapper) .. x10 (until Fire Making) | Flint Knapper or Fire Pit in the city | throw the yellow stone away (nothing) / strike it again, teach every knapper (10 pct research) / a striker and tinder for every hunter (+1 happy) | once per game, weight 25, long window |
| QA_HOT_STONES | Prehistoric-Ancient, x5..x21 (until Pottery) | Butchery in the city | fish the stones out (nothing) / try every kind of stone (10 pct research) / boil the elders' meat soft every day (+1 health) | once, 25, long |
| QA_STOMACH_BAG | Prehistoric-Ancient, x15..x29 (until Cuisine) | Dairy Barn in the city | throw it out (nothing) / which bag, how warm, how long (10 pct research) / make more for the winter (+1 health) | once, 25, long |
| QA_COCOON_IN_THE_CUP | Ancient, x25..x26 (Apiculture + Textile Loom known, until Sericulture) | an owned forest / ancient forest / jungle / bamboo plot on grassland, plains, lush, marsh or muddy land in the city radius | a fresh cup (nothing) / reel the thread (10 pct toward Sericulture) / plant mulberries (a Silk resource appears on that plot) | once, 50, while Sericulture is researchable |
| QA_LEAVES_IN_THE_POT | Ancient, x24..x25 (Consciousness + Standardization + Fermentation, until Folk Medicine) | Healer's Hut in the city | boil it again (nothing) / taste every leaf (10 pct toward Folk Medicine) / boil every drink with leaves (+1 health) | once, 50, while Folk Medicine is researchable |
| QA_NATRON_BEACH | Ancient, x30..x31 (Bronze Working + Central Heating, until Glass Blowing) | Beach Sand Gatherer in the city (coastal) | let the merchants sail on (nothing) / what melted, how hot (10 pct toward Glass Blowing) / sell the lumps as jewels (gold 50-90) | once, 50, while Glass Blowing is researchable |
| QA_EUREKA | Classical, x33..x41 (Mathematics, until Medieval Lifestyle) | Jeweler in the city | let him run (5 festival) / a stipend and a bath of his own (1 free Scientist) / test every crown and coin in water (+1 gold on the Jeweler) | once, 30, whole Classical era |
| QA_STICKY_SANDALS | Classical, x32..x41 (Classical Lifestyle, until Medieval Lifestyle) | an owned hills plot of rocky, badland, jagged, barren, desert, scrub, plains, grassland, lush, taiga or tundra in the city radius | fetch his sandals (nothing) / does the stone have a soul (10 pct research) / dig into the hill (an Iron Ore resource appears on that hill) | once, 30, whole Classical era |
| QA_DANCING_GOATS | Medieval, x41..x50 (Medieval Lifestyle, until Renaissance Lifestyle) | an owned Coffee resource in the city radius | fence off the bushes (nothing) / berries to the monks for night prayers (1 free Priest) / roast and sell the beans (+1 commerce on the coffee plot) | once, 40, only where coffee grows |
| QA_BOOK_OF_WARNINGS | Medieval, x44..x51 (Alchemist's Lab, until Gunpowder) | Alchemist's Lab in the city | the book of warnings (nothing) / make it again outdoors (10 pct research; 30 pct follow-up: 1 anger) / bamboo fireworks for the new year (200 culture, 10 festival) | once, 30 |
| QA_TWITCHING_FROGS | Renaissance-Industrial, x49..x67 (Anatomy Lab, until Electricity) | Anatomy Lab in the city | to the kitchen (nothing) / fund the railing of legs (+2 research on the Anatomy Lab) / a public debate with the rival (500 culture) | once, 25, long |
| QA_MAUVE | Industrial, x63..x64 (Elixirs and Tonics + Thermodynamics, until Organic Chemistry) | Chemistry Lab in the city | back to the quinine (nothing) / teach every chemist (10 pct toward Organic Chemistry) / patent and a dye works (gold 700-1200) | once, 50, while Organic Chemistry is researchable |
| QA_MELTED_CHOCOLATE | Atomic, x77..x78 (Radar + Modern Physics + Mass Media, until Microwaves) | Radar Station or Laboratory in the city | a new chocolate bar (nothing) / popcorn in a metal box (10 pct toward Microwaves; 30 pct follow-up: 1 anger) / sell radar ranges (gold 1200-2000) | once, 60, while Microwaves is researchable |
| QA_PIGEONS_IN_THE_HORN | Atomic-Information, x79..x89 (Radio Telescope, until Superstring Theory) | Radio Telescope (National Wonder) in the city | accept the hiss (nothing) / ask the cosmologists (+4 research on the Radio Telescope) / pigeons on the postage stamps (2000 culture, 5 festival) | once, 40, one city per player |
| QA_GLOWING_MOSS | Nanotech, x99..x110 (Nanotech Lifestyle, until Transhuman Lifestyle) | Gene Farming Lab in the city | scrape it off (nothing) / find the faulty edit (8 pct research) / plant it in every street (+2 happy) | once, 30, invented |
| QA_ACCIDENTAL_LENS | Transhuman-Stellar, x121..x135 (Deep Space Focused Sunlight Plant, until Stellar Engine) | Deep Space Focused Sunlight Plant in the city (deep-space colonies, Sol map) | grind it back to sand (nothing) / why no flaw (8 pct research) / polish it into a lens (+200 research on the plant) | once, 40, invented |

Follow-ups (one level deep, each with a `LocalInfoText`, never a cost that could block them, no permanent effect):
`EVENT_HZ_QA_BOOK_OF_WARNINGS_4` (the fuse was not long enough: 1 anger) and `EVENT_HZ_QA_MELTED_CHOCOLATE_4`
(somebody tried another egg: 1 anger).

## The real history behind each trigger (for reviewers and the QG guide pages)

| Trigger | History (told in the popup as an in-world event plus one accurate closing line) |
|---|---|
| FOOLS_GOLD | The usual account of how fire-making on demand began: flint struck against pyrite (fool's gold) throws sparks hot enough to light dry tinder such as tinder fungus. Sorensen, Claud and Soressi (Scientific Reports, 2018) read wear on Neanderthal hand axes from France, about 50,000 years old, as the marks of striking pyrite to make fire. Who first did it nobody knows; the popup says "so goes the usual story" and hedges the hand axes with "seem to". |
| HOT_STONES | Stone boiling: water in a hide, skin, basket or pit brought to the boil with stones heated in the fire, recorded among many peoples. Archaeologists think it is older than pottery, and fire-cracked rock is one of the commonest finds at prehistoric camps. How it was first found is not recorded; the popup tells the obvious story and only claims what archaeologists think. |
| STOMACH_BAG | The traditional tale of the first cheese (a traveller's milk carried in a stomach pouch curdles). Rennet does come from a young calf's stomach; some of the oldest chemical traces of cheese making are on pottery sieves from Kuyavia, Poland, about 7,000 years old. |
| COCOON_IN_THE_CUP | Chinese legend of Leizu (Xiling Shi), wife of the Yellow Emperor: a cocoon fell into her cup of hot water (tea in many versions) under a mulberry tree; she unwound it and taught people sericulture. |
| LEAVES_IN_THE_POT | Chinese legend of the Divine Farmer, Shen Nong, who tasted every herb: leaves blew into water he was boiling. Lu Yu's Classic of Tea (eighth century) says tea as a drink began with Shen Nong. |
| NATRON_BEACH | Pliny the Elder, Natural History 36.191: natron merchants at the mouth of the river Belus propped their pots on lumps of natron and found glass in the sand; told by Pliny as hearsay, doubted today (a cooking fire is too cool; glass is older). |
| EUREKA | Vitruvius, On Architecture IX, preface: the gold crown Hiero vowed to a temple as an offering, the overflowing bath, Archimedes running home naked shouting heureka. Vitruvius wrote two centuries later; Galileo doubted the method. |
| STICKY_SANDALS | Pliny, Natural History 36.127, citing the poet Nicander: the magnet is named after the herdsman Magnes, whose shoe nails and staff tip stuck to it on Mount Ida. Aristotle reports Thales' view that the lodestone has a soul. |
| DANCING_GOATS | The goatherd (usually called Kaldi) whose goats danced after eating coffee berries, and the monks who used the brew to stay awake at night prayers; first written down by Antoine Faustus Nairon in the seventeenth century. |
| BOOK_OF_WARNINGS | The Daoist text Zhenyuan miaodao yaolue (usually dated to the mid-ninth century) warns that heating saltpeter, sulfur and realgar with honey burns hands and faces and can burn the house down: one of the oldest known mentions of gunpowder is a warning (it gives no proportions; an alchemical formula dated 808 is older). |
| TWITCHING_FROGS | Luigi Galvani, Bologna, 1780s (published 1791): frog legs kicked when a nerve was touched with a scalpel while an electrical machine sparked, and on brass hooks against an iron railing; animal electricity versus Alessandro Volta's metals; the voltaic pile (1800). The broth for his wife is a later legend ("some say"). |
| MAUVE | William Henry Perkin, 18, Easter 1856, home laboratory in London: trying to make quinine from coal-tar aniline he got mauveine, one of the first synthetic dyes (the purples of the day were lichen dyes and murexide; Tyrian purple had ended with Byzantium, so the popup calls the snail dye "the old royal purple"); patent, dye works; Punch's "mauve measles" (1859). Quinine was synthesized only in 1944. |
| MELTED_CHOCOLATE | Percy Spencer at Raytheon, 1940s: a melted candy bar beside a working magnetron, popcorn, an exploding egg (by most accounts in a colleague's face); patent filed 1945; the first ovens were about as tall as a man. |
| PIGEONS_IN_THE_HORN | Penzias and Wilson, Bell Labs horn antenna, Holmdel, New Jersey, 1964-65: a hiss from every direction was only slightly reduced when the pigeons and their "white dielectric material" were removed (Wilson's Nobel lecture), so the popup says the hiss "barely changed"; it was the cosmic microwave background (Nobel Prize 1978). No living person is named in the game text. |
| GLOWING_MOSS | Invented. Glowing plants are real (bioluminescent petunias have been sold since 2024); a pollution sensor that fails into a streetlamp. |
| ACCIDENTAL_LENS | Invented. In freefall a melt is shaped only by surface tension, so molten quartz forms a sphere of clear glass; a nod to Pliny's natron beach. |

## Subjects considered and not used

* **Porridge that fermented into beer** - round 2 already has it: `EE` `STRONG_BEER` is a brewer's forgotten vat of
  barley beer that came out four times as strong. Same story.
* **Fleming's mould** - round 2 `EL` `MOULD_IN_THE_DISH`.
* **Birch-tar glue found on a stone beside the campfire** (my first replacement idea, after Schmidt et al. 2019) - the
  live mod has `TANNERY_GLUE` (a tanner discovers glue).
* **Tyrian purple and Heracles' dog** - round 1 `HA` has a Tyrian Purple wonder; the dog would also tread on QZ.
* **Coffee appearing on the goats' hillside** (the guide's own example) - not possible in this mod: see "Resources"
  below. The dancing goats need an existing coffee resource instead and reward the plot and the monks.
* Goodyear's rubber, Roentgen's screen, safety glass, cornflakes (a brand), Teflon / superglue / the walking spring /
  the sticky note (trademarks, and one slot per era), Ctesibius' barber-shop organ (kept in reserve for a later round).
* **The bursting clay beasts of Dolni Vestonice and the hyena-bitten flute of Divje Babe** - my first two Prehistoric
  triggers (BURST_FIGURINES, HYENA_FLUTE), replaced after the independent round-4 review: round 1 already tells both
  stories as the installed wonders Kilns of Dolni Vestonice and Divje Babe Flute (`Horizons_HP_CIV4GameText.xml`), and
  my search had covered event texts and keywords but not those wonder names. Their art rows are gone too.
* **Honey water that turned into mead** (one of the lead's suggested replacements) - not used: round 4's `QZ`
  `HONEYGUIDE` is already a Prehistoric honey event, and `EE` `STRONG_BEER` a forgotten-brew one.
* The replacements were checked against the whole mod's GameText (live, modules, rounds 1-3) and the staged round-4
  batches: no text tells the pyrite spark or stone boiling. Neighbours, deliberately not repeated: the live `COOKING`
  event (roasting found by accident, gated on the Fire Pit and obsolete at Cooking - HOT_STONES starts where it ends),
  `EE` `HEARTH_GOES_OUT` (a camp that lost its fire begs an ember; FOOLS_GOLD is how it stops needing to) and the
  Fire Making tech pedia (friction fire only).

Checked against the GameText of the live mod (incl. modules) and every staged batch, rounds 1-4 (QH and QZ were
already staged and have no overlap: QH's dancing plague is a different dance).

## Design decisions

1. **Gates express the story.** A building the discoverer would work in (Flint Knapper or Fire Pit, Butchery, Dairy
   Barn, Healer's Hut, Beach Sand Gatherer, Jeweler, Alchemist's Lab, Anatomy Lab, Chemistry Lab, Radar Station or
   Laboratory, Radio Telescope, Gene Farming Lab, Deep Space Focused Sunlight Plant) or a plot in the city radius (a grove for the
   cocoon, a hill for the shepherd, a coffee resource for the goats). Plot triggers with `bPickCity` pick the city
   first and then an owned qualifying plot among the 37 around it, the city tile skipped
   (`pCity->plots(NUM_CITY_PLOTS, true)` in `CvPlayer::initTriggeredData`); a city without such a plot simply does not
   get the event that turn. Building gates checked for replacement inside the window (verify_qa reports none).
2. **Research toward the fitting technology.** Five triggers name the technology the accident points at (Sericulture,
   Folk Medicine, Glass Blowing, Organic Chemistry, Microwaves). `CvPlayer::isValidEventTech` greys such a choice out
   unless the tech can be researched right now, so these triggers carry exactly that tech's prerequisites in
   `AndPreReqs` and go obsolete with the tech itself: the choice is always available while the trigger can fire, and
   the help text shows the beakers toward that tech. The other look-closer research choices use current research
   (`Tech` omitted) and long windows. All at 10 percent (8 for the two invented ones).
3. **Overflow guard.** Every current-research percent sits on a trigger whose obsolete tech is a mandatory ancestor of
   Kardashev Ascension (computed from the tree by verify_qa: 776 such techs); the late one is guarded by Stellar
   Engine. Named techs are small and never the capstone. (The DLL source in `engine\c2c\Sources` now multiplies cost
   and percent in 64 bits, `CvTeam::changeResearchProgressPercent`; whether the installed DLL has that change I do not
   know, so the guard stays.)
4. **Resources.** `CvPlot::canApplyEvent` only checks `canHaveBonus(bonus, false)`: no resource on the plot yet, the
   resource's terrain or feature + feature-terrain, its hills / flat / peak flags, coast, river side, area size, map
   category and **latitude in degrees**. This mod's `CIV4BonusInfos.xml` gives latitudes on a 0-10 scale (Coffee max
   5, Tea 3-9, Wheat 2-8, Cow max 8, Sheep min 3) while `CvPlot::getLatitude` returns degrees (0-90), so an event can
   place coffee or tea only within a few degrees of the equator (the live coffee and tea discovery events suffer from
   it). Silk and Iron Ore have no latitude limit, so they are the two resources this batch makes appear, and verify_qa
   proves the trigger's plot conditions match their placement rules. What cannot be filtered: a plot that already has
   a resource (`SetOptionalVector` drops `NONE`, so "no bonus" cannot be required); then that one button is greyed out
   and the other two remain.
5. **The free choice.** Every trigger's first choice costs nothing and changes no plot, so the popup always opens and
   the trigger is always marked fired when taken. Fifteen of them do nothing at all (an honest "throw it away"), one
   gives a few festival turns (the philosopher's run).
6. **Permanent effects** (`iHappy`, `iHealth`, free specialists, building commerce, plot yield, resources) appear only
   on these non-recurring triggers. Building bonuses only where the trigger requires exactly that building (Jeweler,
   Anatomy Lab, Radio Telescope, Focused Sunlight Plant); they last until x93 (Jeweler replaced by the Manufacturing
   District) or for good (the other three). The two any-of gates (Flint Knapper or Fire Pit; Radar Station or
   Laboratory) carry no building bonus.
7. **Not used, on purpose:** `iFood` / `iFoodPercent`, `BuildingExtraHappies` / `BuildingExtraHealths`, free buildings,
   free units, Golden Ages, population changes, Properties, `TechFlavors`, Python.
8. **Magnitudes** follow the same-era bands of rounds 2 and 3 (EE / EL notes, OE for space): gold Ancient 50-90,
   Industrial 700-1200, Atomic 1200-2000; culture Medieval 200, Renaissance 500, Information 2000; research percent 10
   (EE used 10-15, EL 10-12); permanent +1 happy / +1 health early, +2 happy in Nanotech; building bonuses +1 gold
   early (Jeweler), +2 research (Anatomy Lab, base +5), +4 research (Radio Telescope, base +5), +200 research (deep-space
   Focused Sunlight Plant; the Deep Space Telescope gives +400, OE gave +400 to an orbital institute); one free
   Scientist (Classical) and one free Priest (Medieval), as EE's milestones did; festival 4-10; anger 1 in follow-ups.
9. **Weights**: 25-30 for long building windows, 40 for rare gates (coffee, the National Wonder, deep space), 50-60 for
   the five named-tech triggers whose windows are only as long as the tech stays unresearched. Core: COOKING 50 with
   building multiplication, early one-time events typically 5-30; EL 30-45. All `iPercentGamesActive` 100.
10. **Text.** Each popup tells the discovery as it happens in the player's city, with roles instead of names (a
    goatherd, a philosopher, an eighteen-year-old chemist), and closes with one accurate line that names the real
    story (Vitruvius on Archimedes, Pliny, the Classic of Tea, Galvani and Volta, Perkin, Percy Spencer, New Jersey).
    Real names therefore never claim a person lived in the player's city. Popup bodies 81-90 words, buttons up to 12
    words, ASCII, American spelling, no quotes, brackets or percent signs. Legends are told as legends ("Chinese legend
    tells", "some say", "by most accounts", "the old story", "so goes the usual story"). No living person is named.
11. **Art.** 16 briefs, one per trigger, each a concrete funny scene (the old fire-keeper offended by the knapper's
    sparks, the cook with the empty soup pot, the egg about to burst in the colleague's face) with palette notes and
    "no text". The two replacement pictures are `hz_qa_fools_gold` and `hz_qa_hot_stones`.

## DLL facts relied on (read in `HorizonsDev\engine\c2c\Sources`)

* `CvInfos.cpp` `CvEventInfo::read` reads `Tech`, `iTechPercent`, `BonusType`, `iBonusChange`, `PlotExtraYields`,
  `FreeSpecialistCounts`, `BuildingExtraCommerces`; `CvEventTriggerInfo::read` reads the plot block, `AndPreReqs`,
  `ObsoleteTechs` (any one ends the trigger, `CvPlayer::isEventTriggerPossible`).
* `CvPlayer::canDoEvent` checks gold, `getBestEventTech` (named tech or current research, `isValidEventTech`), the city
  (`CvCity::canApplyEvent`) and the event plot (`CvPlot::canApplyEvent`) for every choice.
* `CvPlayer::applyEvent`: plot changes (`CvPlot::applyEvent`: bonus set, plot extra yield added) are applied once and
  are not replayed on a modifier recalculation; city modifiers (happy, health, specialists, building commerce) are
  replayed from the city's remembered events.
* `CvPlayerAI::AI_eventValue` values a named-tech percent at cost x percent, free specialists, happy / health, building
  commerce and a new resource, and current-research percent at zero (no `TechFlavors`); so the AI mostly takes the
  cash-in or the named research.
* `CvGameTextMgr::setEventHelp` shows the resource (`TXT_KEY_EVENT_BONUS_GROWTH`), the beakers toward the named tech,
  the plot yield, the free specialist and the building commerce on each button.

## Things I am not sure about - please look at these

* **Frequency.** Not simulated. The five named-tech triggers live only while their tech is researchable (one grid
  column, but side techs such as Sericulture, Folk Medicine or Glass Blowing often wait many turns); weights 50-60
  compensate. A player who beelines those techs will rarely see them. Switching them to current research would widen
  the windows at the cost of the named tech in the help text.
* **Dancing goats needs coffee** within a city radius in the Medieval era, so many games will never see it. The guide's
  idea (coffee appears) is blocked by the latitude scale described above - worth a look by whoever owns the bonus XML,
  because the live coffee, tea and wheat discovery events are affected too.
* **Greyed-out resource buttons** when the picked plot already holds a resource (cannot be filtered in XML).
* **Facts to double-check**: Nairon's first written account (I wrote "seventeenth century", it is 1671); Spencer's
  egg "by most accounts in the face of a colleague"; FOOLS_GOLD's closing line rests on one study's reading of
  microwear (Sorensen, Claud and Soressi 2018, hence "seem to carry the wear of it"); HOT_STONES' "archaeologists
  think ... long before anyone made a pot" and "cracked stones ... turn up at old camps all over the world".
  Already corrected after the lead's fact-check (2026-11-12, sources checked by the reviewer's helper): MAUVE "The old
  royal purple came from sea snails" (the 1850s purples were lichen dyes and murexide); BOOK_OF_WARNINGS "One of the
  oldest known mentions of gunpowder" (the ninth-century passage gives no proportions, a formula of 808 is older);
  PIGEONS "the hiss barely changed" (Wilson's Nobel lecture: only a small reduction); EUREKA "made as an offering for
  the temple" (Vitruvius: a votive crown); NATRON "Pliny the Elder tells this story" (no "exactly"); ACCIDENTAL_LENS
  closes "by accident, in a fire lit for something else". Texts only; no effect changed.
* **Deep-space only**: ACCIDENTAL_LENS needs a Deep Space Focused Sunlight Plant (which itself needs a Deep Space
  Factory and Telescope), so on maps without deep-space cities it never fires.
* **Strength of the free Scientist and Priest** (permanent, one city, once per game): in line with EE's milestones, but
  they are the strongest look-closer rewards in the batch.
* **Pictures**: 16 are requested; until they are painted the `EventArt` paths point at missing files, as in the other
  event batches.

## Validator

```
python HZ\tools\hz_validate.py HZ\staging\QA
  files: 3  (EventInfo x1, EventTriggerInfo x1, TEXT x1)
  new buildings: 0 (WW 0, NW 0, regular 0); events: 50; triggers: 16; text keys: 84
  ERRORS: 0   WARNINGS: 0

python HZ\tools\hz_validate.py HZ\staging
  ERRORS: 0   WARNINGS: 6     <- none in QA: 2 LD leader names that match great persons (known),
                                 4 QZ memorial buildings without PrereqTech (another round-4 batch)

python HZ\staging\QA\_work\gen_qa.py      -> self-check OK
python HZ\staging\QA\_work\verify_qa.py   -> verify_qa: all checks passed
```
