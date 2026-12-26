ACCEPTED (after fixes, 2026-11-15 09:05)

Re-check 09:05: finding 4 - the Fondaco story is replaced by `EVENTTRIGGER_HZ_ZD_E03_THREE_PURSES` (the Van der Buerse
inn at Bruges); checked at the National Bank of Belgium Museum page (museum.nbb.be/en/node/242): "As early as 1285,
Robrecht Van der Buerse was operating the inn", the arms with three purses, the square before it the commercial and
financial centre (bills of exchange, goods, news), and "the term originally referred to the square rather than the
inn" - the popup's "said to have given Europe the word bourse" and "from 1285 at the latest" match. Same shape
(Merchant Inns, Medieval, obsolete with Industrial Lifestyle, free choice 1). Finding 1 applied ("a banquet in the
Piraeus, the port of Athens"). Finding 5 closed on the thread side (CS dropped the Xenophon sentence from its
Puppetry pedia; the coordinator let the quotation stay). Final plan (08:44) sync: `gen_zd.py` re-run - no Type, era
gate, population or art id changed (GameText byte-identical). `verify_zd.py` all checks passed; `validate_r8.py`
ERRORS 0. Thread-side overlaps of ZD's subjects: `OVERLAPS_R8.md` (Tennis for Two).

# Review of batch ZD (stories of the Arena, Brush, Stage, Tale, Inn) - reviewer r8-rev-stories, 2026-11-15

Read: `staging\ZD\_work\gen_zd.py` output (both XML files, the GameText, `art_ZD.tsv`, `notes_ZD.md`), DA's pacer
(`staging\DA\Python\Contrib\HzCrescendo.py` 620-684, `wrappers_DA.py` 19, `HzCrescendoData.py` STORY_BATCHES),
`CvPlayer::initTriggeredData` (CvPlayer.cpp 21320-21345), `CvCity::canApplyEvent`, the EventInfo schema order.
Scratch tools: `content\r8\review\_work\r8-rev-stories\dump_stories.py` (independent re-check of every rule below),
`dupgrep.py` (keyword search of every GameText of the live mod and all staged batches).

## What was run

