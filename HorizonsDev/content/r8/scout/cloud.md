# Domain `cloud` - the Cloud (weather and climate)

Scout: `r8-scout-life`, 2026-11-14. Rows: `scout\candidates_r8-scout-life.tsv` (domain `cloud`, 11 rows).
Sources and helper scripts as in `beast.md` (all READ).

## What exists (enabled techs, era, column)

| era | col | tech | what it covers (pedia, READ) |
|---|---|---|---|
| Ancient | 32 | Cloud Patterns | reading clouds (from Seafaring) |
| Classical | 41 | Weather Lore | folk prediction; Weather Vanes, Tower of the Winds (Horizons) |
| Medieval | 46 | Windmills | power, not weather |
| Renaissance | 56 | Weather Forecasting | one-sentence pedia; sits in the barometer age; Weather Glass Station (Horizons) |
| Renaissance / Industrial | 64 / 69 | Hot Air Balloon, Balloon | flight |
| Industrial | 68 | Oceanography (r7) | Maury's wind and current charts |
| Industrial | 71 | Meteorology | observing networks; Meteorology Lab |
| Atomic | 88 / 90 / 91 | Satellites, Long-Range Forecasting (numerical prediction; Weather Station), Climate Models (Climatology Lab, Climate Satellite) | |
| Nanotech | 118 / 119 | Carbon Capture (r7), Environmental Economics | |
| Transhuman | 131 | Weather Control | one-sentence pedia; Planetary Weather Service, Areosynoptic Weather Bureau |
| Stellar | 137 / 138 | Planetary Terraforming, Planetary Sunshades (r7) | |

Searched: weather, climat, meteor, cloud, rain, gauge, precip, wind, storm, cyclone, hurricane, typhoon, baromet, atmosph,
forecast, almanac, ozone, smog, air quality, geoeng, aerosol, albedo, seeding, rainmak, modification, sunshade, carbon,
ice core, ice age, paleo, radiosonde, upper air, stratosph, front, greenhouse effect, planetary + weather. None of the
candidates exists as a tech. Names avoided: "Atmospheric Engineering" (too close to r7's Atmospheric Engine).

Not proposed, and why: **Barometer / weather instruments** - Weather Forecasting (Renaissance) is the barometer age and
carries the Weather Glass Station; **Storm warnings** on their own - the core of Meteorology, so I folded them into Law of
Storms, which ends in Meteorology; **Weather satellites** - Satellites + Climate Satellite building; **Almanacs** - real
bestsellers but no `to`.

## Candidates in historical order

1. **Wind Rose** (Classical, B) - from Geometry (+ Cloud Patterns), to Monsoon Sailing and Weather Lore. Aristotle's winds,
   Timosthenes' twelve, the Tower of the Winds; the season's wind is what a monsoon passage needs.
2. **Rain Gauges** (Medieval, B) - from Civil Service, to Weather Forecasting. Arthashastra's rain bowl, Qin Jiushao 1247,
   King Sejong's national network of bronze gauges (1441-42); the first numbered weather records.
3. **Law of Storms** (Industrial, B) - from Statistics, to Meteorology. Redfield (1831), Reid (1838), Piddington's "cyclone",
   FitzRoy's first storm warnings (1861) - built from compiled ships' logs.
4. **Climatology** (Industrial, A) - from Thermodynamics (+ Statistics), to Climate Models. Humboldt's isotherms, Fourier,
   Tyndall's CO2 measurements (1859), Köppen's climate map, Arrhenius (1896).
5. **Upper-Air Soundings** (Atomic, A) - from Flight (+ Radio), to Advanced Aviation and Long-Range Forecasting. The
   stratosphere (1902), the Bergen school's fronts (1919), the radiosonde (1930), the jet stream.
6. **Cloud Seeding** (Atomic, B) - from Physical Chemistry, to Weather Control. Schaefer's dry ice (1946), silver iodide,
   Project Stormfury; effectiveness still debated (the pedia must say so).
7. **Atmospheric Chemistry** (Atomic, A) - from Physical Chemistry, to Ecology and Climate Models. Chapman's ozone (1930),
   Haagen-Smit's smog (1952), the Keeling curve (1958), CFCs (1974), Montreal Protocol (1987).
8. **Paleoclimatology** (Atomic, B) - from Radiometric Dating, to Climate Models. Milankovitch, Emiliani, Camp Century and
   Vostok ice cores; the past climates models are tested against.
9. **Planetary Meteorology** (Information, B) - from Planetary Exploration (+ Climate Models), to Planetary Colonization.
   Venus's greenhouse, Mars's dust storms (Mariner 9, Viking, Opportunity), Titan's methane rain.
10. **Solar Geoengineering** (Nanotech, A) - from Carbon Capture (+ Climate Models), to Weather Control and Planetary
    Sunshades. Budyko's aerosols (1974), Latham's cloud brightening (1990), Pinatubo's cooling (1991), Crutzen (2006).
11. **Planetary Climate Engineering** (Transhuman, A) - from Weather Control, to Paraterraforming and Planetary
    Terraforming. Greenhouse-gas factories for Mars (McKay et al. 1991, Marinova et al. 2005), aerogel warming (2019).

## The thread I would pick (8)

Wind Rose - Rain Gauges - Law of Storms - Climatology - Upper-Air Soundings - Atmospheric Chemistry - Solar Geoengineering -
Planetary Climate Engineering.

Why: it runs from **naming** the weather (winds), to **counting** it (rain records), to **explaining** storms and climate,
to **sounding** the whole atmosphere and its chemistry, to **steering** a planet's climate - first Earth's (to halt
warming), then Mars's (to make it warm). The four Rank A picks carry the late game; Wind Rose, Rain Gauges and Law of Storms
are B because each has one or two modest `to`s, but they are the only early weather steps the tree lacks (C2C already has
Cloud Patterns, Weather Lore, Weather Forecasting). Spares: Paleoclimatology (swap for Climatology if the designer prefers a
20th-century step), Cloud Seeding (good flavour; its only `to` is 48 columns away), Planetary Meteorology.

## Into the finale "the Garden"

Planetary Climate Engineering (Transhuman, col ~132) needs Weather Control and is needed by Paraterraforming and Planetary
Terraforming - it is the physical half of terraforming Mars and Venus (warming, thickening, shading), while Ecopoiesis
(`garden`) is the biological half. Solar Geoengineering gives the "restoring Earth" half. A finale project could require
both thread ends. Existing content that would move: Climate Geoengineering (building, oddly on Dystopia Pathogens),
Terraforming Volatiles Exchange, Areosynoptic Weather Bureau.

## Doubts

- **The one that matters: the long arrows.** Cloud Seeding -> Weather Control (83 to 131) and Climatology -> Climate Models
  (69 to 91) are long; the weave report shows round 7 kept `to`s mostly close. If long `to`s are unwanted, Climatology could
  instead feed Agricultural Engineering (71; Köppen's map guided dry farming - weaker) and Cloud Seeding could become a
  spare.
- Weather Forecasting's pedia is one sentence and could be read as covering everything from the barometer to today; I
  treated it as the Renaissance instrument age (its column and prerequisites, Astronomy and Cartography, say so).
- Solar geoengineering is politically contested; the pedia should say it is proposed and argued over, not adopted
  (the only large field test was the volcano).
- Sejong's gauges: 1441 (invention) and 1442 (national distribution) are both cited; keep both.
