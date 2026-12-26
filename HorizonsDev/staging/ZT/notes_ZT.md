# Batch ZT - round 14 "Cavalcade", Part III World Wonders, plan rows W5 (Information) - r14-wonder-b, 2026-12-05

Generator `_work\gen_zt.py` (same writer as `ZS\_work\gen_zs.py`; shape of `HZ\staging\PA`), own checks
`_work\verify_zt.py`, table `_work\table_zt.md`, art requests `art_ZT.tsv` (icon + splash per wonder). Files:
`Modules\Horizons\Horizons_ZT_CIV4BuildingInfos.xml`, `XML\GameText\Modules\Horizons\Horizons_ZT_CIV4GameText.xml`.

Checks (2026-12-05): `validate_r14.py` -> `ERRORS: 0  WARNINGS: 0`; `cost_r14.py check` -> 10 ok, 0 PRICE / WEAK;
`names_r14.py --batch ZT` -> 0 clashes (10 names claimed for ZT); `verify_zt.py` -> 0 faults (11 plan rows: 10 written,
reserve Large Binocular Telescope not written; `plan\wonders_taken_by_threads.tsv` lists none of them).

## The list

| Type | name | technology (col) | iCost | value ratio | one-line effect |
|---|---|---|---|---|---|
| BUILDING_HZ_MAUNAKEA_OBSERVATORIES | Maunakea Observatories | TECH_PLANETARY_EXPLORATION (121) | 11070 | 1.18 | research 18 +10 percent, 2 Scientists, Great Scientist 3; peaks or hills nearby |
| BUILDING_HZ_LIVE_AID | Live Aid | TECH_COMMUNICATION_NETWORKS (123) | 11550 | 1.29 | +2 health, +2 happy, culture 15, Great Artist 3, tourism 10 |
| BUILDING_HZ_SESAME_SYNCHROTRON | SESAME Synchrotron | TECH_NANOTECHNOLOGY (123) | 11550 | 1.22 | research 20, 2 Scientist + 2 Envoy slots, Great Scientist 3, education 10 |
| BUILDING_HZ_ARGO_FLOAT_ARRAY | Argo Float Array | TECH_UNMANNED_NAVAL_VEHICLES (124) | 12030 | 1.06 | research 18 +10 percent, 2 Scientists, Great Scientist 2, water pollution -10; coast |
| BUILDING_HZ_GUGGENHEIM_BILBAO | Guggenheim Museum Bilbao | TECH_DIGITIZATION (127) | 13230 | 1.30 | culture 25, gold 10, +2 happy, Great Artist 3, tourism 20 |
| BUILDING_HZ_RUBIN_OBSERVATORY | Vera C. Rubin Observatory | TECH_HZ_SPACE_DOMAIN_AWARENESS (127) | 13230 | 1.12 | research 20 +15 percent, 2 Scientists, Great Scientist 3 |
| BUILDING_HZ_ICECUBE | IceCube Neutrino Observatory | TECH_HZ_MULTI_MESSENGER_ASTRONOMY (132) | 15750 | 1.17 | research 30 +15 percent, 3 Scientists, Great Scientist 3; tundra / permafrost / ice nearby |
| BUILDING_HZ_ROSETTA_COMET_MISSION | Rosetta Comet Mission | TECH_ASTEROID_BELT_PROBES (132) | 15750 | 1.06 | research 25, culture 15, 2 Scientists, Great Scientist 3, space production +15, tourism 10 |
| BUILDING_HZ_HAYABUSA_SAMPLE_RETURN | Hayabusa Sample Return | TECH_ASTEROID_MINING (133) | 16470 | 1.12 | production 15 +5 percent, research 22, 2 Engineers, Great Engineer 3, space production +20 |
| BUILDING_HZ_DART_PLANETARY_DEFENCE_TEST | DART Planetary Defence Test | TECH_HZ_ASTEROID_DEFLECTION (136) | 17910 | 1.06 | research 30, +3 happy, Great Engineer 3, space production +15 |

