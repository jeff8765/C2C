ACCEPTED (final plan synced, 2026-11-15 09:05; two numbers changed by the reviewer)

Final plan (08:44) sync: Climatology moved from the Industrial to the Renaissance era, so `gen_zg.py` now writes
`EVENTTRIGGER_HZ_ZG_E04_GLASS_CYLINDERS` (was `..._E05_...`; its events and text keys renamed with it), obsolete with
`TECH_ATOMIC_LIFESTYLE` (was Information Lifestyle), `iMinPopulation` 6 (was 8). The art id stays
`hz_zg_glass_cylinders` (only its row moved up in `art_ZG.tsv`). Its self-check then failed on the Renaissance
envelope, so I changed the table in `gen_zg.py`: choice 1 culture 1000 -> 600, choice 2 gold cost 600 -> 400 (as
ZG's other Renaissance stories), and corrected the notes sentence on skippable stories (Climatology before Atomic
Lifestyle). The popup states no era and names no neighbouring technology; nothing else changed. `gen_zg.py`
self-check ok; `verify_zg.py` all checks passed; `validate_r8.py` ERRORS 0; `names_r8.py --batch ZG` 0 clashes.
Thread-side overlaps of ZG's subjects: none left (CC, CN, CO and CZ dropped the anecdotes; the York Retreat pedia no
longer tells Hannah Mills).

# Review of batch ZG (stories of the Beast, Grove, Cloud, Home, Mind) - reviewer r8-rev-stories, 2026-11-15

18 triggers (three each for CZ CG CC CO, six for CN as the coordinator allowed), 54 events, 90 text keys, 18 art rows.
Read: both XML files, the GameText, `art_ZG.tsv`, `notes_ZG.md`; DA's pacer; the engine functions named in
REVIEW_ZF. Scratch tools: `content\r8\review\_work\r8-rev-stories\dump_stories.py`, `dupgrep.py`.

## What was run

* `verify_zg.py`: all checks passed (NOTE lines: five stories a civilization can skip - the guide's rule; key words
  that occur in non-event texts - checked below).
* `hz_validate.py staging\ZG`: ERRORS 36, WARNINGS 0 = 18 x "unknown tech TECH_HZ_*" + 18 x hook
  `hzCrescendoStoryTurn`. Known and accepted.
* `validate_r8.py staging\ZG`: ERRORS 18, all the hook kind.
* `names_r8.py --batch ZG`: 0 clashes.
* My checker over 18 triggers / 54 events: 0 problems (era `<nn>` = plan era of the technology for all 18; obsolete
  gateways, none for the Transhuman story; every technology a round-8 one of the right thread; iWeight -1 + hook;
  city events only; no forbidden tag; gold speed-scaled, inside the envelope, costs at most half and paired with a
  lasting gain; a free, always-applicable choice in every trigger; popups use only `%s2_city`; ASCII and character
  rules; art ids match). No building reference; no Preparedness gate (optional for Cloud and Home, and rightly not
  built on round-8 buildings that do not exist yet).

## Facts and quotations (checked by me)

Callixenus in Athenaeus 5.200f-201c (LacusCurtius, Gulick: 24 elephant chariots, ostriches, wild asses, camels with
frankincense and myrrh, 2,400 dogs, parrots and peacocks, "one large white she-bear", fourteen leopards, one giraffe,
one Aethiopian rhinoceros, "the city stadium"); Xenophon, Oeconomicus 4 (Cyrus, Lysander, Sardis, the oath by
Mithras); Cicero, De Oratore 2.351-353 (Simonides); the Cheugugi (Wikipedia: built 1441 on the crown prince's idea,
standard gauges sent to the provinces in 1442; the Sillok's first vessel is copper, the later ones iron - the popup
describes only the first); Pere David's deer (flood broke the Nanyuan wall in 1895, the herd eaten, the 11th Duke of
Bedford's 18 at Woburn, return in 1985); Visingso (oaks planted by the navy from 1831; the navy declined them in
1975; the forest stands); Sir John Harington (godson of Elizabeth I, the Ajax at Kelston, 1596, "jakes", banished
again after it); Hannah Mills (a Quaker widow, visitors refused, died in the York Asylum; the admission register
gives 1790, some pages 1791 - the author follows the register; the Retreat took its first patients in June 1796);
Eunice Foote (Wikipedia: air pump, two glass cylinders, four thermometers, "An atmosphere of that gas would give to
our earth a high temperature", read by Joseph Henry at Albany on 23 August 1856, "Science was of no country and of no
sex", Tyndall 1859); Hubert Cecil Booth (the American blower, the handkerchief on a restaurant chair, Puffing Billy,
the Abbey carpets for Edward VII's coronation - 1902 is right; Wikipedia's 1901 is wrong); Anna O. (Breuer
1880-82, the talking cure and chimney sweeping, Freud's credit to Breuer); ELIZA (MIT 1964-67, the secretary who
asked Weizenbaum to leave the room, his later criticism); Kurt (2020, cells frozen 1980 in San Diego's Frozen Zoo, a
domestic surrogate mare); the November 2016 switch to neural translation and the Tokyo professor of the New York
Times Magazine story (not named, living); SCoPEx (the Saami Council's opposition, the Swedish Space Corporation's
cancellation of the 2021 Esrange flight, the project's end in 2024); Hy-Fi at MoMA PS1 (2014, mycelium bricks,
composted); the Wake Forest / USC memory prosthesis (2018, DARPA, 35-37 percent); the western swamp tortoise (moved
poleward in 2016 expressly because of climate change, a first for an endangered vertebrate).

Living peoples and patients are treated with care: the Saami Council's objection is stated as theirs and the
"listen first" choice is offered; Hannah Mills and Bertha Pappenheim are named with what they stood for, not as cases.

Duplicates: the key words found by `verify_zg.py` in non-event texts are not the same episodes (Foote = "fin-footed"
and "Blue-footed"; "Anna O" = "Anna Oxpecker" style substrings; Przewalski's horse in round 7's Conservation Biology
pedia is the captive breeding, not the clone). The live Sejong and Jang Yeong-sil pedias name the rain gauge without
the crown prince's episode. No subject is told in the round-8 thread batches staged so far (CH, CI, CS).

## Findings

1. NOTE - `E05_GLASS_CYLINDERS`: "three years later John Tyndall measured the same effect" - Tyndall measured the
   absorption of heat radiation by the gases, a related and more precise measurement. Acceptable as told.
2. NOTE - `E08_BALLOON_GROUNDED`: "Fly it anyway" carries no price beyond the choices it forgoes. Fine for a story;
   the player's own choice.
3. NOTE - cross-batch: the thread batches CZ, CG, CC, CO, CN are not staged yet. When they are, their pedias must not
   retell these episodes (Ptolemy's procession, Cyrus's paradise, Simonides, the Cheugugi, Pere David's deer,
   Visingso, Harington's Ajax, Hannah Mills and the York Retreat, Eunice Foote, Puffing Billy, Anna O., Kurt the
   cloned horse, ELIZA's secretary, the 2016 translation switch, SCoPEx, Hy-Fi, the memory prosthesis, the swamp
   tortoises). I will check again when they are staged; the coordinator may want to tell those authors now.
4. NOTE - the author's pacing remark for DA (round 7's live pacer would also count the round-8 stories) is DA's to
   settle (`staging\DA\Python\patch_hztapestry_DA.md` exists); slots never collide either way.
