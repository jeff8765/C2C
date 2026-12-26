# Batch TK - "the Hour" (clocks and time), round 7 "Tapestry"

Everything (names, numbers, texts, art briefs, re-homes, great people, hints) is in `_work\gen_tk.py`; the batch's
own rules are checked by `_work\verify_tk.py`. Re-run both after any change:

    python HZ\staging\TK\_work\gen_tk.py
    python HZ\staging\TK\_work\verify_tk.py
    python HZ\tools\hz_validate.py "<absolute path>\HorizonsDev\staging\TK"

Final state (2026-11-14): verify_tk 0 problems; hz_validate `ERRORS: 0 WARNINGS: 0`. A whole-tree run shows no TK
errors; its only TK lines are "text key is not referenced" warnings for the 20 technology texts (the weave's tech XML,
batch TX, is not staged yet - expected).

Tool note: called with a RELATIVE folder (`hz_validate.py staging/TK`) the validator reports every great-person name
and both hints as "also in batch TK" - it compares the file with itself because the skip test compares a relative with
an absolute path (`hz_validate_r7.py` `other_gp_names` / `check_hints`). With the absolute path the errors vanish. A
tool quirk, not a fault of the batch; worth fixing for the other authors.

## Technologies (plan rows; texts in the GameText file)

| tech | cost col | advisor | flavours | effect |
|---|---|---|---|---|
| Water Clocks (Anc) | 31 | science | science 5, growth 3, religion 2 | - |
| Pendulum Clock (Ren) | 55 | science | science 7, production 3, gold 2 | - |
| Marine Chronometer (Ren) | 58 | economy | gold 6, science 4, military 2 | `iGlobalForeignTradeModifier:10` (the plain meaning: ships that know their longitude trade overseas) |
| Standard Time (Ind) | 68 | economy | production 5, gold 4, growth 2 | - |
| Atomic Timekeeping (Ato) | 79 | science | science 8, production 2, military 2 | - |

One effect in five (the cap is a third). Each pedia names the technology it leads to (Ancient Machinery, Physics,
Geodesy, Management, Laser and Satellite Navigation) and its predecessors (Astrology / Sundial / Plumbing,
Heliocentrism, Telegraph / railways, microwaves). I read the plan rows and TECH_WEAVE_REPORT section (iii) for the
neighbours; I did not open the weave pictures.

## Buildings

Costs are the house table at each technology's cost_col (x1 / x2 / x6). All Earth, `iHurryCostModifier` 100.

