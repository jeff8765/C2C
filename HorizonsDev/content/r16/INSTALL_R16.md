# Round 16 "Sunward" - install paper (r16-census)

`HZ` = HorizonsDev, `R16` = `HZ\content\r16`, `SB` = `R16\tools\_stageb`. Stage B (decision 19 of `DECISIONS_R16.md`) ran
on 2026-12-08, 00:40-01:40, engine rebuilt18. It started from the game as patch 15.2 left it (rounds 1-15, 13.1, 15.1 and
15.2). The steps followed `R16_TOOLS.md` section D. Logs are in `SB\live\`.

**Nothing was installed into the live game; no test stage was put in.** Both belong to the bench and to a later
decision.

## 1. State now (01:40)

**The game** (`<mod>\Assets` and `PrivateMaps`) is byte for byte as Stage B found it:
- `SB\fp16_live.py s9_end` against `HZ\content\r15\tools\_stageb\fp\after_p152.json` (Assets + PrivateMaps, size:mtime):
  0 changed, 0 added, 0 removed of 10,335 files; 0 .pyc.
- The same at the start (`s0_start`).
- No `Civ4BeyondSword.exe` at any step; `test_stage.py status` = "no test install in place".
- **The reference fingerprint for the benches stays `after_p152.json`.**

**The tools and HZ are now round 16's:**
- The 5 round-16 tool patches are applied, with a `.bak_r16` beside each file:
  - `tools\core_units.py`, `tools\integrate.py`, `tools\assemble.py`, `tools\test_stage.py`, `art\build_art.py`;
  - two new tools: `tools\hz_r16.py` and `tools\apply_core_patch_sw.py`.
- The mirror `HZ\staging\{SW,SU,ST,MF,DY,SF}` is synced (0 differ).
- Batch SP's 19 pictures are in `art\prod`.
- `final\` is assembled WITH round 16.

**What `integrate.py check --dll rebuilt18` says in this in-between state** (exit 0):
- files 7824 {same 7729, CHANGE 1, new 94}, "generation installed: r15; final/ carries: r15";
- "SW (apply_core_patch_sw.py check): ok" with its blocks "pending"; no "!!!".
- These lines are the PLAN of the next install, not faults: `final\` is ahead of the game, as between every Stage B and
  its install.

**Is the game safe to play now?** Yes:
- The game reads only `<mod>\Assets`, which is exactly the after_p152 state.
- Only rule: no install, test stage or remove while the player plays (the tools refuse while `Civ4BeyondSword.exe` runs).

## 2. Log - Stage B (2026-12-08, r16-census)

| step | result | log (`SB\live\`) |
|---|---|---|
| S0 | fingerprint = after_p152 (0 / 0 / 0 of 10,335); `integrate.py check --dll rebuilt18` exit 0, files 7730 {same 7730}; no test stage; game closed | `fp_s0_start.json`, `s0_check.txt` |
| S1 | Patches. `patch_all_r16.py check` (each edit found exactly once), then the sandbox proof again (`SB\sbx_tools_r16.py`: TOOLS: PASS), then `apply --stage-b`: 0 of 5 failed. Edits per file: core_units 2, integrate 15 (+ hz_r16.py, apply_core_patch_sw.py), assemble 8, test_stage 6, build_art 11. 7 files compile | `s1_check.txt`, `s1_sbx_tools.txt`, `s1_apply.txt` |
| S2 | Mirror. `sync_staging_r16.py sync --stage-b`: new files SW 13, SU 9, ST 6, MF 91, DY 10, SF 50; `check` 0 differ (again 0 after the assembly) | `s2_sync.txt` |
| S3 | Fenced blocks. Proof with the REAL `staging\SW\_work\blocks_SW.md` on copies of the live `CvRandomEventInterface.py` and `init.xml` (`SB\sbx_blocks_r16.py`): BLOCKS: PASS. Each block lands directly after the voyages block and equals the payload; a second apply changes nothing; revert is byte-equal; no backup is left | `s3_blocks_real.txt` |
| S4 | Validators. `validate_r16.py` on each batch alone and on the six together: **ERRORS 0 everywhere, MF included**. Warnings: SU 2 (`[+]` / `[-]` in TXT_KEY_HZ_SU_DIAL_HINT); MF 7 (the layer check C2 on older rounds' improvement pairs, not MF's) | `s4_validate.txt` |
| S5 | Art. `build_art.py promote --r16 --check`: 19 requested, 19 to copy, 0 not painted (exit 1 = "a copy is due", by design). Then `promote --r16`: 19 copied, including the Cohort's button `hz_sw_collector_cohort`. `status --r16`: ST 7, MF 5, DY 1 icons and SF 6 event pictures, all "rendered" | `s5_status_before.txt`, `s5_promote.txt` |
| S6 | Assembly. `tools\assemble.py --no-pack-models --dll rebuilt18 --r13-acts=I,II`, 00:55-01:10, exit 0 (see below) | `s6_assemble.log`, `s6_final_diff.txt` |
| S7 | Checks. `integrate.py check --dll rebuilt18` exit 0 (section 1). Cross-reference pass `SB\xref_final_r16.py`: 18 round-16 module files, 144 art paths, 46 ArtDefineTags, 197 text keys, 0 problems | `s7_check.txt`, `s7_xref.txt` |
| S8 | Whole-round rehearsal on a SANDBOX (`SB\make_sbx_r16.py game` + `hz`, `SB\prove_r16.py --dll rebuilt18`): **ALL PASS, 37 checks** (section 3) | `s8_prove_console.txt`, `SB\prove\` |
| S9 | Sandbox deleted. Mirror 0 differ; no game process; no test stage; fingerprint = after_p152 (0 / 0 / 0, 0 .pyc); HorizonsDev still hidden | `s9_end.txt` |

**What the S6 assembly printed:**
- LV's and SW's core patches checked against the game (read only).
- The round-15 weave: emit, then verify 55 / 0 failed.
- Rounds 9-14 skipped as installed. Round 15 skipped too: "every staged round-15 file (20) is byte-identical to the installed game's", the new `same15` rule.
- `validate_r16.py` over the six together: ERRORS 0.
- Packed: 13 buttons and 6 event pictures of round 16, among the totals.
- "assembly complete".

**`final\` against before the assembly** (sha1 of every file):
- Added 95: 18 module, 6 text, 3 Python, 48 model files, 13 buttons, 6 event pictures, and the payload
  `patches\SW\blocks_SW.md`.
- Changed 2: `Horizons_CIV4ArtDefines_Building.xml` (+ the Keystone's generated entry) and `weave\emit_summary.json`.
- Removed 0.

**Deviations from section D's plan:**
- The rehearsal installed a byte copy of the LIVE `final\` instead of a second, sandbox assembly: what was rehearsed is
  exactly what the live install will copy.
- First rehearsal run: 4 FAIL, none a fault of round 16.
  - 3 were my own threshold "more than 100 files" in the file check (the round has 75; nothing was missing).
  - 1 was a sandbox gap: `tools\proofs_r12\sbx12.py` does not copy round 15's pack folder
    `art\Interface\Screens\Horizons`. Install + remove therefore "added" LO's plate `hz_lo_sky_chart.dds` to the copy.
  - Fixed in `make_sbx_r16.py` and `prove_r16.py`; a fresh sandbox; run 2 ALL PASS. Run 1's logs are in
    `SB\prove\run1\` and `SB\live\s8_prove_console_run1.txt`.

## 3. The sandbox rehearsal (S8, run 2, `SB\prove\prove_r16.out.txt`)

**The sandbox:**
- A copy of the game as it is: rounds 1-15 + 15.1 + 15.2, unit r15, rebuilt18.
- The patched tools as byte copies, and the live `final\`.
- `HZ_MOD_ROOT` points at the sandbox. Round 15's `prove_shim` keeps the "game running" guard from tripping on a bench
  game.

**A - install:**
- `integrate.py check`, then `install`: exit 0, "installed 95 files (1 pack files refreshed)", i.e. 94 new + the shared
  building art define.
- In place:
  - all 75 module / text / Python / model files;
  - the 19 pictures at the paths the XML names;
  - DY's `zDepend_Horizons_DY_CIV4TechInfos.xml`;
  - the sunward block once in each file, after the voyages block.
- Unchanged: the tech unit stays r15; the core `CIV4TechInfos.xml` and `Horizons_TX_CIV4TechInfos.xml` are
  byte-unchanged.
- `check --deep`: exit 0, no "!!!". Install again: 0 files.
- Refusals: `remove ST` alone is REFUSED ("round 16 goes as ONE unit"); `remove LV` is REFUSED ("round 16 is
  installed").
- `remove SW SU ST MF DY SF`: exit 0. Unit r15, no sunward block, the voyages block once.
- **Fingerprint of the sandbox game = the start, byte for byte** (8,744 files, sha256, no exceptions).

**C - test stage:**
- `test_stage.py install --r16-unit`: 95 files (19 painted pictures, 1 generated building art define, 48 model files,
  3 Python, the blocks); the same contents checks pass.
- `status`: "complete, 95 files"; then `remove`.
- Fingerprint = before the stage.

**D - install again and the Python 2.4 import:**
- Install again; the contents checks pass; `check --deep` exit 0.
- python24 import (`SB\py24_sbx_import_r16.py` through `staging\SW\_work\py_check\run_py24.ps1`): **14 checks, 0
  failed**:
  - the three modules import from the installed `Contrib`, and each equals its staged copy;
  - REI with the sunward block compiles under 2.4;
  - init.xml loads HzSunward once;
  - the voyages blocks are intact and come before the sunward ones;
  - no .pyc is left behind.

## 4. Test stage commands for the bench

Game closed for install / remove; run from `HZ`:

    python -B tools\test_stage.py install --r16-unit      (= SW SU ST MF DY SF; about 1 min)
    python -B tools\test_stage.py status
    python -B tools\test_stage.py remove                  (takes out exactly what install put in)

**What the stage holds** (sandbox proof C):
- the six batches' 24 module / text files;
- `HzSunward.py`, `HzSunwardData.py` (SW) and `HzSunwardScreen.py` (SU);
- SW's "sunward" blocks in `CvRandomEventInterface.py` and `Config\init.xml`;
- MF's 48 model files under `art\Terrain\Horizons\hz_sw\`;
- the 19 pictures as the art build packs them;
- 1 generated building art define (the Keystone's).

95 files in all. The tech unit is NOT touched: round 16 has no technology.

**Refused unless:**
- all six are named (`--r16-unit` names them);
- the mirror equals the authors' tree;
- round 15 is installed whole;
- the game is closed.

## 5. What a bench must check after a restore (every end of a turn or stop)

**SINCE THE LIVE INSTALL (section 10) this section is out of date.** Read it with these changes:
- The reference is `content\r16\tools\_stageb\fp\after_r16.json`.
- `integrate.py check` now shows files 7824 {same 7824}.
- The sunward block is present once in `CvRandomEventInterface.py` and once in `init.xml`.
- A bench no longer stages round 16: it is installed.

1. No `Civ4BeyondSword.exe` of the bench's own.
2. `python -B tools\test_stage.py remove`, then `status` = "no test install in place".
3. `python -B tools\integrate.py check --dll rebuilt18` exit 0, no "!!!". Expect files 7824 {same 7729, CHANGE 1,
   new 94} and the SW blocks "pending": that is the state of section 1 (`final\` is round 16's, the game is not).
4. The fingerprint equals `HZ\content\r15\tools\_stageb\fp\after_p152.json` with 0 .pyc under `Assets\Python`. Use
   `python -B content\r16\tools\_stageb\fp16_live.py <name>`, which exits 0 only then.
5. `CvRandomEventInterface.py` and `init.xml` hold NO `horizons-sunward` line.
6. `bench.py finish` if a run was interrupted.

## 6. Live install and checks for later (only on the coordinator's word)

Game closed throughout; no test stage in place; run from `HZ`:

    python -B tools\integrate.py install --dll rebuilt18        (about 1-2 min)
    python -B tools\integrate.py check --deep --dll rebuilt18   -> exit 0, every file "same", no "!!!"
    python -B tools\integrate.py install --dll rebuilt18        -> "installed 0 files"
    python -B tools\build_refs_r11.py
    python -B content\r16\tools\_stageb\fp16_live.py after_install

**Expected against after_p152** (sandbox proof A), to be stated again before the install:
- **Added 94:**
  - `Modules\Horizons` 18;
  - `XML\GameText\Modules\Horizons` 6;
  - `Python\Contrib` 3;
  - `art\Terrain\Horizons\hz_sw` 48;
  - `art\Interface\Buttons\Horizons` 13;
  - `art\Event_Images\Horizons` 6.
- **Changed 3:** `Modules\Horizons\Horizons_CIV4ArtDefines_Building.xml`,
  `Python\EntryPoints\CvRandomEventInterface.py`, `Config\init.xml`.
- **Tolerated:** time-only rewrites with the same bytes (HzAtlas.py, HzTapestry.py, as at every install).
- Removed 0; unit r15 unchanged; the core tech file and the TX module unchanged.

**Python 2.4 import** (32-bit PowerShell; the script removes the .pyc files it makes), expecting "RESULT: 14 checks, 0
failed":

    C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -NoProfile -ExecutionPolicy Bypass -File
      content\r16\staging\SW\_work\py_check\run_py24.ps1 -Script content\r16\tools\_stageb\py24_sbx_import_r16.py
      -Dir <mod folder> -Out content\r16\tools\_stageb\live\py24_live.txt

The script reads `<Dir>\HorizonsDev\staging`. With `-Dir` = the mod folder, that is the live mirror.

Afterwards take a NEW reference fingerprint for the benches (`fp16_live.py after_r16`) and name it here.

**Remove** (proven in the sandbox: byte-identical game afterwards):

    python -B tools\integrate.py remove SW SU ST MF DY SF
    python -B tools\integrate.py check --deep --dll rebuilt18

- Round 16 goes as ONE unit (a single batch is refused) and must go before any round-15 batch.
- Removal deletes the 24 files, the 3 Python modules, both sunward blocks, MF's models, the pictures and the Keystone's
  art define.
- Saves made while round 16 was installed cannot be loaded afterwards: they hold round-16 Types. The sunward record in a
  save stays unread.

**Tools back** (after a remove, or at any point before the install):

    python -B content\r16\tools\_stageb\patches\patch_all_r16.py revert --stage-b

- This puts the 5 files back from `.bak_r16` and deletes `hz_r16.py` and `apply_core_patch_sw.py`.
- `assemble.py` returns to its round-15 state (layers: original -> 13.1 -> round 15 -> round 16).
- Revert round 16 before any older round's patches. After a revert, re-assemble before the next install of round 15
  material.

## 7. Before removing round 16: which saves still load (decision 22.1)

**A save in which a round-16 story has fired does NOT load once round 16 is removed.**
- The game stops with "Unreadable Save Game ... missing class EVENTTRIGGER_HZ_SW_FIRST_FIELD" (or another round-16
  story).
- This is true of every round that brings stories, not only this one.
- Keep the game on round 16, or go back to a save from before the first round-16 story.

**Saves made before round 16 was installed load normally after a removal** (bench check ps0).

So does a round-16 save in which no round-16 story has fired yet, as far as the stories are concerned. But section 6
still holds: it can contain round-16 buildings, units or map features, and then it does not load either.

## 8. Known limits accepted for the install (decisions 16, 17, 19, 22)

What the round does not do, and what a player may notice:

**Playing the round** (decisions 16, 17, 22):
- **Fog of war (22.2).** Without a unit near the Sun, the player sees the Sun and the collector fields under the fog
  tint (dull olive / grey). Keep a unit at the ring to see the swarm in full colour. Python cannot give sight; a fix
  needs one engine export (a possible patch 16.1).
- **Random events must be on (16.1, 16.5).** The swarm grows through the events engine. In a game without random
  events, the Dyson Swarm Coordinator carries the Keystone by itself and the player is told once; the help texts say so.
- **AI autoplay of the player's own seat (16.2).** The two builds are switched off for a human seat's automated
  workers. Under AI AUTOPLAY of that seat (a test tool) this does not hold. The map write still never touches a
  city's nine plots.
- **Multiplayer (16.4).** The look cursor and the audit live in memory on each machine and can drift apart between
  machines. The player plays alone.
- **The 400 cap of round 12 (16.3)** applies only while round 16 is running in that game (a Sun found, the gate
  technology known), never merely because round 16 is installed.
- **Berths share build progress (17).** Workers on the same berth share one build progress.
- **Fallout or smog can hide a field (17).** A fallout or smog feature can hide a field's picture until the next audit
  puts it back.
- **Quarries (17).** A quarry may be opened on a plot that already holds an improvement; the improvement stays. The
  quarry's help text says so.
- **The Cohort cannot capture (17).** Its Capture is NONE.
- **The Coordinator's own rules (22.3).** It is buildable only in a SOLAR_SYSTEM city, with `VICTORY_DYSON_SWARM`
  valid and its prerequisite buildings present. This is the building's old rule, not round 16's; round 16 changes
  only its cost.

**How it looks (19):**
- The ring's outline is octagonal.
- Small square veil tabs show at the Sun's four stepped corners.
- The quarry cuts look faceted and grey; cut C overhangs a small rock.
- The berths are faint.

**Owed to a person's eyes (22.4), the smoke steps:**
- Mirror Swarms of a real old game keep their plots.
- The rebuilt record can lose owners, but only after a damaged record.
- The striped Sun on the stage-5 chart at small sizes.
- The pacing of the rivals' news.

## 9. Log - Stage B2 (decision 23; r16-census, 2026-12-08 08:07-08:35)

Logs are in `SB\b2\`. The bench fixes X5-X9 (decisions 22-23) changed only batches SW and SU.

**Steps:**
- **Before:** no game process; no test stage; live fingerprint = after_p152 (0 / 0 / 0, 0 .pyc).
- **Mirror:** `sync_staging_r16.py sync --stage-b`, then `check` 0 differ.
  - SW 7 changed: `HzSunward.py`, `HzSunwardData.py`, its text file, `gen_sw.py`, notes, `test_sw.py`, `out_py24.txt`.
  - SU 5 changed: `HzSunwardScreen.py`, its text file, `gen_su.py`, py_check files.
  - `blocks_SW.md` unchanged; the blocks proof passed again anyway (BLOCKS: PASS).
- **Validators:** each of the six alone and all six together, ERRORS 0 (warnings as at Stage B: SU 2, MF 7).
- **Assembly:** 08:10-08:23, exit 0. `final\` against before changed exactly 6 files:
  - the three Python modules, each now equal to the authors' staging;
  - the SW and SU text files;
  - `weave\emit_summary.json`.
  - Added 0, removed 0. Cross-references 0 problems. `integrate.py check` exit 0: files 7824 {same 7729, CHANGE 1,
    new 94}.
- **Short rehearsal on a fresh sandbox** (`prove_r16.py --only AD`): **ALL PASS, 26 checks.**
  - Install, then `check --deep`, install again = 0 files.
  - The two refusals.
  - Remove: the sandbox game byte-equal to the start (8,744 files).
  - Install again, then `check --deep`.
  - python24 import: 14 checks, 0 failed.
  - Sandbox deleted afterwards.

STAGE B2 PASSED: 2026-12-08 08:35.

## 10. Log - LIVE INSTALL (decision 23; r16-census, 2026-12-08)

Logs are in `SB\install\`.

**Before (08:32):**
- No `Civ4BeyondSword.exe`; `test_stage.py status` = "no test install in place".
- Live fingerprint = after_p152 (0 / 0 / 0 of 10,335, 0 .pyc).
- A sha1 snapshot of every file under `Assets` (10,282) and `PrivateMaps` (53) was taken.
- The expected change was stated in section 6 before the install.

**Install and checks:**
- **Install:** `integrate.py install --dll rebuilt18`, 08:33:09-08:34:14, exit 0.
  - "installed 95 files (0 mod files replaced with backup, 1 pack files refreshed)" = 94 new + the shared building art
    define.
  - Core patch SW: both files patched.
  - "verified: all 7824 files of final/Assets are installed byte for byte"; tech unit whole (944 core + 661 module
    technologies).
- **`check --dll rebuilt18`:** exit 0, files 7824 {same 7824}, no "!!!", "generation installed: r15".
- **`check --deep --dll rebuilt18`:** exit 0, every file compared byte for byte, 0 stale, SW's wrappers and init.xml line
  "applied", no "!!!".
- **Install again:** "installed 0 files".
- **`build_refs_r11.py`:** exit 0, wrote `tools\hz_refs_r11_installed.json`.

**In the live files:**
- `zDepend_Horizons_DY_CIV4TechInfos.xml`: TECH_KARDASHEV_ASCENSION iCost 650000.
- `zDepend_Horizons_DY_CIV4BuildingInfos.xml`: BUILDING_DYSON_SWARM_COORDINATOR iCost 80000.
- The sunward block once in `CvRandomEventInterface.py` and once in `Config\init.xml` (`<events module="HzSunward"/>`,
  line 123).
- **Python 2.4 import from the live game** (`install\i6_py24_live.txt`): RESULT 14 checks, 0 failed. The three modules
  are equal to the staging, the blocks are after the voyages ones, and no .pyc is left.
- 0 .pyc under `Assets\Python`. HorizonsDev still hidden. The game was never started.

**Fingerprint** (`install\fp_after_r16.py` -> `install\fp_after_r16.txt`):
- **NEW REFERENCE for the benches: `content\r16\tools\_stageb\fp\after_r16.json`** (LIVE: Assets + PrivateMaps,
  size:mtime, 10,429 entries, sha1 12684b9dfc9f...). Check against it with
  `python -B content\r16\tools\_stageb\fp16_live.py <name> content\r16\tools\_stageb\fp\after_r16.json`.
- Against after_p152 (size:mtime): added 94, removed 0, changed 5.
- In bytes against the snapshot before the install, Assets:
  - **added 94** = exactly the unit's files: `Modules\Horizons` 18, `XML\GameText\Modules\Horizons` 6,
    `Python\Contrib` 3, `art\Terrain\Horizons\hz_sw` 48, `art\Interface\Buttons\Horizons` 13,
    `art\Event_Images\Horizons` 6;
  - **changed 3** = by design: `Horizons_CIV4ArtDefines_Building.xml`, `CvRandomEventInterface.py`, `Config\init.xml`;
  - removed 0.
- Time-only (same bytes): `HzAtlas.py` and `HzTapestry.py`, as at every install.
- PrivateMaps: 0 differ.
- **VERDICT: the change equals the unit's file list and nothing else.**

ROUND 16 INSTALLED: 2026-12-08 08:34 (verified 08:45). The game holds rounds 1-16, patches 13.1 / 15.1 / 15.2, and engine
rebuilt18. The live load proof belongs to the bench (`r16-look`).
