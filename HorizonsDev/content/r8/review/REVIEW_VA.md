ACCEPTED (after fixes, 2026-11-15 01:25) - first verdict 00:35 was ACCEPTED WITH FIXES (one false fact, two balance fixes, one unclear text); all four re-checked in the staged XML and GameText, see "Re-check" at the end.

# Review of batch VA - 14 civics in Government, Rule, Power, Military, Religion, Society, Justice

Reviewer: r8-rev-civics. Read: `notes_VA.md`, `_work\gen_va.py` (the table and the writer), the staged
`Horizons_VA_CIV4CivicInfos.xml` and GameText, `art_VA.tsv`, `_work\live_VA.txt`, `_work\compare_VA.txt`; the live
civics of the seven categories (core census `review\_work\r8-rev-civics\census.txt`, round 7's installed TV / TI files).
Engine lines read for this review: `CvCity.cpp:5843-5893, 13881-13884` (free specialists), `CvCity.cpp:7186-7195`
(state-religion great-people modifier), `CvPlayer.cpp:8677-8685` + `CvCity.cpp:5715-5732` (civic percent anger).

## Tools (last lines)

- `staging\VA\_work\verify_va.py`: `ERRORS: 0   WARNINGS: 0   NOTES: 24` (the notes are anarchy = category mode,
  MEDIUM upkeep below the era's usual HIGH, maintenance bonuses inside the whitelist, Restorative Justice "no negative
  line" - see finding 3).
- `tools\hz_validate.py staging\VA`: `ERRORS: 34   WARNINGS: 1`. All explained, none real: 28 = "civics belong to TV
  and TI only" / "not in CIVICS_PLAN_R7.tsv" (the round-7 tool knows only round 7's civic plan); 2 = "unknown tech"
  `TECH_HZ_E_GOVERNMENT`, `TECH_HZ_EXISTENTIAL_RISK_STUDIES` (both are round-8 rows of `TECH_PLAN_R8.tsv`,
  INFORMATION, columns 109 and 122; the old tool does not read that plan); 4 = `CIVICOPTION_HZ_JUSTICE` treated as new
  (it is installed: `Assets\Modules\Horizons\Horizons_TV_CIV4CivicOptionInfos.xml`, default Blood Feud first in
  `Horizons_TV_CIV4CivicInfos.xml`; module files load alphabetically, so TV's civics stay ahead of VA's); 1 warning =
  `iStateReligionGreatPeopleRateModifier` -10 on Interfaith Dialogue (live Antireligion -20, live default Irreligion -5:
  inside the live range).
- `content\r8\tools_wip\validate_r8.py staging\VA`: `ERRORS: 4   WARNINGS: 1` - the same 4 Justice lines and the
  same warning.
- `names_r8.py --batch VA`: `batch VA: 0 clash(es)`.

## Checked and found sound

- Shape: live tag forms, positional yield / commerce lists, `CivicAttitudeChanges` in the live core shape
  (`CIV4CivicInfos.xml:666-672`), attitude reason in the live round-7 form (`%D1_AttitudeChange: "..."`, TI); no tag
  from the "Do NOT use" list; `iInflation` absent; no tech-less civic added to a live category; no entry for a live civic.
- References: every technology live and enabled with the plan's era (`tech_tree_r8.tsv`: Cybersocial Integration
  Nanotech 121, Social Calculus Transhuman 125, Colony Governance Stellar 139, Sapientroids Transhuman 128, Fission
  Atomic 81, Advanced Warmachines Transhuman 129, Globalization Atomic 84, Environmental Economics Nanotech 119,
  Transhumanism Transhuman 128, Posthumanism Stellar 143, Computational Sociology Information 105, Neuron Engineering
  Transhuman 123) or a round-8 plan technology (the two above). Named types are live: `BUILDING_FUTARCHY_MARKET`
  (Cybersocial Integration), `BUILDING_BOMB_SHELTERS` (Fission), `BUILDING_BUNKER` (Electricity, obsolete at Superstrong
  Alloys), `SPECIALIST_SCIENTIST`, `CIVIC_AUTONOMOUS_SWARMS`, the three properties; `TXT_KEY_CIVIC_HZ_WE_LOVE_ASSEMBLY`
  is live (TV).
- AI: every property civic carries `iAIWeight` 2-4 (per city, below 10); anarchy 1 everywhere (the category modes);
  no civic is free to switch to. Upkeep is no price in the player's game (1.3 billion gold) but the AI sees it.
- Free specialists: `iFreeSpecialist` (Plural Personhood) and `FreeSpecialistCounts` (Franchise of Minds) add
  specialists WITHOUT a citizen in C2C (`getMaxSpecialistCount` = free + population), so "a free specialist of its
  choice" is true (any type the city may employ).
- Texts: ASCII only, no `%` / `<` / `>` / `&` outside the engine's attitude token, no double hyphen; pedias 140-150
  words; strategy texts promise nothing the XML lacks (except finding 4).
- Facts spot-checked (more than a third, all quotations): Brodie's sentence and its source (Air and Space Forces
  Magazine June 2013 reprint of "Implications for Military Policy", The Absolute Weapon, Harcourt Brace 1946) - real and
  correctly attributed; Vivekananda's opening words 1893 (standard); MAD coined by Donald Brennan, Hudson Institute,
  1962 (Wikipedia "Mutual assured destruction", fetched); Iowa Electronic Markets 1988; Policy Analysis Market
  cancelled July 2003; Swedish Freedom of the Press Act 1766 and Chydenius; US FOIA 4 July 1966; the eight founding
  governments of the OGP, September 2011; Ostrom / Tiebout / Warren 1961, Governing the Commons 1990, Nobel 2009;
  Finland 1993 / 2000, Knesset 2001-2006, Hungary 2008 / 2012, Wales 2015; New Zealand suffrage 1893, EP resolution
  2017, open letter 2018; Polaris patrol November 1960; Petrov 26 September 1983, one then four missiles, sunlight on
  clouds; Article 36 / Campaign April 2013 / CCW May 2014 / ICRC 2021; Nostra Aetate 1965, A Common Word 2007 (138);
  Lynn White March 1967, Inter Sanctos 1979, Assisi 1986, Laudato si' and the Istanbul declaration 2015; More 1993,
  Sandberg 2001, EU Charter 2000 Art. 3; Great Ape Project 1993, Cecilia November 2016, Te Urewera 2014, Te Awa Tupua
  2017 with two guardians; Elmira / Kitchener 1974, Zehr 1990; CCLE 2000, Ienca and Andorno 2017, Chile October 2021,
  Supreme Court August 2023, Colorado 2024. All correct except finding 1. Living persons named are public scholars and
  officials for their published work.

