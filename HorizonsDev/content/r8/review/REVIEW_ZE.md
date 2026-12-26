ACCEPTED (after fixes, 2026-11-15 01:00; final plan synced 09:05)

Final plan (08:44) sync: `gen_ze.py` re-run - no Type, era gate, population or art id changed (GameText
byte-identical; none of ZE's technologies moved). `verify_ze.py` all checks passed; `validate_r8.py` ERRORS 0.
Thread-side overlap of ZE's subjects: `OVERLAPS_R8.md` (Drake Well).

Re-check: the regenerated GameText (00:39) has "the first scheduled airline in the United States to fly winged
aircraft" (finding 1) and "half a year after molecular machines won the Nobel Prize" (finding 2); a diff of the full
dump shows no other change. `verify_ze.py`: all checks passed; `hz_validate.py` ERRORS 30 and `validate_r8.py` ERRORS
15, all of the accepted kinds; `names_r8.py --batch ZE`: 0 clashes.

# Review of batch ZE (stories of the Lens, Flask, Mine, Wheel, Wing) - reviewer r8-rev-stories, 2026-11-15

Read: both XML files, the GameText, `art_ZE.tsv`, `notes_ZE.md`, `_work\gen_ze.py` output; DA's pacer
(`HzCrescendo.py` 620-684), `CvPlayer::initTriggeredData`, `CvCity::canApplyEvent`, the EventInfo schema order.
Scratch tools: `content\r8\review\_work\r8-rev-stories\dump_stories.py`, `dupgrep.py`.

## What was run

* `verify_ze.py`: all checks passed (NOTE lines only: four stories a civilization can skip - the guide's rule).
* `hz_validate.py staging\ZE`: ERRORS 30, WARNINGS 0 = 15 x "unknown tech TECH_HZ_*" + 15 x hook
  `hzCrescendoStoryTurn` (staged in DA's `wrappers_DA.py`). Known and accepted.
* `validate_r8.py staging\ZE`: ERRORS 15, all the hook kind.
* `names_r8.py --batch ZE`: 0 clashes.
* My checker over 15 triggers / 45 events: 0 problems (era `<nn>` = plan era of the technology for all 15, plan file
  of 2026-11-14 23:52; obsolete gateways; three stories per thread in the right thread; iWeight -1 + hook; city events
  only; no forbidden tag; gold speed-scaled and inside the envelope, costs at most half and paired; a free,
  always-applicable choice in every trigger; popups use only `%s2_city`; ASCII and character rules; art ids match).
* No BUILDING reference; no display name of a staged round-8 item in the texts ("road builders" in the
  FIRE_AND_VINEGAR news line is the plain phrase, not batch MA's unit - harmless).

## Facts and quotations (checked by me)

Talmud, Yoma 38a (Sefaria, William Davidson edition, read in full: smoke "in a column like a stick", Alexandrian
craftsmen, wages twelve to twenty-four maneh, "Never did a perfumed bride emerge from their homes"); Samguk Sagi vol. 41
(Korean Wikisource: "乃造偶人, 抱火載於風鳶而颺之", 647, Bidam); Plutarch, Numa 9 (LacusCurtius); Livy 21.37; Chester
Moor Hall, Scarlett, Mann, Bass, Dollond patent 1758 (Wikipedia; the judge's words are reported by Hutton and others
for Mansfield or Camden - the popup rightly names no judge); Gonesse 27 August 1783; Rebecca Riots (1839-43, Efail-wen,
the 1844 Act halved the toll on lime) and Genesis 24:60 KJV; Drake (railway conductor, "Colonel" from Townsend, drive
pipe, backers gave up April 1859, 69.5 feet on 27 August, Billy Smith next morning, no patent, impoverished);
Shinkansen (Sogo kept estimates low, resigned 1963; JHU Press excerpt: neither Sogo nor Shima attended, they watched
on television); Airboat Line (1 January 1914, Pheil 400 dollars, 23 minutes, 5 dollars, 1,205 passengers); Expedition 1
(2 November 2000, uninterrupted "as of 2026"); Nanocar Race (Toulouse 28-29 April 2017, 100 nm gold track, two bends,
-269 C, 36 hours); Djehutihotep (172 men, c. 1900 BC, water halves the force); Mercury crater names (Bach, Beethoven,
Rembrandt, Mark Twain are IAU names). The Galileo 1990 fly-by paper (Sagan et al., Nature 1993) is as described.

No subject is told elsewhere in the live mod, rounds 1-7 or the staged round-8 batches (keyword search over all
GameText: Djehutihotep, Avtinas, Hannibal's vinegar, Vesta's mirror, Kim Yu-sin, Dollond, Gonesse, Rebecca, Drake,
Shinkansen, airboat, Galileo looking at Earth, nanocar, Expedition 1, Mercury's craters).

## Findings

1. FIX - `EVENTTRIGGER_HZ_ZE_E06_AIRBOAT_TICKET` popup: "the first scheduled airline with winged aircraft" is
   claimed for the world. Wikipedia (St. Petersburg-Tampa Airboat Line) gives it as "the first scheduled winged
   airline service in the United States" and notes that France's Compagnie generale transaerienne ran scheduled
   passenger flights in fixed-wing aircraft from 22 March 1913. Write "the first scheduled airline in the United
   States to fly winged aircraft" (or "often called the first ..."). Correct the source line in the notes as well.
2. FIX - `EVENTTRIGGER_HZ_ZE_E08_NANOCAR_RACE` popup: "in April 2017, a year after molecular machines won the Nobel
   Prize in Chemistry" - the prize was announced in October 2016, six months before the race. Write "the year after"
   (or "half a year after").
3. NOTE - `E02_SUN_FIRE`: Plutarch (Numa 9.5-7) describes the relighting by concave mirrors in his chapter on the
   Vestal fire but does not name the city for the method itself, and Festus has the Vestals drill fire from wood.
   The usual reading (e.g. Wikipedia, Burning glass: "a burning mirror ... installed at the temple of the Vestal
   Virgins") supports "Plutarch describes such curved mirrors kindling the fire of Vesta". Acceptable as written.
4. NOTE - `E08_LIFE_ON_EARTH` and ZF's `E10_LIFE_ON_MARS` both close on Carl Sagan (different episodes: the Galileo
   test and the Cosmos sentence). A late player may meet both. No action.
5. NOTE - `E08_NANOCAR_RACE` says "a few hundred atoms"; the cars had "a few tens or hundreds". Fine as a story.
6. NOTE - engine (for the coordinator): the trigger's city loop runs before its PythonCanDo (CvPlayer.cpp
   21320-21345); a waiting story costs one city loop a turn until it fires. Round 7's pattern; no action.

## What the author must do

Fix 1 and 2 in `gen_ze.py`, re-run the generator and `verify_ze.py`, and message `r8-rev-stories` with the new last
lines. Nothing else needs to change.
