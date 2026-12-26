# Round 12 "Worldwright" - install plan (r12-tools, 2026-12-01)

The exact command sequence per ACT: a test stage (bench owner), its removal, the real install and the removal (install
engineer), with what each step prints when it is right. Acts install and remove one by one, in any order, on top of
the installed round 11. The tools: `tools\R12_TOOLS.md`. Proofs: `tools\r12proof\` (sandbox copies; the game was never
touched). **Nothing of this has been run on the game.** Only the coordinator's word starts a stage (bench owner) or an
install.

All commands from `HZ` (`<mod>\HorizonsDev`), Python 3.11 `python`, PowerShell, the GAME CLOSED.

| act | batches | what goes in | engine | tech unit |
|---|---|---|---|---|
| I Earthworks | KA KB KT KS KE KP KX | module XML / texts / art, HzWorldwright.py (KP), KA's schema lines (`tools\apply_core_patch_r12.py`), the Polder and Super-Greenhouse re-homes (marks in WN / PH, owner KT), `Horizons_KA_GlobalDefines.xml` | `rebuilt15-*` (switched first) | round 12's (`content\r12\weave\out`), the round-11 unit archived in `tools\tech_units\r11` |
| II Skylines | VK (VL VM later) | models under `Assets\art\Terrain\Horizons\hz_wm_*` + their entries in the shared `Horizons_CIV4ArtDefines_Building.xml` | unchanged | unchanged |
| III History | JK | `HzHistory.py`, `HzHistoryText.py`, `HzHistoryData.py` + 4 blocks in `CvMainInterface.py` + 1 line in `Config\init.xml` (`tools\apply_core_patch_jk.py`) | unchanged (`rebuilt15` only adds the optional event-turn binding) | unchanged |

## P. Preconditions (every part)

    P1  no Civ4BeyondSword.exe; no tools\test_stage_manifest.json (python tools\test_stage.py status -> "no test install in place")
    P2  python tools\integrate.py check            -> exit 0, "files: 6383 {'same': 6383}" (the round-11 install)
    P3  python tools\hz_r12.py                     -> the registry; "staged True" for the batches of the act
    P4  (Act I) python tools\archive_r11_unit_r12.py --check   -> "ok   archive ... 0 differences" (made 2026-12-01:
        518 technologies, module 92d87fb59e34, core 6c693afdeff9)
    P5  (Act I) the DLL variant exists: content\r12\engine\dll\<rebuilt15-name>\CvGameCoreDLL.dll (ENGINE_BUILD_R15.md 6)

## 1. Test stage (bench owner) - per act or several at once

    Act II   python tools\test_stage.py install VK
             right: three "skyline: BUILDING_HZ_... (VK): LSYSTEM_..." lines, "skyline: Horizons_CIV4ArtDefines_Building.xml
                    swapped for the art build's --skyline=VK bytes (sha256 3b4d6ae7892c -> e58c8167b839)", "6 art files
                    copied", exit 0
    Act III  python tools\test_stage.py install JK              (optional: --dll rebuilt15-perf for the History bindings)
             right: "Python/Contrib/HzHistory*.py copied" (3), "core patch tools\apply_core_patch_jk.py: apply",
                    "CvMainInterface.py: patched", "init.xml: patched", "2 mod files changed (copies kept)"
    Act I    python tools\test_stage.py install KA KB KT KS KE KP KX --dll <rebuilt15-name>
             right: "engine unit: rebuilt14 in use ...; the stage uses <rebuilt15-name>", "tech unit: weave output
                    ...content\r12\weave\out - SWAPPED for the installed round-11 unit", the preflight "... new technologies
                    ... every prerequisite resolves", "core patch tools\apply_core_patch_r12.py: apply" (KA's schema)
             refused (nothing changed): a build tag without KA; no --dll / not rebuilt15; the round-11 archive damaged
    status   python tools\test_stage.py status
    remove   python tools\test_stage.py remove
             right (VK): "skyline: ... VERIFIED byte-identical to before the test install (sha256 3b4d6ae7892c)",
                    "test install removed: 6 files, 3 empty art folders"
             right (JK): "JK blocks removed" (2), "byte-identical to before the test install" (2) - or, when the city
                    governor was installed / removed meanwhile, "identical to before the test install apart from the city
                    governor's blocks"; "test install removed: 5 files"
             right (Act I): the DLL back, "tech unit: the round-11 module tech file is back (VERIFIED ...)", "= the archived
                    round-11 unit in tools/tech_units/r11 ...: VERIFIED", the schema "VERIFIED"/"byte-identical"
    Interrupted at any point: `python tools\test_stage.py remove` once more.
    The whole cycle: python tools\fingerprint.py take tools\fp_before_teststage_r12.json --art before, ... _after_ after,
    fingerprint.py diff -> "added 0, removed 0, changed 0".

## 2. The real install (install engineer, on the coordinator's word)

    F1  python tools\fingerprint.py take tools\fingerprint_before_install_r12.json --art
        (ONCE, before the FIRST round-12 install: the round-11 game, the key of backups\r11_state; install refuses
        without it. Later acts reuse it.)
    K1  xcopy /E /I /Q final backups\final_r11_<hhmm>     (the installed round-11 final - assemble deletes final\)
    A1  python tools\assemble.py --no-pack-models --dll <V> --r12-acts=<the acts to install, e.g. II or II,III or I,II,III>
        right: "=== round 12: acts ... - staged and wanted: ...", gather "round 12: acts ...; gathered ...", pack art
               "SKYLINE: 3 wonder models written into the building art defines (batches VK)" (Act II), validate_r12
               "ERRORS: 0" (Acts I / II / III), for Act I also "round 12 re-homes (tools/rehome_r12.py apply)" "3 lines
               written, 0 refused" and "round 12 weave: techweave.py emit / verify"; ends without "WITH FAILURES"
        <V> = rebuilt14 for Acts II / III alone, the rebuilt15 variant with Act I
    C1  python tools\integrate.py check [--dll <V>]
        right: exit 0; Act II alone: "files: 6389 {'same': 6382, 'CHANGE': 1, 'new': 6}" - the CHANGE is
               Modules\Horizons\Horizons_CIV4ArtDefines_Building.xml; Act III adds 3 new pack files and the line
               "JK (apply_core_patch_jk.py check): ok" with its "pending" states; "round 12 Act II: final/ carries VK;
               installed -"
    I1  python tools\integrate.py install [--dll <V>]
        right (first round-12 install): "round 12: final/ carries ...", "round-11 state: N files of the round-11 game
               archived before round 12 replaces them (backups\r11_state)" (Act II: 1 - the shared art define), "installed
               N files", "core patch JK ...: patched" (Act III), "verified: all ... files of final/Assets are installed byte
               for byte"; Act I also "engine unit (round 12 Act I): ...", the DLL switch, "tech unit: core patch ...",
               "core patch KA (apply_core_patch_r12.py): ... patched"
        an interruption: the same command again
    V1  python tools\integrate.py check --deep [--dll <V>]  -> exit 0, "{'same': N}" (all), "round 12 Act II: final/ carries
                                                               VK; installed VK" (per act), no "!!! round 12" line
    I2  python tools\integrate.py install                  -> "installed 0 files" (idempotence)
    B1  python tools\build_refs_r11.py ; python tools\build_names_r9.py --out content\r11\names_existing_r11.tsv
        (the judging base of validate_r12 / names_r12 now holds the installed acts)
    S1  the player's save: Act I - on load "Should the modifiers be recalculated?" -> Yes. Acts II / III change no Type.

**Staging is never changed by A1 (since 2026-12-01 ~23:30).** assemble.py takes a snapshot of `staging\` at its start
and puts staging back byte for byte when it ends (also after a failure): the re-homes of rounds 7 / 8 / 11 / 12 and every
generated guide page exist only inside that assembly's `final\`, generated from the same state gather reads. A1 prints
"=== staging snapshot taken ..." first and "=== staging put back to the state before the assembly (end of the assembly):
N paths" last (Act III or II + III alone: 0 paths; with Act I: 5 paths - WN x2, PH, KZ text, KZ notes). Only ONE
assembly at a time: a second start while one runs is "REFUSED: another assembly is running (pid ...)"; a cut-off
assembly's snapshot is restored by the next start. Never run two assemblies (or edit staging) at the same time.

### 2a. Predicted `final\` per act combination (A1 proven 2026-12-01 23:xx, `tools\r12proof\prove_assembly_acts.py`)

Compared with the kept round-11 final (`backups\final_r11_2208`), by bytes. The full lists:
`tools\r12proof\assembly_acts\list_III.txt`, `list_IIIII.txt` (II,III), `list_IIIIII.txt` (I,II,III). Files outside
`final\Assets` (`patches\`, `strata\*.report.txt`, `weave\emit_summary.json` ...) are bookkeeping, not installed.

**`--r12-acts=III`** (`--no-pack-models --dll rebuilt14`) - C1: `files: 6388 {'same': 6382, 'new': 5, 'CHANGE': 1}`,
"will replace" exactly ONE line:
```
  will replace: XML\GameText\Modules\Horizons\Horizons_QG_CIV4GameText.xml      (round 4's guide: "Hz Automata" -> "Automata", accepted)
  new: Assets\Modules\Horizons\Horizons_JK_CIV4ArtDefines_Interface.xml
       Assets\Python\Contrib\HzHistory.py, HzHistoryData.py, HzHistoryText.py
       Assets\art\Interface\Buttons\Horizons\hz_history_button.dds
```
round 12 lines: "Act I: final/ carries -", "Act II: final/ carries -", "Act III: final/ carries JK; installed -".

**`--r12-acts=II,III`** (`--dll rebuilt14`) - C1: `files: 6424 {'same': 6381, 'CHANGE': 2, 'new': 41}`:
```
  will replace: Modules\Horizons\Horizons_CIV4ArtDefines_Building.xml           (18 wonder models swapped in: VK 10 + VL 8)
  will replace: XML\GameText\Modules\Horizons\Horizons_QG_CIV4GameText.xml
  new: the 5 History files above
       36 model files Assets\art\Terrain\Horizons\hz_wm_<name>\hz_wm_<name>.nif + .dds for catalhoyuk,
       colossus_of_djehutihotep, dolni_vestonice, garden_of_thutmose, great_ball_court, lalibela_churches, nabta_playa,
       newgrange, pantheon, pillars_of_ashoka, pyramids_of_meroe, stelae_of_aksum, step_pyramid, tower_of_hercules,
       tower_of_jericho, tower_of_london, tower_of_the_winds, valley_of_the_temples
```
"Act II: final/ carries VK VL".

**`--r12-acts=I,II,III`** (`--dll rebuilt15-rc1`) - C1: `files: 6648 {'same': 6375, 'CHANGE': 8, 'new': 265}`:
```
  will replace: Modules\Horizons\Horizons_CIV4ArtDefines_Building.xml           (models + Act I's wonder / marker art)
  will replace: Modules\Horizons\Horizons_CIV4ArtDefines_Movie.xml              (KB's wonder splashes)
  will replace: Modules\Horizons\Horizons_PH_CIV4BuildingInfos.xml              (re-home: Super-Greenhouse Works -> TECH_HZ_SUPER_GREENHOUSE_GASES)
  will replace: Modules\Horizons\Horizons_TX_CIV4TechInfos.xml                  (tech unit generation r12)
  will replace: Modules\Horizons\Horizons_WN_CIV4BuildInfos.xml                 (re-home: Polder build -> TECH_HZ_DIKES_AND_SLUICES)
  will replace: Modules\Horizons\Horizons_WN_CIV4ImprovementInfos.xml           (re-home: Polder improvement)
  will replace: XML\GameText\Modules\Horizons\Horizons_KZ_CIV4GameText.xml      (round 11's guide: Polder now "[LINK=TECH_HZ_DIKES_AND_SLUICES]Dikes and Sluices[\LINK]")
  will replace: XML\GameText\Modules\Horizons\Horizons_QG_CIV4GameText.xml
  new (265): Assets\art\Interface 97, art\Terrain 68 (the 36 model files + the canal / stage-feature models),
       art\Movies 38, art\Event_Images 30, Modules\Horizons 20, XML\GameText 7, Python\Contrib 5 (HzHistory x3,
       HzWorldwright, HzWorldwrightData)
```
"Act I: final/ carries KA KB KT KS KE KP KX". No round-12 technology key appears raw in any text of any of the three
finals (checked); without Act I, KZ is byte-identical to the installed KZ.

**Updated 2026-12-02 - Act III INSTALLED, Lalibela held** (`r12proof\prove_after_act3.py`, on a copy of the game as it
is now; the round-7 re-home step no longer trips over the installed HzHistoryData.py - R12_TOOLS.md section I):
- **`--r12-acts=II,III`** (`--no-pack-models --dll rebuilt14`) - C1 against the game with Act III:
  `files: 6422 {'same': 6387, 'CHANGE': 1, 'new': 34}`; the one "will replace" = `Modules\Horizons\Horizons_CIV4ArtDefines_Building.xml`
  (17 wonder models); new = 34 model files (the 2a list without `hz_wm_lalibela_churches\*.nif / .dds` - a model whose row
  is in `staging\<B>\_work\models_<B>_held.tsv` is neither gathered nor installed); round 12 lines "Act II: final/
  carries VK VL; installed -", "Act III: final/ carries JK; installed JK". QG is already installed (no CHANGE).
- **`--r12-acts=I,II,III`** (`--dll rebuilt15-rc2`) - C1 against the game with Act III:
  `files: 6646 {'same': 6381, 'CHANGE': 7, 'new': 258}`; "will replace" = the 2a list for I,II,III without QG.

### 2b. STAGE E - Act I onto the game as it is on 2026-12-02 (Acts II + III installed, 17 models, engine rebuilt14)

Proven on a sandbox copy of exactly that game (`tools\r12proof\prove_stage_e.py`, ALL PASS 2026-12-02 ~09:50 with KS's
pass-3 models staged; full outputs per step in `tools\r12proof\stage_e\out_*.txt`). Engine name: **`rebuilt15`** = the
rc2 files (`engine\dll\rebuilt15\`, DLL sha1 df91ef0b6f48..., README.txt there). Defines: module file only (the core
switch `content\r12\engine\DEFINES_IN_CORE` must NOT exist). F1 is NOT taken again (the round-11 fingerprint of the
first round-12 install stays the key).

    K1  xcopy /E /I /Q final backups\final_r12_IIIII_<hhmm>
    A1  python tools\assemble.py --no-pack-models --dll rebuilt15 --r12-acts=I,II,III
        right: "=== round 12: acts I,II,III - staged and wanted: KA KB KT KS KE KP KX VK VL JK", "=== staging snapshot
        taken", "=== round 12 re-homes (tools/rehome_r12.py apply)" + "apply: 3 lines written, 0 refused", "=== round 12
        weave: techweave.py emit / verify" (55 checks, 0 FAILED), "=== round 12 guide pages", validate_r12 "ERRORS: 0"
        per batch, "assembly complete", last "=== staging put back ... : 5 paths (restored KZ\notes_KZ.md, KZ\...GameText,
        PH\..., WN\... x2)" and NO "=== staging: N paths changed DURING the assembly" line (if it appears: someone wrote
        staging meanwhile - stop and look)
    C1  python tools\integrate.py check --dll rebuilt15
        right: exit 0, exactly these seven
          will replace: Modules\Horizons\Horizons_CIV4ArtDefines_Building.xml
          will replace: Modules\Horizons\Horizons_CIV4ArtDefines_Movie.xml
          will replace: Modules\Horizons\Horizons_PH_CIV4BuildingInfos.xml
          will replace: Modules\Horizons\Horizons_TX_CIV4TechInfos.xml
          will replace: Modules\Horizons\Horizons_WN_CIV4BuildInfos.xml
          will replace: Modules\Horizons\Horizons_WN_CIV4ImprovementInfos.xml
          will replace: XML\GameText\Modules\Horizons\Horizons_KZ_CIV4GameText.xml
        files: 6646  {'same': 6415, 'CHANGE': 7, 'new': 224}
        stale files install would prune ...: 0
          KA (apply_core_patch_r12.py check): ok / KA (apply_core_patch_r12defs.py check): ok / KP (apply_core_patch_kp.py
          check): ok / JK (apply_core_patch_jk.py check): ok
          engine unit: in use rebuilt14 (sha1 dcd90ab698c5) ...
        round 12 Act I: final/ carries KA KB KT KS KE KP KX; installed -
        round 12 Act II: final/ carries VK VL; installed VK VL
        round 12 Act III: final/ carries JK; installed JK
          generation installed: r11; final/ carries: r12
    I1  python tools\integrate.py install --dll rebuilt15
        right, in this order: "tech unit preflight ok ... 540 new technologies ...", "engine unit (round 12 Act I): rebuilt14
        in use now (sha1 dcd90ab698c5); Act I will use rebuilt15", "round 12: final/ carries KA KB KT KS KE KP KX VK VL JK
        (acts I,II,III); installed now: VK VL JK", "tech unit: the installed core patch is not what final/ gives - taking
        it off before the files change", "round-11 state: 5 files of the round-11 game archived ..." (Movie art define,
        PH, WN x2, KZ - the building art define and QG are archived already), "engine unit: rebuilt15 in use",
        "installed 231 files (0 mod files replaced with backup, 7 pack files refreshed)", "Assets/XML/Schema/
        C2C_CIV4UnitSchema.xml: patched (backup ... created)" (the schema lines), core patch KA r12defs with NO
        GlobalDefinesAlt line (switch off: the defines are read from Modules\Horizons\Horizons_KA_GlobalDefines.xml),
        "Assets/Python/EntryPoints/CvRandomEventInterface.py: patched (existing backup kept)" and "Assets/Config/init.xml:
        patched (existing backup kept)" (KP's wrapper - KE's stories call it - and KP's line after JK's), core patch JK
        "already applied" states, "tech unit: core patch (apply_core_patch_techs.py apply): core tech file patched (1135657
        bytes, sha256 6cd224c18e51 ...)" (tech unit r11 -> r12), "verified: all 6646 files of final/Assets are installed
        byte for byte ...", "verified: tech unit whole - installed: 944 core technologies + 540 in Horizons_TX_..."
        (Round 10's engine record follows: "round 10 uses rebuilt15" while Act I is in.)
    V1  python tools\integrate.py check --deep --dll rebuilt15
        -> exit 0, "files: 6646 {'same': 6646} (every file compared byte for byte)", "round 12 Act I: final/ carries KA KB
           KT KS KE KP KX; installed KA KB KT KS KE KP KX" (II: VK VL / VK VL, III: JK / JK), "generation installed: r12",
           no "!!!"
    I2  python tools\integrate.py install --dll rebuilt15   -> "installed 0 files"
    S1  the player's save: on load "Should the modifiers be recalculated?" -> Yes.

**Removing Act I alone** (proven in the same run): `python tools\integrate.py remove KA KB KT KS KE KP KX` -> exit 0:
"tech unit: taking the core patch off ...", "core tech file reverted ... 1106602 bytes", KA's schema "revert" (backup
removed), KA r12defs "nothing to revert", KP "revert" (two backups kept - other patches of the pack), "engine unit:
rebuilt14 in use again (as before round 12 Act I)" (round 10's record back to rebuilt14), "round-11 state: round-11
batch files that Act I had replaced put back ... Horizons_KZ_CIV4GameText.xml: back as round 11 had it" (new
2026-12-02: Act I's own share of the round-11 archive comes back while Acts II / III stay), "tech unit swapped: r11 (518
technologies) ...", "removed 26 files of batches KA KB KT KS KE KP KX, 85 art-define entries, 196 pictures" and the NOTE
that saves made with Act I do not load afterwards. Acts II and III untouched; fingerprint against the game before I1:
0 / 0 / 0; `check` with the Acts II + III final: exit 0. A second install afterwards: exit 0, generation r12, rebuilt15.

**Act III and its book icon (the History button).** Two files carry it, both brought into `final\` by A1:
- the interface art define `staging\JK\Modules\Horizons\Horizons_JK_CIV4ArtDefines_Interface.xml`
  (`INTERFACE_HZ_HISTORY_BUTTON`) - copied to `final\Assets\Modules\Horizons\` by A1's **gather** step;
- the picture `final\Assets\art\Interface\Buttons\Horizons\hz_history_button.dds` (64 x 64, A8R8G8B8 with alpha) - written by
  A1's **pack art** step (`art\build_art.py pack`) from the master `art\prod\icon\hz_history_button.png`. That master is in
  `art\prod` since 2026-12-01 20:5x (`python art\build_art.py promote --r12 --batch=JK`, copied from
  `art\out\r12_jk\icon\`); pack takes JK's pictures because final\ carries JK's pack files. Proven: a pack of a folder with
  JK's files writes the .dds (16,512 bytes). Without the master, `--standins` would write a neutral stand-in at the same path.
C1 for a first Act III install lists both as new (with the three `HzHistory*.py`). Without the define the game shows the
borrowed Writing icon (`HzHistory._buttonArt` falls back); without the .dds the button is blank.
**Updating an Act III that is already installed** (e.g. installed with a stand-in, or before the define existed): no removal
is needed - promote the new master if there is one (`promote --r12 --batch=JK`), K1, A1 with the SAME acts as installed
(install refuses an installed round-12 batch that final\ does not carry), C1 (right: "will replace: art\Interface\Buttons\
Horizons\hz_history_button.dds" when a stand-in is installed, and the define counted under 'new' when it was not there -
the pack's own folders, no backup), I1 (copies them; the JK blocks show "already applied"), V1. A picture change needs a game restart, no
save change.

A later act: K1, A1 with all the acts that are to be in the game (an installed act MUST be in final/ - install refuses
otherwise), C1, I1 (archives only what the new act replaces that is not archived yet), V1, I2. F1 is NOT taken again.

## 3. Removal (install engineer) - per act

    Act III  python tools\integrate.py remove JK
             right: "core patch JK (apply_core_patch_jk.py): revert" with "JK blocks removed" (2) and "backup identical to
                    the reverted file: removed" (2), "removed Assets\Python\Contrib\HzHistory*.py" (3); exit 0
    Act II   python tools\integrate.py remove VK
             right: "skyline: Horizons_CIV4ArtDefines_Building.xml: 3 wonder models taken out of their art defines (VK)"
                    (BEFORE the models go), "removed 6 art files shipped by the batches", and when it was the last
                    round-12 batch: "round-11 state: files of the round-11 game put back"; exit 0
    Act I    python tools\integrate.py remove KA KB KT KS KE KP KX
             right: "tech unit: taking the core patch off (before the round-12 Act I files go and round 11's unit comes
                    back)", "...: N re-homed lines put back to their old technology" (WN, PH), "core patch KA ...: revert",
                    the DLL "in use again (as before round 12 Act I)", "tech unit: the archived round-11 unit comes back",
                    "tech unit swapped: r11 (518 technologies), core tech file sha 6c693afdeff9", the save NOTE; exit 0
             refused (nothing changed): a round-11 or earlier batch named too; a staying batch names a removed Type
    All      python tools\integrate.py remove <every installed round-12 batch>    (same lines, one command)
    D1  python tools\integrate.py check --deep (with HZ_FINAL_ROOT=backups\final_r11_<hhmm>) -> exit 0, every file same
    D2  python tools\fingerprint.py take tools\fp_after_remove_r12.json --art ; fingerprint.py diff
        tools\fingerprint_before_install_r12.json tools\fp_after_remove_r12.json -> "added 0, removed 0, changed 0"
        (when every round-12 batch is out)
    uninstall (the whole pack): the round-12 core patches are reverted by their scripts FIRST (JK's blocks share
        CvMainInterface.py with the city governor's; its backup is deleted by the revert), then every
        *.pre-horizons.bak comes back.

## 4. What the proofs cover and what not

* Proven on sandboxes (tools\R12_TOOLS.md, logs in tools\r12proof): the stage of VK and JK (kills, refusals, the
  governor in both orders); the real path of Acts II and III (gather, pack --skyline, install, check --deep, a second
  install, remove by act, both acts at once, the order refusals, uninstall with JK and the governor) - fingerprint
  0 / 0 / 0 after every removal; KA's schema script (apply / check / revert byte-identical); the re-homes (apply /
  un-mark / revert byte-identical on a copy of WN and PH).
* Act I and the whole round proven on a sandbox with KA KB KT KS KE KP and a STAND-IN DLL (`r12proof\prove_act1.py`):
  C1 for Act I alone gave "files: 6560 {'same': 6380, 'CHANGE': 3, 'new': 177}" (CHANGE = the building and movie art
  defines and the module tech file); install, check --deep, second install 0 files, remove -> 0 / 0 / 0; all three acts
  in and out -> 0 / 0 / 0.
* NOT proven: KX (not staged when proven; KU does not exist - the two units are in KA), the real rebuilt15 (not built), the re-homes inside an assembly (proven on a copy).
  Run `python tools\r12proof\prove_act1.py <a new folder>` again when they exist (about 15 minutes, ~3 GB).
