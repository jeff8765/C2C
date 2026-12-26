# Pictures from the game (`shot()`) - bench harness

Added 2026-11-13 (Horizons round 6). A scenario script can ask for pictures of what the game draws (the 3D map at a
chosen plot and zoom, Civilopedia pages, a wonder splash, the city screen, an event popup); they end up as
`bench\out\<run>\shots\<name>.png`, and every picture is checked before it is accepted.

## Status - read this first

**Update 2026-11-13 evening: REAL PICTURES WORK in an unlocked session.** `bench\out\r6pic_nw4` has 92 real
1600x900 frames of the 46 round-6 wonders (scenario `scenarios\atlas_pictures.py`, see "Picture runs that work"
below). Correction: `deskstate.py` read the wrong field until 2026-11-13 18:50 (offset 12 = SessionState, which is 0
= WTSActive for ANY active session, printed as "locked"); every "lock locked" line printed before then is meaningless,
including the bench's "the Windows session is locked" note. Fixed: SessionFlags at offset 16, and "unlocked" only
when the input desktop is also `Default`. The pictures of `shots1`..`shots4` / `shots_demo` really were stale frames,
but whether the session was truly locked then is unknown - the cause stated below is a likely explanation, not proven.

**Display asleep = no pictures either (2026-11-13 22:15, run `r6pic_fix2`):** with the session UNLOCKED but no input
for about 36 minutes (the display had gone to power-save), every frame came back pure white (`UNIFORM`). So pictures
need an unlocked session AND an awake display; the harness does not wake anything. Check `bench.py status`
("last input N s ago") before a picture run.

**Wake step (2026-11-13 22:40):** `ctl:wake=1` makes `bench.py run` start `wake_display.py --hold <timeout+60>`
first (one-pixel mouse MOVEMENT and back, no clicks or keys - allowed by the user 2026-11-13) and end it after the
run; it prints `wake: ... input events accepted 2 of 2 ...`. By hand: `python wake_display.py --hold 600`.

**But the display being on is not enough (runs `r6pic_fix3`, `r6pic_fix4`, 22:38-22:46):** with the wake accepted,
both runs were pure white again. In `r6pic_fix4` the window list showed the game window visible, not minimised,
1600x900, while the FOREGROUND window was another program (a browser). The parts of the game window that were
visible on screen still showed the game's LOADING image long after the game had loaded. The game does not render
while another window has the foreground (the earlier successful runs had the game in the foreground). The bench does
not take the foreground from another program. A picture run needs the game to be allowed to come to the front.

