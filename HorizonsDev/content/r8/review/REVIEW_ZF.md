ACCEPTED (after fixes, 2026-11-15 01:00; final plan synced 09:05)

Final plan (08:44) sync: `gen_zf.py` re-run - no Type, era gate, population or art id changed (GameText
byte-identical; Modern Policing moved era, but no ZF story requires it). `verify_zf.py` all checks passed;
`validate_r8.py` ERRORS 0 (the hook errors are gone: the validator now knows DA's wrappers). Thread-side overlaps of
ZF's subjects: `OVERLAPS_R8.md` (Ibadat Khana, Palmanova, Quarantine) - the stories keep their anecdotes
(DECISIONS_R8 5).

Re-check: finding 1 - `E08_SEED_KEEPERS` is replaced by `EVENTTRIGGER_HZ_ZF_E08_NOT_ONE_PICTURE` (the National
Gallery's paintings in the Manod slate quarry). Checked against the National Gallery's own page (Safeguarding national
treasures): Churchill's "Hide them in caves and cellars, but not one picture shall leave this island" (word for word,
the popup quotes it as reported speech), the director's thought of sending the collection to Canada, a disused slate
mine in north-west Wales, the entrance enlarged with explosives for the largest paintings, rooms built inside to hold
temperature and humidity, the return to London after the war; the brick bungalows rest on the author's Museums
Journal source. Same shape (Nanotech, obsolete with Galactic Lifestyle, free choice 3 "Seal the entrance", 3000
culture / 3000-gold Artist); art row updated. The subject is told nowhere else in the live mod or any staged batch
(Manod, caves and cellars, not one picture, National Gallery), and it does not touch ZG's Frozen Zoo story or round
7's Seed Bank. Finding 2 - "won the Nobel memorial prize in economics in 2009". A diff of the full dump shows no other
change than these two and a shortened sentence in ALPINE_RULE. `verify_zf.py`: all checks passed; `hz_validate.py`
ERRORS 33 and `validate_r8.py` ERRORS 18, all of the accepted kinds; `names_r8.py --batch ZF`: 0 clashes.

# Review of batch ZF (stories of the Seal, Shadow, Wall, Bell, Altar) - reviewer r8-rev-stories, 2026-11-15

Read: both XML files, the GameText, `art_ZF.tsv`, `notes_ZF.md`; DA's pacer and Preparedness test
(`HzCrescendo.py` 620-684 and 892-963, `wrappers_DA.py` 19 and 96, `HzCrescendoData.py`: `PREPARED_LEVEL = 100`,
`STORY_BATCHES`), `CvPlayer::initTriggeredData` (trigger PythonCanDo, 21337) and `CvPlayer::canDoEvent` (event
PythonCanDo with `(eEvent, EventTriggeredData)`, 21710-21712), `CvCity::canApplyEvent`, the EventInfo schema order
(`PythonCanDo` after `FreeSpecialistCounts` / `iHealth`, before `Button` - as written).
Scratch tools: `content\r8\review\_work\r8-rev-stories\dump_stories.py`, `dupgrep.py`.

## What was run

* `verify_zf.py`: all checks passed (one NOTE: Diogenes can be skipped - the guide's rule).
* `hz_validate.py staging\ZF`: ERRORS 33, WARNINGS 0 = 15 x "unknown tech TECH_HZ_*" + 15 x hook
  `hzCrescendoStoryTurn` + 3 x hook `hzCrescendoPrepared` (both staged in DA's `wrappers_DA.py`). Known and accepted.
* `validate_r8.py staging\ZF`: ERRORS 18, all the two hook kinds.
* `names_r8.py --batch ZF`: 0 clashes.
* My checker over 15 triggers / 45 events: 0 problems (era `<nn>` = plan era for all 15, plan of 2026-11-14 23:52;
  obsolete gateways, none for Transhuman / Stellar; three stories per thread in the right thread; iWeight -1 + hook;
  city events only; no forbidden tag; gold speed-scaled, inside the envelope, costs at most half and paired; a free,
  always-applicable choice in every trigger - the Prepared choices are NOT counted as free because of their Python
  gate, and each of those three triggers still has its free third choice; popups use only `%s2_city`; ASCII and
  character rules; art ids match).
* Preparedness shape is sound: the prepared choice gives the same as the paid one, its text says "Prepared city:"
  and names no level, and without the property or the wrapper it is simply greyed (the bool default of
  `Cy::call`). DA's level is now 100, as the coordinator wanted.
* No BUILDING reference; no display name of a staged round-8 item in the texts.

## Facts and quotations (checked by me)

Gilgamesh XI, closing lines ("Go up, Urshanabi, onto the wall of Uruk and walk around. Examine its foundation, inspect
its brickwork ..."); Plutarch, Alexander 14 ("stand a little out of my sun", "if I were not Alexander, I would be
Diogenes", Corinth, lying in the sun) and Diogenes Laertius 6.38 / 6.37; Pliny, Letters 10.33-34 (attalus.org: no
public fire-engine or bucket, a guild of 150, Trajan's refusal, apparatus for owners and crowd); Herodotus 7.239
(Demaratus, the wax tablet, Gorgo daughter of Cleomenes and wife of Leonidas); Rossignol (Wikipedia: born 1600,
Realmont, Conde, the deciphered letter returned, immediate surrender; "in the 1620s" covers the sources' 1626-1628);
Ragusa 1377 thirty days and the Venetian Senate's forty in 1448 (Wikipedia, Quarantine); Macartney (21 August and 14
September 1793, one knee, planetarium 18 days to assemble, permanent embassy refused, "possesses all things");
Palmanova (7 October 1593, nine bastions, six-sided square, Muir: nobody came, 1622 pardons and free lots); Akbar's
Ibadat Khana (1575, Fatehpur Sikri, Thursday evenings, first Muslim scholars only, then other faiths); RMS Republic
and Jack Binns (23 January 1909, fog off Nantucket, CQD, set damaged and power cut by flooding, repaired, Siasconset,
Baltic that evening, about 1,500 saved, "first major marine rescue made possible by radio", ticker-tape parade); SIKE
(July 2022, SIKEp434 in about an hour on a single core, no quantum computer); C/2013 A1 Siding Spring (3 January
2013, 19 October 2014, 140,497 km; the orbiters on the far side); the Vavilov collection in the siege (staff starved
rather than eat it - at least 19 dead per Wikipedia, so "several" with no number is right); Sagan, Cosmos ch. 5 ("If
there is life on Mars, I believe we should do nothing with Mars. Mars then belongs to the Martians, even if the
Martians are only microbes." - my own reading of the book; web search was exhausted, the author's two printings
agree). The Toerbel rule of 1517 is as Netting and Ostrom report it.

The Akbar story (living faiths) describes every faith with equal standing and keeps to the court's own record; the
Leningrad, siege and comet stories read as museum labels. Tone is right throughout.

## Findings

1. FIX - `EVENTTRIGGER_HZ_ZF_E08_SEED_KEEPERS` retells an episode the pack already tells: the live round-7 Seed Bank
   (`TXT_KEY_BUILDING_HZ_SEED_BANK_PEDIA`, batch TB, installed) says "During the 28-month siege of the city in the
   Second World War, several of its botanists starved to death rather than eat the seeds and potatoes in their care."
   Your duplicate search covered event texts only; ZD and ZE also searched pedias and dropped such episodes. Replace
   it with another true episode for Civilizational Refuges that nobody in the pack tells (check every GameText with
   your keywords). Candidates to check: the National Gallery's paintings hidden in the Manod slate quarry in Wales
   (1941-45; Churchill's answer to the idea of shipping them to Canada, "hide them in caves and cellars, but not one
   picture shall leave this island" - verify the wording and source before you use it); the evacuation of the
   Louvre's collections to country chateaux in 1939 under Jacques Jaujard. Keep the same shape (Nanotech, obsolete
   with Galactic Lifestyle, a free always-applicable choice, magnitudes unchanged). Update the art row and notes.
2. FIX - `EVENTTRIGGER_HZ_ZF_E08_ALPINE_RULE` popup: "Elinor Ostrom ... won the Nobel prize in 2009" - it was the
   Sveriges Riksbank Prize in Economic Sciences in Memory of Alfred Nobel. Write "won the Nobel memorial prize in
   economics in 2009" (batch VB's Peer Production pedia already says it so).
3. NOTE - `E01_WALK_THE_WALL`: "The Epic of Gilgamesh ends just so" is true of the eleven-tablet story; tablet XII is
   an appendix. Acceptable (the author's notes say so). "this is what lasts" is the popup's reading of the passage,
   inside the told story - fine.
4. NOTE - `E10_LIFE_ON_MARS` and ZE's `E08_LIFE_ON_EARTH` both close on Carl Sagan (different episodes). No action.
5. NOTE - engine (for the coordinator): the trigger's city loop runs before its PythonCanDo (CvPlayer.cpp
   21320-21345); a waiting story costs one city loop a turn until it fires. Round 7's pattern; no action.

## What the author must do

Fix 1 and 2 in `gen_zf.py`, re-run the generator, `verify_zf.py`, both validators and `names_r8.py --batch ZF`, and
message `r8-rev-stories` with the new story's sources and the last lines.
