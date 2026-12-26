# Batch ID - new civics in the live categories, part 1 (round 11 "Grandeur")

Status 2026-11-28: COMPLETE and checked (validator, names, verifier, fact check). The generator `_work\gen_id.py`
holds every name, number and text.

## The list (15 civics; plan rows `batch` = ID of `content\r11\civics\CIVICS_PLAN_R11.tsv` minus three)

| category | Type | display name | technology (plan / fallback) | one-line effect |
|---|---|---|---|---|
| Government | CIVIC_HZ_TWO_PARTY_SYSTEM | Two-Party System | TECH_HZ_POLITICAL_PARTIES / TECH_JOURNALISM | gold, anger down, steadier in war; city-count maintenance |
| Government | CIVIC_HZ_SOCIAL_DEMOCRACY | Social Democracy | TECH_HZ_WELFARE_STATE / TECH_APPLIED_ECONOMICS | yields, happiness, health; gold penalty |
| Rule | CIVIC_HZ_DIGITAL_RESIDENCY | Digital Residency | TECH_HZ_DIGITAL_STATEHOOD / TECH_HZ_E_GOVERNMENT | gold and research, trade route, foreign routes; espionage penalty |
| Rule | CIVIC_HZ_SELF_GOVERNING_COLONIES | Self-Governing Colonies | TECH_HZ_FOUNDER_POPULATIONS / TECH_DEEP_SPACE_COLONIES | other-area maintenance down, anger down; capital commerce penalty |
| Power | CIVIC_HZ_UNIVERSAL_SUFFRAGE | Universal Suffrage | TECH_WOMENS_SUFFRAGE (live) | happiness, health; war weariness up |
| Power | CIVIC_HZ_TRIPARTISM | Tripartism | TECH_HZ_OCCUPATIONAL_SAFETY / TECH_LABOR_UNIONS | production, happiness, Labor Union happier |
| Power | CIVIC_HZ_CONSTITUTIONAL_COURT | Constitutional Court | TECH_HZ_HUMAN_RIGHTS (live) | commerce, happiness, crime down |
| Military | CIVIC_HZ_CONDOTTIERI | Condotta (renamed: "Condottieri" is RW's unit) | TECH_HZ_FREE_COMPANIES / TECH_CHIVALRY | great generals, military production, war weariness down; gold penalty |
| Military | CIVIC_HZ_RESERVE_SYSTEM | Reserve System | TECH_HZ_GENERAL_STAFF / TECH_MILITARY_SCIENCE | conscripts, free unit upkeep, XP; war weariness up |
| Religion | CIVIC_HZ_CIVIL_RELIGION | Civil Religion | TECH_HZ_NATIONAL_SYMBOLS / TECH_ROMANTICISM | culture, happiness, other faiths content, war weariness down |
| Religion | CIVIC_HZ_LIBERATION_THEOLOGY | Liberation Theology | TECH_HZ_SLUM_UPGRADING / TECH_URBAN_CULTURE | state religion happiness, anger down, culture; gold penalty |
| Society | CIVIC_HZ_CIVIC_NATIONALISM | Civic Nationalism | TECH_HZ_NATIONAL_SYMBOLS / TECH_ROMANTICISM | gold and culture, happiness, great generals |
| Society | CIVIC_HZ_FREE_PRESS | Free Press | TECH_HZ_PAMPHLETEERING / TECH_LIBERALISM | research and culture, great people; espionage and war weariness penalties |
| Economy | CIVIC_HZ_JUST_WEIGHTS | Just Weights | TECH_HZ_MARKET_WARDENS / TECH_CODE_OF_LAWS | gold, Market Scales happier, crime down |
| Economy | CIVIC_HZ_MARKET_DESIGN | Market Design | TECH_HZ_MECHANISM_DESIGN / TECH_HZ_DISTRIBUTED_LEDGERS | gold and research, trade commerce, health, cheaper corporations |

## The three drops (decision 6.3: Government, Rule and Economy end at 21 civics each)

- **Government - Deliberative Democracy dropped.** Its subject (citizens drawn by lot who deliberate: British Columbia
  2004, Ireland 2016-18) is already told, with the same two examples, by the live round-8 civic Demarchy (VA), and its
  planned lines (C 0/4/4/0, anger -5, WW +15) are a weaker copy of the live Liquid Democracy (C 0/5/7/-5, anger -10,
  WW +30, GP +20) one column before Technocracy: a near-equal pair (trap 10). Two-Party System and Social Democracy
  each fill a real gap (Democracy 73 -> Totalitarianism 98; Totalitarianism 98 -> Liquid Democracy 129).
  The planner proposed dropping Two-Party System instead; I keep it because it is the only party-system civic and the
  Forum thread pairs its Political Club with it.
- **Rule - Home Rule dropped.** Devolution inside the realm is the subject of the live round-7 civic Subsidiarity (TV,
  Atomic, new column 104: "far provinces cheap", maintenance -5/-15, Y 4/4/4) in the same era; Home Rule's planned
  lines (distance -15, capital C -3/-3/0/0, happy +1, culture +3) would sit beside it as a near-equal. Digital
  Residency (124 -> 140) and Self-Governing Colonies (154 -> 173, the only Rule civic for space habitats on other
  areas) fill gaps no live civic covers. The planner proposed dropping Self-Governing Colonies.
- **Economy - Distributed Manufacturing dropped** (as the planner proposed). Fab labs and the maker movement are the
  hardware branch of commons-based peer production, the subject of the live Peer Production (VB, new column 150)
  one era step later; Just Weights fills the longest early gap (Palace Economy 26 -> Guilds 51) and Market Design the
  Green 106 -> Platform Economy 129 gap.

## Files

- `Modules\Horizons\Horizons_ID_CIV4CivicInfos.xml` (15 civics, no option, no merge entry)
- `XML\GameText\Modules\Horizons\Horizons_ID_CIV4GameText.xml` (45 keys: name, pedia, strategy)
- `art_ID.tsv` (15 icon requests `hz_civic_<name>`)
- `_work\gen_id.py` (THE table), `_work\verify_id.py` (checker), `_work\compare_ID.md` (compare table, `verify_id.py --tables`),
  `_work\table_ID.txt`, `_work\techs_used_ID.tsv` (technology actually used per civic), `_work\live_id.py` (live neighbours
  with new-grid columns -> `live_ID.txt`), `_work\explore_id.py` (read-only lookups)

## Technologies (re-run `gen_id.py` whenever TECH_PLAN_R11.tsv changes)

The generator uses the planned technology if TECH_PLAN_R11.tsv holds it, else the plan's live fallback (state at the
last run, 2026-11-28, the plan holds 75 of 212 draft technologies and no `.final` marker):

