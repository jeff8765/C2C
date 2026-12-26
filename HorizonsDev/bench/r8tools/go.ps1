# Round 8 "Crescendo": one bench run per key (bench owner).  Start it in the background and watch it with
#   python waitrun.py <run name> --max 500
# The run names and what each run tests are listed in HorizonsDev\bench\CRESCENDO_TESTS.md.
# Saves are written ONLY by runs that stop at the save ("stop=^SAVETEST 2", as verify_dll.py does): run r8s0_r0 wrote a
# save at load and went on, and the game vanished seconds later (2026-11-15 09:17).
param([Parameter(Mandatory = $true)][string]$Run)
$HZ = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
$B = "$HZ\bench"
$S = "$B\scenarios"
$R = $PSScriptRoot
# copies of the player's save live in bench\r8saves (coordinator, 2026-11-15; the scratch folder was wiped once); the
# game is handed the folder's 8.3 short path (no spaces, no apostrophe)
$V = (New-Object -ComObject Scripting.FileSystemObject).GetFolder("$PSScriptRoot\..\r8saves").ShortPath
# STAGE 0 keys below (R0 ... L1, U4A ... C4AI2, T..., PROF..., F0P...) name rebuilt6 / rebuilt7 explicitly: they belong to
# the state before round 8 was installed and must not be run again as they are.
$SRC = '82A6A09CFA19C84E'       # sha256 (first 16) of the player's save "jeffr March 21, AD-0895" (turn 3310)
$ORIG = "$env:USERPROFILE\OneDrive\Documents\My Games\Beyond the Sword\Saves\single\jeffr March 21, AD-0895.CivBeyondSwordSave"

if (-not (Test-Path -LiteralPath $V)) { New-Item -ItemType Directory -Force -Path $V | Out-Null }   # the scratch folder was wiped once (2026-11-15 11:45, disk full)