| name | class | tech | cost | effect | gates |
|---|---|---|---|---|---|
| Water Master's Clock | ordinary | Water Clocks | 200 | +1 food, -5 crime/turn | fresh water |
| Water Clock of Ctesibius | WW | Water Clocks | 1200 | +3 research, +2 culture (doubles), 1 Engineer slot, Great Engineer 2, tourism 3 | pop 4, Water Master's Clock |
| Clockmaker's Workshop | ordinary | Pendulum Clock | 475 | +2 gold, +2 research, 1 Engineer slot, education 3 | Brass Wares (trade from Brass Working, col 30) |
| Strasbourg Astronomical Clock | WW | Pendulum Clock | 2850 | +4 research, +4 culture (doubles), +1 happy in every city with a Townclock (player-wide: `CvPlayer.cpp` 7593-7596), Great Scientist 2, tourism 5 | pop 6, Clockmaker's Workshop |
| Harbor Time Ball | ordinary | Marine Chronometer | 535 | +10 percent trade route yield, +2 XP for sea units | coast, a harbor-class building (Harbormaster's Office list) |
| Worshipful Company of Clockmakers | NW capstone | Marine Chronometer | 1070 | every Clockmaker's Workshop +1 gold +1 research, every Water Master's Clock +1 gold; +3 culture, education 10, Great Engineer 1 | 3 Clockmaker's Workshops + 2 Water Master's Clocks in the empire (scaled by map size; neither ever obsoletes) |
| Factory Time Clock | ordinary | Standard Time | 800 | +5 percent production, -1 happiness (review R7: was +15) | Factory |
| Time Service Office | ordinary | Standard Time | 800 | +3 gold, +1 percent gold (review R7: was +5 percent) | Telegraph Station or Telephone Network (its replacement) |
| Royal Observatory, Greenwich | WW | Standard Time | 4800 | +6 research, +3 culture (doubles), every Railroad Station +2 gold, Great Scientist 2, education 10, tourism 4 | pop 8, Observatory or Harbor Time Ball |
| Radio Time Signal Station | ordinary | Atomic Timekeeping | 1280 | +5 percent production, +2 research, +1 percent research (review R7: was +5 percent research) | Broadcast Tower / Communication Tower / Network Node |
| Teddington Caesium Clock | WW | Atomic Timekeeping | 7680 | +10 percent research, every Atomic Clock +2 research, Great Scientist 2, education 10 | pop 10, Atomic Clock or Radio Time Signal Station |

Quotas (THREADS_R7: 6 / 4 / 1 / 0 units) met exactly. Envelope checks: ordinary buildings against Cloud Observer's
Hut and Hypocausts (col 30-31), Physics Lab and Patent Office (55-57), Harbormaster's Office and Customs Office,
Construction Firm, Call Center and Factory (65-68), Weather Station and Local Radio Station (late); wonders against
Antikythera Mechanism and Tower of the Winds, Rudolphine and Isaac Newton's College, Edison's Workshop and Einstein's
Laboratory, Arecibo (HT). Where unsure I stayed below the comparison.

Decisions:
* Re-homes and new buildings do not share a subject: the re-homed Waterclock is the generic town water clock (+10
  percent production); the Water Master's Clock is the Persian irrigation-share clock (food, fewer disputes); Ctesibius
  is one historic machine. Atomic Clock (re-homed) vs Teddington Caesium Clock (the one historic first clock).
* Greenwich sits on Standard Time (the 1884 prime meridian) rather than Marine Chronometer; its time ball and the
  chronometer trade appear in the Harbor Time Ball. The capstone guild sits on Marine Chronometer (third of five).
* Not proposed as re-homes: Sundial (has its own tech TECH_SUNDIAL), Townclock and Big Ben (the subject of the live
  tech Clockworks, Medieval - mechanical tower clocks, not pendulum clocks), Su Song's Workshop (a Song-dynasty clock
  tower of 1088; moving it to an Ancient tech would be anachronistic), Tower of the Winds (HC), 10,000 Year Clock,
  Harrison's Sea Watch and Gnomon of Massalia (event trophies, iCost -1).
* No units: no clock technology plainly brings one.

## Re-home proposals (rehome_TK.tsv)

| type | old | new | rehome_check.py |
|---|---|---|---|
| BUILDING_WATERCLOCK | Waterwheels | Water Clocks | SAFE-EARLIER (40 -> 31; its AND tech Calendar keeps it at 35; still waits for an Aqueduct) |
| BUILDING_TIME_ZONES | Management | Standard Time | SAFE-EARLIER (69 -> 68.5) |
| BUILDING_ATOMIC_CLOCK | Modern Physics | Atomic Timekeeping | SAFE-LATER, nothing stranded (76 -> 79) |

If the Atomic Clock re-home is refused, Teddington still works (Modern Physics is earlier than Atomic Timekeeping).

## Quotations (all checked against the primary text or a cited translation)

* Water Clocks - Vitruvius, De architectura IX.8.6, trans. Morgan (1914): "The hours are marked in these clocks on a
  column or a pilaster, and a figure emerging from the bottom points to them with a rod throughout the whole day."
  Verified verbatim in Project Gutenberg ebook 20239 (Morgan's translation) and the Perseus/Perseids text.
* Pendulum Clock - Galileo, letter to G. B. Baliani, 1 August 1639, trans. Stillman Drake, Galileo at Work (1978)
  pp. 399-401: "This we shall obtain from the marvelous property of the pendulum, which is that it makes all its
  vibrations, large or small, in equal times." Source: en.wikiquote.org "Galileo Galilei" (sourced entry). I could not
  open Drake's book itself. (The often-quoted Two New Sciences line "every pendulum has its own time of vibration..."
  was dropped: I could not reach an authoritative edition.)