All on the plan's live technology (no re-home), all Information era, columns 121-136, none `bGlobal` / disabled.
Ratios over the Information median 3.49 between 1.06 and 1.30. All effects are LOCAL (no empire-wide tag).
`iSpaceProductionModifier` 15-20: live precedents Spaceport America 15 (Information WW), Tanegashima 25 (Atomic WW).

## Decisions and departures from the plan row

- Name "Maunakea Observatories" instead of the plan's "Mauna Kea Observatories": the article's title and the
  Hawaiian spelling (claimed; Type BUILDING_HZ_MAUNAKEA_OBSERVATORIES). The pedia names the mountain's place in Native
  Hawaiian religion and the dispute over telescopes, as the plan asked.
- Plan effects not taken: Live Aid "food" (brief: no food gifts - health instead); SESAME "better relations" (no
  attitude tag - two Envoy slots, `SPECIALIST_HZ_ENVOY`, instead); Argo "food from ocean tiles" (food gift; also
  `SeaPlotYieldChanges` has no live building use) - research and cleaner water instead; Rubin "earlier warning" and
  DART "defence" (no asteroid-event tag) - research, and for DART happiness; Hayabusa "cheaper asteroid-mining
  buildings" (no such building tag) - production, Engineers, space production.
- Living persons are not named: Live Aid's organisers ("two musicians"), the Bilbao architect and the king who opened
  it, SESAME's later officials, IceCube's principal investigator. The 1997 SESAME proposers are "two physicists".
