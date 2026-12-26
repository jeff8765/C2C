## 3. Choices and numbers

One choice per story, no cost of any kind, no culture. Gold choices stay inside round 8's era envelope (ZD's
`GOLD_GAIN_MAX`: Ancient 120, Classical 250, Medieval 350, Renaissance 1000, Industrial 1800, Atomic 2500,
Information 5000, Nanotech 8000, Transhuman and Stellar 12000; iGold + iRandomGold, `bGameSpeedScale` 1). The others:
festival turns 4-6 (`iHappyTurns`), permanent +1 health or +1 happiness (`iHealth` / `iHappy`, city), or one free
live specialist (Scientist, Engineer). Per era the two rewards differ in kind. `iAIValue` 1 as round 8.

Live technologies used where the thread has no technology of the era (decision 11), all at live column 25 or later
(`weave\grid_after.tsv` x_old, checked by the generator and by `verify_ec.py`): TECH_CANDLE_MAKING (27, Ancient),
TECH_CUISINE (29, Ancient), TECH_SIEGE_WARFARE (37, Classical), TECH_FUSION_SPACECRAFT and
TECH_HZ_INTERSTELLAR_LASER_LINKS (Stellar, live round-8 pack technology; EA's Bazaar story uses the same technology -
two stories on one technology in different ranks do not collide).

## 4. Fact check (`_work`-free: the two helper reports are in `content\r11\research\factfetch\`)

Two page-fetch helper calls: `fetch_055_a9eab53085.md` (all twenty subjects) and `fetch_057_a2416b4ff4.md` (seven
items the first could not settle). Every claim the popups make is in the source column above; what the helpers could
NOT confirm was taken out of the texts:

- Mari: the letter about washing the ice and the use of the ice at Mari (only the tablet's words are told).
- Polybius: no festival name (the source says only "his procession").
- Gemma Frisius: no place of observation.
- Papin: John Evelyn's "bones as soft as cheese" supper of 12 April 1682 could not be found on any fetched page;
  the story was rewritten around the confirmed digester with its safety valve (1679). "In London" is standard
  history but not quoted by a helper - VERIFY.
- Nansen: the words are the page's ("You are Nansen, aren't you?" - "Yes, I am Nansen"), told without quotation marks.
- Mariner 4: no place (Pasadena), pastels not crayons.
- Feynman: the paper (International Journal of Theoretical Physics 21, 1982) is confirmed; the closing words are
  paraphrased, not quoted (the helper saw them only in a summary of Wikiquote) - the reviewer may verify and quote.
  The 1981 conference was not confirmed, so the popup names the printed lecture only.
- Gene drive: no "eaten alive" and no caged-insect claim; the 2022 model figures (256 mice, 200,000, about 25
  years) are the Gene drive page's.
- Space exercise: no vacuum cylinders / seatless cycle; the figures are the page's (1-1.5 percent a month, at
  least two hours a day).
- Titan submarine: only the NASA page's facts (Kraken Mare about 1,000 km, depths about 300 m, fully autonomous,
  2014); no mission length, carrier, link or temperature.
- Laser beacon: no "outshines the Sun" (the SETI page reports the Cyclops study found that too difficult) and no
  nanosecond pulses; only the textbook point that a laser beam spreads less than a radio beam.
- Daedalus: "robot wardens" without number or mass.
- Quesnay: the zigzag between farmers, landlords and craftsmen is the Tableau's well-known form (not quoted by a
  helper).

Episode checks against the pack (every GameText of the installed game and of `staging`, encyclopedia texts
included): none of the twenty episodes is told elsewhere. Overlaps that remain and why they are accepted: the
Bathysphere, Excelsior and Polar texts of RQ do not tell the bolt or Cape Flora; RV's Camera Obscura text says only
that astronomers watched eclipses through pinholes (no Frisius, no 1544); AO's wonder Project Daedalus describes the
engine and flight, not the wardens; LA's Titan Submarine unit / Kraken Mare Survey Station and BL's Torpor Research
Laboratory describe the same proposals as buildings and units - the vignettes are scenes, not the history again.

## 5. Checks (last runs)

- `python HZ\tools\names_r11.py --batch EC`: 0 clashes.
- `python HZ\tools\validate_r11.py HZ\staging\EC`: ERRORS 0, WARNINGS 10 (R11-K1: ten thread technologies are only
  in the draft so far). The validator did not object to the pacer name `hzGrandeurStoryTurn` (batch LG has started
  staging; nothing to accept).
- `python _work\gen_ec.py`: self-check OK (20 stories, bodies 75-90 words).
- `python _work\verify_ec.py`: OK (two per era with ranks 4 and 5, two per thread, one costless choice each, no
  forbidden tag, obsolete gateways, text keys, art rows, pacing rows, cut-off).

## 6. Doubts and open items

- Ten technologies are still draft-only; when the plan places them in another era, re-run `gen_ec.py`: the Type's
  era number follows, but the "two per era" rule may then break - the verifier will say which era.
- TECH_HZ_BARBERING carries Charlemagne's swims (bathing as care of the body; the Mirror's Barbers' Bathhouse sits
  on the same technology).
- Feast of Lamps uses the live TECH_CANDLE_MAKING (Ancient, column 27) - the Beacon thread starts in the
  Renaissance.

## 7. Ideas for other batches

- Franklin's four-paned street lamp for Philadelphia (Autobiography) - a Beacon story or pedia line not yet told.
- Phantasmagoria (Robertson, Paris 1790s) and Nollet's chain of monks (electric shock, c. 1746) - not told anywhere.
- The Writer (Jaquet-Droz) is RR's wonder; the Nysa automaton of Ptolemy II's procession is already in ZG.
- John Evelyn's "philosophical supper" (1682) if a reviewer can confirm it from a copy of the diary.

## Review (r11-rev-m2, 2026-11-28) - details in `_work\review_EC.md`

- On the FINAL plan: Digital Imaging moved to Atomic (Mariner 4 moves to the Screen's TECH_HZ_VOLUMETRIC_CAPTURE),
  Gene Drives to Transhuman (live TECH_HZ_DE_EXTINCTION), Induced Torpor was dropped (live TECH_CRYONICS).
- REPLACED: the Two Hours a Day vignette (it repeated LM's Microgravity Fitness text) by the Soviet Penguin Suit
  (`EVENTTRIGGER_HZ_EC_E08_SUIT_THAT_PULLS`).
- VERIFY items resolved: Papin in London 1679 (Wikipedia Denis Papin); Feynman's closing words (Wikiquote; the popup
  paraphrases faithfully); Oxford 30 June 1860 (Wikipedia 1860 Oxford evolution debate body, Samuel Wilberforce).
- Taken out as unconfirmed: the torpor crew's waking crewmate, galley and gym; Daedalus' orders by radio.