* Marine Chronometer - James Cook, A Voyage Towards the South Pole and Round the World (1777), vol. 1, at the Cape,
  late 1772: "Mr Kendal's watch had answered beyond all expectation, by pointing out the longitude of this place to
  within one minute of time..." (sentence continues "to what it was observed by Messrs Mason and Dixon in 1761").
  Verified verbatim in Project Gutenberg ebook 15777. The same book calls the watch "our never-failing guide" (used
  in the pedia).
* Standard Time - Thoreau, Walden (1854), "Sounds": "...the farmers set their clocks by them, and thus one well
  conducted institution regulates a whole country." Verified verbatim in Project Gutenberg ebook 205.
* Atomic Timekeeping - 13th CGPM (1967), Resolution 1: "The second is the duration of 9 192 631 770 periods of the
  radiation corresponding to the transition between the two hyperfine levels of the ground state of the caesium 133
  atom." Verified on bipm.org (the French text is the official one; this is the BIPM's English).

## Sources of the facts

English Wikipedia articles read as source text on 2026-11-14 (and their cited sources where shown): Water clock
(Karnak / Amenhotep III; Babylon; Herophilos; Persian pengan/fenjan, mir ab, Zibad until 1965), Qanat, Ctesibius,
Pendulum clock (1602, 1637/1649, 25 Dec 1656, 15 min -> 15 s a day, Coster), Salomon Coster (1657, "met privilege"),
Anchor escapement (Wadham 1670, Clement), John Harrison (Scilly 1707, Act 1714, H4: 81 days, 5 s slow; never a member
of the Clockmakers), Marine chronometer (Arnold and Earnshaw 1780; Royal Navy 1825), Railway time (GWR Nov 1840, RCH
1847, Act 1880), Standard time (18 Nov 1883, Allegheny 1869), Time signal (Greenwich telegraph 1852, USNO 1865,
radio since 1905), International Meridian Conference (Oct 1884, 22-1, no time zones adopted), Sandford Fleming
(1876-1879), Time ball (Wauchope, Portsmouth 1829; Greenwich 1833, 1 pm; Lyttelton; San Fernando), Royal Observatory,
Greenwich (1675, Wren, Flamsteed, Tompion clocks: 4 s pendulum, 7 s a day; transit circle 1851; museum), Shepherd
Gate Clock (1852), Strasbourg astronomical clock (1352-54 cockerel; 1574 Dasypodius, Habrecht, Stimmer; stopped c.
1788; Schwilgue 1838-43, thirty workers, computus, 12:30 procession), Worshipful Company of Clockmakers and
Clockmakers' Museum (1631 charter, ten miles, Tompion Master 1703, motto, museum 1813, Science Museum 2015, H5,
medals), Time clock (Bundy 20 Nov 1888, Auburn NY; ITR 1900), Atomic clock and Louis Essen (Rabi 1930s; ammonia 1949;
NPL 1955 with Parry; Markowitz; 1967), Time from NPL (Rugby 1927, MSF 1950), Radio clock (WWV, DCF77; consumer
clocks 1983), and the people in gp_names_TK.tsv (dates from their articles).

## What I am unsure of

* The web-search budget of the session ran out early; after that I verified only by reading the pages above
  directly. Not separately verified: that the 1949 ammonia prototype was American (it was the US National Bureau of
  Standards - from memory); the maser -> laser line in the Atomic Timekeeping pedia (common knowledge, not fetched);
  "still the number on which the world's clocks agree" (the 2019 SI fixes the caesium frequency at 9 192 631 770 Hz -
  from memory); "at first above all for ships at sea" for early radio time signals (an inference from the US Naval
  Observatory's stated purpose); "whole districts and valleys lived by the trade" (deliberately general).
* Balance: Water Master's Clock (+1 food for 200) may be on the strong side for a building with only a fresh-water
  gate; Factory Time Clock (+5 percent production for -1 happiness since the round-7 review, was +15) is a deliberate trade-off.
* `PrereqAmountBuildings` counts scale with map size; on huge maps the capstone may ask for many workshops. I did not
  set `bForceNoPrereqScaling`.
* Hint 1 is long (two clauses); both hints pass the validator.
