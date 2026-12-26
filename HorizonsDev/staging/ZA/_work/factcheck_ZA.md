# Fact check ZA (round 7 stories) - independent checker, 2026-11-14

| text key | what the text says | verdict | correction (ready wording) | source |
|---|---|---|---|---|
| TXT_KEY_EVENT_TRIGGER_HZ_ZA_E01_THREE_RAVENS_1 | "The Book of Settlements tells how Floki Vilgerdarson found Iceland so" | IMPRECISE | "...tells how Floki Vilgerdarson reached Iceland so..." (Landnamabok puts Naddodd and Gardar Svavarsson there before him; Floki went looking for Gardar's land) | https://www.worldhistory.org/article/1317/the-legendary-settlement-of-iceland/ ; https://canadianmysteries.uvic.ca/sites/vinland/archives/internetsource/4569en.html |
| TXT_KEY_EVENT_TRIGGER_HZ_ZA_E04_CATHEDRAL_LAMP_1 | "Christiaan Huygens built the first pendulum clock in 1656" | IMPRECISE | "...Christiaan Huygens designed the first pendulum clock in 1656." (the first clocks to his design were made by Salomon Coster, 1657; the batch's own source says "designed") | https://www.britannica.com/biography/Christiaan-Huygens |
| TXT_KEY_EVENT_TRIGGER_HZ_ZA_E04_CAPE_BOJADOR_1 and TXT_KEY_EVENT_HZ_ZA_E04_CAPE_BOJADOR_3 | "This year he was sent again, stood well out to sea, and passed it." / button "Teach every pilot how he stood out to sea." | IMPRECISE | "This year he was sent again, held his course, and passed it." / "Teach every pilot the way past the cape." (Zurara does not say how Eanes passed; standing out to sea is a modern explanation, told here as fact) | https://gutenberg.org/files/35764/35764-h/35764-h.htm ; https://en.wikipedia.org/wiki/Gil_Eanes |
| TXT_KEY_EVENT_TRIGGER_HZ_ZA_E05_BURNED_LOOM_1 | "the boy who sat on top of the old draw loom pulling cords" | IMPRECISE | "the boy who pulled the cords of the old draw loom" (by Jacquard's time the Lyon drawboy worked standing at the side of the loom, Simblot's "simple"; seated on top is the older and Asian form) | https://www.britannica.com/technology/mechanical-drawboy ; https://gutenberg.org/cache/epub/53318/pg53318-images.html |
| TXT_KEY_EVENT_TRIGGER_HZ_ZA_E07_LAB_BURGER_1 | "it had cost more than 250,000 euros" | IMPRECISE | "it had cost about 250,000 euros." (reported as 250,000 euros / 215,000 pounds, not more) | https://www.bbc.com/news/science-environment-23576143 |

Checked and found right (not listed above): Murex and Heracles' dog told as legend; Thales (Politics 1259a); Athenian court water clocks (Ath. Pol. 67); Sushruta's cheek flap; Eudoxus and the Indian castaway (Strabo 2.3.4); Florence money changers 1299 (Arte del Cambio statutes, ed. Camerani Marri 1955, ban 1299-1316); coffeehouse proclamation 29 Dec 1675 / 8 Jan 1676 (twelve days to 10 January); Briggs and Napier 1615, Lilly's wording; the Paris map anecdote correctly hedged ("is said"); Gil Eanes 1433/1434 and Saint Mary's roses; Jacquard (burned looms, statue of 1840 on the site of the destroyed loom as widely reported); Day of Two Noons 18 Nov 1883 and 1918 Act; Bathybius (Buchanan 1875, Huxley's retraction); Semmelweis 18 percent to about 2 percent; Pittsburgh nylon queue 1946 (40,000 / 13,000); GCHQ 1970-74, published 1976/77, revealed 1997; H01 connectome (1 cubic mm, 57,000 cells, 150 million synapses, 1.4 PB, 2024); SEXTANT Nov 2017, four millisecond pulsars, under 10 km RSS within about 7.5 hours (https://heasarc.gsfc.nasa.gov/docs/nicer/science_nuggets/20171117.html).

checked: 0 quotations (2 quoted phrases inside events: Lilly on Briggs and Napier, the tasters' "close to meat", both right), 0 wonders, 21 events, 63 choice texts; findings: 5

## Applied

All 5 findings applied in `gen_za.py` (texts only; the lab-burger source column also corrected to "about 250,000 euros (215,000 pounds)"). Nothing left for the coordinator.

* `python staging\ZA\_work\gen_za.py` -> `self-check OK`
* `python staging\ZA\_work\verify_za.py` -> `verify_za: all checks passed`
* `python tools\hz_validate.py "<HZ>\staging\ZA"` -> `ERRORS: 0   WARNINGS: 0`

Note for the painter (art brief, not changed): the Bojador brief shows a lateen sail "standing far out from" the cape; Eanes sailed a barca (square sail) and how he passed is not recorded.
