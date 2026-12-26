ACCEPTED WITH CHANGES - one subject replaced (Bone Density Clinic -> Hearing Clinic), the living senator dropped, two texts re-anchored away from overlaps, six facts corrected; numbers and happiness untouched.

# Review of batch BH "Commons" (round 9), 2026-11-15

Reviewer: r9-rev (batches BE, BH). All changes made in `HZ\staging\BH\_work\gen_bh.py`, then regenerated.

## Runs

| | before | after |
|---|---|---|
| `validate_r9.py staging\BH` | ERRORS 0, WARNINGS 0 | ERRORS 0, WARNINGS 0 |
| `verify_bh.py` | CHECK: 0 errors (food 95) | CHECK: 0 errors (food 95) |
| `names_r9.py --batch BH` | 0 clashes | 0 clashes (Hearing Clinic / BUILDING_HZ_HEARING_CLINIC free) |

Numbers: no change. Happiness stays at its staged size (task). Decision 13 culture-percent trim: BH has no culture
percent modifier (only research +3 and +6) - nothing to halve. Food 95 of 120, no building above 15; the two
happiness-percent and two health-percent buildings are the guide's allowance. `SPECIALIST_HZ_ATHLETE` is live
(`Assets\Modules\Horizons\Horizons_YS_CIV4SpecialistInfos.xml`, not commented out); four buildings use it (decision 12).

## Changes (old -> new)