**`ctl:front=1` (prepared 2026-11-13, NOT yet used - only with the user's permission for that run):** once the game
window exists, `bench.py` (via `front.py`) remembers the foreground window, sends the one-pixel nudge, calls
`SetForegroundWindow(game)` and checks `GetForegroundWindow`. It prints only the CLASS name of what was in front,
never a title. If the switch fails, the run stops as `FRONT FAILED`, with no clicks, keys, minimising or closing.
`finish()` gives the foreground back to that window if it still exists. In this mode `scr` is removed from the
capture methods. One run:
`python bench.py run r6pic_fix5 turns=50 timeout=600 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:scenario=<bench>\scenarios\atlas_pictures.py" "ctl:scn_r6_lists=<bench>\scenarios\r6_lists.tsv" "ctl:scn_mode=wonders" "ctl:scn_zooms=0.08,0.18" "ctl:scn_only=TRITON_GEYSERS,TIGER_STRIPES,GRAND_CANYON"`

**Used with the user's permission on 2026-11-13 (runs r6pic_fix5-7):** `ctl:front=1` worked every time: Chrome was in front before, the game came to the front, and Chrome was back in front after. The "Autosaving..."
bar of the game start does NOT fade by time while the game sits at turn 0 (still there after 40 s). It is gone once
the camera has visited a second wonder, so shoot a wanted close frame second or later. With `scn_only`, the
pictures follow the order given there.

**A game somebody is playing comes first (2026-12-23):** `front.py` does not take the front while the program in front fills
the screen or is a game, and the keyboard, the mouse or a game controller is in use; the run then ends as `FRONT FAILED` and
restores itself. So start a chain with `python front.py wait 9 && ...`: it waits (up to 9 hours) until nobody is busy.
`python front.py busy` says what it sees now. The file before: `front.before-busy.py`.

**A dialog is open (2026-12-25).** A file chooser or a message box: the tools wait while a PERSON is at the PC (`front.person_seconds()`: the pointer
went more than 3 pixels, or input came in three seconds running) and go on after five minutes without one; the time of the last input alone does not
tell, single events come all night. A question of Windows ITSELF (class `Shell_SystemDialog`, e.g. the firewall: "allow this program ...?") dims the
whole screen (`Shell_SystemDim` lies over everything) and lets no window past, neither by SetForegroundWindow nor by a click (run v4soft1:
FRONT FAILED after 18 minutes of loading). Then `front.py wait` waits as long as it takes. Answering is up to the user: never click it, never close it.
Such questions came from freshly built test copies of another project; which program asks:
`HKLM\SYSTEM\CurrentControlSet\Services\SharedAccess\Parameters\FirewallPolicy\FirewallRules`, the newest "Query User" entries.

**`ctl:frontwhen=<text>` (added 2026-11-14, round 7; `bench.py.before-frontwhen.bak` is the file before):** with
`ctl:front=1` the game window is brought to the front only once `<text>` has appeared in the run's `bench.log`, so
that it is in front for the pictures and not for the whole load (two to three minutes on a busy PC). Without the key
nothing changes. Used in runs `r7pic` (`"ctl:frontwhen=SCENARIO loaded"`; the scenario then waits 10 s before its
first screen: 12 real pictures) and `r7picq` (a loaded save). Two lessons from those runs:
- choose a line that is written when the game is IDLE. A first try used a line written at the start of the human
  player's turn processing in the 161-city save; the game window did not answer for several seconds, Windows had
  put its "Ghost" stand-in window in front, and the switch ended as `FRONT FAILED` (the run stops cleanly, the
  settings are restored). The line written after the turn processing worked.
- in a loaded save from before an asset change the first thing on screen is C2C's own question "Should the modifiers
  be recalculated?" (Yes / No). It stands in front of every later popup (events, technology splash screens), and
  nothing unattended can answer it: such popups cannot be photographed without a click.

**Never use `scr` (screen-DC capture) while another program can be on top:** it copies whatever is on the screen
in the game's rectangle, i.e. other people's windows. `r6pic_fix4` used `ctl:shotmethod=pw2,scr` as a diagnosis and
captured another program's window; those files were deleted at once. Use `pw2` only.

### Picture runs that work (2026-11-13)

    python bench.py run r6pic_nw4 turns=50 timeout=900 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:scenario=<bench>\scenarios\atlas_pictures.py" "ctl:scn_r6_lists=<bench>\scenarios\r6_lists.tsv" "ctl:scn_mode=wonders" "ctl:scn_zooms=0.08,0.18"

What gets in the way and how it is handled:
- the Revolution start popup ("Caveman2Cosmos ... Ctrl+Shift+Q", a third of the screen): `ctl:revpopup=0` sets
  `ActivePopup = False` in the mod's `UserSettings\Revolution.ini` for one run (the file is in bench.py's PROTECTED
  list: backed up before, restored by `finish`);
- fog and Platyping's discovery popups: `CyGame().toggleDebugMode()` draws the whole map without revealing anything
  (revealing a wonder plot queues its discovery popup for a human player); a wonder discovered by the start units
  still pops up - `splash_close()` closes it (the WonderMovieScreen);
- a selected settler shows the yield icons of every plot: put it to sleep (`setActivityType(ACTIVITY_SLEEP)`) and
  select another unit. Do NOT kill it: a player without a city and without a settler is defeated at once (popup,
  the queue stops) even when other units are left;
- "What would you like to name this settlement?" appears when a city is made for a HUMAN player - found none;
- zoom: `SetZoom` 0.08 = one wonder fills about a third of a 1600x900 frame, 0.18 = with its surroundings, 0.3+ =
  regional view.

**The machinery works end to end, but the game draws no frames while the Windows session is LOCKED.** The machinery
here means the queue in the game, the hand-off, the capture, the checks and the bench.py integration.
All test runs on 2026-11-13 (`shots1` ... `shots4`, `shots_demo`) ran in a locked session, so no real game picture has
been taken yet. What was proven:

