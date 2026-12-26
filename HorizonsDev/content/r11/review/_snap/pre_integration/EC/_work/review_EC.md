# Review of batch EC (stories, ranks 4 and 5) - reviewer r11-rev-m2, 2026-11-28

Shared scan for all sixty stories: `content\r11\review\stories_scan_r11.py`.

## Before / after

- Before (plan partial): validator `ERRORS: 0 WARNINGS: 10` (R11-K1), `VERIFY_EC: OK`, 0 clashes.
- After (FINAL plan): validator `ERRORS: 0 WARNINGS: 0`, `VERIFY_EC: OK (0 errors)`, `batch EC: 0 clash(es)`, gen
  self-check OK (bodies 75-90 words); `STORIES SCAN: 0 problems`; `gen_lg.py`: 60 stories, `PROBLEMS: 0`.

## Changed (all through `gen_ec.py`; one fix in `verify_ec.py`)

1. **Era layout on the final plan** (Types unchanged, original eras kept):
   - "Mars by numbers": Digital Imaging -> Atomic (col 119); now the Screen's own Information technology
     TECH_HZ_VOLUMETRIC_CAPTURE (col 137).
   - "The island and the mice": Gene Drives -> Transhuman; the Helix has no Nanotech technology; now live
     TECH_HZ_DE_EXTINCTION (col 144).
   - "A crew that sleeps to Mars": Induced Torpor DROPPED; the Frost has no Transhuman technology; now live
     TECH_CRYONICS (col 155).
   - `read_techs()` / `era_of()` no longer count unplaced spare rows or, after the final marker, draft-only rows.
2. **REPLACED "Two hours a day"** (vignette): it repeated LM's own Microgravity Fitness text (1-1.5 percent bone a
   month, two hours a day, treadmill, cycle, resistive device). New: `EVENTTRIGGER_HZ_EC_E08_SUIT_THAT_PULLS`, "A suit
   that pulls", on the same technology: work suits with sewn-in elastic bands, after the Soviet "Penguin Suit" of the
   late 1960s (Wikipedia Adeli suit, Weightlessness). +1 health as before.
3. **VERIFY resolved**: Papin's digester in London 1679 (Wikipedia Denis Papin: with Boyle 1676-1679, addressed the
   Royal Society on the digester in 1679); Feynman's closing words (Wikiquote prints them from the 1982 paper; the
   popup's paraphrase is faithful and quotes nothing); Oxford debate Saturday 30 June 1860 (Wikipedia's debate page
   body and Samuel Wilberforce page; the debate page's lead "7 July" is its own slip).
4. Taken out as unconfirmed: the torpor crew's "one waking crewmate" and "no galley and no gym" (now "far less
   room"); Daedalus' "new orders reach them by radio from home".

## Checked and kept

- Duplicates: none of the historical episodes is told elsewhere (RQ's Bathysphere texts do not tell the bolt, RQ's
  Polar text not Cape Flora, RV's camera obscura texts not Frisius, TE / XB tell Papin's 1690 piston, not the
  digester). Accepted overlaps of vignettes (scene distinct, one basis sentence): the NIAC torpor habitat (LF's text
  and BL's Torpor Research Laboratory), the NIAC Titan submarine (LA's texts and unit), Burt 2003 (RX's text).
- Live technologies all at column 25 or later, not disabled, not religion-founding.

## Open

- EC E10 Beacon and EA E10 Bazaar share TECH_HZ_INTERSTELLAR_LASER_LINKS (accepted, INFO).
- New art id `hz_ec_suit_that_pulls` (old `hz_ec_two_hours_a_day` gone; nothing painted).