| civic | planned | used now | era / new column |
|---|---|---|---|
| Two-Party System | TECH_HZ_POLITICAL_PARTIES | planned | Renaissance 74 |
| Social Democracy | TECH_HZ_WELFARE_STATE | fallback TECH_APPLIED_ECONOMICS | Atomic 100 |
| Digital Residency | TECH_HZ_DIGITAL_STATEHOOD | fallback TECH_HZ_E_GOVERNMENT | Information 124 |
| Self-Governing Colonies | TECH_HZ_FOUNDER_POPULATIONS | fallback TECH_DEEP_SPACE_COLONIES | Transhuman 153 |
| Universal Suffrage | TECH_WOMENS_SUFFRAGE (live) | - | Industrial 85 |
| Tripartism | TECH_HZ_OCCUPATIONAL_SAFETY | fallback TECH_LABOR_UNIONS | Industrial 84 |
| Constitutional Court | TECH_HZ_HUMAN_RIGHTS (live, round 7) | - | Atomic 104 |
| Condotta | TECH_HZ_FREE_COMPANIES | planned | Medieval 58 |
| Reserve System | TECH_HZ_GENERAL_STAFF | fallback TECH_MILITARY_SCIENCE | Industrial 79 |
| Civil Religion | TECH_HZ_NATIONAL_SYMBOLS | fallback TECH_ROMANTICISM | Industrial 79 |
| Liberation Theology | TECH_HZ_SLUM_UPGRADING | fallback TECH_URBAN_CULTURE | Atomic 112 |
| Civic Nationalism | TECH_HZ_NATIONAL_SYMBOLS | fallback TECH_ROMANTICISM | Industrial 79 |
| Free Press | TECH_HZ_PAMPHLETEERING | planned | Renaissance 74 |
| Just Weights | TECH_HZ_MARKET_WARDENS | planned | Classical 46 |
| Market Design | TECH_HZ_MECHANISM_DESIGN | fallback TECH_HZ_DISTRIBUTED_LEDGERS | Information 126 |