## Findings

1. **BLOCKER (false fact)** - GameText `TXT_KEY_CIVIC_HZ_RESTORATIVE_JUSTICE_PEDIA` (table: `gen_va.py`, key
   RESTORATIVE_JUSTICE): "most cases now go to a family group conference". Wrong: most youth offending in New
   Zealand is settled by the police with warnings and alternative action; Wikipedia "Youth justice in New Zealand"
   (fetched): "62% of youth crime is handled by police without moving onward to FGCs or Youth Court", police refer
   "around 6% of cases to FGCs"; Te Ara's 2014 figures (seen in a search summary): 43 percent alternative action, 21
   percent warnings, the rest to conferences. What to do: e.g. "offences too serious for a police warning now go to a
   family group conference, where ...". Keep the word count inside 90-150.

2. **FIX (balance: dominated)** - `CIVIC_HZ_DETERRENCE` (Military, Atomic) is weaker than round 7's Standing Army
   (Renaissance, two eras back, live) at almost everything: experience +3 against +5, no military production against
   +15, gold -5 against -4, the same HIGH upkeep; it gains only 5 points of war weariness (-25 / -20) and two flat
   building-production lines (Bomb Shelters, Bunker: the AI counts 0.4 per point, unscaled - 16 points). Voluntary
   (Renaissance, MEDIUM) has +7 experience and positive commerce. A player who has either never takes it; the
   author's own estimate ranks it below both (481 against 821 / 1,541 at 40 x 30). What to do: give it one
   AI-visible strength its Renaissance neighbours lack, true to the subject - recommended: replace the
   `BuildingProductionModifiers` line by `iFreeUnitUpkeepMilitaryPopPercent` 25 (a standing deterrent force carried by
   the national budget, paid for by the gold -5 line; whitelist 10-45, live Conscription / Vassal Levies 30, Autonomous
   Swarms 25, the AI rates it). Optional fifth line, AI-invisible but real for the player: `iNationalCaptureResistanceModifier`
   25 (hardened cities; Autonomous Swarms / Starfaring 25). Keep experience +3 and gold -5. Strategy text: drop
   "bunkers and shelters go up quickly" if that line goes, say that the standing forces cost little upkeep.