| method | what it returned in the locked session |
|---|---|
| `pw2` PrintWindow(PW_RENDERFULLCONTENT) | pure white for the game window. It does work for GDI windows in the same state: a desktop test returned the real wallpaper |
| `pw0` PrintWindow(0), `wdc` BitBlt from the window DC | white at first, later the game's loading-screen frame |
| `scr` BitBlt from the screen DC | black for every other window; for the game's rectangle, the loading-screen frame |
| `game` the game's own Print Screen (posted `WM_KEYDOWN/UP VK_SNAPSHOT` to the game window only) | **works mechanically**: the exe reads window messages and writes `Civ4ScreenShot####.JPG` (1600x900) into the player's `ScreenShots` folder; the harness moves it out at once. But the picture is the same stale loading-screen frame |
| `nudge` (posting WM_ACTIVATEAPP / WM_ACTIVATE / WM_NCACTIVATE / WM_SETFOCUS to the game window first) | no change |

Every method shows the frame the game drew while it was loading, and nothing after that. The game logic runs normally:
cities are founded, the Civilopedia "opens", `isCityScreenUp()` is True, events fire. But the main loop slows to about
4 updates per second (`gameUpdate` 121 calls in about 30 s). That is the pattern of a Direct3D 9 renderer whose device
is "lost": a non-Ex D3D9 device is lost while the secure desktop (lock screen) is up, and the engine waits instead
of drawing. `python bench\deskstate.py` shows the state (`lock locked`, `LogonUI.exe` running).

**What is needed for real pictures:** an unlocked session while the picture run plays (somebody logs in; the run then
opens its window for about two minutes). Whether a turned-off display with an unlocked session still works is NOT
tested. It is likely, because no secure desktop is involved and DWM keeps composing, but check the first picture.
The harness itself does not unlock, wake or log in to anything. While the session is locked, every picture is answered
`BAD the Windows session is LOCKED ...` within a second (plus one diagnostic image `_diag_locked_<name>.png`), so a
picture run in a locked session costs only the run time and never produces a wrong "OK".

Options that would work without an unlocked session (not done, each needs a decision):
- a Vulkan translation of Direct3D 9 (DXVK's `d3d9.dll` next to `Civ4BeyondSword.exe` for the length of a run).
  Vulkan devices are not lost on the lock screen, so the game would at least render into its back buffer and
  `game` screenshots could see it. That means a third-party binary in the game folder; untested.
- for 3D models alone: render the `.nif` files outside the game (Blender with a NIF importer). That does not show the
  game's lighting, terrain or scale.

## How it works

    scenario (in the game, Python 2.4)            bench.py run (outside, Python 3)
    ----------------------------------            --------------------------------
    look(x, y, 0.5); shot("uluru")   -> queue
    hook: gameUpdate -> _shotsUpdate() works the queue one step at a time, never blocking
      wait 1.5 s (settle), then writes
      shots\007_uluru.req  ------------------->  ShotServer (polls every 0.3 s): finds the game window,
                                                 grabs it (method list ctl:shotmethod, default pw2),
                                                 checks it, saves shots\uluru.png (or uluru.BAD.png),
      waits for the answer (max 45 s)  <-------  writes shots\007_uluru.res: "OK pw2 1600x900 mean ... sd ..."
      bench.log: SHOT uluru OK ... / BAD ... / MISSED                    or "BAD <why>"
    next step ...

- The checks: a picture is rejected (`BAD`, saved as `<name>.BAD.png`) when it is nearly uniform (standard
  deviation < 4 or brightness range < 16 on a 256-pixel-wide grey copy: all black, all white, one colour) or, unless
  `shot(name, differ=False)`, practically identical to the previous accepted picture (mean difference < 0.5 of 255).
  A failing method is retried twice (0.7 s apart), then the next method in `ctl:shotmethod` is tried. The first
  picture of a run cannot be compared with a previous one; its result says so.
- `MISSED` = bench.py did not answer in 45 s (e.g. the scenario was started without bench.py).
- The queue holds the end of the run: when the turn limit is reached with pictures still queued, the hook waits for
  them (at most 10 minutes) before writing DONE. `then_finish()` ends the run itself.
- `bench\out\<run>\shots\shots.tsv` lists every answer; the `.req` files disappear when answered, the `.res` files stay.
- `ctl:shotmethod=pw2,game` adds the game's own screenshot as a fallback (the file passes through the player's
  `My Games\Beyond the Sword\ScreenShots`, which is under OneDrive on this PC, for about a second). `bench.py finish`
  also compares that folder before / after every run and moves any new file to `shots\moved_from_ScreenShots`.
  Other tokens: `scr`, `wdc`, `pw0` (diagnosis), `nudge` (the activation experiment), `evenlocked` (skip the lock check).

