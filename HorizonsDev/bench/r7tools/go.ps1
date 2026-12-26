# Round 7 "Tapestry", stage 1: one bench run per key (bench owner).  Start it in the background and watch it with
#   python waitrun.py <run name> --max 500
# The run names and what each run tests are listed in HorizonsDev\bench\TAPESTRY_TESTS.md.
param([Parameter(Mandatory = $true)][string]$Run)
$HZ = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
$B = "$HZ\bench"
$S = "$B\scenarios"
$sp = $PSScriptRoot
$V = "$sp\saves"
$SRC = '82A6A09CFA19C84E'       # sha256 (first 16) of round 5's copy of the player's save, turn 3309

function Fresh([string]$n) {
    # a copy of the player's save that is still byte-identical to the source copy
    $p = "$V\r7_$n.CivBeyondSwordSave"
    $h = (Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.Substring(0, 16)
    if ($h -ne $SRC) { throw "the save copy $p is not the pristine copy any more ($h)" }
    return $p
}

Set-Location $B
switch ($Run) {
    # the baseline: the save without round 7 (no test stage installed)
    'base' { python -u ab.py r7base (Fresh 'base') "ctl:scenario=$S\tapestry_save.py" "ctl:scn_pass=base" "stop=^R7S DONE" maxwait=900 *> "$sp\runs\r7base.out" }
    # A  new game, Sol Duel: T1 G0 G1 T3 REACH G3 and the screens without pictures
    'A' { python -u bench.py run r7a turns=150 timeout=1800 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\tapestry_check.py" *> "$sp\runs\r7a.out" }
    # B  new game, Continents Small, 60 turns of AI play with a growing research bonus: T5 G5, the Old Books silent, T6 save
    'B' { python -u bench.py run r7ai turns=90 timeout=3300 quickstart=1 Map=C2C_Continents WorldSize=WORLDSIZE_SMALL "ctl:scenario=$S\tapestry_ai.py" "ctl:scn_turns=60" "ctl:scn_boost=200" "ctl:scn_savefile=$V\r7ai_out.CivBeyondSwordSave" *> "$sp\runs\r7ai.out" }
    # B0 the same game as B WITHOUT the test stage (after "remove"): the baseline for the civic changes of the AI
    'B0' { python -u bench.py run r7ai0 turns=90 timeout=3300 quickstart=1 Map=C2C_Continents WorldSize=WORLDSIZE_SMALL "ctl:scenario=$S\tapestry_ai.py" "ctl:scn_turns=60" "ctl:scn_boost=200" *> "$sp\runs\r7ai0.out" }
    # C  T6: load the save of run B
    'C' { python -u ab.py r7rt "$V\r7ai_out.CivBeyondSwordSave" "ctl:scenario=$S\tapestry_roundtrip.py" "ctl:killhuman=0" "stop=^R7RT DONE" maxwait=800 *> "$sp\runs\r7rt.out" }
    # D  T7: a new game that starts in the Industrial era, three turns
    'D' { python -u bench.py run r7late turns=30 timeout=1800 quickstart=1 Map=C2C_Continents WorldSize=WORLDSIZE_SMALL Era=C2C_ERA_INDUSTRIAL "ctl:scenario=$S\tapestry_ai.py" "ctl:scn_turns=3" *> "$sp\runs\r7late.out" }
    # E  the save, AI at the controls: T2 G2, the Old Books choice 1 for every player, two more turns, T6 save of the big game
    'E' { python -u ab.py r7sa (Fresh 'a') "ctl:scenario=$S\tapestry_save.py" "ctl:scn_pass=a" "ctl:scn_names=1" "ctl:scn_more=2" "ctl:scn_savefile=$V\r7sa_out.CivBeyondSwordSave" "stop=^R7S DONE" turns=9 maxwait=2400 *> "$sp\runs\r7sa.out" }
    # F  the save, player 0 human: the human research queue (five cheap new technologies in one turn), the Old Books offered
    'F' { python -u ab.py r7sc (Fresh 'c') "ctl:scenario=$S\tapestry_save.py" "ctl:scn_pass=c" "stop=^R7S DONE" maxwait=900 *> "$sp\runs\r7sc.out" }
    # G  T6 on the big game: load the save of run E
    'G' { python -u ab.py r7srt "$V\r7sa_out.CivBeyondSwordSave" "ctl:scenario=$S\tapestry_roundtrip.py" "ctl:killhuman=0" "stop=^R7RT DONE" maxwait=900 *> "$sp\runs\r7srt.out" }
    # P  pictures of the screens (needs the unlocked session, the display awake and the game window in front)
    'P' { python -u bench.py run r7pic turns=50 timeout=700 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=$S\tapestry_check.py" "ctl:scn_tests=T4" "ctl:scn_shots=1" *> "$sp\runs\r7pic.out" }
    # Q  picture of the Old Books popup in the save (player 0 human)
    'Q' { python -u bench.py run r7picq turns=6 timeout=900 quickstart=1 WorldSize=WORLDSIZE_DUEL screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=R7 TX engine calls" "ctl:loadfile=$(Fresh 'b')" "ctl:killhuman=1" "ctl:livelog=1" "ctl:scenario=$S\tapestry_save.py" "ctl:scn_pass=c" "ctl:scn_noqueue=1" "ctl:scn_wait=20" "ctl:scn_shots=1" "ctl:scn_finish=1" *> "$sp\runs\r7picq.out" }
    default { throw "unknown run key $Run" }
}
