# Batch EB - stories of round 11 "Grandeur", part 2 (threads RK RO RD RA RT RE RL RY RN RZ)

Author `r11-eb`, 2026-11-28. This file is written by `_work\gen_eb.py` from `_work\notes_head_eb.md` (this head),
the story table of the generator and `_work\notes_tail_eb.md` (decisions, checks, sources, doubts).

Files: `Modules\Horizons\Horizons_EB_CIV4EventTriggerInfos.xml`, `Horizons_EB_CIV4EventInfos.xml`,
`XML\GameText\Modules\Horizons\Horizons_EB_CIV4GameText.xml`, `art_EB.tsv` (20 event pictures), `stories_EB.tsv`
(columns `trigger era rank thread tech` for batch LG's pacer data), `_work\gen_eb.py`, `_work\verify_eb.py`,
`_work\factcheck_EB.md`.

Shape (PRIMER_R11 4.12, DECISIONS_R11 11): `EVENTTRIGGER_HZ_EB_E<nn>_<NAME>` + `EVENT_HZ_EB_E<nn>_<NAME>_1`,
`<nn>` = era number of the technology; once per civilization (not recurring), `bPickCity`, `iMinPopulation` by era
(round 8's table), `iWeight -1`, `PythonCanDo hzGrandeurStoryTurn`, `iPercentGamesActive 100`, AndPreReqs = the one
technology, ObsoleteTechs = the gateway two eras later (none for Transhuman and Stellar). Stories of the sea (RO,
RN) need a coast plot among the picked city's plots, as round 8's sea stories. ONE choice, costless: gold (at most
half of round 8's era envelope `GOLD_GAIN_MAX`, game-speed scaled), a permanent +1 happy or +1 health, festival
turns or one free live specialist in the picked city. No culture (a culture choice can become unavailable near the
int32 culture ceiling, and an `iWeight -1` trigger whose only choice is unavailable re-fires every turn), no
`iTechPercent`, `iFood`, `Properties`, `BuildingExtra*`, `iMaxPillage`, plot changes, no building requirement.
Ranks: within each era the story whose thread comes first in decision 11's EB list (RK RO RD RA RT RE RL RY RN
RZ) is rank 2, the other rank 3.

Nanotech, Transhuman and Stellar stories are vignettes in the game's present of a future era, each built on a real
proposal or a real present-day custom that the text names with its year (Blacic 1985, NASA's 1975 summer study,
Cockell 2013, the Antarctic Midwinter Day, the 2019 Antarctic accent study, O'Neill's Island Three).