* `verify_zd.py`: all checks passed (NOTE lines only: five stories a civilization can skip - the guide's rule).
* `hz_validate.py staging\ZD`: ERRORS 30, WARNINGS 0 = 15 x "unknown tech TECH_HZ_*" (plan technologies, not yet
  emitted) + 15 x hook `hzCrescendoStoryTurn` not in CvRandomEventInterface.py (staged in DA's `wrappers_DA.py`).
  Both kinds known and accepted.
* `validate_r8.py staging\ZD`: ERRORS 15, all the hook kind; 175 plan technologies known.
* `names_r8.py --batch ZD`: 0 clashes.
* My checker over the 15 triggers / 45 events: 0 problems. Era `<nn>` of every Type = the era of its technology in
  `TECH_PLAN_R8.tsv` (file of 2026-11-14 23:52); `ObsoleteTechs` = gateway two eras later; 3 stories per thread, all
  round-8 techs of the right thread; iWeight -1, iPercentGamesActive 100, PythonCanDo hook, bPickCity, not recurring,
  not global; every choice a city event; no iTechPercent / iFood / BuildingExtra* / Tech / Building / follow-up; every
  gold amount speed-scaled, gains within the era envelope, costs at most half of it and paired with a lasting gain;
  every trigger has at least one choice with no cost (no gold cost, culture or Python gate - always applicable per
  `CvCity::canApplyEvent`); popups use only `%s2_city` (no `%s1`, which is the OTHER player's adjective in a popup);
  ASCII only, no `%`, `<`, `>`, `&`, long dashes; text keys complete; art ids = `EventArt` file names.
* No BUILDING reference anywhere; no display name of any staged round-8 item in the texts (only the plain word
  "envoy", which is not the specialist).

## Facts and quotations (checked by me)

Every quotation and most dated facts were checked against the source or a reference page fetched directly:
Herodotus 1.94 (Lydian games, eighteen years); Vitruvius 2.8.9 (LacusCurtius: Sparta, wooden cases, Comitium, Varro
and Murena); Seneca, Letter 56 (Wikisource, Gummere: every noise in the list, "Accordingly, I shall change from my
present quarters"); Xenophon, Symposium (Gutenberg 1181, Dakyns: "on the silly fools who come and see my puppet show.
I live on them"; Philip's "great store of corn and wine, but dearth of wits"); Fondaco dei Tedeschi (1228, weapons to
the Fontegher, commission, fire 1505, rebuilt 1505-08, frescoes 1508); Eclipse (1 April 1764, chestnut, 3 May 1769,
"is said to", 18 of 18); Ben Jonson, An Expostulation with Inigo Jones (Cambridge Edition online: line 50 "Painting and
carpentry are the soul of masque", early 1631, Jones objected to his name standing second); Goddard (19 October 1899,
aged 17, the meadow, Anniversary Day, The War of the Worlds, 16 March 1926); Fanny Burney (Gutenberg 6042 text, read
in full: "printed in golden letters upon most of the bathing-machines", "make it their motto over the windows",
bonnets and waists, "popped his royal head under water than a band of music, concealed in a neighbouring machine,
struck up"); Tennis for Two (18 October 1958, three weeks, knob and button, dismantled after 1959); Cinerama (30
September 1952, Broadway Theatre, Crowther's "the shrill screams of the ladies and the pop-eyed amazement of the
men"); Edmond de Belamy (25 October 2018, 432,500 dollars, estimate 7,000-10,000, 15,000 portraits, loss-function
signature); Crypt of Civilization (25 May 1940, over 600,000 pages, a toaster, the Language Integrator, 8113).
Senefelder's laundry list is his own account (1818/1819) and is told as such. Late or doubtful tales (the Lydians'
claim, O'Kelly's bet, Herodotus at Olympia and the weeping Thucydides) are marked in the popups as what they are.

No subject is told elsewhere in the live mod, rounds 1-7 or the staged round-8 batches (keyword search: Lydian games,
Varro and Murena, Seneca's baths, puppet show, Thucydides, Fondaco, Eclipse, Senefelder, Inigo Jones, Goddard's
cherry tree, Weymouth, Tennis for Two, Cinerama, Belamy, Crypt of Civilization).

## Findings

1. NOTE - `EVENTTRIGGER_HZ_ZD_E02_FOOLS_ARE_MY_LIVING`: Xenophon sets the banquet at Callias's house "in the
   Piraeus"; the popup says "at a banquet in Athens". The Piraeus was Athens' own port and deme, so this is not
   false; "at a banquet in the Piraeus, the port of Athens" would be exact. Optional, at the author's next run.
2. NOTE - engine, for the coordinator: `initTriggeredData` picks the city (a loop over all cities) BEFORE it calls
   the trigger's PythonCanDo (CvPlayer.cpp 21320-21345), so a live story that waits for its slot still costs one
   city loop per turn. Same as round 7's stories; transient (a story fires once and is gone). No action.
3. NOTE - `E05_ROYAL_DIP` needs a coast plot in reach; a civilization without one never hears it (the author says so).

Added 2026-11-15, after the thread batches CH, CI and CS were staged:

4. FIX - `EVENTTRIGGER_HZ_ZD_E03_ONE_ROOF_FOR_STRANGERS` now names a round-8 building and repeats its pedia: batch CI
   builds `BUILDING_HZ_FONDACO_DEI_TEDESCHI` ("Fondaco dei Tedeschi", on Merchant Inns), whose pedia tells the same
   facts (1228, weapons to the fontegher, the 1505 fire, rebuilt by 1508, frescoes by Giorgione and Titian). A story
   may not name a round-8 building, and the player would read the same history twice on the same technology.
   Replace this story with another true Merchant Inns episode that neither the pack nor the staged thread batches
   tell (search `staging\CI` too - it also has a Funduq). Same shape (Medieval, obsolete with Industrial Lifestyle,
   a free always-applicable choice, the same magnitudes); update the art row and notes.
5. FIX (the coordinator decides which side changes) - `E02_FOOLS_ARE_MY_LIVING` and batch CS's
   `TXT_KEY_TECH_HZ_PUPPETRY_PEDIA` tell the same anecdote: "In the Symposium of Xenophon ... a showman from Syracuse
   says he lives on the fools who come to watch his marionettes". The story is built wholly on it, the pedia uses it
   as one example among several (Sanskrit sutradhara, Song shadow theatre, wayang, Karagoz). My recommendation: CS
   drops or replaces its Xenophon sentence; otherwise ZD replaces the story.
6. NOTE - batch CS's `TXT_KEY_TECH_HZ_IMMERSIVE_CINEMA_PEDIA` names Cinerama's first showing (Broadway Theatre, 30
   September 1952); `E06_ROLLER_COASTER_SCREEN` tells that night's audience. Overlap of one date, different episode;
   acceptable. CS's Stagecraft pedia names Inigo Jones's scenery, not the quarrel of `E04_PAINTING_AND_CARPENTRY`;
   acceptable.