- **Bone Density Clinic -> Hearing Clinic** (Regenerative Medicine; same Type slot, class, cost, +1 happy +2 health +8 production): bone loss of workers coming back from the axis was already the subject of this batch's own Reconditioning Gymnasium ("every passage strains the body"; "a ward for those back from long tours in free fall") and of the live Low-Gravity Convalescence Ward ("bone-loading rigs") and Pressurized Trauma Ring ("regeneration vats"). New subject: noise of the machine decks and regrowth of inner-ear hair cells (ISS hearing protection rules; bird hair-cell regeneration, Science 1988). Production now follows from keeping machine-deck workers at work.
- Arrivals Hostel: the Jake Garn passage removed (a living person named for his illness and for a joke unit, not for something he publicly did) -> Gherman Titov (died 2000), the first known case of space sickness, Vostok 2, August 1961.
- Counsellors' House: Mars-500 anchor -> the Samaritans' first call, 2 November 1953 (batch BL's Isolation Studies Laboratory tells the same Mars-500 story; the counselling angle fits a counsellors' house better).
- Spin Dairy: text turned from medicinal milk (the live Microgravity Nutraceutical Vatworks says engineered milk animals "were a poor fit for a station" and moved them into vats) to a dairy and cheese counter: "the medicines moved into vats ... the animals stayed for the table". Pair Spin Dairy / Vat Protein Ranch: different subject (animals and dairy against cultured meat), kept.
- Academy of Orbital Cookery: "The history of eating in space began with John Glenn" -> "On 20 February 1962 John Glenn, the first American to orbit the Earth, squeezed applesauce ..." (Titov ate in orbit in 1961).
- Apiary Gardens: "about 3,300 honeybees" -> "a colony of honeybees" (the count rests on press items only).
- Aquaponic Fish Market: Yuegong-1 crews "ate mealworms raised on their own plant waste" -> "ate mealworms bred inside as well as the plants they grew" (the plant-waste feeding is documented for the 2014 run, not the 370-day run).
- Habitat Daylight Office: "the length of the summer the city chooses to have" -> "the colour of noon" (seasons and the festival year are BC's Keepers of the Calendar).
- Notes generator: the "near neighbours" paragraph and the Garn doubt rewritten to match.

Pairs flagged by the authors, judged: Reconditioning Gymnasium / Freefall Trauma Ward - different (exercise and reconditioning against care of injuries), kept. Bone Density Clinic / Pressurized Trauma Ring - replaced (above). Spin Dairy / Vat Protein Ranch - kept, text re-angled.

## Fact checks (claim - source - verdict)

National Wonders (all):
- College of Physicians, charter of Henry VIII 1518 at Linacre's petition, to license practitioners in London - RCP history (history.rcp.ac.uk; charter 23 Sep 1518) - true.
- IOC founded Paris 1894; FAI founded Paris 1905, keeps spaceflight records, 100 km line - olympics.com; FAI history pages (14 Oct 1905), Wikipedia "FAI" (Karman line, ICARE records) - true.
- Public Health Act 1848, General Board of Health; Snow, Broad Street pump 1854, handle removed - Paneth, AJPH 1998 (UCLA Snow site) - true.
- Glenn applesauce, Friendship 7, 20 Feb 1962; Young's corned beef sandwich, Gemini 3, March 1965, House appropriations stir - NASA history "Fallout from the Unauthorized Gemini III Space Sandwich", Space.com - true; "history of eating in space began with Glenn" false (Titov 1961), reworded.
- Open University charter 1969, first students 1971; MIT OCW announced 2001 - open.ac.uk (23 Apr 1969, Jan 1971); MIT News, CSM 6 Apr 2001 (4 Apr 2001) - true.

Ordinary buildings (17 of 28 checked):
- About half of space travellers are sick at first - Wikipedia "Space adaptation syndrome" (about 50 percent), NASA NTRS 20040089364 (nearly 70) - "roughly half" acceptable.
- Titov first to suffer space sickness, hid it until landing - Wikipedia "Gherman Titov", Moscow Times obituary - true (new text).
- Garn flew April 1985, "Garn scale" - not used: dropped as a living person's illness.
- Glenn STS-95, October 1998, aged 77, ageing experiments - NASA, Astronomy.com - true. Okinawan moai - Blue Zones / JAL / popular sources only - plausible, kept as generally reported.
- Nature 2008 poll: about 1,400 answered, one in five used drugs for concentration or memory - Maher, Nature 452:674 (1,427 respondents) - true.
- Veggie lettuce eaten 10 Aug 2015 - NASA/collectSPACE, Scientific American - true.
- Zinnias brought through mould to flower, January 2016 - Space.com, EarthSky (Kelly, 16 Jan 2016) - true.
- Rodding folk high school 1844, Grundtvig's ideas - danishfolkhighschools.com, tidsskrift.dk (opened 7 Nov 1844; founder Christian Flor, Grundtvigian) - true.
- Starch from CO2, Tianjin, Science Sept 2021, several times faster than maize - Science 373 (24 Sep 2021), phys.org (8.5 times) - true.
- McAuliffe chosen 1985, Challenger 28 Jan 1986, lessons recorded on the ISS in 2018 - Challenger Center, Space.com, WBUR - true.
- ATryn, first drug from a GE animal, approved Feb 2009 - FDA release 6 Feb 2009 - true.
- Stein et al. NEJM 2016: asthma about four times rarer among Amish; house dust protective in mice - NEJM 375:411, ScienceDaily, AAFA - true.
- Washington first state to allow natural organic reduction, May 2019 - PBS, VOA (signed 21 May 2019, SB 5001) - true.
- Medaka mated in orbit on IML-2, July 1994, first vertebrates - Ijiri 1995/1998 (J-STAGE) - true. Yuegong-1 370 days to May 2018, mealworms - Beihang, CGTN, China Daily - true (worded as above).
- Honeybees on STS-41-C, April 1984, built comb - Wikipedia "STS-41-C", press-kit text and NASA photo caption as quoted in search results - true; "3,300" not found at a primary source, removed.
- Schaefer, dry ice over Mount Greylock, 13 Nov 1946 - Britannica, Mass Moments, WGBH - true.
- NASA Twins Study, Science, April 2019, most changes reversed after landing - Science 364:144 (12 Apr 2019) - true.
- Skylab shower 1973, used about weekly - NASA image caption, IAC-06 paper, Smithsonian - true (weekly for the first crew).
New texts written by the review (checked): Samaritans, 2 Nov 1953, Chad Varah, St Stephen Walbrook (samaritans.org history); ISS hearing protection at 67 dBA 24-hour exposure and during treadmill exercise (NASA NTRS 20100039608); bird hair-cell regeneration after noise, Science 240 (1988) 1772 and 1774 (Corwin and Cotanche; Ryals and Rubel).
Not checked: Padua 1545, UNESCO food listings 2010/2013, Law et al. 2014 CO2 headaches, ISS LED lamps 2016, ISS exercise two hours and the 45-day reconditioning, Biosphere 2 1991.

## For the coordinator

1. **Baths are staged twice**: BG's Retreat line has a "Low-Spin Bathhouse" (Roman baths, joints, company) beside BH's Spin Bathhouse (Roman and Japanese baths, hygiene). Guide 6.5 names baths for BH; decision 5 gives charter lines to BG. BH kept as it is; BG's step needs another subject or a plainly different angle.
2. The Arrivals Hostel (BH, hostel for newcomers) and BE's Spaceplane Arrivals Hall shared the space-sickness image; the review removed it from BE.

## To be seen in the game later

- The four Athlete slots and the Doctor slots: the governor fills megacities with Engineers (round 3 finding) - check whether anyone ever works them.
- Happiness and health percent-of-population buildings (Commons Kitchen, Weathermakers' Pavilion; Spin Bathhouse, Public Health Directorate) at 340-450 citizens: +7 each, as computed.
- Swimming Sphere (needs Comet Cistern) and Reef Lagoon (needs Wilderness Cylinder): both requirements live in both orbital categories? Validator passed; confirm in a deep-space colony.