## Hook callbacks for scenarios (not queued)

`onStart()`, `onTurn(iTurn)` and `onUpdate()` (every game update) are available. Loaded saves also get:
- `onPlayerEnd(iPlayer, iTurn)`, at the end of a player's turn processing;
- `onPlayerBegin(iPlayer, iTurn)`, at its start, before the player's events (added 2026-11-13).

Player 0 in a loaded save: the hook's AI autoplay is reset when player 0's own turn starts, so a HUMAN player 0 gets
popups that nobody answers, and the events are not recorded. Set `GC.getGame().setAIAutoPlay(0, n)` again in
`onPlayerBegin` if the AI should answer them (`atlas_save_probe.py` does).

## Scenario API (all queued; `bench\shotlib.py`, loaded by the hook into every scenario)

    look(x, y, zoom=None)      camera onto a plot (CyCamera.JustLookAt; JustLookAtPlot raised a C++ exception here)
    zoom(z)                    CyCamera.SetZoom(z): absolute value; the game started at 0.28, values 0.25 / 0.5 / 1.0
                               were accepted (what they look like is not known yet - no rendered picture)
    interface(mode)            "show" | "hide" | "hideall" (clean view) | "minimap"
    wait(seconds)              let the scene draw / a screen open
    shot(name, differ=True, settle=1.5)
    pedia(kind, TYPE) / pedia_close()     kind: building unit tech feature terrain improvement bonus civic civ leader
                                          project promotion religion specialist corporation route concept
    splash(BUILDING_TYPE, city=None) / splash_close()   the wonder splash screen (CvWonderMovieScreen)
    city_screen(city) / city_close()      CyInterface.selectCity / clearSelectedCities
    do(fn, arg, ...)           any call at that point of the queue      note(text)  a log line
    then_finish(reason)        write DONE when the queue gets there
    revealAll()                immediate (not queued): reveal the map to the active player's team

Copy-paste example (a scenario file, Python 2.4, tabs):

    GC = CyGlobalContext()
    def onStart():
    	try:
    		pl = GC.getPlayer(GC.getGame().getActivePlayer())
    		sp = pl.getStartingPlot()
    		city = pl.initCity(sp.getX(), sp.getY())
    		p = GC.getMap().plot(sp.getX() + 2, sp.getY())
    		p.setFeatureType(GC.getInfoTypeForString("FEATURE_PLATY_ULURU"), 0)
    		revealAll()
    		wait(3)
    		interface("hideall")
    		look(p.getX(), p.getY(), 0.5)
    		shot("uluru_close")
    		interface("show")
    		pedia("building", "BUILDING_HZ_HABITAT_ASSEMBLY_HALL")
    		wait(2)
    		shot("pedia_page")
    		pedia_close()
    		city_screen(city)
    		wait(2)
    		shot("city")
    		city_close()
    	except:
    		fail("my scenario")
    	then_finish("pictures done")      # always queued, so the run ends even after an error

Run it (from `HorizonsDev\bench`):

    python bench.py run <name> turns=50 timeout=400 quickstart=1 WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:scenario=<full path>\my_scenario.py"

- `autorun=0` (picture runs): player 0 stays HUMAN, so the game stops at the first human turn and the scene stays
  still while the pictures are taken. The AI does not move, popups for player 0 are shown, and the city screen is the
  player's own. The run then ends only through `then_finish()` (or the timeout), so always queue it, even after an
  error (see the `try` above). With the harness default `autorun=1` every player is AI. The turns go on during the
  pictures, and popups never appear because `CvPlayer::addPopup` drops them for non-human players.
