# Batch FA - three religions (round 8 "Crescendo", family "Faith and firms")

Author: agent `r8-fa`, 2026-11-14. Guide section 8.1, facts `content\r8\ENGINE_FACTS_R8_FAITH.md` (1.3, 2, 6.1, 6.3).
Everything is written by `_work\gen_fa.py` (one table); `_work\verify_fa.py` checks the batch's own rules;
`_work\peek_rel.py` is a read-only helper that summarised the live religious buildings used as models.

## Files

| file | what |
|---|---|
| `Modules\Horizons\Horizons_FA_CIV4ReligionInfo.xml` | RELIGION_HZ_DREAMING (TGA 29), RELIGION_HZ_BON (30), RELIGION_HZ_MITHRAISM (31) |
| `Modules\Horizons\Horizons_FA_CIV4BuildingInfos.xml` | 18 buildings: per religion 3 tiers + 1 own building + 1 World Wonder + 1 holy-city shrine |
| `Modules\Horizons\Horizons_FA_CIV4UnitInfos.xml` | 3 missionaries |
| `Modules\Horizons\Horizons_FA_CIV4ArtDefines_Unit.xml` | 3 unit art defines: live missionary models, new buttons |
| `Modules\Horizons\zDepend_Horizons_FA_CIV4UnitInfos.xml` | UNIT_PROPHET merge: ReligionSpreads (3 x 100) + Buildings (3 shrines) + FormationType restated |
| `XML\GameText\Modules\Horizons\Horizons_FA_CIV4GameText.xml` | 75 keys: per founding tech name / _ADJECTIVE / _PEDIA / _QUOTE / _STRATEGY (the religion uses the tech's keys, live convention), 18 x 3 building keys, 3 x 2 unit keys |
| `techs_FA.tsv` | the 3 founding technologies (header as the coordinator asked, with `leaf_under`) |
| `art_FA.tsv` | 36 rows: 3 tech icons, 3 religion buttons (+ `_D` twins asked for in the brief), 3 glyph requests, 3 unit icons, 18 building icons, 6 splashes (3 wonders, 3 shrines) |

## Founding technologies (`techs_FA.tsv`; the architect places them)

| Type | name | era | leaf under | cost column assumed |
|---|---|---|---|---|
| TECH_HZ_THE_DREAMING | The Dreaming | Prehistoric | plan: Animism (proposed + Petroglyphs) | 14 |
| TECH_HZ_BON | Bon | Ancient | plan: Astrology (proposed + Divination) | 31 |
| TECH_HZ_MITHRAISM | Mithraism | Classical | plan: Geocentrism (proposed Calendar + Military Training) | 40 |

The architect placed the three in `TECH_PLAN_R8.tsv` on 2026-11-14 23:43 (one parent each); `techs_FA.tsv` now
repeats the plan's parents, and the costs were regenerated against the plan's cost columns (2026-11-15).

All three: `ADVISOR_RELIGION`, `bGlobal 1`, `FirstFreeProphet UNIT_PROPHET`, leaves (no technology may require them -
ENGINE_FACTS_R8_FAITH 2.4; `verify_fa.py` checks the plan for this once the rows exist). Names follow the live
convention (the tech's display name IS the religion's name: "Shinto", "Tengriism"). The generator reads the cost
column from `TECH_PLAN_R8.tsv` (thread FA) as soon as the architect writes it, and falls back to "latest parent + 1"
until then; re-run `gen_fa.py` after the plan lands - the building costs follow automatically.

## What was made

Costs: the house table (`survey\house_cost_rule.txt`) at max(founding tech's cost column, the special-building
class's technology - Temple: Priesthood 26, Monastery: Meditation 33, Cathedral: Musical Notation 40 - , the
building's own PrereqTech); World Wonders x6. Shrines have no iCost: they are built only by the Great Prophet,
exactly like the 29 live shrines.

| building | class | religion | tech / gate | cost | effect |
|---|---|---|---|---|---|
| Bora Ground | (base, like Druid / Shaman altars) | Dreaming | - | 80 | +1 happy (state religion), +1 culture, priest, +1 education, religion +2 |
| Corroboree Ground | MONASTERY_II (missionary) | Dreaming | Bora Ground | 80 | +1 happy, +2 culture, +2 education |
| Painted Rock Shelter | CATHEDRAL_II | Dreaming | Mysticism, Corroboree Ground | 98 | +1 happy (state), +3 culture, +2 percent culture, 2 priests, +2 education, +1 tourism |
| Cultural Burning Grounds | own | Dreaming | - | 80 | +1 food, flammability -5 (static property, as live fire buildings) |
| Baiame's Ngunnhu | World Wonder | Dreaming | Fishing, river | 480 | +3 food, +1 health, +1 happy, +3 culture (doubling), 2 Prophet points, +2 tourism |
| Murujuga | holy-city shrine | Dreaming | Great Prophet | - | +4 culture (doubling), GlobalReligionCommerce, 1 Prophet point, +3 tourism |
| Bon Temple | TEMPLE | Bon | - | 200 | +1 happy (state), +2 culture, priest, +1 education |
| Bon Monastery | MONASTERY (missionary) | Bon | - | 216 | +1 research, +2 culture, +1 health, heals people, -10 percent war weariness, +2 education |
| Bon Dialectic School | CATHEDRAL | Bon | Bon Temple + Bon Monastery | 280 | +2 research, +5 percent research, +2 percent culture, +1 happy, +1 happy (state), priest + scientist, +5 education |
| Ma Tri Mantra Wall | own | Bon | - | 200 | +1 happy, +2 culture, -10 percent war weariness |
| Yeru Wensakha | World Wonder | Bon | Philosophy, Bon Monastery | 1512 | +4 research, +3 culture (doubling), free priest, +1 happy (state), 2 Prophet points, +6 education |
| Menri Monastery | holy-city shrine | Bon | Great Prophet | - | +2 research, +4 culture (doubling), GlobalReligionCommerce, +3 education |
| Mithraeum | TEMPLE | Mithraism | - | 280 | +1 happy (state), +1 gold, +1 culture, priest, +1 education |
| Mithraic Brotherhood | MONASTERY (missionary) | Mithraism | - | 280 | +10 percent military production, +1 gold, +1 culture, +2 education |
| Painted Mithraeum | CATHEDRAL | Mithraism | Mithraeum | 280 | +1 happy, +2 happy (state), +2 culture, +2 percent culture, 2 priests, -15 percent war weariness, +3 education |
| Frontier Mithraeum | own | Mithraism | Barracks | 280 | +2 XP for land units, -10 percent war weariness |
| Carnuntum Mithraeum | World Wonder | Mithraism | Paved Roads, Mithraeum | 1680 | +3 XP land units, +15 percent military production, +1 happy (state), +3 culture (doubling), 2 Prophet points |
| Mithraeum of San Clemente | holy-city shrine | Mithraism | Great Prophet | - | +2 gold, +4 culture (doubling), GlobalReligionCommerce, +3 tourism |

Missionaries (copies of UNIT_TENGRI_MISSIONARY; spread 80, iCost 110, PrereqAndBuildings = the religion's
monastery class; each is the religion's FreeUnit x1): Message Stick Carrier (model of the Shaman missionary), Bonpo
Lama (Buddhist missionary model), Mithraic Initiate (Hellenic missionary model).

Religions: spread factor 10 / 15 / 30 (the Dreaming is not a proselytising faith; Mithraism spread fastest of the
three in history); commerces (gold, research, culture) - global 0/0/1, 0/1/1, 1/0/1; holy city culture 4 / 3 / 3;
state religion culture 2 / 1 / 1 - inside the range of the live Prehistoric, Ancient and Classical faiths. Founding
movies and sounds reuse live ones (Shaman, Tengri, Hellenism), as Cao Dai does.

## Decisions and doubts

* **Tiers by era.** The Dreaming uses the live Prehistoric pattern (Druidic Traditions, Shamanism): a plain base
  building, MONASTERY_II and CATHEDRAL_II, because SPECIALBUILDING_TEMPLE needs Priesthood (Ancient). Bon and
  Mithraism use TEMPLE / MONASTERY / CATHEDRAL like Shinto and Asatru. For Mithraism the "monastery" class is the
  Brotherhood (the cult had no monks; live precedent: Hellenism's monastery class is its Gymnasia).
* **Missionaries of faiths that did not proselytise.** The Dreaming and Mithraism did not send missionaries. The
  units are named for what really carried them: the message-stick messenger who summoned neighbours to ceremonies,
  and the initiate who moved with the army and trade; the pedia says so plainly.
* **Bon glyph.** The true emblem of Bon is the left-turning yungdrung (swastika). At 16 pixels it would read as a
  swastika to most players, so the art row asks for a white mountain peak under a sun disc instead (Zhangzhung's
  holy mountain). Coordinator may decide otherwise; the texts explain the yungdrung.
* **Sensitive content.** No secret-sacred matter is described: only what the communities and public sources present
  publicly (bora layout, public corroborees, public rock art). No named deceased Aboriginal person appears (a
  widespread cultural protocol). The Murujuga custodian quoted at the UN in 2022 is not named (a living person).
* **Santa Prisca verse rejected.** "Et nos servasti eternali sanguine fuso" is widely quoted for Mithraism, but
  Panciera (1979) and a 2014 review after restoration show "servasti eternali" is very doubtful - not used.
* **"Mithraism" as a name** is a modern word; the Romans spoke of the mysteries of Mithras. Kept, as the live
  religion names are modern too.
* **Not done (optional extras of 6.1 step 8):** `UNITCOMBAT_RELIGION_*` classes; leader `FavoriteReligion`
  (fitting: the Tibetan civilization of batch LD for Bon, the core Aborigines for the Dreaming - another batch's /
  core files, so only proposed); CIVIC_CHURCH / CIVIC_RELIGIOUS lists (civics never merge); a link to round 7's
  civic CIVIC_HZ_MYSTERY_CULTS (would suit Mithraism; needs a civic batch).
* **Two UNIT_PROPHET merge entries in round 8** (this batch and FB): each module entry is merged onto the result of
  the previous one by `copyNonDefaults`, and both lists are united (ENGINE_FACTS_R8_FAITH 6.1 step 5), so two files
  should be fine - GUESS until test R1 shows all six shrines in the Prophet's build list.
* **Glyphs depend on test F0** (ENGINE_FACTS_R8_FAITH 3.3): in this install religion font characters may be invisible
  for all religions; the cells 8608-8613 still have to be painted.

## Validator (`python tools\hz_validate.py staging\FA`)

Last run: `ERRORS: 66   WARNINGS: 30`. Every error is the tool not knowing round 8's new kind:
* 63 x `unknown identifier RELIGION_HZ_DREAMING / _BON / _MITHRAISM` (in buildings, units and the Prophet merge) -
  the validator does not read `*_CIV4ReligionInfo.xml` yet ("file name does not match any known kind" warning);
* 3 x `no <iCost>` on the three holy-city shrines - correct by design: live shrines (BUILDING_THE_ISE_JINGU,
  BUILDING_KHAN_TENGRI ...) have no iCost and are built only by the Great Prophet (ENGINE_FACTS_R8_FAITH 6.1 step 4).
Warnings: 14 x "no PrereqTech" (religious buildings are gated by PrereqReligion, as all live ones), 15 tech text keys
"not referenced" (the weave tool writes the tech XML; the religions reference 9 of them), the religion file kind.
The schema validation of buildings and units passes. `verify_fa.py` checks the religion file against the live
Shinto entry's tag order instead.

`verify_fa.py`: `verify_fa: 0 errors, 0 warnings` (TGA unique / contiguous / no clash with live or FB; founding tech
new, one per religion, leaf in the plan; religion tag order = live Shinto; class set per era; one shrine each and all
in the Prophet merge; missionary = FreeUnit, UNITAI_MISSIONARY, spreads only its own religion, needs its
monastery class; cost rule; texts ASCII, no forbidden characters, quote format; display names unique against
`names_existing_r8.tsv` and all staged batches; art rows complete). Negative test: TGA 31 -> 28 gives 2 errors.

## Quotations (technology quotes)

1. The Dreaming: "One cannot 'fix' The Dreaming in time: it was, and is, everywhen." - W. E. H. Stanner, essay "The
   Dreaming" (1953; printed in T. A. G. Hungerford (ed.), Australian Signpost, 1956; repr. in The Dreaming and Other
   Essays, 2009, p. 58). Verified wording: keithlyons.me/?p=12914, themathesontrust.org/papers/art/nature/The_dreaming.pdf
   (text headed "The Dreaming (1953)"), Wikipedia "Dreamtime" (cites Stanner 2009 p. 58).
2. Bon: "Om ma tri mu ye sa le du." - the great mantra (Ma Tri) of Yungdrung Bon, one of its three heart mantras,
   which anyone may recite. Sources: ravencypresswood.com "The Three Essence Mantras of Yungdrung Bon" (2016);
   Himalayan Art Resources item 54457 ("om ma tri mu ye sa la du"); Olmo Ling daily prayers. An epigraph from the
   tradition's own liturgy rather than a sentence of a person (guide: "an honest epigraph from a primary document").
3. Mithraism: "To the Unconquered Sun God Mithras, patron of their empire, the most devout Jovian and Herculian Augusti
   and Caesars restored this sanctuary." - imperial altar at Carnuntum, AD 308. Latin: D(eo) S(oli) I(nvicto)
   M(ithrae) / FAVTORI IMPERII SVI / IOVII ET HERCVLII / RELIGIOSISSIMI / AVGVSTI ET CAESARES / SACRARIVM /
   RESTITVERVNT (carnuntum.at magazine "Mithras in Carnuntum: a cult between military and mystery", photo caption
   KHM Wien AS III 123). Translation ours, literal.

## Sources of facts (checked 2026-11-14)

* Dreaming terms (Tjukurpa, Jukurrpa, Ngarrankarni, Wongar, Alcheringa), Gillen 1896 "dream times" taken up by Spencer
  (the word Dreamtime), while Stanner's 1953 essay calls it The Dreaming as many Aboriginal people did in English
  (REVIEW_FA finding 5), Stanner
  "everywhen", songlines holding water / burning knowledge: en.wikipedia.org/wiki/Dreamtime.
* Murujuga: over one million petroglyphs, some dated to more than 45,000 years; traditional owners the Yaburara,
  killed in great numbers in the Flying Foam massacre of February-May 1868 (Wikipedia "Flying Foam massacre"; 150th
  anniversary marked 2018, SBS / NITV - the Murujuga article's "1869" is wrong, REVIEW_FA finding 3); since then five
  peoples, Yaburara, Ngarluma, Mardudhunera, Yindjibarndi, Wong-Goo-Tt-Oo, care for it together; national heritage 2007; World
  Heritage July 2025 (47th session, Paris); 2022 UN statement "The rock art archives our lore": en.wikipedia.org/wiki/Murujuga.
* Baiame's Ngunnhu: Ngemba Wayilwan custodians, Baiame's net, two sons, shared use, traps allocated to family groups,
  400 m rock bar, largest system recorded, "may be the oldest human construction", NSW SHR 11 Aug 2000, National
  Heritage List 3 June 2005: en.wikipedia.org/wiki/Brewarrina_Aboriginal_Fish_Traps.
* Bora: eastern Australia initiation; two circles joined by a path (south-east), larger public, smaller sacred; SE
  Queensland / eastern NSW; Baiame; sky bora in the Milky Way: en.wikipedia.org/wiki/Bora_(Australian).
* Corroboree: Dharug garaabara; sacred, festive or warlike; 1885 Grand Corroboree at Adelaide Oval, about 100
  performers, about 20,000 spectators, profits to the performers: en.wikipedia.org/wiki/Corroboree.
* Message sticks: designated messengers, carried visibly (spear tip, net bag, headband), envoy's right of passage,
  message spoken with the marks, summons to mortuary / initiation ceremonies and corroborees, median 17 cm:
  en.wikipedia.org/wiki/Message_stick.
* Rock art: Ubirr (Kakadu) X-ray art in the main gallery, painted and repainted for millennia; Wandjina repainted by
  the Mowanjum community, repainting tied to the monsoon in Mowanjum belief: en.wikipedia.org/wiki/Ubirr,
  en.wikipedia.org/wiki/Wandjina.
* Cultural burning: term "fire-stick farming" coined by Rhys Jones 1969; Noongar "cold fire"; 2019 Darwin Centre for
  Bushfire Research study: en.wikipedia.org/wiki/Fire-stick_farming.
* Bon: Tonpa Shenrab Miwoche, Olmo Lungring / Tazig, Zhangzhung around Kailash, persecutions under Drigum Tsenpo and
  Trisong Detsen (r. 740-797), Shenchen Luga early 11th century, Bon Kanjur and Tenjur, Nine Ways to Dzogchen,
  left-facing yungdrung "indestructibility and eternity", more than 300 monasteries before the occupation,
  recognition 1979 by the Tibetan government in exile (Bon representatives in Dharamshala, equal rights with the
  Buddhist schools), restated by the Dalai Lama 1987 (REVIEW_FA finding 7), about 400,000 followers (2019):
  en.wikipedia.org/wiki/Bon.
  Counterclockwise circumambulation by Bonpos: en.wikipedia.org/wiki/Mount_Kailash.
* Menri: founded 1405 by Nyamme Sherab Gyaltsen (1356-1416) on Mount Shari Phowa, Tobgyal, Tsang; Yeru Wensakha
  founded 1072, destroyed by flood 1386; debating college 1947; four colleges, 250 branches, 400-500 monks in 1959;
  refounded at Dolanji 1967 by Lungtok Tenpai Nyima and Lopon Tenzin Namdak; one of two Bon geshe programmes with
  Triten Norbutse: en.wikipedia.org/wiki/Menri_Monastery.
* Yeru Wensakha founder Dru Jetsun / Druje Yungdrung Lama, 1072: treasuryoflives.org/en/institution/Yeru-Wensakha;
  studybuddhism.com "Bonpo Monasteries: Menri". Name spellings vary (noted in the pedia).
* Mithraism: mithraea appear in the last quarter of the 1st century AD; army 1st-4th century; suppressed by the end
  of the 4th; soldiers, merchants, customs officials, minor bureaucrats, freedmen and slaves; 15-30 diners, rarely
  over 40; seven grades and planets; Felicissimus mosaic at Ostia; syndexioi (handshake with the pater); Cumont's
  "Roman form of Mazdaism" rejected since the 1970s (Hinnells, Gordon, Beck); Dura-Europos graffiti list members by
  grade, prophets with scrolls: en.wikipedia.org/wiki/Mithraism.
* Mithraeum form (cave or imitation, benches for the meal, roof openings in some): en.wikipedia.org/wiki/Mithraeum.
* San Clemente: mithraeum about 200 AD in an insula courtyard, 9.6 m x 6 m, pumice-lined apse, tauroctony altar,
  pater Cnaeus Arrius Claudianus, found 1867, explorable from 1914, basilica just before 1100, Great Fire of 64:
  en.wikipedia.org/wiki/Basilica_of_San_Clemente_al_Laterano.
* Carnuntum: five mithraea, Legio XV Apollinaris then XIV Gemina, altar KHM Wien AS III 123, cults banned 391-392:
  carnuntum.at magazine (above); conference 11 November 308, Licinius made Augustus of the West: Wikipedia
  "Conference of Carnuntum" (mirrors). Constantine at the Milvian Bridge 312: general knowledge.
* Carrawburgh (Brocolitia): mithraeum early 3rd century, found 1949, excavated 1950, three monuments by prefects of
  Cohors I Batavorum: en.wikipedia.org/wiki/Carrawburgh; ordeal pit early 3rd century: Wikipedia "Mithraism".
  Housesteads and Rudchester mithraea: both excavated (Housesteads 1822 / 1898, Rudchester 1844 / 1953), confirmed by
  the reviewer (REVIEW_FA finding 9).
* Capua: initiation scenes on the front panels of the side benches, painted tauroctony at the end (Vermaseren,
  Mithriaca I, 1971; mithraeum.eu monument pages); Dura-Europos: Mithras as mounted archer hunting, found 1934, rebuilt
  at the Yale University Art Gallery: Wikipedia "Mithraeum of Dura-Europos", duraeuropos.artgallery.yale.edu.

## Open

* Re-run `gen_fa.py` once `TECH_PLAN_R8.tsv` has the FA rows (cost columns); `verify_fa.py` then also checks the leaf rule.
* hz_validate needs the ReligionInfo kind (r8-tools-val) - then the 63 identifier errors go.
* In-game tests R1-R4 and F0-F2 of ENGINE_FACTS_R8_FAITH section 7.

## Review round (r8-rev-society, REVIEW_FA, 2026-11-15)

Applied in `gen_fa.py`, regenerated: Murujuga massacre year 1868 and the Yaburara as traditional owners (findings 3,
4); the Dreaming / Dreamtime wording (5); costs against the plan (6: Mithraism cost column 40 -> its four buildings
280, Carnuntum 1680); who recognised Bon in 1979 (7); "the two monasteries in exile" (8). The Carnuntum Mithraeum's
PrereqTech moved from Citizenship (cost column 38) to Paved Roads (40), so that the house rule (founding column 40) and
hz_validate's PrereqTech check give the same 1680. After the fixes: `verify_fa: 0 errors, 0 warnings`; hz_validate
`ERRORS: 66` = 63 unknown RELIGION_HZ_* + 3 shrines without iCost (as before, by design).
