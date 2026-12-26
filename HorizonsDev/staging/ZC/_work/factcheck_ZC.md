# Fact check ZC (round 7 stories) - independent checker, 2026-11-14

| text key | what the text says | verdict | correction (ready wording) | source |
|---|---|---|---|---|
| TXT_KEY_EVENTTRIGGER_HZ_ZC_E10_POOR_GUYS_IDEA | "Archivists ... have found who first imagined the telescope at the Sun's focus." | WRONG | "Archivists of the %s1_civ_adjective city of %s2_city have found how an amateur once talked a great physicist into writing about star lenses." (Mandl's idea and Einstein's 1936 paper are about one star lensing another; the Sun as a telescope was proposed by Eshleman in 1979, the batch's own source column says so) | Science 84 (1936) 506; Eshleman, Science 205 (1979) 1133 |
| TXT_KEY_EVENT_TRIGGER_HZ_ZC_E10_POOR_GUYS_IDEA_1 | "have found the old paper where the idea began ... Einstein published it in 1936, at the urging of Rudi Mandl." | IMPRECISE | "...have found one of the old papers its idea rests on. ... Einstein published it in 1936, at the urging of Rudi Mandl; the Sun itself was first proposed as such a telescope in 1979." (lensing by a star was worked out before 1936: Einstein's own 1912 notes, Chwolson 1924) | Renn, Sauer and Stachel, Science 275 (1997) 184 |
| TXT_KEY_EVENT_TRIGGER_HZ_ZC_E05_POTASSIUM_1 | "the current of the largest battery in the land" | UNVERIFIABLE | "the current of a great battery of hundreds of plates" (Davy's Bakerian Lecture of 1807 gives 24 + 100 + 150 plates; nothing found that it was the largest in Britain, and the larger Royal Institution batteries came in 1808-10) | https://archive.org/download/b21710028/b21710028.pdf |
| TXT_KEY_EVENT_TRIGGER_HZ_ZC_E08_PARTED_TETHER_1 | "when the reel stopped at nineteen kilometres: the line had parted" | IMPRECISE | "when at nineteen kilometres the line went slack: it had parted near the ship." (on TSS-1R the tether burned through near the top of the deployer boom and ran off with the satellite; nothing stopped the reel) | NASA TSS-1R Mission Failure Investigation Board report, 1996; https://en.wikipedia.org/wiki/STS-75 |

Checked and found right (the batch's own second pass already fixed 67P, Einstein's letter and the Blanc trial): clay envelopes of Susa and Uruk; "Schooldays"; Aristotle's catfish (40-50 days, Agassiz 1857); the Blanc brothers 1834-36; Malesherbes hiding the Encyclopedie papers ("in the 1750s"); Humphrey Potter told as a story; Davy October 1807, Edmund Davy's "bounded about the room"; LO, 29 October 1969, UCLA to SRI; Marie Tharp 1952, "girl talk"; Bermuda 1996; TV pickup 1990 semi-final, 2,800 MW; CarbFix 2016; Apollo dust (gunpowder smell, Apollo 17 boot wear); 67P perfume; Galileo 2003, Cassini 2017; Biosphere 2 oxygen 20.9 to about 14.5 percent in 16 months.

checked: 0 quotations (quoted phrases: Edmund Davy, "girl talk", "poor guy", all right), 0 wonders, 18 events, 54 choice texts; findings: 4

## Applied

All 4 findings applied in `gen_zc.py` (texts only). Nothing for the coordinator.

* `python staging\ZC\_work\gen_zc.py` -> `self-check OK`
* `python staging\ZC\_work\verify_zc.py` -> `verify_zc: all checks passed`
* `python tools\hz_validate.py "<HZ>\staging\ZC"` -> `ERRORS: 0   WARNINGS: 0`

Note for the painter (not changed): the POOR_GUYS_IDEA art brief is still right (letter, journal page, solar-lens telescope).