The numbers were chosen to fit both the fallback and the draft window of each civic (the eras match or differ by one).
`verify_id.py` rule D fails if the staged technology no longer matches the plan rule, so a stale run is caught.

## The civics: neighbours (live, new grid) and why a player would pick each

All: anarchy 1 (the live weight of all seven categories, rule L), `iInflation` 0, 2-4 effect lines + upkeep, whitelist
tags only; rule P of the verifier finds every civic a sidegrade against its nearest live neighbours (and no dominance
against any live civic within 15 columns). AI ratings in `_work\compare_ID.md`.

- **Two-Party System** (MEDIUM): commerce 5/2/0/0, anger -10 percent, war weariness -15, city-count maintenance +10.
  Neighbours Constitutional Monarchy 71 / Democracy 73 and Totalitarianism 98. Cheaper and narrower than Democracy;
  against Constitutional Monarchy (yields and +2 flat happiness) it wins gold and a percent anger cut that grows with
  city size, and war weariness. Pick it for large cities and long wars without Democracy's HIGH upkeep.
- **Social Democracy** (HIGH): yields 2/3/2, happy +2, health +1, gold -3, city-count +10. Between Totalitarianism 98
  and Liquid Democracy 129 (a 31-column gap). A peaceful, broad, healthy government paid in gold.
- **Digital Residency** (MEDIUM): commerce 4/2/0/-5, +1 trade route, foreign routes +10, distance -10. Beside Open
  Government 124, before Grid / Polystate 140. Trade-route precedents of the era: Platform Economy (+2), Democracy and
  Polycentric Governance (+1). For a trading empire that does not need secrets.
- **Self-Governing Colonies** (HIGH, AI weight 3 because other-area maintenance is AI-blind): other-area maintenance
  -15 (precedent CIVIC_HZ_HIGH_FRONTIER -15), anger -5 percent (scales with orbital megacities), capital commerce
  -5/0/-5/0, distance -10. Between Machine Rule 153 / Mind Control 154 and Societal Molding / Phronesis / Polycentric
  Governance 173. For an empire of habitats and colonies on other areas.
- **Universal Suffrage** (MEDIUM): happy +2, health +1, war weariness +10. Between Separation of Power 73 and Single
  Party 98. Cheaper and more content than Separation of Power, without its commerce.
- **Tripartism** (MEDIUM): production +4 percent, happy +1, Labor Union (a national wonder of Labor Unions, never
  obsolete) +2 happy, city-count +5. Between Separation of Power 73 and Single Party 98. A production civic for
  industrial empires.
- **Constitutional Court** (MEDIUM, AI weight 3 for crime): commerce 3/3/3/0, happy +1, crime -8. Between Single Party
  98 and Trustees of Posterity 137. The plan had HIGH upkeep and capture resistance: capture resistance is the UNIT
  capture mechanic (CvUnit.cpp 33523, CvCity.cpp 23339), not conquest, and AI-blind - replaced by crime; MEDIUM so that
  it is not a cheaper-nothing copy of Separation of Power.
- **Condotta** (MEDIUM): great generals +15, military production +10, war weariness -10, gold -4. Between Vassal Levies
  49 and Standing Army 66. The plan's lines (XP +3, free upkeep 20, WW -10) were nearly those of the live Mercenaries
  (XP 3, free upkeep 15, WW -10); the condottieri were famous CAPTAINS (Hawkwood, Sforza), hence great generals.
  Renamed from "Condottieri" (RW's staged unit has that name; RW's notes propose "Condotta" for a civic).
- **Reserve System** (MEDIUM): draft 3, free military upkeep 20 per 100 citizens, XP +3, war weariness +10. Between Mass
  Mobilization 73 and Deterrence 100. A big trained army cheaply in peace.
- **Civil Religion** (MEDIUM): culture +4, happy +1, +1 happy per non-state religion, war weariness -10, city-count +10.
  No `bStateReligion` (like Secularism: a civic creed beside all faiths, no established church). Between Religious
  Toleration 65 and Antireligion 88.
