# Batch HL - legacy set National Wonders (12)

All twelve: `iMaxPlayerInstances 1`, `bNeverCapture 1`, Earth only, **no ObsoleteTech**, set requirement as
`PrereqAmountBuildings` (one `PrereqBuilding` per member, `iNumBuildingNeeded 1`), no in-city / resource / power / civic gates,
`iPrereqPopulation` none (prehistoric, ancient), 3 (classical), 7 (renaissance onward). Cost ratings = per-era medians of live
National Wonders (survey/national_wonder_tag_usage.tsv). Splash `ART_DEF_MOVIE_HZ_<NAME>`, art `ART_DEF_<Type>`.
`work/gen.py` generated the building XML (kept for reproducibility; it is not a deliverable).

| Name | Members | Tech (x) | Signature reward (empire) | Extras (host city) |
|---|---|---|---|---|
| Cradle of Humankind | Laetoli Footprints, Olduvai Gorge, Sibudu Cave | Composite Tools (9) | +1 happiness in all cities (`iGlobalHappiness`) | +2 food, +1 culture |
| Megalithic Heritage Trail | Stonehenge, Newgrange, Nabta Playa | Ceremony (25) | +2 culture from every Monument (`GlobalBuildingExtraCommerces`) | +3 culture, tourism +5, prophet 1 |
| House of Tablets | Epic of Gilgamesh, Library of Nineveh, Hammurabi Stele of Laws | Oratory (27) | -10 percent maintenance in all cities (`iGlobalMaintenanceModifier`) | +2 culture, education +5, scientist 1 |
| Legacy of the Roman Engineers | Pantheon of Rome, Baths of Caracalla, Via Appia | Paved Roads (40) | workers 30 percent faster (`iWorkerSpeedModifier`, player-wide) | +2 production, +3 culture, engineer 1 |
| Republic of Letters | The Royal Society, The Encyclopedie, Isaac Newton's College | Physics (57) | +15 percent great-people rate in all cities (`iGlobalGreatPeopleRateModifier`) | +3 culture, education +10, scientist 2 |
| Ironmasters' Institute | Maudslay's Workshop, SS Great Britain, Brooklyn Bridge | Steel (66) | +25 percent production toward Foundry and Factory in every city (`GlobalBuildingProductionModifiers`) | +10 percent production, +2 culture, engineer 2 |
| Interoceanic Canal Authority | Suez Canal, Panama Canal | Foreign Policy (69) | +1 trade route in every city (`iGlobalTradeRoutes`) | +6 gold, +2 culture, merchant 2 |
| Pioneers of Computing | Bletchley Park, Church-Turing Thesis, Homebrew Computer Club | Personal Computers (81) | +4 percent research in all cities (`GlobalCommerceModifiers`) | +5 research, +2 culture, scientist 2 |
| Museum of Flight | Montgolfier Workshop, Kitty Hawk, Vehicle Assembly Building | Lunar Exploration (84) | +3 percent culture in all cities (`GlobalCommerceModifiers`) | +6 culture, tourism +10, education +5, engineer 2 |
| World Conservation Trust | Yellowstone, Kew Gardens, Svalbard Global Seed Vault | Genetics (84) | +2 health in all cities (`iGlobalHealth`) | air and water pollution -10 each, +3 culture, scientist 2 |
| Great Observatories Program | Mount Wilson Observatory, Arecibo Observatory, James Webb Space Telescope | Exoplanet Discovery (88) | research capital: +25 percent research and 2 free scientists in the city | education +10, +3 culture, scientist 2 |
| Frontiers of Physics | National Ignition Facility, LIGO, CERN Accelerator | Controlled Plasma (92) | one free technology (`iFreeTechs`) | +20 research, +3 culture, scientist 3 |

Magnitude anchors (live content): global happiness/health 1-2 on NWs and WWs; Treasury (Ancient NW) +2 percent global gold;
global maintenance -10 on Group Wonders, -25 on Palace of the Soviets; worker speed 25 on NWs, 30/50 on WWs; global GP rate
5/10 on NWs, 20-50 on WWs; global trade route +1 on Petra, Behistun and others; global research +2 on Info-era NWs,
+5 on The Encyclopedie; National Science Foundation (Renaissance NW) has a free tech; Supercollider/NSF +25 percent local research.

## Unsure / for the lead
- **House of Tablets needs Hammurabi Stele of Laws, which itself requires the Mesopotamism religion** (PrereqReligion,
  StateReligion). A player without that religion can only complete the set by capturing the Stele. That is in the set
  definition, not something I added; flagging it.
- Megaliths: Stonehenge already places a free Monument in every city, so the Monument bonus effectively covers the whole
  empire while Stonehenge stands. After Stonehenge obsoletes (Modern Sanitation) the free Monuments vanish and the bonus only
  applies to Monuments actually built. I judged that acceptable (the reward still exists) but it does shrink.
- Computing (+research) and Flight (+culture) both use `GlobalCommerceModifiers`, on different commerce types. I counted them as
  different kinds of reward; swap one if the lead disagrees.
- Great Observatories Program is the one reward that is mainly local (strong research city); every other signature is empire-wide.
- Frontiers of Physics: `iFreeTechs` is a one-off grant; it outlives the set by construction but gives nothing more after
  completion except the host-city research and great-scientist points.
- Checked against scratchpad/dllsrc: `iGlobalMaintenanceModifier`, `iGlobalGreatPeopleRateModifier`, `iGlobalTradeRoutes`,
  `iGlobalHealth`, `iGlobalHappiness`, `iWorkerSpeedModifier`, `GlobalBuildingProductionModifiers` are applied player-wide in
  CvPlayer::processBuilding (CvPlayer.cpp ~7629-7721); `GlobalBuildingExtraCommerces` goes to owner.changeBuildingCommerceChange
  (CvCity.cpp 5196). `iFreeTechs` is granted on completion (CvCity.cpp ~14895).
