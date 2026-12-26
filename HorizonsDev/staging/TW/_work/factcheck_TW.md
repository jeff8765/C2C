# Fact check TW (independent checker r7-fc-3, 2026-11-14)

| text key | what the text says | verdict | correction, as ready-to-use wording | source (URL) |
|---|---|---|---|---|
| TXT_KEY_TECH_HZ_TYPEWRITER_PEDIA | "The typewriter grew out of the precise, interchangeable parts of the assembly line" | IMPRECISE (anachronism: Remington built it from 1873 on the "American system" of interchangeable parts; the moving assembly line dates from 1913) | "The typewriter grew out of the precise, interchangeable parts of factory mass production, the road to the assembly line, and it made modern management possible: the memo, the form and the file." | https://en.wikipedia.org/wiki/Sholes_and_Glidden_typewriter ; https://en.wikipedia.org/wiki/Assembly_line |
| TXT_KEY_TECH_HZ_HYPERTEXT_PEDIA | "Hypertext grew out of fast fibre-optic lines" | IMPRECISE (hypertext - Bush 1945, Nelson 1960s, Engelbart 1968 - is older than fibre-optic networks, as the text itself says; only the Web's spread rode on them) | "The Web spread over the fast fibre-optic lines of the age, and it made the communication networks of the modern world possible." | https://en.wikipedia.org/wiki/Hypertext |
| TXT_KEY_BUILDING_HZ_ST_CATHERINES_LIBRARY_PEDIA | "The Codex Sinaiticus ... lay there until 1859." | IMPRECISE (43 leaves went to Leipzig in 1844, the bulk in 1859, and further leaves found in 1975 are still at the monastery) | "Most of the Codex Sinaiticus, a Greek Bible of the fourth century, lay there until 1859." | https://en.wikipedia.org/wiki/Codex_Sinaiticus |

Notes (no finding): all nine quotations match their sources (Aeschylus/Smyth, Genesis 38:18 KJV, Martial I.2 Bohn,
Diamond Sutra colophon per BL, Chappe 1791 test message, Twain to Orion 9 Dec 1874, Licklider and Taylor 1968,
Bush 1945, Hooke / NASA 18 Nov 2008). Author's UNVERIFIED list resolved as correct: Han beacons, Aeneas Tacticus /
Polybius, atumpan / dundun / Congo slit drums, Arslantepe sealings, Pliny-Varro on Pergamon (NH 13.70), Nag Hammadi
covers, St Cuthbert Gospel, Bulguksa dharani (before 751), Bi Sheng 1040s, Jianyang, 1837 monopoly law, operators
without the code, X.25 1976, ARPANET dates (1966, 29 Oct 1969 "LO", four sites by Dec 1969, e-mail 1971, Norway and
UCL 1973, TCP/IP 1 Jan 1983, retired 1990), Engelbart 1968, CERN 1989/1991/1993, Mars light time 3-22 min, IPN
1998, Haeinsa halls / WHS 1995, Eanna, great-people dates. Le Quesnoy message of 15 Aug 1794 confirmed (news reached
the Convention the same day; https://www.ethw.org/France_Builds_Visual_Telegraph). Stationers' Hall: bought 1606 or
1611, rebuilt by 1674 (https://en.wikipedia.org/wiki/Stationers%27_Hall). Deep Space Network "begun in 1958"
acceptable (forerunner January 1958, NASA concept December 1958; https://en.wikipedia.org/wiki/NASA_Deep_Space_Network).
No living person is a subject or quotation author.

checked: 9 quotations, 6 wonders (5 WW + 1 NW), 0 events, 25 other texts (9 tech pedias, 11 buildings, 11 great people, 2 hints); findings: 3

## Applied

All 3 findings applied in `_work\gen_tw.py` (texts only). Typewriter pedia now 158 words, Hypertext 162, Saint
Catherine's 120 (all inside 120-200).

* `python staging\TW\_work\gen_tw.py` -> `written: building XML, game text, techs_TW.tsv, art_TW.tsv (32 rows), rehome_TW.tsv, gp_names_TW.tsv, hints_TW.json`
* `python staging\TW\_work\verify_tw.py` -> `verify_tw: 0 error(s)` (as before)
* `python tools\hz_validate.py "<abs>\staging\TW"` -> `ERRORS: 0   WARNINGS: 0` (as before)