- `screenwidth` / `screenheight` set the window size in the temporary ini (the player's ini is restored afterwards;
  the harness default is 1024x768; 1600x900 was accepted - `ScreenResolution.init ... Resolution: 1600x900`).

Rerun the demo:

    python bench.py run shots_demo turns=50 timeout=400 quickstart=1 WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:scenario=C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\bench\scenarios\shots_demo.py"

`scenarios\shots_demo.py` founds the capital on the starting plot, puts Uluru (desert), Fuji (tundra) and Victoria
Falls (lush) on the ring two plots away, reveals the map and queues 18 pictures: the default start view, the capital
without interface, each wonder at the default zoom and at 0.5 and 0.25, the Civilopedia pages of
`BUILDING_HZ_HABITAT_ASSEMBLY_HALL` and `FEATURE_PLATY_ULURU`, the closed Civilopedia, the Mohole splash right away and
after 4 s (the info panel appears after 3 s), the capital's city screen and the popup of
`EVENTTRIGGER_HZ_QA_FOOLS_GOLD` (the capital gets a Fire Pit for it). `scenarios\shots_probe.py` is a three-picture
quick test.

## Cost

- The queue does one step per game update. In a locked session the game updates only about 4 times a second. With
  `autorun=1` the AI keeps playing meanwhile: the 3D-spike run (2026-11-13) queued 16 pictures and played 53 turns
  before DONE. For pictures, use `autorun=0` (the scene stays still at turn 0).

- Game start to first picture: about 35 s (load), then per picture: the settle wait (1.5 s by default) plus about
  0.5-1 s for capture and check (a failing picture that tries all methods: up to about 20 s). The demo with its 18
  pictures took 74 s from launch to DONE in the locked session. Expect about 2 minutes when the pictures are real,
  plus about 10 s to close the game and restore the settings.

## What the game did (facts from the runs)

- `CyCamera` methods in this exe: GetBasePitch GetBaseTurn GetCameraMovementSpeed GetCurrentPosition
  GetDefaultViewPortCenter GetDestinationPosition GetLookAt GetLookAtSpeed GetTargetDestination GetZoom JustLookAt
  JustLookAtPlot LookAt LookAtUnit MoveBaseTurnLeft MoveBaseTurnRight ReleaseLockedCamera ResetZoom SetBasePitch
  SetBaseTurn SetCameraMovementSpeed SetCurrentPosition SetDestinationPosition SetLookAtSpeed SetTargetDestination
  SetViewPortCenter SetZoom SimpleLookAt Translate ZoomIn ZoomOut isMoving setOrthoCamera.
- `JustLookAtPlot(plot)` raised "unidentifiable C++ exception" every time (maybe only while the renderer is
  stopped); `JustLookAt(plot.getPoint())` worked. After a look the zoom changed by itself (0.25 -> 0.78), so
  `look(x, y, z)` sets the zoom after the look.
- There is no screenshot call for Python in this build (`takeJPEGScreenShot` of other mods is not in the DLL's engine
  interface); the exe's console has `takeScreenShot` / `takeFullScreenShot` (TGA, `AllowScreenShots=1`), not
  reachable from Python. The Print Screen key works when posted to the game window.