3. **FIX (balance: no price, megacity strength)** - `CIVIC_HZ_RESTORATIVE_JUSTICE` has no negative line, and its
   `iCivicPercentAnger` -5 removes 5 percent of the population's anger (`CvCity.cpp:5715-5732`): about 15 content
   citizens in a 300-citizen orbital, more than Rehabilitative Justice's flat +2 happy - so for the player's
   161-city megacity empire it beats its round-7 neighbour on happiness, nearly matches its crime line (-5 / -6), and
   costs less (MEDIUM against HIGH; upkeep is no price at 1.3 billion gold). The two also sit close in the author's
   tight-happiness AI estimate (897 / 961), the near-equal pair that trap 10 warns of (switching in golden ages).
   What to do: add the gold line the author offered in doubt 2, `CommerceModifiers` gold -3 (facilitators and
   conferences; the same price as Rehabilitative Justice's), and say it in the strategy text.

4. **FIX (unclear text)** - `TXT_KEY_CIVIC_HZ_INTERFAITH_DIALOGUE_STRATEGY`: "fewer of its great prophets appear".
   `iStateReligionGreatPeopleRateModifier` lowers the rate of ALL great people in every city that has the state
   religion (`CvCity::getTotalGreatPeopleRateModifier`, `CvCity.cpp:7186-7195`), not prophets only. Write e.g. "great
   people are born a little more slowly in the cities of the state faith".

5. NOTE - the author's three doubts, judged as choices: **Polycentric Governance** (Stellar Rule) sits inside its
   category's spread (estimates Polystate 421, Phronesis 115 / 1,315, Machine Rule 32, Polycentric 205) and offers the
   161-city player +1 trade route in every city and -15 / -15 maintenance against a -5 percent capital commerce:
   a real choice, no change. **Ecotheology** is the only late religion civic for health and clean air; in its own
   era it rates with Interfaith Dialogue (157), Religious Toleration (72) and Secularism (47), behind the later
   Neo-Syncretism (308): acceptable. **Demarchy** (+3 happy, crime -8 for -2 percent production): useful exactly
   where happiness is short, which the estimate shows (27 spare / 1,035 tight). No change to any of the three.

6. NOTE - Futarchy and Demarchy rate far below the live Technocracy for the AI, as every live late Government civic
   does (Technocracy 3,467 at 40 x 30); Futarchy's +8 gold is still the best gold line of the category in its eras. No
   change.

7. NOTE - Meaningful Human Control: AIs running it are -2 toward a player running Autonomous Swarms. It is an AI
   opinion of a free choice (the live Monarchy / Pacifism pattern), takes nothing away. Accepted.

8. NOTE for the install (trap 3): Open Government and Trustees of Posterity depend on round-8 technologies
   (`TECH_HZ_E_GOVERNMENT`, `TECH_HZ_EXISTENTIAL_RISK_STUDIES`). If the weave does not emit them, both civics are
   adoptable from turn 0. G0 must show neither name in `Xml_MissingTypes.log`.

## After the fixes

The author changes the table in `gen_va.py` (findings 1-4), regenerates, re-runs `verify_va.py`, refreshes
`notes_VA.md` (the generated tables and the doubts), and messages r8-rev-civics. I re-check exactly these findings.

## Re-check (2026-11-15 01:25, read in the staged files, not in the author's report)

1. Done: the pedia now reads "offences too serious for a police warning now go to a family group conference, where
   offender, family, victim and police agree on a plan" (150 words) - true.
2. Done: Deterrence = XP +3, `iFreeUnitUpkeepMilitaryPopPercent` 25, war weariness -25, gold -5, HIGH; the building
   line is gone; strategy text "the standing forces cost little upkeep". Now a sidegrade to Standing Army (free upkeep
   against its experience and military production).
3. Done: Restorative Justice has `CommerceModifiers` gold -3; strategy text "Facilitators cost gold".
4. Done: Interfaith Dialogue strategy "great people are born a little more slowly in its cities".
Tools: `verify_va.py` ERRORS 0 WARNINGS 0 NOTES 23; `validate_r8.py` ERRORS 4 WARNINGS 1 (the same Justice tool
limit and the same deliberate warning as before); names 0 clashes; GameText ASCII only.