- **Liberation Theology** (LOW): state religion, +1 happy with it, anger -5 percent, commerce -3/0/+3/0. Between
  Interfaith Dialogue 103 and Ecotheology 147 (the longest Religion gap). AI weight 0 (the planner proposed 2): every
  line is AI-visible; decision 6.5 lets the reviewer and the soak decide.
- **Civic Nationalism** (MEDIUM): commerce 2/0/4/0, happy +1, great generals +10. Between Nationalist 72 and Marxist 83.
  The plan's capture resistance dropped (unit capture, see Constitutional Court) and `iDomesticGreatGeneralRateModifier`
  avoided (not on the whitelist); a content, cultured nation instead of Nationalist's -2 happy.
- **Free Press** (MEDIUM): commerce 0/5/5/-5, great people +10, war weariness +15. Between Nationalist 72 and Marxist
  83 (the plan's window was 53-65; Pamphleteering sits at 74). Research and culture without Egalitarian's maintenance.
- **Just Weights** (LOW, AI weight 2 for crime): gold +5, Market Scales (Standardization, live column 23, never obsolete)
  +1 happy, crime -3. Between Palace Economy 26 and Guilds 51, the longest early Economy gap. The plan's trade line
  dropped (Trade 25 already has trade 4/4/4).
- **Market Design** (MEDIUM): commerce 6/3/0/0, trade commerce +3, health +1 (kidney exchanges), corporation maintenance
  -15. Between Green 106 and Platform Economy 129.

Upkeep and flavours follow the plan except Constitutional Court (HIGH -> MEDIUM). Government civics carry live
celebration keys (TXT_KEY_CIVIC_WE_LOVE_PRESIDENT / _PRIME_MINISTER) and Democracy-like Revolution tags (inert).

## Building pairings suggested by the threads (DECISIONS_R11 14; switch `PAIR_R11`, ON)

Decision 14 lets an ID civic name buildings of "the thread their plan row names". The generator writes a pairing only
if the staged building's batch is the TECH_DRAFT_R11 batch of the civic's PLANNED technology, so these three are in:
+1 happy for BUILDING_HZ_POLITICAL_CLUB (Two-Party System, RF), BUILDING_HZ_SAFETY_INSPECTORATE (Tripartism, RG, added
to its Labor Union list) and BUILDING_HZ_PAMPHLET_PRESS (Free Press, RF); the strategy texts name them. Skipped and
printed: BUILDING_HZ_CAMPAIGN_COMMITTEE_ROOM for Universal Suffrage (RF suggested it, but the row's technology is the
live Women's Suffrage, which names no thread) - the coordinator may allow it. `gen_id.py --nopair` leaves all out.
`validate_r11.py` gives the accepted R11-F4 warning for the three; `verify_id.py` rule C accepts exactly this case
(note) and errors on any other round-11 name. The civics reviewer re-checks the three names after the RF / RG reviews.
Safety Inspectorate's technology (Occupational Safety) is not yet in the plan while Tripartism sits on the Labor Unions
fallback: until then the line only acts once that later building exists.

## Sources and fact check

One page-fetch helper call (report `content\r11\research\factfetch\fetch_049_a77f1625e9.md`). Texts were changed after
it: Washington "dangers of party" (not "spirit of party"); Van Buren's organisation dated to Jackson's 1828 election;
Hobhouse phrase given as the reference page has it ("His Majesty's Loyal Opposition", "in Parliament"); Bad Godesberg
"remaining Marxist aims"; Estonia's 2005 vote = nationwide internet voting in LOCAL elections, attack length not stated;
Virginia 1619 = burgesses to a General Assembly (the separate House dates from 1642); Hawkwood "buried with great honour"
(not "state funeral"); the 42,000 limit not dated; Swiss "periodic training"; Bellah's examples softened; NRMP match
"the late 1990s" (adopted 1997); the unverified Miller 2008 child-mortality claim removed (replaced, see below);
Austria's 1957 commission and Czechoslovakia's 1920 court removed (not found).

Confirmed by the helper (page and phrase in the report): Exclusion Crisis 1679-81 and both insults; Farewell Address
1796; Duverger 1951; Bernstein 1899; folkhemmet 1928; SAP 1932-1976 with the 1936 break; Godesberg 1959; Estonia 1991,
X-Road 2001, ID card 2002, internet voting 2005, attacks from 27 April 2007, e-residency 1 Dec 2014, Luxembourg data
embassy 20 June 2017; Mayflower Compact Nov 1620 outside Virginia, "civil Body Politick"; Durham Report 1839; Nova
Scotia Feb 1848, Province of Canada March 1848; Sheppard petition 31,872; NZ 1893, UK 1918/1928, US 1920, France 1944,
Switzerland 1971, UDHR "universal and equal suffrage"; Finland 1906 and 19 women 1907; ILO 1919 delegation 2+1+1;
Saltsjobaden 20 Dec 1938 LO-SAF, Grand Hotel; SER 1950; Marbury quote verbatim; Austrian court 1920 (Kelsen);
Karlsruhe 1951 and the individual complaint; Catalan Company 1303; Bretigny 1360; Hawkwood's employers, death 1394,
Uccello 1436; Sforza 1450; condotta = contract; Landwehr 1813; Swiss weapons at home; Rousseau IV.8 dogmas (deity,
afterlife, reward / punishment, no intolerance); Supreme Being 8 June 1794; Bellah 1967; Romero 24 March 1980 at Mass,
canonised 2018; Gutierrez 1971; Renan 11 March 1882, Sorbonne, daily plebiscite, Switzerland; Kohn 1944; levee en masse
23 Aug 1793; Areopagitica 1644; Licensing Act expired 1695; Zenger 1735; Proverbs 11:1 (KJV, verbatim); ten
agoranomoi; Gale-Shapley 1962; Roth-Shapley Nobel 2012; NYC 2003; Milgrom-Wilson FCC auction design, Nobel 2020.

From memory, NOT confirmed by the helper - VERIFY for the reviewer (all standard facts, none disputed by a page read):
Machiavelli, The Prince ch. 12 "disunited, ambitious ... unfaithful"; Prussian law of 1814 (Boyen) on reserve and
Landwehr; Moltke's railway mobilisation 1866 / 1870; Rousseau's "sanctity of the social contract and the laws" and IV.8
being the next-to-last chapter; Bellah in Daedalus; Medellin 1968, Puebla 1979 "preferential option for the poor",
Brazilian base communities, the Vatican instruction of 1984 (helper: "mid-1980s"); Milton's "who kills a man ... kills
reason itself"; Sweden 1766 and Denmark 1770 censorship abolished; First Amendment 1791; W. H. Russell from the Crimea
1854; metronomoi (Ath. Pol. 51); the aediles' edict on defects; Magna Carta clause 35; the muhtasib; FCC auctions from
July 1994; Finland's right to stand in 1906; the Sheppard-Towner Act of 1921 (clinics for mothers and infants);
light time Earth-Mars 3-22 min and Earth-Jupiter over 30 min (computed from 54.6-401 million km and 588 million km).

## Checks (last run 2026-11-28)

- `python tools\names_r11.py --batch ID`: 0 clashes (one rename: Condotta)
- `python tools\validate_r11.py staging\ID`: ERRORS: 0  WARNINGS: 3 (R11-F4, the three accepted pairings)
- `python _work\verify_id.py --tables`: ERRORS: 0  WARNINGS: 0  NOTES: 45 (category counts after round 11 with the
  staged civic batches: Government 21, Rule 21, Economy 21, Power 21, Military 21, Society 21, Religion 19 - other
  civic batches IA-IE not yet staged except IB without civics)

## Open / for the coordinator

1. The three drops (Deliberative Democracy, Home Rule, Distributed Manufacturing) differ from the planner's suggestion in
   two of three categories; reasons above.
2. Pairings (above): Universal Suffrage's Campaign Committee Room is left out because its row names no thread.
   Tool note: R11_TOOLS d says a civic naming a round-11 building is an ERROR; validate_r11 only WARNs (R11-F4).
3. Ten of fifteen civics sit on fallbacks today; re-run the generator and the verifier when the plan is final. If a
   draft technology lands far outside its window, the neighbours in `compare_ID.md` change.
4. Power gains three civics in the Industrial-Atomic span (84, 85, 104); Military, Power and Society also reach 21.