- The pedia jumps, the splash (`showWonderMovie`; the profile's "no movies" option is off), `selectCity`
  (`isCityScreenUp` True) and `pl.trigger()` all ran without error; what they draw is unverified until a picture
  can be taken.

## Files

- `bench\shotlib.py` (new) - the scenario API and the queue (outside Assets\Python: editable between runs without the
  hot-reload risk).
- `bench\wincap.py` (new) - window capture (`python wincap.py list`, `python wincap.py grab out.png all`), checks,
  Print Screen / activation posts.
- `bench\deskstate.py` (new) - lock state of the session.
- `bench\py24_compile.py` (new) - Python 2.4 syntax check of the in-game files, run in the game's own
  `python24.dll` (command in the file's header).
- `bench\scenarios\shots_demo.py`, `bench\scenarios\shots_probe.py` (new).
- `bench\bench.py` (changed; before: `bench.py.before-shots.bak`): `ShotServer`, run loop polls every 0.3 s,
  `ctl:shotmethod`, lock note, ScreenShots folder before/after check, and a fix in `finish()` (when Steam was already
  running the launched process is the game itself; finish used to think "no game appeared" and waited out the 150 s
  grace period).
- `Assets\Python\Contrib\HorizonsBench.py` (changed; before: `bench\HorizonsBench.before-shots.py.bak`): loads
  `shotlib.py` into the scenario namespace, gives scenarios `finish()` and `outdir`, calls `_shotsUpdate` /
  `onUpdate()` on every gameUpdate, defers the turn-limit DONE while pictures are queued. Still inert without
  `bench\control.txt` (nothing is registered unless that file exists).

## Round 7 additions (2026-11-14, bench owner of "Tapestry")

- **The game's `time.time()` cannot be used for waits.** In the game's Python it moves in steps of 128 seconds
  (run `r7p_splash`: `time.time 1794721152.000` for 16 s of real time, then `1794721280.000`; 128 s is the spacing
  of a 24-bit number of that size, so the likely cause is the processor's floating point unit running in single
  precision, which Direct3D sets). So no `wait()` of `shotlib.py` was ever kept, and a pending picture could be
  logged `MISSED (no answer within 45 s)` at once although `bench.py` answered after 1.5 s (run `r7p_city`, second
  take: the splash was closed before it was captured). Measured from the files of five picture runs of 2026-11-14:
  from one picture's answer to the next request 1.1 - 2.3 s whatever the scenario asked for (3 s, 4.5 s, 6.5 s) -
  the queue simply moved one step per game update (four a second), and that was enough for most pictures.
  **Fixed 21:45:** `_shotsUpdate` in `shotlib.py` now reads `time.clock()` (the performance counter; the hook has
  always used it for its timings), so waits are now really kept and a picture run takes longer than before. The
  fix compiled in the game's Python 2.4 but has NOT yet run in the game (the same clock did, in `holdClock` of run
  `r7p_splash`). Copy of the old file: `bench\shotlib.before-clock.py.bak`.
- **The wonder / discovery screen** (`CvWonderMovieScreen`, one Python object for wonder splashes, religion movies
  and the "natural wonder discovered" popup): hiding it while it is NOT open runs its `onClose`, which deletes
  fields that are not there (an `AttributeError` in `PythonErr.log`) and can leave the object half-made - the next
  splash then fails with `no attribute 'iMovieType'` and every key-up event logs `no attribute 'iInfoPanel'`
  (run `r7p_ui`). Close it only when it is open: `hasattr(CvScreensInterface.screenMap[WONDER_MOVIE_SCREEN],
  "screenId")` (`wonderClose()` in `scenarios\tapestry_pictures.py`). Its information panel comes over the picture
  after 3 seconds.
- **A new city can reveal a natural wonder**, and the discovery screen then stands in front of the city screen
  (runs `r7p_ui`, `r7p_glyph_low`). `tapestry_pictures.py` takes every `FEATURE_PLATY_*` feature within seven plots
  off the map before it founds its picture city.
- **City screen lists by script** (what a click on the tab buttons does): `mi = CvScreensInterface.mainInterface`;
  set `mi.iShowBuildings` (0 buildings, 1 wonders, 2 the rest) and `mi.iShowBonus` (1 map resources, 2 manufactured,
  3 culture), then `mi.buildCityListLeft(screen, mi.InCity)` / `mi.buildCityListRight(screen, mi.InCity)` with
  `screen = CyGInterfaceScreen("MainInterface", CvScreenEnums.MAIN_INTERFACE)` (`cityTabs()` in
  `tapestry_pictures.py`; pictures `out\r7p_city`, `out\r7p_city_low`).
- **The technology screen scrolls on mouse-wheel input** (`CvTechChooser.update` reads `Win32.getMouseWheelDiff`):
  a wheel turn that reaches the game window while it is in front moves the tree (run `r7p_screens`: the picture for
  column 26 showed columns 105-108). Check the column numbers in a tree picture before using it.
- **Steam's overlay notice** ("Access Steam features ...", bottom right) stays for about ten seconds after the game
  window first comes to the front: wait 12 s before the first picture that matters (`scn_toastwait`).
- Waits that must hold whatever the clock does: `holdClock(seconds, key)` in `tapestry_pictures.py` (a queue step
  that puts itself back at the head of `_SQ` until `time.clock()` has moved on).
