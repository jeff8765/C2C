# Batch KB - painter notes (r12-art-a, 2026-12-01)

Modules: `HZ\art\icons_r12_kb1.py` (wonders Ancient - Medieval), `icons_r12_kb2.py` (Renaissance - Atomic),
`icons_r12_kb3.py` (Atomic - Information + the 6 National Wonders), `icons_r12_kb4.py` (the 17 markers).
Contract as round 11 (`ART_BRIEF_R11.md` section 4): `from r11kit import *`, `ICONS = {}`, `kinds(ICONS)`, scene ids =
function names = the ids of `staging\KB\art_KB.tsv`, `run(__name__, ICONS, 'r12_kbN')`. Shared helpers live in kb1;
kb2 / kb3 import them (keep those names importable). No registration in a shared file is needed (build_art scans
`icons_*` modules; the `--r12` switch is r12-tools' work).

## Reference sources (what the shapes follow)

Fetched 2026-12-01 (English Wikipedia API extracts, scratch copy only), plus `model_flags_KB.tsv` / `factcheck_KB.md`:
- Barton Swing Aqueduct (https://en.wikipedia.org/wiki/Barton_Swing_Aqueduct): 100 m iron trough of water swinging on
  a central pier, brick control tower on an island, Barton Road swing bridge beside it. Paint colour NOT stated -
  painted neutral iron grey (the brief's colour).
- Rendsburg High Bridge (https://en.wikipedia.org/wiki/Rendsburg_High_Bridge): railway viaduct over the Kiel Canal that
  is also a transporter bridge; a gondola hangs from the main span a few metres above the water. Painted: dark steel
  truss main span on tall approach trestles, the gondola under it.
- Thames Barrier (https://en.wikipedia.org/wiki/Thames_Barrier): nine concrete piers across 520 m, rising sector gates.
  Shell roofs from model_flags (photographs).
- MOSE (https://en.wikipedia.org/wiki/MOSE): rows of hollow steel box gates hinged on the sea bed, raised by
  compressed air so they rotate up out of the water; yellow paint from model_flags (photographs).
- Jerwan (https://en.wikipedia.org/wiki/Jerwan): stone arches across the Khenis river, more than two million dressed
  stones. Arch shape (pointed corbelled) and count (five in the splash, three in the button) are an artistic choice.
- Ma'rib Dam (https://en.wikipedia.org/wiki/Ma%27rib_Dam): packed earth, triangular section, 580 m, linked to the rock
  with stonework, waterworks at the northern and southern ends -> two dressed-stone sluice blocks at the ends.
- Water Tribunal of the plain of Valencia: sits at the cathedral's Doorway of the Apostles (Gothic portal, pointed arch
  with statues in the jambs) - painted as a generic Gothic portal, no readable figures.
- Gemaal Lovink (https://en.wikipedia.org/wiki/Gemaal_Lovink): 1950s brick pumping station of the Flevopolder (main
  block with the engine room) -> the Flevoland splash's pumping station is a generic brick block of that kind.
- Sand engine (https://en.wikipedia.org/wiki/Sand_engine): hook-shaped peninsula off the straight South Holland coast
  with an inner lagoon.
- Hong Kong International Airport: flattened island, two runways, terminal under long vaulted roofs (model_flags).
- Aswan Dam (page "Aswan High Dam"): broad embankment; the lotus-shaped Friendship monument (five petals, white,
  model_flags from photographs).
- Beemster, Hohokam, Bahr Yussef, Rhine-Main-Danube Canal: as factcheck_KB.md.

## State (2026-12-01, end of the painter's session)

All 77 pictures rendered and looked at: 30 icons + 30 splashes (kb1-kb3), 17 marker icons (kb4); ids checked against
art_KB.tsv (77 = 77, none missing, none extra). Sheets: `art\out\r12_kb1..4\r12_kbN_icon_*.png`, `_splash_*.png`; all 47
buttons side by side at 64 and 32 px: `art\out\r12_kb_overview_64.png`. Cross-module lint (wonders): only Hohokam ~
Marib ~ Canal Inspectorate (shape only, different palettes) and Zhengguo ~ Bedford (colour distance 0.93) - judged
distinct by eye. The markers are look-alikes on purpose (one family; counts differ by pips / gold ring).
Weakest pictures: hz_aswan_high_dam (the lotus monument reads as a sheaf of blades), hz_gezira_scheme (the sluice gate
is a blocky grey box), hz_canal_commission (the lock is a plain grey box), hz_chek_lap_kok (terminal roof a row of white
bumps), hz_sennacheribs_canal splash (a flat wall across the frame), hz_sand_motor at 32 px.
Splash render cost on this PC today: 35-80 s per splash per process (4 processes: about 6-10 min per module).

## Choices that a reviewer may want to know

- Markers (kb4): one emblem per counter on a dark round ground, silver frame without badge (round 8's marker finish).
  Spade = channel segments, lock gate = canal tiles, dike with green land = reclaimed plots, wave in a round bank =
  reservoir plots, flattened hill with a blade = levelled hills. Thresholds as pips (no digits): CITY markers show the
  exact number as round pips (1-6); EMPIRE markers have a gold outer ring and count in tally pips - a gold diamond = 5,
  a round pip = 1 (12 = 2 diamonds + 2 pips, 30 = 6 diamonds). The tsv says the pictures of one counter are "the same
  picture"; the coordinator's brief asked for the threshold number of pips, so they differ only in the pips/ring.
- No text, flags, emblems or portraits anywhere. The Canal Inspectorate's tablet carries wedge-shaped strokes that are
  not readable cuneiform. The Water Board has no seal or arms (a table, a map of drains, a staff, the window view).