- No brands: the Bilbao design software is "three-dimensional design software" (the page names a commercial product).
- Gates: Maunakea peaks / hills; Argo coast; IceCube the polar vicinity (the same gate as ZS's Antarctic Treaty).
- Six of ten are research wonders (the plan's picks: observatories and missions); they differ in gate and second
  effect (Envoys, water, culture, production, happiness).

## Sources (all fetched 2026-12-05 through the Wikipedia API, plain-text extract; facts used / dropped)

| wonder | page | facts used | dropped / reworded |
|---|---|---|---|
| Maunakea Observatories | https://en.wikipedia.org/wiki/Maunakea_Observatories | 4,207 m; above most water vapour, dark skies; Kuiper, dry air, infrared; governor bulldozed a road; University of Hawaii won NASA contract, two-metre class telescope (2.24 m built); building began 1967, first light 1970; reserve 1968; 13 facilities, as many as 11 countries each (2012); centrality in Native Hawaiian religion and culture, controversy; three or four telescopes to be dismantled | "largest telescopes on Earth" not on the page - dropped |
| Live Aid | https://en.wikipedia.org/wiki/Live_Aid | BBC reports October 1984, "biblical famine in the 20th century"; charity single December 1984; 13 July 1985 Wembley and JFK Stadium; other countries same day; "global jukebox"; one of the largest satellite link-ups / broadcasts; estimated 1.9 billion in 150 nations; millions of pounds to NGOs in Ethiopia; impact debated | organisers (living) not named; the plan's "1.5-1.9 billion" -> the page's 1.9 billion estimate |
| SESAME Synchrotron | https://en.wikipedia.org/wiki/Synchrotron-Light_for_Experimental_Science_and_Applications_in_the_Middle_East | synchrotron light brightest artificial X-ray source; Abdus Salam's 1983 proposal of an international materials laboratory; 1997 proposal to use BESSY I parts (Berlin); UNESCO auspices 30 May 2002; Allan, Jordan, only country with relations to all founders (Bahrain, Cyprus, Egypt, Iran, Israel, Pakistan, Palestinian Authority, Turkey); groundbreaking 6 January 2003; inaugurated 16 May 2017; only synchrotron in the Middle East; CERN model | the plan's title "SESAME (synchrotron)" returned no page; the full title was fetched |
| Argo Float Array | https://en.wikipedia.org/wiki/Argo_(oceanography) | proposed at OceanObs 1999; named for the ship Argo, paired with the Jason altimeters; float 20-30 kg; parking depth 1,000 m; every 10 days to 2,000 m and up; temperature, salinity, pressure; satellite; 3,000-float array complete and global November 2007; almost 4,000 floats; more than 30 nations, all continents; data free without restriction; ocean heat content | - |
| Guggenheim Museum Bilbao | https://en.wikipedia.org/wiki/Guggenheim_Museum_Bilbao | 1991 Basque Government offer, decrepit port area once the main source of income, Foundation to manage and lend; beside the Nervion; stone, glass, titanium; 33,000 titanium plates like fish scales; computer design software; opened 18 October 1997; 2010 World Architecture Survey; visitors' taxes repaid the cost; "Bilbao effect", also used for gentrification | architect and king (living) not named; software brand not named |
| Vera C. Rubin Observatory | https://en.wikipedia.org/wiki/Vera_C._Rubin_Observatory | El Penon peak of Cerro Pachon, 2,682 m, northern Chile; proposed 2001 as LSST; construction from 1 August 2014; NSF and DOE; renamed 2019 for Vera Rubin (galaxy rotation, dark matter); 8.4 m mirror; 3.5 degree field; 3.2-gigapixel camera, largest built; first light June 2025; image every 40 s; southern sky every few nights for ten years; millions of supernovae, >5 million asteroids, ~100,000 NEOs, 90 percent of NEOs > 300 m | telescope's donor name not used |
| IceCube Neutrino Observatory | https://en.wikipedia.org/wiki/IceCube_Neutrino_Observatory | University of Wisconsin-Madison; Amundsen-Scott South Pole Station; hot-water drill; summer-only 24-hour drilling; strings of 60 modules at 1,450-2,450 m; 86 strings; cubic kilometre; completed December 2010; 2018: neutrino traced to blazar TXS 0506+056, 3.7 billion light-years, Orion; 2023 galactic plane; upgrade completed February 2026 | 2026 Nobel laureate (living) not named |
| Rosetta Comet Mission | https://en.wikipedia.org/wiki/Rosetta_(spacecraft) | ESA; launch 2 March 2004, Kourou; Earth and Mars flybys, two asteroids; 6 August 2014 first comet orbiter, 30 to 10 km; Philae 12 November 2014, harpoons did not fire, bounced twice, rest in a cliff's shadow, first soft landing on a comet nucleus, battery out two days later; end 30 September 2016 by hard landing; names from the Rosetta Stone and the Philae obelisk | "ten-year chase", "studied it as it passed the Sun" dropped |
| Hayabusa Sample Return | https://en.wikipedia.org/wiki/Hayabusa | "peregrine falcon"; JAXA; launch 9 May 2003; Itokawa, near-Earth; xenon ion engines nearly continuous two years; rendezvous September 2005; X and Y reaction wheels failed 2005; landed November 2005, about 30 minutes on the surface; MINERVA failed to reach the surface; fuel leak, power outage, contact lost 8 December 2005; capsule 13 June 2010 by parachute near Woomera; about 1,500 grains; first asteroid sample returned | "spacecraft burned up" not checked - dropped |
| DART Planetary Defence Test | https://en.wikipedia.org/wiki/Double_Asteroid_Redirection_Test | NASA and Johns Hopkins APL; Dimorphos ~160 m moonlet of Didymos, no threat; launch 24 November 2021; impact 26 September 2022 at ~23,000 km/h, ~10.9 million km from Earth; LICIACube (Italian Space Agency) photographed; orbit shortened by 32 minutes vs 73 s threshold; recoil from ejecta; orbit of the pair around the Sun slightly changed, the first time a human action measurably did so | - |

## Open for the coordinator / reviewer

- IceCube and the Antarctic Treaty (ZS) share the polar gate; on maps without tundra / ice both are unbuildable.
- "Vera C. Rubin Observatory" holds a period in the display name (no colon, validator clean).