function Fresh([string]$n) {
    # a NEW copy of the player's save for one run, checked byte-identical to the original first
    $p = "$V\p_$n.CivBeyondSwordSave"
    Copy-Item -LiteralPath $ORIG -Destination $p -Force
    $h = (Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.Substring(0, 16)
    if ($h -ne $SRC) { throw "the copy $p is not the player's save ($h)" }
    return $p
}

function Copy1([string]$src, [string]$n) {
    # a copy of a save written by an earlier run (the written file itself is never loaded)
    $p = "$V\$n.CivBeyondSwordSave"
    Copy-Item -LiteralPath "$V\$src.CivBeyondSwordSave" -Destination $p -Force
    return $p
}

$SC = "ctl:scenario=$S\crescendo_s0.py"
$FPSTOP = 'stop=^FP t\d+ player=0 '
$SAVESTOP = 'stop=^SAVETEST 2'
Set-Location $B
switch ($Run) {
    # E1-1 / F0 / F1 with rebuilt6 on a copy of the player's save (R0 = the first attempt with a save at load: vanished)
    'R0' { python -u ab.py r8s0_r0b (Fresh 'r0b') dll=rebuilt6 ctl:fingerprint=2 $SC ctl:scn_mode=e1 ctl:scn_after=1 ctl:scn_sweep=1 ctl:scn_dll=rebuilt6 ctl:scn_savevic=10 "stop=^R8 S0 DONE" maxwait=1800 *> "$R\runs\r8s0_r0b.out" }
    # saves written at load (the game state of the source save, written today): S10 by rebuilt6 from the player's save,
    # S11 by rebuilt7 from S10 (E1-3), S11b / S11c by rebuilt7 / rebuilt7g from S11 (round trip)
    'MK10' { python -u ab.py r8s0_mk10 (Fresh 'mk10') dll=rebuilt6 "ctl:savetest=$V\s10.CivBeyondSwordSave" $SAVESTOP maxwait=900 *> "$R\runs\r8s0_mk10.out" }
    'MK11' { python -u ab.py r8s0_mk11 (Copy1 's10' 'in_mk11') dll=rebuilt7 "ctl:savetest=$V\s11.CivBeyondSwordSave" $SAVESTOP maxwait=900 *> "$R\runs\r8s0_mk11.out" }
    'MK11B' { python -u ab.py r8s0_mk11b (Copy1 's11' 'in_mk11b') dll=rebuilt7 "ctl:savetest=$V\s11b.CivBeyondSwordSave" $SAVESTOP maxwait=900 *> "$R\runs\r8s0_mk11b.out" }
    'MK11C' { python -u ab.py r8s0_mk11c (Copy1 's11' 'in_mk11c') dll=rebuilt7g "ctl:savetest=$V\s11c.CivBeyondSwordSave" $SAVESTOP maxwait=900 *> "$R\runs\r8s0_mk11c.out" }
    # the save step of verify_dll, reference rebuilt6: on S10 (10 victories) and on S11 (11 victories)
    'V1' { python -u ab.py r8s0_v1 (Copy1 's10' 'in_v1') dll=rebuilt6 ctl:fingerprint=2 $SC ctl:scn_mode=e1 ctl:scn_after=1 ctl:scn_dll=rebuilt6 ctl:scn_savevic=10 "stop=^R8 S0 DONE" maxwait=1800 *> "$R\runs\r8s0_v1.out" }
    'V2' { python -u ab.py r8s0_v2 (Copy1 's10' 'in_v2') dll=rebuilt7 ctl:fingerprint=2 $SC ctl:scn_mode=e1 ctl:scn_after=1 ctl:scn_dll=rebuilt7 ctl:scn_savevic=10 "stop=^R8 S0 DONE" maxwait=1800 *> "$R\runs\r8s0_v2.out" }
    'V3' { python -u ab.py r8s0_v3 (Copy1 's10' 'in_v3') dll=rebuilt7g ctl:fingerprint=2 $SC ctl:scn_mode=e1 ctl:scn_after=1 ctl:scn_dll=rebuilt7g ctl:scn_savevic=10 "stop=^R8 S0 DONE" maxwait=1800 *> "$R\runs\r8s0_v3.out" }
    'V4' { python -u ab.py r8s0_v4 (Copy1 's11' 'in_v4') dll=rebuilt6 ctl:fingerprint=2 $SC ctl:scn_mode=e1 ctl:scn_dll=rebuilt6 ctl:scn_savevic=11 $FPSTOP maxwait=1500 *> "$R\runs\r8s0_v4.out" }
    'V5' { python -u ab.py r8s0_v5 (Copy1 's11' 'in_v5') dll=rebuilt7 ctl:fingerprint=2 $SC ctl:scn_mode=e1 ctl:scn_dll=rebuilt7 ctl:scn_savevic=11 $FPSTOP maxwait=1500 *> "$R\runs\r8s0_v5.out" }
    'V6' { python -u ab.py r8s0_v6 (Copy1 's11' 'in_v6') dll=rebuilt7g ctl:fingerprint=2 $SC ctl:scn_mode=e1 ctl:scn_dll=rebuilt7g ctl:scn_savevic=11 $FPSTOP maxwait=1500 *> "$R\runs\r8s0_v6.out" }
    # round trip: S11b / S11c (written by rebuilt7 / rebuilt7g) loaded by rebuilt6 - must equal V4
    'V7' { python -u ab.py r8s0_v7 (Copy1 's11b' 'in_v7') dll=rebuilt6 ctl:fingerprint=2 $SC ctl:scn_mode=e1 ctl:scn_dll=rebuilt6 ctl:scn_savevic=11 $FPSTOP maxwait=1500 *> "$R\runs\r8s0_v7.out" }
    'V8' { python -u ab.py r8s0_v8 (Copy1 's11c' 'in_v8') dll=rebuilt6 ctl:fingerprint=2 $SC ctl:scn_mode=e1 ctl:scn_dll=rebuilt6 ctl:scn_savevic=11 $FPSTOP maxwait=1500 *> "$R\runs\r8s0_v8.out" }
    # det1 / det2 of verify_dll (new games with fixed seeds, per-turn digests) for each DLL; E1-5 (all victories ON)
    { $_ -match '^D[12](r6|r7|r7g)$' } {
        $dll = @{ 'r6' = 'rebuilt6'; 'r7' = 'rebuilt7'; 'r7g' = 'rebuilt7g' }[$Run.Substring(2)]
        python "$HZ\engine\dllswap.py" use $dll
        $name = "r8s0_" + $Run.ToLower()
        if ($Run.StartsWith('D1')) {
            python -u bench.py run $name timeout=1800 autorun=1 quickstart=1 WorldSize=WORLDSIZE_STANDARD ctl:fingerprint=1 turns=60 Era=C2C_ERA_CLASSICAL $SC ctl:scn_mode=e1 "ctl:scn_dll=$dll" ctl:scn_savevic=11 *> "$R\runs\$name.out"
        } else {
            python -u bench.py run $name timeout=1800 autorun=1 quickstart=1 WorldSize=WORLDSIZE_STANDARD ctl:fingerprint=1 turns=50 Era=C2C_ERA_INDUSTRIAL maprandseed=777 syncrandseed=31337 $SC ctl:scn_mode=e1 "ctl:scn_dll=$dll" ctl:scn_savevic=11 *> "$R\runs\$name.out"
        }
    }
    # the Coordinator test (with a test city on solar-system terrain) under rebuilt6 on S10: victory invalid -> nowhere
    'E1R6' { python -u ab.py r8s0_e1r6 (Copy1 's10' 'in_e1r6') dll=rebuilt6 $SC ctl:scn_mode=e1 ctl:scn_after=1 ctl:scn_dll=rebuilt6 ctl:scn_savevic=10 "stop=^R8 S0 DONE" maxwait=1800 *> "$R\runs\r8s0_e1r6.out" }
    # the same under rebuilt7 / rebuilt6 with the test city given culture (r8s0_l1: visible but not buildable without it)
    'E1R7' { python -u ab.py r8s0_e1r7 (Fresh 'e1r7') dll=rebuilt7 $SC ctl:scn_mode=e1 ctl:scn_after=1 ctl:scn_dll=rebuilt7 ctl:scn_savevic=10 "stop=^R8 S0 DONE" maxwait=1800 *> "$R\runs\r8s0_e1r7.out" }
    'E1R6B' { python -u ab.py r8s0_e1r6b (Fresh 'e1r6b') dll=rebuilt6 $SC ctl:scn_mode=e1 ctl:scn_after=1 ctl:scn_dll=rebuilt6 ctl:scn_savevic=10 "stop=^R8 S0 DONE" maxwait=1800 *> "$R\runs\r8s0_e1r6b.out" }
    # E1 on a copy of the player's save with rebuilt7: 10 game turns of autoplay, nobody wins; then the Coordinator and F1
    'L1' { python -u ab.py r8s0_l1 (Fresh 'l1') dll=rebuilt7 turns=12 $SC ctl:scn_mode=long ctl:scn_turns=10 ctl:scn_dll=rebuilt7 ctl:scn_savevic=10 "stop=^R8 S0 DONE" maxwait=9000 *> "$R\runs\r8s0_l1.out" }
    # ---- baselines for round 8 (rebuilt6, today's XML); dump files in bench\out\r8base
    # 4a trainable units per tech column (new game, one American coastal city that owns everything)
    'U4A' { python "$HZ\engine\dllswap.py" use rebuilt6; python -u bench.py run r8b_units turns=3 timeout=2400 quickstart=1 Map=C2C_Continents WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\crescendo_units.py" "ctl:scn_out=$B\out\r8base" *> "$R\runs\r8b_units.out" }
    # 4b improvements on player 0's plots: at load and after 20 turns, the automated units kept (killhuman=auto)
    'I4B' { python -u ab.py r8b_impr (Fresh 'i4b') dll=rebuilt6 turns=22 ctl:killhuman=auto ctl:census=1 "ctl:scenario=$S\crescendo_save.py" ctl:scn_mode=impr ctl:scn_turns=20 "ctl:scn_out=$B\out\r8base" "stop=^R8 SAVE DONE" maxwait=14400 *> "$R\runs\r8b_impr.out" }
    # 4d first-turn popups: player 0 human from the AI turns of the loaded turn on; saved after its next turn processing
    'P4D' { python -u ab.py r8b_pop (Fresh 'p4d') dll=rebuilt6 ctl:killhuman=0 "ctl:scenario=$S\crescendo_save.py" ctl:scn_mode=popups ctl:scn_wait=15 "ctl:scn_savefile=$V\pop_r6.CivBeyondSwordSave" "stop=^R8 SAVE DONE" maxwait=3600 *> "$R\runs\r8b_pop.out" }
    # 4c turn time of the save: three game turns, player 0 on autoplay without its units (killhuman=1, as every ab.py timing)
    #     (the hook delivers a BeginGameTurn for the loaded turn too: 4 events = T lines of the loaded turn 3310 and of 3311, 3312)
    'C4S' { python -u ab.py r8b_time (Fresh 'c4s') dll=rebuilt6 turns=6 "ctl:scenario=$S\crescendo_save.py" ctl:scn_mode=time ctl:scn_turns=4 "stop=^R8 SAVE DONE" maxwait=5400 *> "$R\runs\r8b_time.out" }
    # 4c AI game: Sol Standard, Industrial start, 60 turns, civics at 20 / 40 / 60
    'C4AI' { python "$HZ\engine\dllswap.py" use rebuilt6; python -u bench.py run r8b_ai turns=62 timeout=7200 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD Era=C2C_ERA_INDUSTRIAL "ctl:scenario=$S\crescendo_ai.py" ctl:scn_turns=60 "ctl:scn_out=$B\out\r8base" *> "$R\runs\r8b_ai.out" }
    # the same game again (r8b_ai vanished at game turn 791 = +51 without a log line); game memory in runs\load.log
    'C4AI2' { python "$HZ\engine\dllswap.py" use rebuilt6; python -u bench.py run r8b_ai2 turns=62 timeout=7200 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD Era=C2C_ERA_INDUSTRIAL "ctl:scenario=$S\crescendo_ai.py" ctl:scn_turns=60 "ctl:scn_out=$B\out\r8base" *> "$R\runs\r8b_ai2.out" }
    # item 1 F0 with pictures (unlocked session; the player allows wake + front for the bench's own window)
    { $_ -match '^F0P(6|7G)$' } {
        $dll = @{ '6' = 'rebuilt6'; '7G' = 'rebuilt7g' }[$Run.Substring(3)]
        $tag = @{ '6' = 'r6'; '7G' = 'r7g' }[$Run.Substring(3)]
        python "$HZ\engine\dllswap.py" use $dll
        python -u bench.py run "r8s0_f0p_$tag" turns=50 timeout=900 quickstart=1 Map=C2C_Continents WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=$S\crescendo_f0pic.py" "ctl:scn_tag=$tag" *> "$R\runs\r8s0_f0p_$tag.out"
    }
    # item 3: where does player 0's turn processing spend its time - the sampling profiler during "P 0" of turn 3311
    'PROF6' { python -u ab.py r8t_prof6 (Fresh 'prof6') dll=rebuilt6 sample=12 "sampleat=^P 0 begin" maxwait=1800 *> "$R\runs\r8t_prof6.out" }
    'PROF7G' { python -u ab.py r8t_prof7g (Fresh 'prof7g') dll=rebuilt7g sample=12 "sampleat=^P 0 begin" maxwait=1800 *> "$R\runs\r8t_prof7g.out" }
    # item 3 timing, A / B / A / B: the player's turn ("P 0 end", ab.py's standard timing with killhuman=1)
    { $_ -match '^T(6|7g|7)[a-h]$' } {
        $dll = @{ '6' = 'rebuilt6'; '7' = 'rebuilt7'; '7g' = 'rebuilt7g' }[$Run.Substring(1, $Run.Length - 2)]
        $name = "r8t_" + $Run.ToLower()
        python -u ab.py $name (Fresh $name) "dll=$dll" maxwait=1800 *> "$R\runs\$name.out"
    }
    # ==== ROUND 8 INSTALLED (engine rebuilt7g) - Part 1: load proof, Stage 1.1, 1.2, 1.7
    'P1A' { python -u bench.py run r8p1_a turns=5 timeout=2400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\crescendo_p1.py" ctl:scn_mode=check "ctl:scn_ref=$B\out\r8p1_ref" *> "$R\runs\r8p1_a.out" }
    'P1V' { python -u bench.py run r8p1_v60 turns=62 timeout=3600 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\crescendo_p1.py" ctl:scn_mode=v60 ctl:scn_turns=60 "ctl:scn_ref=$B\out\r8p1_ref" *> "$R\runs\r8p1_v60.out" }
    'P1PIC' { python -u bench.py run r8p1_vpic turns=50 timeout=900 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=$S\crescendo_p1.py" ctl:scn_mode=vpic "ctl:scn_ref=$B\out\r8p1_ref" *> "$R\runs\r8p1_vpic.out" }
    # the player's save: AI at player 0's controls, 10 game turns (killhuman=1 as baseline c), the books / filters answered by the AI
    'P1SA' { python -u ab.py r8p1_sa (Fresh 'p1sa') turns=13 "ctl:scenario=$S\crescendo_r8save.py" ctl:scn_mode=ai ctl:scn_turns=10 "ctl:scn_ref=$B\out\r8p1_ref" "stop=^R8 SAVE DONE" maxwait=10800 *> "$R\runs\r8p1_sa.out" }
    # the player's save: player 0 human (units kept, as baseline d): first-turn popups, then the human's accept emulated
    'P1SH' { python -u ab.py r8p1_sh (Fresh 'p1sh') turns=4 ctl:killhuman=0 "ctl:scenario=$S\crescendo_r8save.py" ctl:scn_mode=human ctl:scn_wait=15 "ctl:scn_savefile=$V\pop_r8.CivBeyondSwordSave" "ctl:scn_ref=$B\out\r8p1_ref" "stop=^R8 SAVE DONE" maxwait=5400 *> "$R\runs\r8p1_sh.out" }
    # ==== Part 2: Stage 1.3 - 1.6
    'P2D' { python -u bench.py run r8p2_dest turns=60 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\crescendo_p2.py" ctl:scn_mode=destiny ctl:scn_turns=55 *> "$R\runs\r8p2_dest.out" }
    'P2D2' { python -u bench.py run r8p2_dest2 turns=62 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\crescendo_p2.py" ctl:scn_mode=destiny ctl:scn_turns=57 ctl:scn_capture=47 ctl:scn_savek=30 "ctl:scn_savefile=$V\p2_dest.CivBeyondSwordSave" "ctl:scn_record=$V\p2_record.txt" *> "$R\runs\r8p2_dest2.out" }
    'P2K2' { python -u bench.py run r8p2_kinds2 turns=16 timeout=3600 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\crescendo_p2k.py" ctl:scn_turns=13 *> "$R\runs\r8p2_kinds2.out" }
    'P2K3' { python -u bench.py run r8p2_kinds3 turns=16 timeout=3600 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\crescendo_p2k.py" ctl:scn_turns=13 *> "$R\runs\r8p2_kinds3.out" }
    # ==== Part 3a: the harness fault of 19:24-19:50 (games ended by the driver after 300 s)
    'P2K4' { python -u bench.py run r8p2_kinds4 turns=16 timeout=3600 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\crescendo_p2k.py" ctl:scn_turns=13 *> "$R\runs\r8p2_kinds4.out" }
    'P2K5' { python -u bench.py run r8p2_kinds5 turns=16 timeout=3600 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\crescendo_p2k.py" ctl:scn_turns=13 *> "$R\runs\r8p2_kinds5.out" }
    # ==== Part 3b (follow-up update installed 21:09)
    # ==== Part 3 block D: Stage 2 items 2-9 on the real install (rebuilt7g)
    'S2B' { python -u bench.py run r8s2_bld turns=8 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\tapestry_buildings.py" "ctl:scn_lists=$S\r8_lists.tsv" "ctl:scn_rehome=$R\rehome_accepted_r8.tsv" ctl:scn_tests=C1,B1,B2,B3,B4,B5,B6,B7,RH1,RH2 *> "$R\runs\r8s2_bld.out" }
    'S2ST' { python -u bench.py run r8s2_sto turns=8 timeout=3600 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\crescendo_stories.py" "ctl:scn_lists=$S\r8_lists.tsv" *> "$R\runs\r8s2_sto.out" }
    'S2U' { python -u bench.py run r8s2_units turns=3 timeout=2400 quickstart=1 Map=C2C_Continents WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\crescendo_units.py" "ctl:scn_out=$B\out\r8s2" *> "$R\runs\r8s2_units.out" }
    'S2AI' { python -u bench.py run r8s2_ai turns=62 timeout=7200 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD Era=C2C_ERA_INDUSTRIAL "ctl:scenario=$S\crescendo_ai.py" ctl:scn_turns=60 "ctl:scn_out=$B\out\r8s2" *> "$R\runs\r8s2_ai.out" }
    'S2I' { python -u ab.py r8s2_impr (Fresh 's2i') turns=22 ctl:killhuman=auto ctl:census=1 "ctl:scenario=$S\crescendo_save.py" ctl:scn_mode=impr ctl:scn_turns=20 "ctl:scn_out=$B\out\r8s2" "stop=^R8 SAVE DONE" maxwait=14400 *> "$R\runs\r8s2_impr.out" }
    'S2CV' { python -u bench.py run r8s2_civ turns=14 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD "ctl:scenario=$S\tapestry_civics.py" *> "$R\runs\r8s2_civ.out" }
    'S2AI200' { python -u bench.py run r8s2_ai200 turns=205 timeout=36000 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD Era=C2C_ERA_CLASSICAL "ctl:scenario=$S\crescendo_ai.py" ctl:scn_turns=200 ctl:scn_marks=50,100,150,200 ctl:scn_inventory=1 "ctl:scn_out=$B\out\r8s2_200" *> "$R\runs\r8s2_ai200.out" }
    'S2CV2' { python -u bench.py run r8s2_civ2 turns=14 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD "ctl:scenario=$S\tapestry_civics.py" ctl:scn_eras=C2C_ERA_NANOTECH,C2C_ERA_TRANSHUMAN,C2C_ERA_GALACTIC *> "$R\runs\r8s2_civ2.out" }
    'S2OPT' { python -u ab.py r8s2_opt (Fresh 's2opt') turns=2 "ctl:scenario=$S\crescendo_r8save.py" ctl:scn_mode=ai ctl:scn_turns=1 "ctl:scn_ref=$B\out\r8p1_ref" "stop=^R8 SAVE DONE" maxwait=3600 *> "$R\runs\r8s2_opt.out" }
    'P3K2' { python -u bench.py run r8p3_kinds2 turns=16 timeout=3600 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\crescendo_p2k.py" ctl:scn_turns=13 ctl:scn_advesp=1 *> "$R\runs\r8p3_kinds2.out" }
    'S2T' { python -u ab.py r8s2_time (Fresh 's2t') turns=6 "ctl:scenario=$S\crescendo_save.py" ctl:scn_mode=time ctl:scn_turns=4 "stop=^R8 SAVE DONE" maxwait=5400 *> "$R\runs\r8s2_time.out" }
    'P3A' { python -u bench.py run r8p3_load turns=3 timeout=1200 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\crescendo_p3pic.py" ctl:scn_mode=check *> "$R\runs\r8p3_load.out" }
    'P3AN' { python -u bench.py run r8p3_animals turns=50 timeout=1500 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=$S\crescendo_p3pic.py" ctl:scn_mode=animals *> "$R\runs\r8p3_animals.out" }
    'P3PG' { python -u bench.py run r8p3_pangolin turns=50 timeout=1200 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=$S\crescendo_p3pic.py" ctl:scn_mode=animals ctl:scn_only=PANGOLIN *> "$R\runs\r8p3_pangolin.out" }
    'P3LP' { python -u bench.py run r8p3_leopard turns=50 timeout=1200 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=$S\crescendo_p3pic.py" ctl:scn_mode=animals ctl:scn_only=PANGOLIN,DODO,LEOPARD ctl:scn_reverse=1 *> "$R\runs\r8p3_leopard.out" }
    'P3IM' { python -u bench.py run r8p3_impr turns=50 timeout=1500 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=$S\crescendo_p3pic.py" ctl:scn_mode=impr *> "$R\runs\r8p3_impr.out" }
    'P3CC' { python -u bench.py run r8p3_commons turns=172 timeout=7200 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\crescendo_p2.py" ctl:scn_mode=concord ctl:scn_commons=1 ctl:scn_turns=160 ctl:scn_asmend=15 *> "$R\runs\r8p3_commons.out" }
    'P3SA' { python -u ab.py r8p3_sa (Fresh 'p3sa') turns=23 "ctl:scenario=$S\crescendo_r8save.py" ctl:scn_mode=ai ctl:scn_turns=20 "ctl:scn_ref=$B\out\r8p1_ref" "stop=^R8 SAVE DONE" maxwait=10800 *> "$R\runs\r8p3_sa.out" }
    'P3K' { python -u bench.py run r8p3_kinds turns=16 timeout=3600 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\crescendo_p2k.py" ctl:scn_turns=13 ctl:scn_corptgt=mars *> "$R\runs\r8p3_kinds.out" }
    'P2C' { python -u bench.py run r8p2_concord turns=262 timeout=9000 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\crescendo_p2.py" ctl:scn_mode=concord ctl:scn_turns=250 *> "$R\runs\r8p2_concord.out" }
    'DIAG1' { python -u bench.py run r8diag1 turns=3 timeout=900 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL *> "$R\runs\r8diag1.out" }
    'P2D3' { python -u bench.py run r8p2_dest3 turns=62 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\crescendo_p2.py" ctl:scn_mode=destiny ctl:scn_turns=57 ctl:scn_capture=47 *> "$R\runs\r8p2_dest3.out" }
    'P2LD2' { python -u ab.py r8p2_reload2 "$V\p2_dest.CivBeyondSwordSave" turns=2 "ctl:scenario=$S\crescendo_p2.py" ctl:scn_mode=reload "ctl:scn_record=$V\p2_record.txt" "stop=^R8 P2 DONE" maxwait=1800 *> "$R\runs\r8p2_reload2.out" }
    'P2LD' { python -u ab.py r8p2_reload "$V\p2_dest.CivBeyondSwordSave" turns=2 "ctl:scenario=$S\crescendo_p2.py" ctl:scn_mode=reload "ctl:scn_record=$V\p2_record.txt" "stop=^R8 P2 DONE" maxwait=1800 *> "$R\runs\r8p2_reload.out" }
    'P2G' { python -u bench.py run r8p2_garden turns=25 timeout=3600 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL VictoryConditions=111111111011111 "ctl:scenario=$S\crescendo_p2.py" ctl:scn_mode=garden ctl:scn_turns=20 *> "$R\runs\r8p2_garden.out" }
    'P2R8' { python -u ab.py r8p2_rule8 (Fresh 'p2r8') turns=10 "ctl:scenario=$S\crescendo_r8save.py" ctl:scn_mode=rule8 ctl:scn_turns=8 "ctl:scn_ref=$B\out\r8p1_ref" "stop=^R8 SAVE DONE" maxwait=7200 *> "$R\runs\r8p2_rule8.out" }
    'P2R8B' { python -u ab.py r8p2_rule8b (Fresh 'p2r8b') turns=10 "ctl:scenario=$S\crescendo_r8save.py" ctl:scn_mode=rule8 ctl:scn_capstones=1 ctl:scn_turns=8 "ctl:scn_ref=$B\out\r8p1_ref" "stop=^R8 SAVE DONE" maxwait=7200 *> "$R\runs\r8p2_rule8b.out" }
    'P2F' { python -u bench.py run r8p2_filters turns=40 timeout=3600 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\crescendo_p2f.py" ctl:scn_turns=35 *> "$R\runs\r8p2_filters.out" }
    'P2K' { python -u bench.py run r8p2_kinds turns=30 timeout=3600 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\crescendo_p2k.py" ctl:scn_turns=25 *> "$R\runs\r8p2_kinds.out" }
    # the catalogue's help dump (r8-catalog's request, 2026-11-15; Stage 2.1 "the catalogue's help dump"): the hook's dump +
    # r8-catalog's scenario catalog\dump_r8.py (reads infos and help texts only; writes catalog\help_dump_more.tsv)
    'DUMP8' { python -u bench.py run dump8 turns=2 timeout=900 autorun=1 quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:dump=$HZ\catalog\help_dump.tsv" "ctl:scenario=$HZ\catalog\dump_r8.py" *> "$R\runs\dump8.out" }
    default { throw "unknown run key $Run" }
}






