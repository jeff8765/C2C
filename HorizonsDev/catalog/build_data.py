# Builds data.json for the Horizons catalogue page from the INSTALLED mod files.
# Round 2: future wonders (FW), early / late events (EE, EL), units (UA), projects and great-people names (PJ),
# leaders and civilizations (LD), plus the game's own help text (help_dump.tsv) as the primary list of effects.
# Round 3 "Orbitals": habitat hulls, life support and per-citizen districts (OH), wonders of orbital cities (OW), power
# beaming and its trade goods (OP), tile improvements for open space with their worker builds and the merge entry that
# gives those builds to three existing workers (OT), seed ships and liners (OU), events (OE), guide pages, hints and
# great-people names (OG).
# Round 4 "Curiosities": follies (QF), cabinets of curiosity with the Kunstkammer set (QC), touring troupes with the
# Perform action - an outcome mission with two outcomes of the pack's own (OutcomeInfos) and embedded Python (QP), happy
# accidents (QA), hoaxes, manias and bloodless wars (QH), famous animals with four memorials that only an event can
# grant (QZ), guide pages, hints and great-people names (QG).
# Round 5 "Epics": world races (SR: per race an opening trigger, the quest it opens, a global done trigger with three
# choices and a trophy that only the winner's choice grants), sagas (SA, SB: an opening trigger and six chapters, each a
# quest and the trigger that tests its goal; relics granted by one choice of a chapter, a crown by every choice of the last
# chapter), guide pages, hints and great-people names (SG). They are read into data['epics'] by their own strict reader
# (see "round 5" below); the event list of rounds 1-4 (data['events']) does not hold them.
# Round 6 "Atlas": natural wonders (AN, AS: FeatureInfos and their art defines), Wonder of Nature buildings and landmarks
# (AB), wonder stories (AV, AW), the Great Survey (AY: trigger, events and the constants of HzAtlas.py), peoples (AP, AQ),
# Spirit of the Age (AA), outbound wonders and reports (AO), the Worldship Yard, worldships with the Depart action and
# their halls and letters (AX), guide (AG) -> data['atlas'] plus the usual lists; pictures in sheets (data['sheets'],
# data['pics']). --staging=AN,AS,... reads staged batches before an install (development only).
# Any XML tag, file kind, batch code, mission or markup the builder does not know stops the run ("unhandled ..."), so
# nothing is silently dropped.  Usage: python build_data.py <mod root> [--allow-missing-help] [--staging=AN,AS,...]
import os, re, sys, json, glob, html, collections
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
# the summary printed at the end contains the game's symbols; a console or pipe in a legacy code page must not stop the run
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, 'reconfigure'): _s.reconfigure(encoding='utf-8', errors='replace')
# round 9: --installed "<date time>" may be given as two words; it becomes --installed=<date time>
_argv = []
for _a in sys.argv[1:]:
    if _argv and _argv[-1] in ('--installed', '--r10-installed'): _argv[-1] = _argv[-1] + '=' + _a
    else: _argv.append(_a)
sys.argv[1:] = _argv
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
FLAGS = set(a.split('=')[0] for a in sys.argv[1:] if a.startswith('--'))
# Round 9 "Firmament": --r9-final reads the round's batches from HorizonsDev\final (the exact tree an install copies) on top of
# the installed files, so that the page can be built before the install (and is not disturbed by a test stage of the bench);
# --installed "<date time>" makes the status line say "Round 9 installed <date time>" (without it: "Round 9 - written,
# reviewed and tested in the game; not yet installed"). The two page variants differ in that line only.
R9_INSTALLED = next((a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith('--installed=')), None)
# Round 10 "Strata": --r10-staged reads the eight staged batches (HZ\staging\GX GW GS GL GO GE GU GK) on top of the module
# (before the install; data['stage'] stays empty, unlike --staging); --r10-installed "<date time>" makes the round-10 status
# line say "Round 10 installed <date time>" (without it: "Round 10 - written, reviewed and tested in the game; not yet
# installed"). After the install the batches are read from final\ (--r9-final) or the installed module like every round.
R10_INSTALLED = next((a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith('--r10-installed=')), None)
R10_BATCHES = ('GX', 'GW', 'GS', 'GL', 'GO', 'GE', 'GU', 'GK')
# --r7-help-pending (off by default): round-7 items without a row in help_dump.tsv are shown from the files and listed
# as pending on the page; everything else stays strict
# --r8-help-pending (off by default): the same for round 8 (the page names them as pending)
if len(ARGS) != 1 or FLAGS - {'--allow-missing-help', '--staging', '--ingame', '--r7-help-pending', '--r8-help-pending', '--r9-help-pending', '--r9-final', '--installed', '--r10-staged', '--r10-installed'}:
    raise SystemExit('usage: python build_data.py <mod root> [--allow-missing-help] [--r7-help-pending] [--r8-help-pending] [--r9-help-pending] [--r9-final] [--installed "<date time>"] [--r10-staged] [--r10-installed "<date time>"] [--staging=AN,AS,...] [--ingame=<folder of re-shot frames>]')
MOD = ARGS[0]
A = os.path.join(MOD, 'Assets')
HZ = os.path.join(A, 'Modules', 'Horizons')
TX = os.path.join(A, 'XML', 'GameText', 'Modules', 'Horizons')
DEV = os.path.join(MOD, 'HorizonsDev')
PROD = os.path.join(DEV, 'art', 'prod')
STAGING = os.path.join(DEV, 'staging')
# --staging=AN,AS,... (development only, before an install): the module XML, the game text and the Python of these staged
# batches are read as if they were installed, from HZ\staging\<B>\Modules\Horizons, ...\XML\GameText\Modules\Horizons
# and ...\Python. Nothing is copied into the mod. A staged file with the name of an installed one replaces it. The normal
# run (no option) reads the installed tree only.
STAGED = [x for a in sys.argv[1:] if a.startswith('--staging=') for x in a.split('=', 1)[1].split(',') if x]
HZ_DIRS = [HZ] + [os.path.join(STAGING, b, 'Modules', 'Horizons') for b in STAGED]
TX_DIRS = [TX] + [os.path.join(STAGING, b, 'XML', 'GameText', 'Modules', 'Horizons') for b in STAGED]
PY_DIRS = [os.path.join(A, 'Python')] + [os.path.join(STAGING, b, 'Python') for b in STAGED]
FINAL_A = os.path.join(DEV, 'final', 'Assets')
if '--r9-final' in FLAGS:   # round 9: the pack's module and text files from final\ (rounds 1-9) instead of the installed folder
    # (which may hold a test stage of the bench); its Python files over the installed ones
    HZ_DIRS[0] = HZ = os.path.join(FINAL_A, 'Modules', 'Horizons')
    TX_DIRS[0] = TX = os.path.join(FINAL_A, 'XML', 'GameText', 'Modules', 'Horizons')
    PY_DIRS.append(os.path.join(FINAL_A, 'Python'))
if '--r10-staged' in FLAGS:   # round 10 before its install: the eight staged batches over the module (nothing is copied)
    for _b in R10_BATCHES:
        HZ_DIRS.append(os.path.join(STAGING, _b, 'Modules', 'Horizons'))
        TX_DIRS.append(os.path.join(STAGING, _b, 'XML', 'GameText', 'Modules', 'Horizons'))
        PY_DIRS.append(os.path.join(STAGING, _b, 'Python'))
# the tree the round builders compare their staged files with (build_r7.check_staged, build_r8.check_staged): the installed
# one, or final\ when the page is read from final\
CHECK_A = FINAL_A if '--r9-final' in FLAGS else A
def multi_glob(dirs, pattern):
    """The files matching pattern in any of dirs, in name order; a later directory's file replaces an earlier one's."""
    by = {}
    for d in dirs:
        for f in glob.glob(os.path.join(d, pattern)): by[os.path.basename(f)] = f
    return [by[k] for k in sorted(by)]
def hz_glob(pattern): return multi_glob(HZ_DIRS, pattern)
# Round 6: in-game screenshots of the natural wonders (1600 x 900 game frames, interface hidden, the wonder at the centre),
# nw_<name>_z08.png. The base set is the bench run r6pic_nw4; --ingame=<folder> adds a folder of re-shot frames whose
# files replace the base frames of the same name. INGAME_CROP is the part of every frame shown (the whole model and some
# terrain; it starts at the top edge because tall models such as the Matterhorn reach it), scaled to INGAME_CELL.
# --ingame may be given several times (or with folders separated by ';'): a later folder wins per wonder.
# 2026-11-17 the bench runs up to that day were moved out of the mod folder (the game's start-up scan of the mod folder,
# memory civ4-startup-scans-mod-folder): a run folder is read from bench\out, else from that store.
BENCH_STORE = os.path.join(os.path.expanduser('~'), 'HorizonsStore', 'bench_out_until_2026-11-17')
def bench_out(*parts):
    p = os.path.join(DEV, 'bench', 'out', *parts)
    return p if os.path.exists(os.path.join(DEV, 'bench', 'out', parts[0])) else os.path.join(BENCH_STORE, *parts)
INGAME_DIRS = [bench_out('r6pic_nw4', 'shots')] + [d for a in sys.argv[1:] if a.startswith('--ingame=') for d in a.split('=', 1)[1].split(';') if d]
for _d in INGAME_DIRS:
    if not os.path.isdir(_d): raise SystemExit('--ingame: no such folder %s' % _d)
INGAME_CROP = (240, 0, 1360, 700)   # left, top, right, bottom in the 1600 x 900 frame
INGAME_CELL = (448, 280)
SHOT_SRC = {}
def py_file(rel):
    """A file of the game's Python (rel below Assets\\Python), the staged copy first."""
    for d in reversed(PY_DIRS):
        p = os.path.join(d, rel)
        if os.path.exists(p): return p
    return None
# the game's own help text, written by a test run of the game (bench.py ... ctl:dump=<this file>)
DUMP_PATH = os.path.join(HERE, 'help_dump.tsv')

ROUND1 = {'HP', 'HA', 'HC', 'HR', 'HI', 'HT', 'HN', 'HL', 'IG', 'RS', 'EV', 'UN', 'PD', 'XX'}
ROUND2 = {'FW', 'EE', 'EL', 'UA', 'PJ', 'LD', 'XY'}   # batches of the second round (XY = its Civilopedia pages)
ROUND3 = {'OH', 'OW', 'OP', 'OT', 'OU', 'OE', 'OG'}   # "Orbitals" (OG = its guide pages, hints and great-people names)
ROUND4 = {'QF', 'QC', 'QP', 'QA', 'QH', 'QZ', 'QG'}   # "Curiosities" (QG = its guide pages, hints and great-people names)
ROUND5 = {'SR', 'SA', 'SB', 'SG'}                     # "Epics" (SG = its guide pages, hints and great-people names)
# "Atlas": natural wonders of Earth (AN) and of the Solar System (AS), their Wonder of Nature buildings and the landmark
# line (AB), one story per wonder (AV Earth, AW space), the Great Survey (AY), peoples (AP, AQ), Spirit of the Age (AA),
# outbound wonders and reports (AO), worldships and letters (AX), guide pages, hints and great-people names (AG)
ROUND6 = {'AN', 'AS', 'AB', 'AV', 'AW', 'AY', 'AP', 'AQ', 'AA', 'AO', 'AX', 'AG'}
# "Tapestry": 141 technologies woven into the tree in 19 threads (one batch each: its technologies' buildings, wonders,
# units), civics (TV, TI), map resources and the buildings that use them (TR), the technologies themselves, the re-homes
# and the Old Books / Prospectors events (TX), the guide (TY), stories (ZA, ZB, ZC) -> data['tapestry'], read by build_r7.py
R7_THREADS = ('TL', 'TH', 'TN', 'TC', 'TK', 'TQ', 'TM', 'TS', 'TJ', 'TP', 'TA', 'TF', 'TG', 'TW', 'TU', 'TB', 'TE', 'TO', 'TD')
ROUND7 = set(R7_THREADS) | {'TV', 'TI', 'TR', 'TX', 'TY', 'ZA', 'ZB', 'ZC'}
# "Crescendo": 175 technologies in 20 threads (one batch each: buildings, wonders, capstone), the roads of the five destinies
# and the Great Filters (DS DV DG DC DK DF, the victories and Python of DA), civics (VP VA VB), stories (ZD-ZG), units (MA-MU),
# promotions (NS NT NV), religions and corporations (FA FB FC), Preparedness, specialists, espionage (YP YS YE), animals,
# native cultures, improvements and routes, living worlds (WA WC WI WT), projects (JA), the Almanac (XA), the guide (KY)
# -> data['crescendo'], read by build_r8.py
R8_THREADS = ('CA', 'CB', 'CS', 'CT', 'CI', 'CL', 'CF', 'CM', 'CW', 'CV', 'CD', 'CH', 'CR', 'CU', 'CP', 'CZ', 'CG', 'CC', 'CO', 'CN')
ROUND8 = set(R8_THREADS) | set('DS DV DG DC DK DF DA VP VA VB ZD ZE ZF ZG MA MB MC MD MS MU NS NT NV FA FB FC YP YS YE WA WC WI WT JA XA KY'.split())
# "Firmament": buildings for orbital cities in 13 batches (BS BL BM BI BE BH BC: science, defence, industry with four trade
# goods, trade, daily life, culture; BG the eight habitat charters and their lines; BZ place-bound lines; BR the map
# resources of open space with their improvements, builds and buildings; BX BY BQ World Wonders), the Lodes survey for
# running games (BA, events + Python) and the guide (BK) -> data['firmament'], read by build_r9.py
ROUND9 = set('BS BL BM BI BE BH BC BG BZ BR BX BY BQ BA BK'.split())
# "Strata": several improvements per tile (engine rebuilt8): GX the layer tags and land-use marks of live improvements, GS
# the solar and wind ladders, GL new land complementaries, GW water, GO open space, GE the engine's texts, GU the screens,
# GK the guide -> data['strata'], read by build_r10.py
ROUND10 = set(R10_BATCHES)
ROUNDS = (ROUND1, ROUND2, ROUND3, ROUND4, ROUND5, ROUND6, ROUND7, ROUND8, ROUND9, ROUND10)
def rnd(batch):
    for n, s in enumerate(ROUNDS):
        if batch in s: return n + 1
    raise SystemExit('unknown batch code %s (add it to a ROUND set and to the page)' % batch)

# ---------------------------------------------------------------- round 6: the constants of HzAtlas.py (batch AY)
# The Great Survey, the Earth quota of the map script, the story pacer and the letters' timing live in one Python module.
# Its top-level constants are read with the Python parser (literal values only); the page states nothing about them that
# is not read here.
import ast
ATLAS_PY = py_file(os.path.join('Contrib', 'HzAtlas.py'))
ATLAS = {}
if ATLAS_PY:
    for _node in ast.parse(open(ATLAS_PY, encoding='latin-1').read()).body:
        if isinstance(_node, ast.Assign) and len(_node.targets) == 1 and isinstance(_node.targets[0], ast.Name):
            try: ATLAS[_node.targets[0].id] = ast.literal_eval(_node.value)
            except ValueError: pass
    for _k in ('EARTH_NAMES', 'SPACE_NAMES', 'EARTH_QUOTA', 'EARTH_ALL_SIZES', 'QUOTA_UNKNOWN_SIZE', 'SPACING', 'STORY_PACE',
               'AX_LETTERS', 'AX_HALLS', 'AX_SPACING', 'EVENT_COMMISSION', 'EVENT_RESERVES', 'RESERVE_VEGETATION', 'RESERVE_IMPROVED', 'RESERVE_SPACE', 'PREFIX'):
        if _k not in ATLAS: raise SystemExit('HzAtlas.py has no literal %s: the page reads it' % _k)

def strip(t): return t.split('}')[-1]
def kids(e): return [(strip(c.tag), c) for c in e]
def val(e): return (e.text or '').strip()
def batch_of(f):
    if os.path.basename(f) == 'HeritageInfos.xml': return 'WA'   # round 8: the engine loads only a file of exactly this name
    return re.search(r'Horizons_([A-Z]{2})_', os.path.basename(f)).group(1)

# Every XML file of the module must be of a kind this builder reads, or one it leaves out on purpose (art defines: which
# model, button and sound an entry uses). A file of any other kind stops the run instead of staying off the page.
FILE_KINDS_READ = {'CIV4BuildingInfos', 'CIV4BonusInfos', 'CIV4UnitInfos', 'CIV4EventInfos', 'CIV4EventTriggerInfos',
                   'CIV4ProjectInfo', 'CIV4CivilizationInfos', 'CIV4LeaderHeadInfos', 'CIV4ColorVals', 'CIV4PlayerColorInfos',
                   'CIV4NewConceptInfos', 'CIV4Hints', 'CIV4ImprovementInfos', 'CIV4BuildInfos', 'CIV4MissionInfos',
                   'CIV4OutcomeInfos', 'CIV4AutomateInfos', 'CIV4FeatureInfos',
                   'CIV4TechInfos', 'CIV4CivicInfos', 'CIV4CivicOptionInfos',   # round 7 (build_r7.py)
                   # round 8 (build_r8.py): the kinds the pack writes for the first time
                   'CIV4PromotionInfos', 'CIV4PromotionLineInfos', 'CIV4UnitCombatInfos', 'CIV4ReligionInfo', 'CIV4CorporationInfo',
                   'CIV4SpecialistInfos', 'CIV4EspionageMissionInfo', 'CIV4PropertyInfos', 'CIV4VictoryInfo', 'CIV4VoteSourceInfos',
                   'CIV4VoteInfo', 'CIV4SpawnInfos', 'CIV4RouteInfos', 'CIV4RouteModelInfos', 'HeritageInfos'}
# Merge entries (zDepend_*): units (great-people names, worker builds) and, since round 7, the re-homes of batch TX
# (existing buildings and resources moved onto a new technology; read by build_r7.py); round 8: the re-homes of batch DA
# and the units of round-8 batches (upgrade edges, sub-combats, missionaries, builds), read by build_r8.py
MERGE_KINDS = {'CIV4UnitInfos', 'CIV4BuildingInfos', 'CIV4BonusInfos', 'CIV4ImprovementInfos', 'CIV4BuildInfos'}   # the last two: round 10 only
files_seen = {}   # path -> kind, for every module file that has to be read
for _f in hz_glob('*'):
    _n = os.path.basename(_f)
    if _n == 'HeritageInfos.xml':   # round 8 (WA): a file of exactly this name, merged into the game's heritage list
        files_seen[_f] = 'HeritageInfos'; continue
    # round 10: GX's second merge file of improvements (zDepend_Horizons_GX_Edges_...) and its art-define overrides
    # (Horizons_GX_ArtOverrides_CIV4ArtDefines_Improvement.xml, written at gather) carry a word between batch and kind
    _n = re.sub(r'^((?:zDepend_)?Horizons_G[A-Z]_)(?:Edges|ArtOverrides)_', r'\1', _n)
    _m = re.match(r'^(zDepend_)?Horizons_(?:([A-Z]{2})_)?(CIV4[A-Za-z]+?)(_[A-Za-z]+)?\.xml$', _n)
    if not _m: raise SystemExit('unhandled file %s in the module folder' % _n)
    if _m.group(3) == 'CIV4ArtDefines': continue
    if _m.group(3) not in FILE_KINDS_READ or _m.group(4): raise SystemExit('unhandled kind of file: %s' % _n)
    if not _m.group(2): raise SystemExit('file without a batch code: %s' % _n)
    # balance update 2026-11-18: XR = complete bForceOverwrite definitions of 118 CORE replacement buildings (Ancient
    # Customs ...) that absorb the effects of our buildings (tools\replace_apply.py); no pack item, read by
    # build_balance.py for the Balance tab
    if _m.group(2) == 'XR' and _m.group(1) and _m.group(3) == 'CIV4BuildingInfos': continue
    rnd(_m.group(2))
    if _m.group(1) and _m.group(3) not in MERGE_KINDS: raise SystemExit('unhandled merge file: %s' % _n)
    if _m.group(1) and _m.group(3) in ('CIV4ImprovementInfos', 'CIV4BuildInfos') and _m.group(2) in ROUND10: pass   # round 10: live improvements and builds re-tagged / retuned (build_r10.py)
    elif _m.group(1) and _m.group(3) != 'CIV4UnitInfos' and _m.group(2) not in ('TX', 'DA'): raise SystemExit('unhandled merge file (only TX and DA re-home buildings and resources): %s' % _n)
    files_seen[_f] = _m.group(3)
files_read = set()
def hz_files(pattern):
    """The module files matching a glob pattern, in name order; each is marked as read."""
    fs = hz_glob(pattern)
    files_read.update(fs)
    return fs

refs = json.load(open(os.path.join(DEV, 'tools', 'hz_refs.json'), encoding='utf-8'))
TECHS = refs['techs']; RB = refs['buildings']; ERAS = refs['eras']
ERA_NAME = {'C2C_ERA_PREHISTORIC': 'Prehistoric', 'C2C_ERA_ANCIENT': 'Ancient', 'C2C_ERA_CLASSICAL': 'Classical',
            'C2C_ERA_MEDIEVAL': 'Medieval', 'C2C_ERA_RENAISSANCE': 'Renaissance', 'C2C_ERA_INDUSTRIAL': 'Industrial',
            'C2C_ERA_ATOMIC': 'Atomic', 'C2C_ERA_INFORMATION': 'Information', 'C2C_ERA_NANOTECH': 'Nanotech',
            'C2C_ERA_TRANSHUMAN': 'Transhuman', 'C2C_ERA_GALACTIC': 'Stellar'}

# ---------------------------------------------------------------- text
TXT = {}
for f in multi_glob(TX_DIRS, '*.xml'):
    s = open(f, encoding='utf-8').read()
    for k, v in re.findall(r'<Tag>(.*?)</Tag>\s*<English>(.*?)</English>', s, re.S):
        TXT[k] = html.unescape(v.strip())

# ---------------------------------------------------------------- round 7: technologies and names (build_r7.py)
R7_NAMES = {}   # Type -> display name: the round's technologies, civics and civic categories
R8_NAMES = {}   # round 8 (build_r8.early, called before the buildings are read): every Type a round-8 file names itself
sys.path.insert(0, HERE)
import build_r7
build_r7.early(globals())
import build_r8

ICON_WORD ={'RESEARCH': 'research', 'PRODUCTION': 'production', 'HAPPY': 'happiness', 'HEALTHY': 'health',
             'CULTURE': 'culture', 'FOOD': 'food', 'GOLD': 'gold', 'ESPIONAGE': 'espionage', 'COMMERCE': 'commerce'}

def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'\[LINK=[^\]]*\]', '', t).replace('[\\LINK]', '')
    t = re.sub(r'\[COLOR_[A-Z_]+\]', '', t).replace('[\\COLOR_REVERT]', '')
    t = t.replace('[BOLD]', '<b>').replace('[\\BOLD]', '</b>').replace('[SPACE]', ' ')
    t = re.sub(r'\[ICON_([A-Z]+)\]', lambda m: ICON_WORD.get(m.group(1), m.group(1).lower()), t)
    t = t.replace('%s2_city', '<i>the city</i>').replace('%s1_civ_adjective', '<i>(your)</i>').replace('%s5_building', '<i>the building</i>')
    t = t.replace('%s4_civ_adjective', '<i>(foreign)</i>')
    left = re.findall(r'\[[A-Z_\\]+[=:\]]', t) + re.findall(r'%[sd]\d', t)
    if left: raise SystemExit('unhandled markup %r in %r' % (left, t[:120]))
    return t.strip()

def rich(t):
    """Civ4 pedia markup -> small HTML."""
    out = []; ul = []
    def flush():
        if ul:
            out.append('<ul>' + ''.join('<li>%s</li>' % x for x in ul) + '</ul>'); del ul[:]
    t = re.sub(r'\[PARAGRAPH:\d+\]', '[NEWLINE]', t)
    for line in t.split('[NEWLINE]'):
        line = line.strip()
        if not line: continue
        # round 7 (guide pages of TY): "[SPACE][SPACE][ICON_BULLET]" is a bullet under the bullet before it
        m = re.match(r'^((?:\[SPACE\])+)\[ICON_BULLET\]', line)
        if m:
            ul.append('<span class="sub">%s</span>' % inline(line[m.end():])); continue
        if line.startswith('[ICON_BULLET]'):
            ul.append(inline(line[len('[ICON_BULLET]'):])); continue
        flush()
        m = re.match(r'^\[BOLD\](.*?)\[\\BOLD\]$', line)
        if m and '[BOLD]' not in m.group(1): out.append('<h4>%s</h4>' % inline(m.group(1)))
        else: out.append('<p>%s</p>' % inline(line))
    flush()
    return ''.join(out)

# ---------------------------------------------------------------- names of things outside the pack
def pretty(t):
    w = t.split('_', 1)[1].replace('_', ' ').title()
    return w
NAME_OVERRIDE = {
    'MAPCATEGORY_EARTH': 'Earth', 'MAPCATEGORY_CISLUNAR': 'Cislunar space', 'MAPCATEGORY_LUNAR': 'Luna',
    'MAPCATEGORY_MARTIAN': 'Mars', 'MAPCATEGORY_VENUSIAN': 'Venus', 'MAPCATEGORY_JOVIAN': 'Jupiter and Saturn systems',
    'MAPCATEGORY_TITANIC': 'Titan', 'MAPCATEGORY_SOLAR_SYSTEM': 'Deep space',
    'TERRAIN_INNER_SOLAR_SYSTEM': 'Inner system space', 'TERRAIN_HILL': 'Hills', 'TERRAIN_PEAK': 'Peak',
    'TERRAIN_CISLUNAR_SPACE': 'Cislunar space', 'TERRAIN_OUTER_SOLAR_SYSTEM': 'Outer system space',
    'TERRAIN_TRANSNEPTUNIAN_SPACE': 'Trans-Neptunian space',
    'DOMAIN_AIR': 'air', 'DOMAIN_LAND': 'land', 'DOMAIN_SEA': 'sea', 'DOMAIN_IMMOBILE': 'immobile',
    'PROPERTY_AIR_POLLUTION': 'air pollution', 'PROPERTY_WATER_POLLUTION': 'water pollution', 'PROPERTY_CRIME': 'crime',
    'PROPERTY_DISEASE': 'disease', 'PROPERTY_EDUCATION': 'education', 'PROPERTY_FLAMMABILITY': 'flammability',
    'PROPERTY_TOURISM': 'tourism',
    'SPECIALIST_GREAT_SCIENTIST': 'Great Scientist', 'UNIT_WARGALLEY': 'War Galley', 'UNIT_UBOAT': 'U-Boat', 'UNITCOMBAT_ARMOR_MODERN': 'Modern Armor',
}
UC = {'Recons': 'Recon', 'Hunters': 'Hunter', 'Gunpowders': 'Gunpowder', 'Siege Weapons': 'Siege', 'Stealths': 'Stealth',
      'Dreadnoughts': 'Dreadnought', 'Submarines': 'Submarine', 'Heals As (Naval)': 'Naval', 'Traders': 'Trade', 'Robots': 'Robot',
      'Mounteds': 'Mounted', 'Health Cares': 'Health Care', 'Entertainers': 'Entertainer', 'Spies': 'Spy', 'Workers': 'Worker',
      'Settlers': 'Settler'}
def ucname(t):
    n = name(t); return UC.get(n, n)
KINDS_RE = r'(BONUS|UNIT|SPECIALIST|PROMOTION|FEATURE|TERRAIN|UNITCOMBAT|IMPROVEMENT|CIVIC|RELIGION|TRAIT|CIVILIZATION|MISSION|OUTCOME|MAPCATEGORY|WORLDSIZE)_[A-Z0-9_]+'
need = set()
# round 6: names that HzAtlas.py states (the world sizes of the Earth quota, the vegetation a reserve may clear)
if ATLAS: need.update(list(ATLAS['EARTH_QUOTA']) + list(ATLAS['EARTH_ALL_SIZES']) + list(ATLAS['RESERVE_VEGETATION']))
for f in hz_glob('*.xml'):
    if 'ArtDefines' in f: continue
    for e in ET.parse(f).iter():
        t = val(e)
        if re.match('^' + KINDS_RE + '$', t) and '_HZ_' not in t:
            need.add(t)
        # the seed ships and liners name their terrains inside embedded Python, as 'TERRAIN_'+t for t in [...]
        if strip(e.tag) == 'Python':
            for lst in re.findall(r"'TERRAIN_'\s*\+\s*t\s+for\s+t\s+in\s+\[(.*?)\]", t):
                need.update('TERRAIN_' + x for x in re.findall(r"'([A-Z_]+)'", lst))
            # round 4: the troupes name the specialist they leave behind as a quoted Type ('SPECIALIST_ARTIST')
            need.update(x for x in re.findall(r"'([A-Z][A-Z0-9]*_[A-Z0-9_]+)'", t) if re.match('^' + KINDS_RE + '$', x) and '_HZ_' not in x)
desc_key = {}
pat = re.compile(r'<Type>(' + '|'.join(sorted(need)) + r')</Type>(.{0,1500}?)<Description>(TXT_KEY_[A-Za-z0-9_]+)</Description>', re.S)
INFO_FILES = ('bonusinfo', 'unitinfo', 'specialistinfo', 'promotioninfo', 'featureinfo', 'terraininfo', 'unitcombatinfo',
              'improvementinfo', 'civicinfo', 'religioninfo', 'traitinfo', 'civilizationinfo', 'missioninfo', 'outcomeinfo',
              'mapcategoryinfo', 'worldinfo')

# Entries of the mod outside the pack that the page states facts about (the workers that gain builds, the outcome a
# mission uses). Only the core XML and the module folders the game really loads are searched.
_mlf = ET.parse(os.path.join(A, 'Modules', 'MLF_CIV4ModularLoadingControls.xml')).getroot()
LOADED = [val(dict(kids(m))['Directory']) for m in _mlf.iter() if strip(m.tag) == 'Module' and val(dict(kids(m))['bLoad']) == '1']
if 'Horizons' not in LOADED: raise SystemExit('the module load file does not load Horizons')
_live_cache = {}
def live_info(hint, T):
    """The one definition of Type T in the loaded files whose name contains hint, as {tag: element}."""
    if (hint, T) in _live_cache: return _live_cache[(hint, T)]
    found = []
    for root in [os.path.join(A, 'XML')] + [os.path.join(A, 'Modules', d) for d in LOADED if d != 'Horizons']:
        for dp, dn, fn in os.walk(root):
            if 'GameText' in dp: continue
            for n in sorted(fn):
                if hint not in n.lower() or not n.lower().endswith('.xml'): continue
                s = open(os.path.join(dp, n), encoding='utf-8', errors='replace').read()
                for m in re.finditer(r'<(\w+)>\s*<Type>%s</Type>.*?</\1>' % re.escape(T), s, re.S):
                    found.append((os.path.join(dp, n), ET.fromstring(re.sub(r'<!--.*?-->', '', m.group(0), flags=re.S))))
    if len(found) != 1:
        raise SystemExit('%d definitions of %s in the loaded %s files (expected one): %s' % (len(found), T, hint, [f for f, e in found]))
    _live_cache[(hint, T)] = dict(kids(found[0][1]))
    return _live_cache[(hint, T)]
for root in ('XML', 'Modules'):
    for dp, dn, fn in os.walk(os.path.join(A, root)):
        if 'GameText' in dp or 'Horizons' in dp: continue
        for n in fn:
            if not n.lower().endswith('.xml'): continue
            low = n.lower()
            if not any(k in low for k in INFO_FILES): continue
            try: s = open(os.path.join(dp, n), encoding='utf-8', errors='replace').read()
            except OSError: continue
            for m in pat.finditer(s):
                if '<Type>' in m.group(2): continue
                desc_key.setdefault(m.group(1), m.group(3))
# A second pass for the Types the first one missed: some entries hold more than 1500 characters before their Description
# (the great people: UNIT_SCIENTIST lists hundreds of UniqueNames first). It reads on to the entry's own Description, and
# never past the next <Type>. Types the first pass resolved keep exactly the names they had.
_late = sorted(need - set(desc_key))
if _late:
    pat2 = re.compile(r'<Type>(' + '|'.join(_late) + r')</Type>')
    for root in ('XML', 'Modules'):
        for dp, dn, fn in os.walk(os.path.join(A, root)):
            if 'GameText' in dp or 'Horizons' in dp: continue
            for n in fn:
                low = n.lower()
                if not low.endswith('.xml') or not any(k in low for k in INFO_FILES): continue
                try: s = open(os.path.join(dp, n), encoding='utf-8', errors='replace').read()
                except OSError: continue
                for m in pat2.finditer(s):
                    nd, nt = s.find('<Description>', m.end()), s.find('<Type>', m.end())
                    if nd < 0 or (0 <= nt < nd): continue
                    m2 = re.match(r'<Description>(TXT_KEY_[A-Za-z0-9_]+)</Description>', s[nd:nd + 200])
                    if m2: desc_key.setdefault(m.group(1), m2.group(1))
# traits: the negative flag comes from the core trait file
TRAIT = {}
for e in ET.parse(os.path.join(A, 'XML', 'Civilizations', 'CIV4TraitInfos.xml')).getroot().iter():
    if strip(e.tag) != 'TraitInfo': continue
    d = dict(kids(e)); T = val(d['Type'])
    if T in need:
        TRAIT[T] = {'neg': 'bNegativeTrait' in d and val(d['bNegativeTrait']) == '1'}
# ---------------------------------------------------------------- game constants that round-4 lines rely on
# TEMP_HAPPY: the happiness a running happiness timer gives (CvCity: +TEMP_HAPPY while the timer is above 0); events with
# iHappyTurns and the troupes' festival both use it. ADAPT_DEFAULT: the adaption of the troupes' outcome amounts
# (IntExprAdapt -> CvGameObject::adaptValueToGame: times the percent that the game speed, the world size and the
# handicap define for that ID). The page says "scaled by game speed", which is true only while the ID is defined for
# game speeds alone and equals each speed's iSpeedPercent; Normal speed must be 100 percent for "at Normal speed".
def loaded_xml(hint):
    for root in [os.path.join(A, 'XML')] + [os.path.join(A, 'Modules', d) for d in LOADED]:
        for dp, dn, fn in os.walk(root):
            if 'GameText' in dp: continue
            for n in sorted(fn):
                if hint in n.lower() and n.lower().endswith('.xml'): yield os.path.join(dp, n)
def nocomment(p): return re.sub(r'<!--.*?-->', '', open(p, encoding='utf-8', errors='replace').read(), flags=re.S)
_th = [int(x) for p in loaded_xml('globaldefines') for x in re.findall(r'<DefineName>TEMP_HAPPY</DefineName>\s*<iDefineIntVal>(-?\d+)</iDefineIntVal>', nocomment(p))]
if len(_th) != 1: raise SystemExit('%d definitions of TEMP_HAPPY in the loaded files (expected one)' % len(_th))
TEMP_HAPPY = _th[0]
SPEEDS = {}
for _hint in ('gamespeedinfo', 'worldinfo', 'handicapinfo'):
    for _p in loaded_xml(_hint):
        for _m in re.finditer(r'<(GameSpeedInfo|WorldInfo|HandicapInfo)>(.*?)</\1>', nocomment(_p), re.S):
            _T = re.search(r'<Type>(\w+)</Type>', _m.group(2)).group(1)
            _v = re.findall(r'<ID>ADAPT_DEFAULT</ID>\s*<iValue>(-?\d+)</iValue>', _m.group(2))
            if _m.group(1) != 'GameSpeedInfo':
                if _v: raise SystemExit('%s defines ADAPT_DEFAULT: outcome amounts would scale with it too, and the page says "scaled by game speed"' % _T)
                continue
            _sp = int(re.search(r'<iSpeedPercent>(\d+)</iSpeedPercent>', _m.group(2)).group(1))
            if _v != [str(_sp)]: raise SystemExit('ADAPT_DEFAULT of %s is %s, not its speed percent %d' % (_T, _v, _sp))
            SPEEDS[_T] = _sp
if SPEEDS.get('GAMESPEED_NORMAL') != 100: raise SystemExit('Normal game speed is not 100 percent: the amounts "at Normal speed" need new words')

wanted = set(desc_key.values())
ext_txt = {}
tpat = re.compile(r'<Tag>(' + '|'.join(sorted(wanted)) + r')</Tag>\s*<English>(.*?)</English>', re.S) if wanted else None
for dp, dn, fn in os.walk(os.path.join(A, 'XML', 'GameText')):
    for n in fn:
        if not n.lower().endswith('.xml'): continue
        s = open(os.path.join(dp, n), encoding='utf-8', errors='replace').read()
        for m in tpat.finditer(s):
            v = m.group(2)
            if '<Text>' in v: v = re.search(r'<Text>(.*?)</Text>', v, re.S).group(1)
            ext_txt.setdefault(m.group(1), html.unescape(v.strip()))
unresolved = []
def name(t):
    if t in NAME_OVERRIDE: return NAME_OVERRIDE[t]
    if t in R7_NAMES: return R7_NAMES[t]
    if t in R8_NAMES: return R8_NAMES[t]
    if t.startswith('TECH_'):
        return TECHS[t]['desc']
    if t.startswith('BUILDING_'):
        if t in HZB: return HZB[t]
        if t in RB and RB[t].get('name'): return RB[t]['name']
        unresolved.append(t); return pretty(t)
    if t.startswith(('BONUS_HZ_', 'UNIT_HZ_', 'LEADER_HZ_', 'CIVILIZATION_HZ_', 'PROJECT_HZ_', 'IMPROVEMENT_HZ_', 'MISSION_HZ_', 'OUTCOME_HZ_')):
        return TXT['TXT_KEY_' + t]
    if t.startswith('FEATURE_PLATY_HZ_'):   # round 6: the natural wonders (FEATURE_PLATY_HZ_NW_X -> TXT_KEY_FEATURE_HZ_NW_X)
        return TXT['TXT_KEY_FEATURE_' + t[len('FEATURE_PLATY_'):]]
    k = desc_key.get(t)
    if k and k in ext_txt:
        v = ext_txt[k].split(':')[0]
        v = re.sub(r'\[[^\]]*\]', '', v).strip()
        if v: return v
    unresolved.append(t)
    return pretty(t)

# ---------------------------------------------------------------- art
# Pictures are looked up by id. The id comes from the manifest by Type; a Type the manifest does not know yet takes the
# id from the art request tables (hz_ + lower-case name after _HZ_). A picture counts only if its file exists, so the
# page omits pictures that are still being painted and picks them up when the scripts run again.
man = json.load(open(os.path.join(PROD, 'manifest.json'), encoding='utf-8'))
ART = {e['type']: e for e in man if e.get('type')}
REQ_IDS = collections.defaultdict(set)   # id -> kinds requested in the art tables
for f in sorted(glob.glob(os.path.join(STAGING, '*', 'art_requests_*.tsv')) + glob.glob(os.path.join(STAGING, '*', 'art_[A-Z][A-Z].tsv'))):
    # not every table has a header line (OH has none): a row counts if its first field is a picture id
    for line in open(f, encoding='utf-8').read().splitlines():
        p = line.split('\t')
        if len(p) >= 2 and p[0].startswith('hz_'): REQ_IDS[p[0]].add(p[1])
# Round 6: an alias row ("= hz_nw_<name>" as its subject) is never painted; the art tools use the target's picture (the
# Wonder of Nature buildings show their wonder's icon; the stories of AV / AW the centred square of the wonder's painting).
ALIAS = {e['id']: e['alias'] for e in man if e.get('alias')}
def art_id(T):
    if T in ART: return ART[T]['id']
    return 'hz_' + T.split('_HZ_', 1)[1].lower() if '_HZ_' in T else None
ART_DIR = {'icon': 'icon', 'splash': 'splash', 'event': 'event', 'portrait': 'portrait', 'flag': 'flag'}
ART_EXT = {}
def has_art(aid, kind):
    if aid and kind in ALIAS.get(aid, {}):   # an event alias points at a painting (splash) of the wonder
        t = ALIAS[aid][kind]
        return any(os.path.exists(os.path.join(PROD, ART_DIR[k], t + '.png')) for k in ((kind, 'splash') if kind == 'event' else (kind,)))
    return bool(aid) and os.path.exists(os.path.join(PROD, ART_DIR[kind], aid + '.png'))
art_want = collections.defaultdict(set)   # kind -> ids the pack asks for (to report found / missing)
icon_order = [e['id'] for e in man if e.get('icon')]
for i in sorted(REQ_IDS):
    if 'icon' in REQ_IDS[i] and i not in icon_order: icon_order.append(i)
for i in icon_order: art_want['icon'].add(i)
icon_ids = [i for i in icon_order if 'icon' not in ALIAS.get(i, {}) and has_art(i, 'icon')]
ICON_IX = {i: n for n, i in enumerate(icon_ids)}
def ic(aid): return ICON_IX.get(ALIAS.get(aid, {}).get('icon', aid), -1)
def splash(aid):
    if not aid: return None
    art_want['splash'].add(aid)
    return aid if has_art(aid, 'splash') else None

# ---------------------------------------------------------------- the game's own help text
CP1252_EXTRA = set(bytes(range(0x80, 0xA0)).decode('cp1252', errors='ignore'))
def is_glyph(ch): return ord(ch) > 0xFF and ch not in CP1252_EXTRA
if not os.path.exists(DUMP_PATH):
    raise SystemExit('%s is missing: it is written by a test run of the game (bench.py ... ctl:dump=...)' % DUMP_PATH)
DUMP = {}; LEGEND = {}; DUMP_KINDS = collections.Counter()
DUMP_ROW_KINDS = ('building', 'unit', 'project', 'bonus', 'leader', 'civ', 'feature')   # feature: round 6, if the game writes them
for line in open(DUMP_PATH, encoding='utf-8'):
    line = line.rstrip('\r\n')
    if not line.strip(): continue
    f = line.split('\t')
    if len(f) >= 4 and f[0] in DUMP_ROW_KINDS:
        DUMP[f[1]] = '\t'.join(f[3:]); DUMP_KINDS[f[0]] += 1
    elif len(f) == 3 and f[0] in DUMP_ROW_KINDS:
        DUMP[f[1]] = ''; DUMP_KINDS[f[0]] += 1          # an item the game has no help text for (its row ends after the name)
    elif len(f) >= 4:
        raise SystemExit('unhandled kind of row in the help dump: %r' % f[0])
    elif len(f) == 3:
        sym, cp, nm = f[0], f[1].strip(), f[2].strip()
        ch = sym if len(sym) == 1 else None
        if ch is None:
            m = re.match(r'^(?:U\+|0x|0X)([0-9A-Fa-f]+)$', cp)
            if m: ch = chr(int(m.group(1), 16))
            elif cp.isdigit(): ch = chr(int(cp))
        if ch and nm: LEGEND.setdefault(ch, []).append(nm)
# Round 7: the game's help text of the technologies and civics, written by the same game run into a file of its own
# (kinds tech and civic only; the same row format). Every row must be for an installed round-7 technology or civic, and
# every one of those must have a row (checked in build_r7.py and at the end, like every other row).
DUMP_PATH_TC = os.path.join(HERE, 'help_dump_techs_civics.tsv')
# Round 8: the same game run writes help_dump_more.tsv (catalog\dump_r8.py, a scenario of the bench hook): the technologies
# and civics of rounds 7 and 8 and the kinds the hook does not know - promotions, unit combats, religions, corporations,
# specialists, improvements, routes, heritage - plus "symbol" rows for the corporations' font characters. Once it exists it
# replaces round 7's file of technologies and civics.
DUMP_PATH_MORE = os.path.join(HERE, 'help_dump_more.tsv')
MORE_KINDS = ('tech', 'civic', 'promotion', 'unitcombat', 'religion', 'corporation', 'specialist', 'improvement', 'route', 'heritage')
for _p, _kinds in ((DUMP_PATH_MORE, MORE_KINDS),) if os.path.exists(DUMP_PATH_MORE) else ((DUMP_PATH_TC, ('tech', 'civic')),) if os.path.exists(DUMP_PATH_TC) else ():
    for line in open(_p, encoding='utf-8'):
        line = line.rstrip('\r\n')
        if not line.strip(): continue
        f = line.split('\t')
        if len(f) == 3 and f[0] == 'symbol' and _p == DUMP_PATH_MORE:
            LEGEND.setdefault(chr(int(f[1])), []).append(f[2].strip()); continue
        if len(f) < 3 or f[0] not in _kinds: raise SystemExit('unhandled row in %s: %r' % (os.path.basename(_p), line[:80]))
        if f[1] in DUMP: raise SystemExit('%s has a row in both help dumps' % f[1])
        DUMP[f[1]] = '\t'.join(f[3:]) if len(f) >= 4 else ''; DUMP_KINDS[f[0]] += 1
# A code point that only names resources (several resources share one glyph) is dropped: the game prints the
# resource's name beside it anyway. Any other legend entry becomes a small word label.
# round 8: a corporation's character too (the game prints its name beside it)
LEGEND = {ch: (None if all(n.startswith(('BONUS_', 'RELIGION_', 'CORPORATION_')) and n != 'RELIGION_CHAR' for n in ns) else ns[0]) for ch, ns in LEGEND.items()}
# The legend written by the game has no entry for the invisibility symbols. One is used by the pack: the Survey Party
# (SeeInvisible INVISIBLE_CAMOUFLAGE) shows it after "Can See".
LEGEND.setdefault(chr(0x211), 'INVISIBLE_CAMOUFLAGE')
GLYPH_INFERRED = {}   # glyphs the legend lacks, worked out from building properties (filled after the buildings are read)
firsts = collections.Counter()
for t in DUMP.values():
    for l in t.split('\\n'):
        l = l.lstrip()
        if l and is_glyph(l[0]): firsts[l[0]] += 1
BULLET = next((c for c, n in LEGEND.items() if n and 'BULLET' in n.upper()), None) or (firsts.most_common(1)[0][0] if firsts else None)
GLYPH_WORD = {'GOLD': 'gold', 'RESEARCH': 'research', 'CULTURE': 'culture', 'ESPIONAGE': 'espionage', 'FOOD': 'food',
              'PRODUCTION': 'production', 'COMMERCE': 'commerce', 'HAPPY': 'happiness', 'UNHAPPY': 'unhappiness',
              'HEALTHY': 'health', 'UNHEALTHY': 'unhealthiness', 'POWER': 'power', 'TRADE': 'trade', 'GREATPEOPLE': 'Great People',
              'GREAT_PEOPLE': 'Great People', 'GREAT_GENERAL': 'Great General', 'STRENGTH': 'strength', 'MOVES': 'moves',
              'ANGRY_POP': 'angry citizens', 'OCCUPATION': 'occupation', 'DEFENSE': 'defence', 'RELIGION': 'religion',
              'BAD_GOLD': 'gold loss', 'BAD_FOOD': 'food loss', 'EATEN_FOOD': 'food eaten', 'CITIZEN': 'citizen',
              'STAR': 'star', 'SILVER_STAR': 'star', 'WAR': 'war', 'PEACE': 'peace', 'MAP': 'map', 'AIRPORT': 'airport'}
def glyph_word(nm):
    if nm in NAME_OVERRIDE: return NAME_OVERRIDE[nm]          # the property symbols: crime, tourism ...
    if nm in R8_NAMES: return R8_NAMES[nm]                    # round 8: Preparedness
    if nm == 'INVISIBLE_CAMOUFLAGE': return 'camouflaged units'
    k = re.sub(r'^(ICON_|FONTSYM_|SYMBOL_|GLYPH_|YIELD_|COMMERCE_)', '', nm.strip().upper().replace(' ', '_'))
    k = re.sub(r'_CHAR$', '', k)
    return GLYPH_WORD.get(k) or k.lower().replace('_', ' ')
def glyph_label(ch):
    if ch == BULLET: return None
    if ch in GLYPH_INFERRED: return GLYPH_INFERRED[ch]
    if LEGEND.get(ch): return glyph_word(LEGEND[ch])
    return None
glyph_seen = collections.Counter(); glyph_dropped = collections.Counter()
HZ_JUMP_IDS = set()   # Types that have a card of their own on the page (buildings, units, tile improvements); filled before any game text is converted
def colour_class(r, g, b):
    if r > 200 and g < 150: return 'warn'
    if r > 200 and g > 200 and b < 100: return 'warn'
    if g > 200 and b > 200 and r < 150: return 'key'
    if g > 200 and r < 180 and b < 100: return 'good'
    return ''
LINK_RE = re.compile(r"<link=('?)([A-Za-z0-9_]+)\1>((?:(?!<link=|</link>).)*)</link>", re.S)
COLOR_RE = re.compile(r'<color=(\d+),(\d+),(\d+),\d+>((?:(?!<color=|</color>).)*)</color>', re.S)
def game_line(s):
    """One line of the game's markup -> clean HTML (links to pack buildings, units and improvements become in-page jumps)."""
    s = re.sub(r'</link>(?=[A-Za-z])', '</link> ', s)   # the game omits the space in "Camel</link>Resources"
    while True:
        s2 = LINK_RE.sub(lambda m: ('\x01%s\x02%s\x03' % (m.group(2), m.group(3))) if m.group(2) in HZ_JUMP_IDS and '\x01' not in m.group(3) else m.group(3), s)
        if s2 == s: break
        s = s2
    while True:
        s2 = COLOR_RE.sub(lambda m: ('\x04%s\x05%s\x06' % (colour_class(int(m.group(1)), int(m.group(2)), int(m.group(3))), m.group(4))), s)
        if s2 == s: break
        s = s2
    s = re.sub(r'</?(link|color)[^>]*>', '', s)
    out = []
    for ch in s:
        if ch in LEGEND or is_glyph(ch):
            glyph_seen[ch] += 1
            w = glyph_label(ch)
            if w: out.append(' \x07%s\x08 ' % w)
            else:
                if ch != BULLET and ch not in LEGEND: glyph_dropped[ch] += 1
                out.append(' ')
        else: out.append(ch)
    s = ''.join(out)
    s = re.sub(r'\((\d+)/(\d+) Total\)', lambda m: '(%s in total)' % m.group(2), s)   # drop the test player's progress
    s = re.sub(r'\(Have \d+\)', '', s)
    s = re.sub(r'\(\s*\)', '', s)
    s = re.sub(r'[ \t]+', ' ', s)
    s = re.sub(r' ([%,.:;)])', r'\1', s).replace('( ', '(')
    s = html.escape(s.strip(), quote=False)
    s = re.sub(r'\x01([A-Za-z0-9_]+)\x02(.*?)\x03', r'<button type="button" class="linkbtn" data-goto="\1">\2</button>', s, flags=re.S)
    while '\x04' in s:
        s2 = re.sub(r'\x04(\w*)\x05([^\x04]*?)\x06', lambda m: ('<span class="g-%s">%s</span>' % (m.group(1), m.group(2))) if m.group(1) else m.group(2), s)
        if s2 == s: s = s.replace('\x04', '').replace('\x05', '').replace('\x06', ''); break
        s = s2
    s = re.sub(r'\x07(.*?)\x08', r'<span class="gl">\1</span>', s)
    s = re.sub(r'<span class="g-\w+">\s*</span>', '', s)
    return s.strip()
def is_heading(raw):
    m = re.match(r'^\s*<color=(\d+),(\d+),(\d+),\d+>([^<]*)</color>\s*$', raw)
    return m and colour_class(int(m.group(1)), int(m.group(2)), int(m.group(3))) in ('good', 'key')
def game_items(text, drop_title=None):
    items = []; head_next = False
    for raw in text.split('\\n'):
        if not raw.strip(): continue
        if re.fullmatch(r'=+', raw.strip()): head_next = True; continue
        st = raw.lstrip()
        bullet = bool(BULLET) and st[:1] == BULLET
        body = st[1:] if bullet else raw
        h = game_line(body)
        if not h: continue
        plain = html.unescape(re.sub(r'<[^>]+>', '', h))
        if drop_title and plain == drop_title: continue
        cls = 'gh' if (not bullet and (head_next or is_heading(raw))) else ('' if bullet else 'nb')
        head_next = False
        items.append((cls, h))
    return items
def items_html(items):
    return '<ul class="game">' + ''.join('<li%s>%s</li>' % (' class="%s"' % c if c else '', h) for c, h in items) + '</ul>' if items else ''
def game_html(T, drop_title=None):
    if T not in DUMP: return None
    return items_html(game_items(DUMP[T], drop_title))
def plain_of(h): return html.unescape(re.sub(r'<[^>]+>', ' ', h or ''))
def sections(T):
    """Split a dump text into (heading, html) sections at its heading lines (leader traits, civ summary)."""
    out = []; cur = None; buf = []
    for c, h in game_items(DUMP.get(T, '')):
        if c == 'gh':
            if cur is not None or buf: out.append((cur, items_html(buf)))
            cur = html.unescape(re.sub(r'<[^>]+>', '', h)); buf = []
        else: buf.append((c, h))
    if cur is not None or buf: out.append((cur, items_html(buf)))
    return out
dump_used = set()

# ---------------------------------------------------------------- round 8: technologies and names (build_r8.py)
build_r8.early(globals())

# ---------------------------------------------------------------- buildings
YN = ['food', 'production', 'commerce']
CN = ['gold', 'research', 'culture', 'espionage']
def sg(n, suffix=''):
    return ('+' + format(n, ',') if n > 0 else '−' + format(-n, ',')) + suffix
def sgf(x):
    """Signed number that may have decimals: +1.5, −0.5, +10,000."""
    if x == int(x): return sg(int(x))
    return ('+%g' % x) if x > 0 else ('−%g' % -x)
def arr(e, tag='iYield'):
    return [int(val(c)) for t, c in kids(e)]
def fmt_arr(vals, names, pct=False, div=1):
    out = []
    for v, n in zip(vals, names):
        if v:
            s = sgf(v / float(div)) if div != 1 else sg(v)
            out.append('%s%s %s' % (s, '%' if pct else '', n))
    return ', '.join(out)
def only_child(e, tag, T, what):
    """The single child of e, which must be <tag>; anything else stops the run."""
    ch = list(e)
    if len(ch) != 1 or strip(ch[0].tag) != tag: raise SystemExit('unhandled %s in %s (expected one <%s>)' % (what, T, tag))
    return ch[0]
def population_term(e, T, what):
    """<AttributeType>ATTRIBUTE_POPULATION</AttributeType><Constant>N</Constant> inside e -> N."""
    parts = kids(e)
    if sorted(t for t, c in parts) != ['AttributeType', 'Constant'] or val(dict(parts)['AttributeType']) != 'ATTRIBUTE_POPULATION':
        raise SystemExit('unhandled %s in %s (expected the city population and a constant)' % (what, T))
    return int(val(dict(parts)['Constant']))
def gp_name(u):
    n = name(u)
    return n if n.lower().startswith('great') else 'Great ' + n
def raise_(e): raise e

SKIP = set('Type Description Civilopedia Strategy Advisor ArtDefineTag MovieDefineTag ConstructSound Flavors iAsset iPower '
           'fVisibilityPriority iConquestProb iCostSizeModifier iCostCountModifier iCostMaterialsModifier '
           'iCostComplexityModifier GreatPeopleUnitType iMinAreaSize iMaxGlobalInstances iMaxPlayerInstances '
           'PrereqTech iCost ObsoleteTech MapCategoryTypes'.split())

def one_building(b, batch):
    d = collections.OrderedDict(kids(b))
    T = val(d['Type'])
    eff = []; req = []; notes = []
    extra = []   # effects the game's help text does not mention at all; the page shows them beside the game's list
    nums = {}    # numbers behind the per-citizen mechanics of round 3; the page's Orbital megacities summary reads them
    gpu = val(d['GreatPeopleUnitType']) if 'GreatPeopleUnitType' in d else None
    helptext = None   # round 8: the author's help line, where the entry has one
    noscale = 'bForceNoPrereqScaling' in d and val(d['bForceNoPrereqScaling']) == '1'
    if 'bForceNoPrereqScaling' in d and 'PrereqAmountBuildings' not in d:
        raise SystemExit('bForceNoPrereqScaling without PrereqAmountBuildings in %s' % T)
    def R(text, needles=None, always=False):
        req.append((text, [n.lower() for n in (needles or [])], always))
    for tag, e in d.items():
        v = val(e)
        if tag in SKIP: continue
        iv = int(v) if re.match(r'^-?\d+$', v) else None
        if tag == 'YieldChanges': eff.append(fmt_arr(arr(e), YN))
        elif tag == 'YieldPerPopChanges':      # hundredths per citizen; not raised by percentage modifiers
            for n_, yn in zip(arr(e), YN):
                if n_:
                    eff.append('%s %s per citizen of this city' % (sgf(n_ / 100.0), yn)); nums.setdefault('pp', {})[yn] = n_ / 100.0
        elif tag == 'CommercePerPopChanges':   # hundredths per citizen; raised by the city's commerce modifiers
            for n_, cn in zip(arr(e), CN):
                if n_:
                    eff.append('%s %s per citizen of this city' % (sgf(n_ / 100.0), cn)); nums.setdefault('pp', {})[cn] = n_ / 100.0
        elif tag == 'TechYieldChanges':        # hundredths: 50000 = +500
            for c in e:
                x = dict(kids(c))
                if set(x) != {'PrereqTech', 'TechYield'}: raise SystemExit('unhandled TechYieldChange in %s' % T)
                ys = arr(x['TechYield'])
                if len(ys) > 3 or any(y % 100 for y in ys): raise SystemExit('unhandled TechYield values %s in %s' % (ys, T))
                tk = val(x['PrereqTech'])
                eff.append('%s once %s is known' % (fmt_arr(ys, YN, div=100), name(tk)))
                nums.setdefault('techy', []).append({'tech': name(tk), 'tx': TECHS[tk]['x'], 'y': ([y // 100 for y in ys] + [0, 0, 0])[:3]})
        elif tag == 'NewCityFree':
            has = dict(kids(only_child(e, 'Has', T, 'NewCityFree')))
            if sorted(has) != ['GOMType', 'ID'] or val(has['GOMType']) != 'GOM_TECH':
                raise SystemExit('unhandled NewCityFree condition in %s' % T)
            # CvPlayer::found hands the building out through canConstruct(..., bIgnoreBuildings = true): what the building
            # needs INSIDE the city (other buildings, power) is not asked for; place, technology and numbers in the empire
            # are. "Every new city that could build it" is therefore only right while nothing inside the city is asked
            # for, or while all of it is handed out as well (tested once all buildings are read, see NEW CITY GIFTS).
            waived = [k for k in ('PrereqOrBuildings', 'PrereqNotInCityBuildings') if k in d and len(list(d[k]))]
            if 'bPrereqPower' in d and val(d['bPrereqPower']) == '1': waived.append('bPrereqPower')
            if waived:
                raise SystemExit('%s is free in new cities (NewCityFree) and also has %s. The game ignores those when it hands the '
                                 'building out, so "every new city that could build it starts with it" would be wrong: the '
                                 'sentence needs new words in build_data.py' % (T, waived))
            s = 'Once %s is known, every new city that could build it starts with it, free' % name(val(has['ID']))
            eff.append(s); extra.append(s); nums['free'] = name(val(has['ID'])); nums['freex'] = TECHS[val(has['ID'])]['x']
        elif tag == 'ConstructCondition':
            n_ = population_term(only_child(e, 'Greater', T, 'ConstructCondition'), T, 'ConstructCondition')
            # CvCity::canContinueProduction asks canConstruct again every turn, and the condition is part of it: a city
            # that falls to the line or below loses the order. checkBuildings never asks it, so a finished building stays.
            R('More than %d citizens in the city (at least %d) from the start of construction until it is finished; once built it keeps working if the city shrinks' % (n_, n_ + 1), always=True)
            nums['gate'] = n_
        elif tag == 'bForceNoPrereqScaling': pass   # read with PrereqAmountBuildings
        elif tag == 'YieldModifiers': eff.append(fmt_arr(arr(e), YN, True) + ' in this city')
        elif tag == 'GlobalYieldModifiers': eff.append(fmt_arr(arr(e), YN, True) + ' in all cities')
        elif tag == 'CommerceChanges':
            s = fmt_arr(arr(e), CN)
            if s: eff.append(s)
        elif tag == 'CommerceChangeDoubleTimes':
            for x, n in zip(arr(e), CN):
                if x: notes.append('Its %s doubles %s years after it is built' % (n, format(x, ',')))
        elif tag == 'CommerceModifiers': eff.append(fmt_arr(arr(e), CN, True) + ' in this city')
        elif tag == 'GlobalCommerceModifiers': eff.append(fmt_arr(arr(e), CN, True) + ' in all cities')
        elif tag == 'RiverPlotYieldChanges': eff.append(fmt_arr(arr(e), YN) + ' on river plots')
        elif tag == 'GlobalSeaPlotYieldChanges': eff.append(fmt_arr(arr(e), YN) + ' on every worked water plot of all your cities')
        elif tag == 'PlotYieldChanges':
            PLOT_WORD = {'PLOT_OCEAN': 'water', 'PLOT_LAND': 'flat land', 'PLOT_HILLS': 'hill', 'PLOT_PEAK': 'peak'}
            for c in e:
                x = dict(kids(c)); pt = val(x['PlotType'])
                if pt not in PLOT_WORD: raise SystemExit('unhandled PlotType %s in %s' % (pt, T))
                eff.append('%s on every worked %s plot of this city' % (fmt_arr(arr(x['Yields']), YN), PLOT_WORD[pt]))
        elif tag == 'TerrainYieldChanges':
            for c in e:
                x = dict(kids(c)); eff.append('%s on worked %s plots' % (fmt_arr(arr(x['YieldChanges']), YN), name(val(x['TerrainType']))))
        elif tag == 'iHappiness': eff.append(sg(iv) + ' happiness')
        elif tag == 'iHealth': eff.append(sg(iv) + ' health')
        elif tag == 'iGlobalHappiness': eff.append(sg(iv) + ' happiness in all cities')
        elif tag == 'iGlobalHealth': eff.append(sg(iv) + ' health in all cities')
        elif tag == 'iAreaHappiness': eff.append(sg(iv) + ' happiness in all cities on this continent')
        elif tag == 'iAreaHealth': eff.append(sg(iv) + ' health in all cities on this continent')
        elif tag == 'iGlobalPopulationChange': eff.append(sg(iv) + ' population in every city you own when it is built')
        elif tag == 'iHappinessPercentPerPopulation':   # percent of the city's population
            eff.append('%s happiness per 100 citizens of this city' % sg(iv)); nums['hap'] = iv
        elif tag == 'iHealthPercentPerPopulation':
            eff.append('%s health per 100 citizens of this city' % sg(iv)); nums['hea'] = iv
        elif tag == 'iPopulationgrowthratepercentage':
            eff.append('The city needs %d%% %s food to grow' % (abs(iv), 'less' if iv < 0 else 'more'))
        # Both revolution indices are read by the Revolution scripts only (RevUtils.getBuildingsRevIdxLocal for the city the
        # building stands in, getBuildingsCivStabilityIndex for the empire), and RevolutionInit starts those only with the
        # game option GAMEOPTION_UNSUPPORTED_REVOLUTION ("Unsupported - Revolutions"). Without it the tags do nothing.
        elif tag == 'iRevIdxLocal': eff.append(sg(iv) + ' local revolution index in this city (negative is more stable; counts only in games with the Revolutions option)')
        elif tag == 'iGreatPeopleRateChange': eff.append('%s %s point%s per turn' % (sg(iv), gp_name(gpu) if gpu else 'Great Person', '' if abs(iv) == 1 else 's'))
        elif tag == 'iGreatPeopleRateModifier': eff.append(sg(iv, '%') + ' Great Person birth rate in this city')
        elif tag == 'iGlobalGreatPeopleRateModifier': eff.append(sg(iv, '%') + ' Great Person birth rate in all cities')
        elif tag == 'SpecialistCounts':
            for c in e:
                x = dict(kids(c)); eff.append('Can turn %s into %s' % ('1 citizen' if val(x['iSpecialistCount']) == '1' else val(x['iSpecialistCount']) + ' citizens', name(val(x['SpecialistType'])) + 's'))
        elif tag == 'FreeSpecialistCounts':
            for c in e:
                x = dict(kids(c)); n = int(val(x['iFreeSpecialistCount'])); eff.append('%d free %s%s' % (n, name(val(x['SpecialistType'])), 's' if n > 1 else ''))
        elif tag == 'iTradeRoutes': eff.append(sg(iv) + ' trade route' + ('s' if abs(iv) > 1 else ''))
        elif tag == 'iCoastalTradeRoutes': eff.append(sg(iv) + ' trade route%s in all coastal cities' % ('s' if abs(iv) > 1 else ''))
        elif tag == 'iGlobalTradeRoutes': eff.append(sg(iv) + ' trade route%s in all cities' % ('s' if abs(iv) > 1 else ''))
        elif tag == 'iTradeRouteModifier': eff.append(sg(iv, '%') + ' trade route yield')
        elif tag == 'iForeignTradeRouteModifier': eff.append(sg(iv, '%') + ' foreign trade route yield')
        elif tag == 'iMaintenanceModifier': eff.append(sg(iv, '%') + ' city maintenance')
        elif tag == 'iGlobalMaintenanceModifier': eff.append(sg(iv, '%') + ' maintenance in all cities')
        elif tag == 'iWarWearinessModifier': eff.append(sg(iv, '%') + ' war weariness in this city')
        elif tag == 'iGlobalWarWearinessModifier': eff.append(sg(iv, '%') + ' war weariness in all cities')
        elif tag == 'iAnarchyModifier': eff.append(sg(iv, '%') + ' length of anarchy')
        elif tag == 'iDefense': eff.append(sg(iv, '%') + ' city defence')
        elif tag == 'iAllCityDefense': eff.append(sg(iv, '%') + ' defence in all your cities')
        elif tag == 'iBombardDefense': eff.append(sg(iv, '%') + ' resistance to bombardment')
        elif tag == 'iEspionageDefense': eff.append(sg(iv, '%') + ' defence against espionage')
        elif tag == 'iAirModifier': eff.append(sg(iv, '%') + ' damage from air attacks')
        elif tag == 'iNukeModifier': eff.append(sg(iv, '%') + ' damage from nuclear strikes')
        elif tag == 'iLineOfSight': eff.append(sg(iv) + ' line of sight from the city')
        elif tag == 'iAirUnitCapacity': eff.append(sg(iv) + ' air unit capacity')
        elif tag == 'iDCMAirbombMission': notes.append('Air-bombing mission target (class %d)' % iv)
        elif tag == 'iInvestigation': eff.append(sg(iv) + ' investigation (catching criminals)')
        elif tag == 'iFoodKept': eff.append('Keeps %d%% of stored food when the city grows' % iv)
        elif tag == 'iWorkerSpeedModifier': eff.append(sg(iv, '%') + ' worker speed')
        elif tag == 'iMilitaryProductionModifier': eff.append(sg(iv, '%') + ' military unit production')
        elif tag == 'iSpaceProductionModifier': eff.append(sg(iv, '%') + ' spaceship part production')
        elif tag == 'iFreeTechs': eff.append('Grants %d free technolog%s on completion' % (iv, 'y' if iv == 1 else 'ies'))
        # round 5: CvCity::totalFreeSpecialists counts it, and getMaxSpecialistCount / extraSpecialists let the city employ
        # that many specialists on top of its citizens (the game says "+1 Free Specialists")
        elif tag == 'iFreeSpecialist':
            if iv < 1: raise SystemExit('unhandled iFreeSpecialist %d in %s' % (iv, T))
            eff.append('%s free specialist%s: the city can employ %s on top of its citizens' % (sg(iv), '' if iv == 1 else 's', 'one specialist' if iv == 1 else '%d specialists' % iv))
        elif tag == 'iRevIdxNational': eff.append(sg(iv) + ' national revolution index (negative is more stable; counts only in games with the Revolutions option)')
        elif tag == 'bPower': eff.append('Provides power')
        elif tag == 'bProvidesFreshWater': eff.append('Provides fresh water')
        elif tag == 'Properties':
            for c in e:
                x = dict(kids(c)); eff.append('%s %s (applied once)' % (sg(int(val(x['iPropertyValue']))), name(val(x['PropertyType']))))
        elif tag == 'PropertiesAllCities':
            for c in e:
                x = dict(kids(c)); eff.append('%s %s in all cities of your team (applied once)' % (sg(int(val(x['iPropertyValue']))), name(val(x['PropertyType']))))
        elif tag == 'PropertyManipulators':
            for c in e:
                x = dict(kids(c))
                # round 6 (AB): <Active><Has>GOM_TECH ...</Has></Active> switches the source on once a technology is known
                when = ''
                if 'Active' in x:
                    has = dict(kids(only_child(x.pop('Active'), 'Has', T, 'property source condition')))
                    if sorted(has) != ['GOMType', 'ID'] or val(has['GOMType']) != 'GOM_TECH' or len(x['iAmountPerTurn']):
                        raise SystemExit('unhandled property source condition in %s' % T)
                    when = ' once %s is known' % name(val(has['ID']))
                if strip(c.tag) != 'PropertySource' or set(x) != {'PropertySourceType', 'PropertyType', 'iAmountPerTurn'} or val(x['PropertySourceType']) != 'PROPERTYSOURCE_CONSTANT':
                    raise SystemExit('unhandled property manipulator in %s' % T)
                pn = name(val(x['PropertyType']))
                if when:
                    eff.append('%s %s per turn%s' % (sg(int(val(x['iAmountPerTurn']))), pn, when))
                elif len(x['iAmountPerTurn']) == 0:
                    eff.append('%s %s per turn' % (sg(int(val(x['iAmountPerTurn']))), pn))
                    nums.setdefault('propflat', []).append([pn, int(val(x['iAmountPerTurn']))])
                elif strip(list(x['iAmountPerTurn'])[0].tag) == 'Div':
                    # round 8 (YP): <Div> of the city population and a constant - IntExprDiv::evaluate, an integer division
                    n_ = population_term(only_child(x['iAmountPerTurn'], 'Div', T, 'property amount'), T, 'property amount')
                    eff.append('+1 %s per turn for every %d citizens of this city (rounded down)' % (pn, n_))
                    nums.setdefault('propdiv', []).append([pn, n_])
                else:   # <Mult> of the city population and a constant: that constant per citizen, every turn
                    n_ = population_term(only_child(x['iAmountPerTurn'], 'Mult', T, 'property amount'), T, 'property amount')
                    eff.append('%s %s per citizen per turn' % (sg(n_), pn))
                    nums.setdefault('prop', []).append([pn, n_])
        elif tag == 'ExtraFreeBonuses':
            for c in e:
                x = dict(kids(c)); eff.append('Provides %s × %s' % (val(x['iNumFreeBonuses']), name(val(x['FreeBonus']))))
        elif tag == 'BonusHealthChanges':
            for c in e:
                x = dict(kids(c)); eff.append('%s health with %s' % (sg(int(val(x['iHealthChange']))), name(val(x['BonusType']))))
        elif tag == 'BonusHappinessChanges':
            for c in e:
                x = dict(kids(c)); eff.append('%s happiness with %s' % (sg(int(val(x['iHappinessChange']))), name(val(x['BonusType']))))
        elif tag == 'SpecialistCommerceChanges':   # CvPlayer::processBuilding -> changeExtraSpecialistCommerce: player-wide
            for c in e:
                x = dict(kids(c))
                if set(x) != {'SpecialistType', 'CommerceChanges'}: raise SystemExit('unhandled SpecialistCommerceChange in %s' % T)
                eff.append('%s from every %s in all your cities' % (fmt_arr(arr(x['CommerceChanges']), CN), name(val(x['SpecialistType']))))
        elif tag == 'LocalSpecialistYieldChanges':
            for c in e:
                x = dict(kids(c)); sn = name(val(x['SpecialistType']))
                eff.append('%s from every %s working in this city' % (fmt_arr(arr(x['YieldChanges']), YN), sn))
                nums.setdefault('spec', {}).setdefault(sn, {}).update({n: y for y, n in zip(arr(x['YieldChanges']), YN) if y})
        elif tag == 'LocalSpecialistCommerceChanges':
            for c in e:
                x = dict(kids(c)); sn = name(val(x['SpecialistType']))
                eff.append('%s from every %s working in this city' % (fmt_arr(arr(x['CommerceChanges']), CN), sn))
                nums.setdefault('spec', {}).setdefault(sn, {}).update({n: y for y, n in zip(arr(x['CommerceChanges']), CN) if y})
        elif tag == 'ImprovementFreeSpecialists':
            for c in e:
                x = dict(kids(c)); n_ = int(val(x['iFreeSpecialistCount']))
                # CvCity::totalFreeSpecialists counts every plot assigned to the city that carries the improvement
                eff.append('%d free specialist%s for every %s on the tiles assigned to this city, worked or not' % (n_, '' if n_ == 1 else 's', name(val(x['ImprovementType']))))
        elif tag == 'BonusYieldChanges':
            for c in e:
                x = dict(kids(c)); eff.append('%s with %s' % (fmt_arr(arr(x['YieldChanges']), YN), name(val(x['BonusType']))))
        elif tag == 'BonusYieldModifiers':
            for c in e:
                x = dict(kids(c)); eff.append('%s with %s' % (fmt_arr(arr(x['YieldModifiers']), YN, True), name(val(x['BonusType']))))
        elif tag == 'BonusCommercePercentChanges':
            for c in e:
                x = dict(kids(c)); eff.append('%s with %s' % (fmt_arr(arr(x['CommercePercents']), CN, div=100), name(val(x['BonusType']))))
        elif tag == 'BonusProductionModifiers':
            for c in e:
                x = dict(kids(c)); notes.append('Built %s%% faster with %s' % (val(x['iProductonModifier']), name(val(x['BonusType']))))
        elif tag == 'TechCommerceChanges':
            for c in e:
                x = dict(kids(c)); eff.append('%s once %s is known' % (fmt_arr(arr(x['CommercePercents']), CN, div=100), name(val(x['TechType']))))
        # round 6 (AB, AA): happiness, health and specialist slots that a technology adds to the building
        elif tag == 'TechHappinessChanges':
            for c in e:
                x = dict(kids(c))
                if set(x) != {'PrereqTech', 'iHappiness'}: raise SystemExit('unhandled TechHappinessChange in %s' % T)
                eff.append('%s happiness once %s is known' % (sg(int(val(x['iHappiness']))), name(val(x['PrereqTech']))))
        elif tag == 'TechHealthChanges':
            for c in e:
                x = dict(kids(c))
                if set(x) != {'PrereqTech', 'iHealth'}: raise SystemExit('unhandled TechHealthChange in %s' % T)
                eff.append('%s health once %s is known' % (sg(int(val(x['iHealth']))), name(val(x['PrereqTech']))))
        elif tag == 'TechSpecialistChanges':
            for c in e:
                x = dict(kids(c))
                if set(x) != {'PrereqTech', 'SpecialistCounts'}: raise SystemExit('unhandled TechSpecialistChange in %s' % T)
                for s_ in x['SpecialistCounts']:
                    y = dict(kids(s_))
                    eff.append('Can turn %s into %ss once %s is known' % ('1 more citizen' if val(y['iSpecialistCount']) == '1' else val(y['iSpecialistCount']) + ' more citizens', name(val(y['SpecialistType'])), name(val(x['PrereqTech']))))
        elif tag == 'iGlobalHurryModifier': eff.append(sg(iv, '%') + ' cost of hurrying production in all cities')
        elif tag == 'iGreatGeneralRateModifier': eff.append(sg(iv, '%') + ' Great General points from combat')
        elif tag == 'BuildingHappinessChanges':
            for c in e:
                x = dict(kids(c)); eff.append('%s happiness from every %s in your empire' % (sg(int(val(x['iHappinessChange']))), name(val(x['BuildingType']))))
        elif tag == 'GlobalBuildingExtraCommerces':
            for c in e:
                x = dict(kids(c)); eff.append('%s from every %s in your empire' % (fmt_arr(arr(x['CommerceChanges']), CN), name(val(x['BuildingType']))))
        elif tag in ('GlobalBuildingProductionModifiers', 'BuildingProductionModifiers'):
            by = collections.OrderedDict()   # one line per percentage
            for c in e:
                x = dict(kids(c)); by.setdefault(int(val(x['iProductionModifier'])), []).append(name(val(x['BuildingType'])))
            for m_, ns in by.items():
                eff.append('%s%% faster construction of %s in %s' % (sg(m_), ', '.join(ns), 'all cities' if tag.startswith('Global') else 'this city'))
        elif tag == 'FreeBuilding': eff.append('Free %s in every city' % name(v))
        elif tag == 'DomainFreeExperiences':
            for c in e:
                x = dict(kids(c)); eff.append('+%s experience for new %s units' % (val(x['iExperience']), name(val(x['DomainType']))))
        elif tag == 'UnitCombatFreeExperiences':
            for c in e:
                x = dict(kids(c)); eff.append('+%s experience for new %s units' % (val(x['iExperience']), ucname(val(x['UnitCombatType']))))
        elif tag == 'FreePromoTypes':
            for c in e:
                x = dict(kids(c)); eff.append('Free %s promotion for units built here' % name(val(x['PromotionType'])))
        elif tag == 'HealUnitCombatTypes':
            for c in e:
                x = dict(kids(c)); eff.append('%s units heal +%s%% per turn here' % (ucname(val(x['UnitCombatType'])), val(x['iHeal'])))
        elif tag == 'DomainProductionModifiers':
            for c in e:
                x = dict(kids(c)); eff.append('%s production of %s units' % (sg(int(val(x['iProductionModifier'])), '%'), name(val(x['DomainType']))))
        elif tag == 'UnitCombatProdModifiers':
            for c in e:
                x = dict(kids(c)); eff.append('%s production of %s units' % (sg(int(val(x['iUnitCombatProdModifier'])), '%'), ucname(val(x['UnitCombatProd']))))
        elif tag == 'UnitProductionModifiers':
            by = collections.OrderedDict()   # one line per percentage
            for c in e:
                x = dict(kids(c)); by.setdefault(int(val(x['iProductionModifier'])), []).append(name(val(x['UnitType'])))
            for m_, ns in by.items(): eff.append('%s production of %s' % (sg(m_, '%'), ', '.join(ns)))
        # ---- requirements (needles: words the game text uses when it states the same requirement, in a "Requires" line)
        # The help text is written in Civilopedia mode, which never states the resources a building needs
        # (CvGameTextMgr::setBuildingHelpActual: the bonus prerequisites are in the branch for !bCivilopediaText), and a
        # resource's name can appear in other lines (The Dunmore Pineapple: "With Apple: 1 gold"); so these always stay.
        elif tag == 'Bonus': R('Resource: ' + name(v), always=True)
        elif tag == 'PrereqBonuses':
            ns = [name(val(c)) for c in e]; R('One of the resources: ' + ', '.join(ns), always=True)
        elif tag == 'PrereqInCityBuildings':
            ns = [name(val(c)) for c in e]; R('In the city: ' + ', '.join(ns), ns)
        elif tag == 'PrereqOrBuildings':
            ns = [name(val(c)) for c in e]; R('In the city, one of: ' + ', '.join(ns), ns)
        elif tag == 'PrereqNotInCityBuildings':
            ns = [name(val(c)) for c in e]; R('Not in a city with: ' + ', '.join(ns), ns)
        elif tag == 'PrereqAmountBuildings':
            ps = []
            for c in e:
                x = dict(kids(c)); n = int(val(x['iNumBuildingNeeded'])); ps.append(('%d × ' % n if n > 1 else '') + name(val(x['BuildingType'])))
            # The game text shows counts scaled to the map size. bForceNoPrereqScaling fixes the count: no map-size scaling
            # and no multiplication by the copies already owned (CvPlayer::getBuildingPrereqBuilding).
            R('In your empire: ' + ', '.join(ps) + (' (a fixed number: it does not grow with the map size or with each copy you build)' if noscale else ''), always=True)
        elif tag == 'PrereqOrImprovement':
            ns = [name(val(c)) for c in e]; R('On a tile of your own within the city\'s reach: ' + ' or '.join(ns), ns)
        elif tag == 'PrereqOrTerrain':
            ns = [name(val(dict(kids(c))['TerrainType'])) for c in e]
            # round 9 words it as CvCity::isValidTerrainForBuildings reads it: a plot of the city's own team in its radius
            # (earlier rounds keep their published words)
            R(("Terrain on a plot of your own in the city's work radius: " if rnd(batch) == 9 else 'Terrain at or beside the city: ') + ' or '.join(ns), ns)
        elif tag == 'PrereqOrFeature':
            ns = [name(val(dict(kids(c))['FeatureType'])) for c in e]
            R(("%s on a plot in the city's work radius (yours, or unclaimed unless the option Strict Vicinity is on)" %' or '.join(ns)) if rnd(batch) == 9 else 'Feature near the city: ' + ' or '.join(ns), ns)
        elif tag == 'bPrereqPower': R('Electric power', ['power'])
        # CvCity::isValidBuildingLocation: with both bWater and bRiver set, either condition is enough
        elif tag in ('bRiver', 'bWater'):
            if v not in ('0', '1'): raise SystemExit('unhandled %s %s in %s' % (tag, v, T))
            both = all(k in d and val(d[k]) == '1' for k in ('bRiver', 'bWater'))
            if v == '0': pass
            elif both:
                if tag == 'bRiver': R('City beside a river or on the coast', ['river', 'coast'])
            elif tag == 'bRiver': R('City beside a river', ['river'])
            else: R('Coastal city', ['coast'])
        elif tag == 'bFreshWater':   # CvCity::isValidBuildingLocation: the city's plot must have fresh water
            if v not in ('0', '1'): raise SystemExit('unhandled bFreshWater %s in %s' % (v, T))
            if v == '1': R('City with access to fresh water', ['fresh water'])
        elif tag == 'iPrereqPopulation': R('City population %d or more' % iv, ['size of at least %d' % iv])
        elif tag == 'iCitiesPrereq': R('At least %d cities' % iv)
        elif tag == 'ReplacementBuildings': notes.append('Replaced by: ' + ', '.join(name(val(c)) for c in e))
        elif tag == 'ObsoletesToBuilding': notes.append('Turns into %s when obsolete' % name(v))
        elif tag == 'bNukeImmune': notes.append('Survives nuclear strikes')
        elif tag == 'bNeverCapture': notes.append('Destroyed if the city is captured')
        elif tag == 'bTeamShare': notes.append('Shared with team-mates')
        elif tag == 'iHurryCostModifier':
            if iv > 100: notes.append('Costs about %g× the usual gold to hurry' % (iv / 100.0))
        # ---- round 7
        # CvCity::hasRawVicinityBonus: the resource on the city plot or on a plot of the city's radius that the player owns
        # (or a building in the city that provides it); no improvement, no technology, no connection
        elif tag == 'RawVicinityBonus':
            R('%s on the city plot or on a plot of your own in the city\'s radius (no improvement or trade connection needed)' % name(v), always=True)
        # CvPlayer::canConstructInternal: every technology of TechTypes is needed besides PrereqTech
        elif tag == 'TechTypes':
            for c in e:
                if strip(c.tag) != 'PrereqTech': raise SystemExit('unhandled TechTypes entry in %s' % T)
            R('Also the technolog%s %s' % ('y' if len(e) == 1 else 'ies', ', '.join(name(val(c)) for c in e)), [name(val(c)) for c in e])
        # CvCity::processBuilding -> changePowerYieldRateModifier: counts while the city has power
        elif tag == 'PowerYieldModifiers': eff.append(fmt_arr(arr(e), YN, True) + ' in this city while it has power')
        # CvPlayer::processBuilding: the free building in every city of yours in the same area (land mass)
        elif tag == 'FreeAreaBuilding': eff.append('Free %s in every city of yours on the same land mass' % name(v))
        # CvTeam::processBuilding -> changeEnemyWarWearinessModifier; CvPlayer's war weariness of a team at war with yours
        # is multiplied by (100 + this) percent
        elif tag == 'iEnemyWarWearinessModifier': eff.append(sg(iv, '%') + ' war weariness for civilizations at war with you')
        # ---- round 8
        # the author's help line (stations and markers of the destinies: how they are granted); the game shows it too
        elif tag == 'Help': helptext = inline(TXT[v])
        # CvCity::hasVicinityBonus: the resource on the city plot, or on a plot of yours in the city's radius that is
        # connected to the city and carries a valid improvement for it (CvPlot::isHasValidBonus)
        elif tag == 'VicinityBonus': R('%s on the city plot or worked into the city from a plot of yours in its radius' % name(v), always=True)
        elif tag == 'PrereqVicinityBonuses':
            R('One of these on the city plot or worked into the city from a plot of yours in its radius: ' + ', '.join(name(val(c)) for c in e), always=True)
        # CvCity::canConstruct: the holy city of the religion (the shrine), or a city that has the religion
        elif tag == 'HolyCity': R('The holy city of %s' % name(v), ['holy city'])
        elif tag == 'PrereqReligion': R('The city has %s' % name(v), [name(v).lower()])
        # CvCity::processBuilding -> changeStateReligionHappiness for the building's own religion (ReligionType)
        elif tag == 'iStateReligionHappiness':
            if 'ReligionType' not in d: raise SystemExit('iStateReligionHappiness without ReligionType in %s' % T)
            eff.append('%s happiness while %s is your state religion' % (sg(iv), name(val(d['ReligionType']))))
        elif tag == 'ReligionType': notes.append('A building of %s' % name(v))
        # CvCity::processBuilding -> changeReligionInfluence: the religion spreads to the city more easily
        elif tag == 'ReligionChanges':
            for c in e:
                x = dict(kids(c)); eff.append('%s influence of %s in this city (the religion spreads here more easily)' % (sg(int(val(x['iReligionChange']))), name(val(x['ReligionType']))))
        # CvCity::getBuildingCommerceByBuilding: the religion's GlobalReligionCommerces for every city in the world that has it
        elif tag == 'GlobalReligionCommerce':
            gc = G_REL_COMMERCE.get(v) or raise_(SystemExit('%s: no global commerce of the religion %s' % (T, v)))
            eff.append('%s for every city in the world that has %s' % (fmt_arr(gc, CN), name(v)))
        elif tag == 'FoundsCorporation': eff.append('Founds %s here: this city becomes its headquarters' % name(v))
        elif tag == 'PrereqCorporation': R('The city has %s' % name(v), [name(v).lower()])
        # CvCity::getBuildingCommerceByBuilding: the corporation's HeadquarterCommerces for every city in the world that has it
        elif tag == 'GlobalCorporationCommerce':
            hc = G_CORP_COMMERCE.get(v) or raise_(SystemExit('%s: no headquarters commerce of the corporation %s' % (T, v)))
            eff.append('%s for every city in the world that has %s' % (fmt_arr(hc, CN), name(v)))
        elif tag == 'DiploVoteType': eff.append('Makes its owner a member of the %s' % name(v))
        elif tag == 'bForceTeamVoteEligible':
            if v == '1': eff.append('Its owner may always stand for the offices of the assembly')
        # CvGame::testVictory: a team wins only while it owns at least iThreshold of every building with a threshold
        elif tag == 'VictoryThresholds':
            for c in e:
                x = dict(kids(c)); n_ = int(val(x['iThreshold']))
                eff.append('Needed for the %s victory%s' % (name(val(x['VictoryType'])), '' if n_ == 1 else ' (%d of them)' % n_))
        elif tag == 'SpecialBuildingType': pass   # a grouping other entries refer to (temples, corporations ...); shown nowhere
        # CvCity::canConstruct: a building with bNoLimit does not count against the wonders a city may hold
        elif tag == 'bNoLimit':
            if v == '1': notes.append('Does not count against the number of wonders a city may hold')
        elif tag == 'bGoldenAge':
            if v == '1': eff.append('Starts a golden age when it is built')
        elif tag == 'iAirlift': eff.append('Can airlift %d unit%s a turn' % (iv, '' if iv == 1 else 's'))
        # ---- round 9: three tags no earlier round used
        # CvCity::getProductionExperience = the city's getFreeExperience (CvCity::processBuilding adds the building's
        # iExperience) + the player's: every unit the city trains starts with it
        elif tag == 'iExperience': eff.append('+%d experience for every unit trained in this city' % iv)
        # CvCity::doAttack: while the team is at war, each enemy unit able to fight on a plot next to the city has a 1 in 4
        # chance each turn of losing this percentage of its remaining hit points
        elif tag == 'iAdjacentDamagePercent':
            eff.append('Enemy units next to the city: each has a 1 in 4 chance every turn of losing %d%% of its remaining strength (while at war)' % iv)
        # CvCity::processBuilding counts it only on a building that also has iDefense; CvCity::cityDefenseRecoveryRate adds it
        # while the city's defence is below the cap those buildings set
        elif tag == 'iBuildingDefenseRecoverySpeedModifier':
            if 'iDefense' in d and int(val(d['iDefense'])) > 0: eff.append('%s speed at which the city\'s defence recovers after bombardment' % sg(iv, '%'))
            else: notes.append('Its defence recovery modifier (%s) does nothing: the game counts it only on a building that also gives city defence' % sg(iv, '%'))
        else:
            raise SystemExit('unhandled tag %s in %s' % (tag, T))
    # Round 5: whether a trophy, relic or crown changes hands is part of its design. CvPlayer::acquireCity hands a building
    # to a city's new owner unless it is bNeverCapture - on every change of owner, trade and culture too; on a conquest only
    # if a roll of 100 falls below iConquestProb (default 50). Rounds 1-4 keep their cards as published: their buildings
    # carry iConquestProb too and it is not worded there.
    if rnd(batch) == 5:
        never = 'bNeverCapture' in d and val(d['bNeverCapture']) == '1'
        cprob = int(val(d['iConquestProb'])) if 'iConquestProb' in d else 50
        if never:
            notes[notes.index('Destroyed if the city is captured')] = 'Lost whenever its city changes hands, by conquest, trade or culture: it never passes to a new owner'
        elif cprob == 100: notes.append('Passes to the new owner whenever its city changes hands, by conquest, trade or culture')
        else: raise SystemExit('%s: iConquestProb %d is unhandled on a building of round 5 (only 100 or bNeverCapture are worded)' % (T, cprob))
    eff = [x for x in eff if x and not x.startswith(' ')]
    # Round 4: a memorial of batch QZ has no technology and iCost -1 - CvPlayer::canConstructInternal refuses cost -1, so
    # no city can build it, and only an event grants it (Building + iBuildingChange; its era is set from that event below).
    # round 8: a building without iCost has the cost -1 (CvBuildingInfo's default): no city builds it (canConstructInternal)
    cost_ = int(val(d['iCost'])) if 'iCost' in d else (-1 if rnd(batch) == 8 else raise_(SystemExit('%s has no iCost' % T)))
    via = None
    if 'PrereqTech' in d:
        ti = TECHS[val(d['PrereqTech'])]
        # round 8 (FC): a headquarters has a technology and no cost - only a great person builds it (build_r8.py checks
        # that a unit's Buildings list names it)
        if cost_ < 0 and rnd(batch) != 8: raise SystemExit('%s has a technology but no cost: unhandled' % T)
    # round 8 (FA, FB): a building of a religion that needs no technology of its own - only the religion in the city. It
    # belongs to the era of the religion's founding technology (the earliest the religion can exist).
    elif rnd(batch) == 8 and cost_ > 0 and 'PrereqReligion' in d:
        rel = val(d['PrereqReligion'])
        ti = TECHS[G_REL_TECH[rel]]
        via = 'needs %s in the city' % name(rel)
    elif cost_ == -1: ti = None
    else: raise SystemExit('%s has no PrereqTech but a cost: unhandled' % T)
    cls = 'WW' if 'iMaxGlobalInstances' in d and int(val(d['iMaxGlobalInstances'])) > 0 else ('NW' if 'iMaxPlayerInstances' in d and int(val(d['iMaxPlayerInstances'])) > 0 else 'B')
    aid = art_id(T)
    obs = val(d['ObsoleteTech']) if 'ObsoleteTech' in d else None
    rec = {
        'id': T, 'n': TXT[val(d['Description'])], 'cls': cls, 'batch': batch, 'r': rnd(batch),
        'era': ERAS.index(ti['era']) if ti else None, 'tech': ti['desc'] if ti and not via else None, 'tx': ti['x'] if ti else None,
        'cost': cost_,
        # round 8: a wonder shows a painting only with a MovieDefineTag (the culture wonders of WC and the headquarters of FC
        # have none: the game shows no painting for them, so the page asks for none)
        'ic': ic(aid), 'sp': splash(aid) if (cls != 'B' and (rnd(batch) != 8 or 'MovieDefineTag' in d)) or (T in ART and ART[T].get('splash')) else None,
        # round 8 (YP): the Preparedness levels have no map category (the property puts them into a city, build_r8.py)
        'where': [name(val(c)) for c in d['MapCategoryTypes']] if 'MapCategoryTypes' in d or rnd(batch) != 8 else [],
        'eff': eff, 'notes': notes,
        'obs': (TECHS[obs]['desc'] if obs else None),
        # round 8: markers, rewards and level buildings of the destinies, Filters and Preparedness have no Strategy text
        'strat': inline(TXT[val(d['Strategy'])]) if 'Strategy' in d or rnd(batch) != 8 else '', 'pedia': rich(TXT[val(d['Civilopedia'])]),
    }
    if extra: rec['extra'] = extra
    if nums: rec['x'] = nums
    if helptext: rec['help'] = helptext
    if via: rec['via'] = via
    if rnd(batch) == 8:   # round 8: what build_r8.py needs about religions, firms, specialists and properties (removed there)
        rec['_r8'] = {'rel': val(d['PrereqReligion']) if 'PrereqReligion' in d else None, 'holy': val(d['HolyCity']) if 'HolyCity' in d else None,
                      'founds': val(d['FoundsCorporation']) if 'FoundsCorporation' in d else None,
                      'corp': val(d['PrereqCorporation']) if 'PrereqCorporation' in d else None,
                      'vt': [(val(dict(kids(c))['VictoryType']), int(val(dict(kids(c))['iThreshold']))) for c in d['VictoryThresholds']] if 'VictoryThresholds' in d else [],
                      'need': [(val(dict(kids(c))['BuildingType']), int(val(dict(kids(c))['iNumBuildingNeeded']))) for c in d['PrereqAmountBuildings']] if 'PrereqAmountBuildings' in d else []}
    # every building: specialist slots and free specialists, and every property it changes (build_r8.py, removed there)
    rec['_slots'] = [(val(dict(kids(c))['SpecialistType']), int(val(dict(kids(c))['iSpecialistCount']))) for c in d['SpecialistCounts']] if 'SpecialistCounts' in d else []
    rec['_frees'] = [(val(dict(kids(c))['SpecialistType']), int(val(dict(kids(c))['iFreeSpecialistCount']))) for c in d['FreeSpecialistCounts']] if 'FreeSpecialistCounts' in d else []
    rec['_pm'] = sorted(set(val(dict(kids(c))['PropertyType']) for tg in ('PropertyManipulators', 'Properties', 'PropertiesAllCities') if tg in d for c in d[tg]))
    rec['_req'] = req
    rec['_incity'] = [val(c) for c in d['PrereqInCityBuildings']] if 'PrereqInCityBuildings' in d else []
    rec['_impneed'] = [val(c) for c in d['PrereqOrImprovement']] if 'PrereqOrImprovement' in d else []
    rec['_feat'] = [val(dict(kids(c))['FeatureType']) for c in d['PrereqOrFeature']] if 'PrereqOrFeature' in d else []
    rec['_impfree'] = {val(dict(kids(c))['ImprovementType']): int(val(dict(kids(c))['iFreeSpecialistCount'])) for c in d['ImprovementFreeSpecialists']} if 'ImprovementFreeSpecialists' in d else {}
    rec['_flat'] = {'food': arr(d['YieldChanges'])[0] if 'YieldChanges' in d else 0,
                    'happy': int(val(d['iHappiness'])) if 'iHappiness' in d else 0, 'health': int(val(d['iHealth'])) if 'iHealth' in d else 0}
    # The game's help text leaves out the building's own flat yields, commerce, happiness, health and great-person
    # points (the Civilopedia shows them in a separate stats panel); this row supplies them from the files.
    base = []
    def gl(w): return '<span class="gl">%s</span>' % w
    if 'YieldChanges' in d:
        base += ['%s %s' % (sg(v), gl(n)) for v, n in zip(arr(d['YieldChanges']), YN) if v]
    if 'CommerceChanges' in d:
        base += ['%s %s' % (sg(v), gl(n)) for v, n in zip(arr(d['CommerceChanges']), CN) if v]
    if 'iHappiness' in d and int(val(d['iHappiness'])): base.append('%s %s' % (sg(int(val(d['iHappiness']))), gl('happiness')))
    if 'iHealth' in d and int(val(d['iHealth'])): base.append('%s %s' % (sg(int(val(d['iHealth']))), gl('health')))
    if 'iGreatPeopleRateChange' in d and int(val(d['iGreatPeopleRateChange'])):
        n = int(val(d['iGreatPeopleRateChange'])); base.append('%s %s point%s' % (sg(n), html.escape(gp_name(gpu) if gpu else 'Great Person'), '' if abs(n) == 1 else 's'))
    rec['base'] = base
    props = []
    for tg, k in (('PropertyManipulators', 'iAmountPerTurn'), ('PropertiesAllCities', 'iPropertyValue'), ('Properties', 'iPropertyValue')):
        if tg in d:
            for c in d[tg]:
                x = dict(kids(c))
                if len(x[k]) or 'Active' in x: continue   # an amount per citizen ("citizens * N"), or one with a condition
                props.append((val(x['PropertyType']), int(val(x[k])), tg))
    rec['_props'] = props
    # raw links for sets / trade chains
    rec['_amount'] = [(val(dict(kids(c))['BuildingType']), int(val(dict(kids(c))['iNumBuildingNeeded']))) for c in d['PrereqAmountBuildings']] if 'PrereqAmountBuildings' in d else []
    rec['_gives'] = [val(dict(kids(c))['FreeBonus']) for c in d['ExtraFreeBonuses']] if 'ExtraFreeBonuses' in d else []
    uses = set()
    if 'Bonus' in d: uses.add(val(d['Bonus']))
    if 'PrereqBonuses' in d: uses.update(val(c) for c in d['PrereqBonuses'])
    for tg in ('BonusHealthChanges', 'BonusHappinessChanges', 'BonusYieldChanges', 'BonusYieldModifiers', 'BonusCommercePercentChanges', 'BonusProductionModifiers'):
        if tg in d: uses.update(val(dict(kids(c))['BonusType']) for c in d[tg])
    rec['_uses'] = sorted(uses)
    return rec

# names of pack buildings first (needed by name() and by the in-page jumps of the game text)
HZB = {}
bfiles = hz_files('Horizons_*_CIV4BuildingInfos.xml')
for f in bfiles:
    for b in ET.parse(f).getroot().iter():
        if strip(b.tag) == 'BuildingInfo':
            d = dict(kids(b)); HZB[val(d['Type'])] = TXT[val(d['Description'])]
HZ_JUMP_IDS.update(HZB)
# units and tile improvements have cards too: the game text links to them (seed ships, Habitat Archipelago ...)
for pattern, tag in (('Horizons_*_CIV4UnitInfos.xml', 'UnitInfo'), ('Horizons_*_CIV4ImprovementInfos.xml', 'ImprovementInfo')):
    for f in hz_glob(pattern):
        if batch_of(f) == 'TR': continue   # round 7: entries of existing improvements (no card of the pack)
        if batch_of(f) in ROUND10: continue   # round 10: its improvements have rows on the Strata tab, not cards that a jump finds
        for b in ET.parse(f).getroot().iter():
            if strip(b.tag) == tag: HZ_JUMP_IDS.add(val(dict(kids(b))['Type']))
buildings = []
for f in bfiles:
    batch = batch_of(f)
    for b in ET.parse(f).getroot().iter():
        if strip(b.tag) == 'BuildingInfo': buildings.append(one_building(b, batch))
# Collections of the Buildings view. OT's two buildings (Tether Commons, Mirror Furnace Works) are ordinary buildings of
# orbital cities and are listed with the habitats; the tile improvements they depend on have their own view.
COLL = {'HP': 'history', 'HA': 'history', 'HC': 'history', 'HR': 'history', 'HI': 'history', 'HT': 'history', 'HN': 'history',
        'HL': 'legacy', 'IG': 'ice', 'RS': 'trade', 'FW': 'future',
        'OH': 'habitat', 'OW': 'owonder', 'OP': 'power', 'OT': 'habitat',
        'QF': 'folly', 'QC': 'curio', 'QZ': 'memorial',   # round 4: follies, cabinets of curiosity, animal memorials
        'SR': 'trophy', 'SA': 'relic', 'SB': 'relic',      # round 5: race trophies, saga relics (crowns: set from their grants)
        # round 6: Wonder of Nature buildings (the landmark line of AB is set apart below: 'landmark'), spirits of the age,
        # outbound wonders, the Worldship Yard and the memorials of departed worldships
        'AB': 'nature', 'AA': 'spirit', 'AO': 'outbound', 'AX': 'worldship',
        # round 7: the buildings, wonders and capstones of the 19 threads, and the buildings that use the new map resources
        'TR': 'reswork'}
COLL.update({b: 'thread' for b in R7_THREADS})
# round 8: the 20 threads; the stations, finales and rewards of the destinies (DA: the destinies' core); the Great Filters;
# religions, corporations, Preparedness, animals, native cultures, living worlds and the Almanac
COLL.update({b: 'crescendo' for b in R8_THREADS})
COLL.update({'DS': 'destiny', 'DV': 'destiny', 'DG': 'destiny', 'DC': 'destiny', 'DK': 'destiny', 'DA': 'destiny', 'DF': 'filter',
             'FA': 'faith', 'FB': 'faith', 'FC': 'firm', 'YP': 'prepared', 'WA': 'animal', 'WC': 'culture', 'WT': 'living',
             'XA': 'almanac'})
# round 9: the orbital buildings of the seven theme batches and of the place-bound lines, the charters and their lines, the
# buildings of the space resources, and the World Wonders of the three wonder batches
COLL.update({b: 'firmament' for b in ('BS', 'BL', 'BM', 'BI', 'BE', 'BH', 'BC', 'BZ')})
COLL.update({'BG': 'charter', 'BR': 'lodework', 'BX': 'fwonder', 'BY': 'fwonder', 'BQ': 'fwonder'})
# Property glyphs (tourism, crime, pollution ...) are not in the legend. Work them out: a building whose XML changes a
# property by N per turn shows "N <glyph> / Turn" in its game text; a glyph is named only if every such match agrees.
votes = collections.defaultdict(collections.Counter)
for b in buildings:
    t = DUMP.get(b['id'], '')
    for amount, ch in re.findall(r'([+\-]?\d+) ?(\S) ?/ ?Turn', t):
        if not is_glyph(ch) or LEGEND.get(ch): continue
        m = [p for p, a, tg in b['_props'] if tg == 'PropertyManipulators' and a == int(amount)]
        if len(m) == 1: votes[ch][m[0]] += 1
    for ch, amount in re.findall(r'(\S) \(All Cities\): ([+\-]?\d+)', t):
        if not is_glyph(ch) or LEGEND.get(ch): continue
        m = [p for p, a, tg in b['_props'] if tg == 'PropertiesAllCities' and a == int(amount)]
        if len(m) == 1: votes[ch][m[0]] += 1
for ch, c in votes.items():
    if len(c) == 1: GLYPH_INFERRED[ch] = name(list(c)[0])
for b in buildings: del b['_props']
help_expected = []   # every Type the game writes help text for; one without a row in the dump stops the run (see the end)
for b in buildings:
    if b['batch'] not in COLL: raise SystemExit('unknown building batch %s (add it to COLL and to the page)' % b['batch'])
    b['coll'] = COLL[b['batch']]
    help_expected.append(b['id'])
    g = game_html(b['id'])
    req = b.pop('_req')
    if g:
        dump_used.add(b['id'])
        # only the game's "Requires ..." and "Can Not be Built in the Same City as ..." lines count as stating a
        # requirement: a name can also appear in an effect line ("With Murex: 2 gold") or inside another name ("Factory (Books)")
        said = ' '.join(x for x in (html.unescape(re.sub(r'<[^>]+>', '', h)).lower() for c, h in game_items(DUMP[b['id']])) if 'requires' in x or 'can not be built' in x)
        b['game'] = g
        # requirements the game text does not state stay; the rest is already in the game's own list
        b['req'] = [t for t, needles, always in req if always or not needles or not all(n in said for n in needles)]
        b['_s'] = plain_of(g)
    else:
        b['game'] = None
        b['req'] = [t for t, needles, always in req]
def bsort_key(b): return (b['era'] if b['era'] is not None else 99, b['tx'] if b['tx'] is not None else 0, b['n'])
buildings.sort(key=bsort_key)   # sorted again once the event-only memorials have the era of their event
BIX = {b['id']: b for b in buildings}

# ---------------------------------------------------------------- legacy sets
# Round 1: every building of batch HL. Round 4: the Kunstkammer of batch QC, a National Wonder that needs three of the
# batch's World Wonders in the empire, built in the same manner. (Other buildings that count buildings in the empire,
# such as the Examination Hall, state it in their own card under "Also requires".)
SET_BATCHES = ('HL', 'QC')
sets = []
for b in buildings:
    if b['batch'] not in SET_BATCHES: continue
    if not b['_amount']:
        if b['batch'] == 'HL': raise SystemExit('%s of batch HL is not a set' % b['id'])
        continue
    if b['cls'] != 'NW': raise SystemExit('the set %s is not a National Wonder' % b['id'])
    mem = []
    for t, n in b['_amount']:
        m = BIX.get(t)
        if m and m['cls'] != 'WW': raise SystemExit('the set %s counts %s, which is not a World Wonder' % (b['id'], t))
        mem.append({'id': t, 'n': name(t), 'ic': m['ic'] if m else -1, 'own': bool(m), 'cnt': n,
                    'obs': (m['obs'] if m else None), 'era': (m['era'] if m else None)})
    sets.append({'id': b['id'], 'r': b['r'], 'members': mem})

# ---------------------------------------------------------------- trade goods
BONUS_KNOWN = set('Type Description Civilopedia BonusClassType ArtDefineTag TechReveal TechCityTrade iHealth iHappiness'.split())
bonuses = []
for f in hz_files('Horizons_*_CIV4BonusInfos.xml'):
    batch = batch_of(f)
    if batch == 'TR': continue   # round 7: map resources (not trade goods), read by build_r7.py
    if rnd(batch) == 8: continue   # round 8: the native cultures' resources (WC), read by build_r8.py
    if batch == 'BR': continue     # round 9: the map resources of open space, read by build_r9.py
    for e in ET.parse(f).getroot().iter():
        if strip(e.tag) != 'BonusInfo': continue
        d = dict(kids(e)); T = val(d['Type'])
        extra = set(d) - BONUS_KNOWN
        if extra: raise SystemExit('unhandled trade good tags %s in %s' % (sorted(extra), T))
        if val(d['BonusClassType']) != 'BONUSCLASS_MANUFACTURED': raise SystemExit('unhandled class %s of the trade good %s' % (val(d['BonusClassType']), T))
        help_expected.append(T)
        g = game_html(T)
        if g: dump_used.add(T)
        trade = val(d['TechCityTrade']) if 'TechCityTrade' in d else val(d['TechReveal'])
        bonuses.append({
            'id': T, 'n': TXT[val(d['Description'])], 'ic': ic(art_id(T)), 'batch': batch, 'r': rnd(batch),
            'reveal': TECHS[val(d['TechReveal'])]['desc'], 'era': ERAS.index(TECHS[val(d['TechReveal'])]['era']),
            'tx': TECHS[val(d['TechReveal'])]['x'],
            'trade': TECHS[trade]['desc'] if trade != val(d['TechReveal']) else None,
            'health': int(val(d['iHealth'])) if 'iHealth' in d else 0, 'happy': int(val(d['iHappiness'])) if 'iHappiness' in d else 0,
            'pedia': rich(TXT[val(d['Civilopedia'])]), 'game': g,
            'makers': [b['id'] for b in buildings if T in b['_gives']],
            'users': [b['id'] for b in buildings if T in b['_uses']],
        })
bonuses.sort(key=lambda g: g['r'])   # stable: file order inside each round

# ---------------------------------------------------------------- units
# Tags read into the stats below, and tags deliberately not shown (AI hints, art, or effects the game text states).
U_SHOWN = set('Type Description Civilopedia Help PrereqTech Combat Domain MapCategoryTypes iCombat iMoves iCost iCityAttack '
              'iCityDefense iChanceFirstStrikes iCollateralDamage iCollateralDamageLimit iCollateralDamageMaxUnits iWithdrawalProb '
              'iEarlyWithdraw iPursuit iCombatLimit iBaseFoodChange UnitCombatMods FreePromotions Actions PrereqAndBuildings '
              'PrereqOrBuildings PrereqBonuses BonusType TrainCondition ObsoleteTech UnitUpgrades iMaxPlayerInstances iMaxGlobalInstances '
              'bOnlyDefensive bIgnoreBuildingDefense bCanMoveImpassable bRivalTerritory bPillage bNoCapture bMilitaryHappiness bFood'.split())
U_SKIP = set('Advisor DefaultUnitAI UnitAIs NotUnitAIs UnitMeshGroups FormationType Flavors iAsset iPower iAdvancedStartCost '
             'iXPValueAttack iXPValueDefense SubCombatTypes Capture Special iBaseUpkeep bMilitarySupport bMilitaryProduction '
             'bMilitaryTrade bRenderBelowWater iHurryCostModifier iInstanceCostModifier bNoNonTypeProdMods bCanMoveAllTerrain '
             'bIgnoreTerrainCost BonusProductionModifiers Buildings Builds FeatureAttacks HealUnitCombatTypes PropertyManipulators '
             'PursuitVSUnitCombatTypes SeeInvisible TechTypes TerrainImpassableTypes TerrainPassableTechs UnitCombatTargets '
             'bAssassin bBarbCoExist bCounterSpy bInvestigate bInvisible bMechanized bNoBadGoodies bNoDefensiveBonus bPassage '
             'bSpy bUpgradeAnywhere iAnimalCombat iBaseTrade iConscription iMinAreaSize iNumHealSupport iTradeMultiplier iWorkRate'.split())
def gom_list(e):
    """TrainCondition: the resources a city must have (And / Or of GOM_BONUS)."""
    def walk(x):
        t = strip(x.tag)
        if t == 'Has':
            d = dict(kids(x))
            if val(d['GOMType']) != 'GOM_BONUS': raise SystemExit('unhandled TrainCondition %s' % val(d['GOMType']))
            return name(val(d['ID']))
        if t in ('And', 'Or'):
            parts = [walk(c) for c in x]
            return (' and ' if t == 'And' else ' or ').join(parts)
        raise SystemExit('unhandled TrainCondition node %s' % t)
    return ' '.join(walk(c) for c in e)

# Missions the pack defines itself (round 3: the liners' "Settle Passengers"). Only the name and the help line matter to
# a reader; the other tags say how the button behaves (no target, no animation, no sound).
MISSION_KNOWN = set('Type Description Help Waypoint EntityEventType iTime bTarget bBuild bSound bVisible Button'.split())
MISSIONS = {}
for f in hz_files('Horizons_*_CIV4MissionInfos.xml'):
    for e in ET.parse(f).getroot().iter():
        if strip(e.tag) != 'MissionInfo': continue
        d = dict(kids(e)); T = val(d['Type'])
        extra = set(d) - MISSION_KNOWN
        if extra: raise SystemExit('unhandled mission tags %s in %s' % (sorted(extra), T))
        if val(d['bBuild']) != '0' or val(d['bTarget']) != '0' or val(d['iTime']) != '0':
            raise SystemExit('unhandled kind of mission %s (a build, a targeted or a timed mission)' % T)
        MISSIONS[T] = {'n': TXT[val(d['Description'])], 'help': inline(TXT[val(d['Help'])]), 'batch': batch_of(f), 'used': []}

# Round 3: seed ships and liners act through an outcome mission whose rules are embedded Python. The page states what
# that Python does, so the builder reads it strictly: the calls it may contain are listed here, and each number and
# list is taken from the one statement that sets it. Anything else in the code stops the run.
PY_CALLS = {'isPossible', 'doOutcome', 'getDisplay', 'getAIValue',            # the four functions the game looks for
            'CyGlobalContext', 'getInfoTypeForString', 'getPlayer', 'getOwner', 'getTerrainType', 'getX', 'getY',
            'canFound', 'found', 'getNumCities', 'getPlotCity', 'getPopulation', 'setPopulation', 'hasBuilding',
            'changeHasBuilding', 'isDisorder', 'isOccupation', 'foodConsumption', 'getYieldRate', 'print_exc'}
NUMBER_WORD = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10,
               'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16}
content_notes = []   # places where the pack's own texts and its files disagree; printed at the end
OPEN_SPACE = ('TERRAIN_CISLUNAR_SPACE', 'TERRAIN_INNER_SOLAR_SYSTEM', 'TERRAIN_OUTER_SOLAR_SYSTEM', 'TERRAIN_TRANSNEPTUNIAN_SPACE')
def py_one(pattern, code, T, what):
    m = re.findall(pattern, code, re.S)
    if len(m) != 1: raise SystemExit('unhandled mission Python in %s: expected exactly one %s, found %d' % (T, what, len(m)))
    return m[0]
def py_list(text, T, what):
    items = re.findall(r"'([A-Za-z0-9_]+)'", text)
    if not items or ','.join("'%s'" % i for i in items) != re.sub(r'\s', '', text):
        raise SystemExit('unhandled mission Python in %s: the %s is not a plain list of names' % (T, what))
    return items
# ---- round 4: the troupes' Perform action (MISSION_HZ_PERFORM)
# One Action with two outcomes of the pack's own (Horizons_QP_CIV4OutcomeInfos.xml): a show at home and a show on tour.
# Each outcome carries one native amount - culture at home, gold on tour, Adapt(ADAPT_DEFAULT) = scaled by game speed,
# paid by CvOutcome::execute to the unit's owner and to the city the unit stands in - and embedded Python that does
# everything else. The Python must be exactly one of the templates below (indentation, statements and order); only
# the numbers, the specialist and the terrain list may differ, and they are read from the slots. Anything else stops.
OUTCOME_KNOWN = set('Type Description Message bFriendlyTerritory bNeutralTerritory bHostileTerritory bCity'.split())
OUTCOMES = {}
for f in hz_files('Horizons_*_CIV4OutcomeInfos.xml'):
    for e in ET.parse(f).getroot().iter():
        if strip(e.tag) != 'OutcomeInfo': continue
        d = dict(kids(e)); T = val(d['Type'])
        extra = set(d) - OUTCOME_KNOWN
        if extra: raise SystemExit('unhandled outcome tags %s in %s' % (sorted(extra), T))
        OUTCOMES[T] = {'n': TXT[val(d['Description'])], 'msg': inline(TXT[val(d['Message'])]), 'batch': batch_of(f), 'used': [],
                       'flags': tuple(val(d[k]) if k in d else None for k in ('bFriendlyTerritory', 'bNeutralTerritory', 'bHostileTerritory', 'bCity'))}
# CvOutcome::isPossible: friendly = own team or a vassal, neutral = any other owner at peace (or nobody), hostile = at war;
# the barbarian flag is absent (false). Home: friendly only; tour: friendly or neutral; both only in a city.
PERFORM_FLAGS = {'OUTCOME_HZ_PERFORM_HOME': ('1', '0', '0', '1'), 'OUTCOME_HZ_PERFORM_TOUR': ('1', '1', '0', '1')}
def tabs(t):
    """A template written with four-space indents -> the tab-indented form of the XML."""
    out = []
    for l in t.strip('\n').split('\n'):
        n = len(l) - len(l.lstrip(' '))
        if n % 4: raise SystemExit('template indent: %r' % l)
        out.append('\t' * (n // 4) + l.lstrip(' '))
    return '\n'.join(out)
PY_MERRY = '''
def merryTurns():
    gc = CyGlobalContext()
    iTurns = {TURNS} * gc.getGameSpeedInfo(gc.getGame().getGameSpeedType()).getSpeedPercent() // 100
    if iTurns > {MIN}:
        return iTurns
    return {MIN}
'''
PY_RESIDENTS = '''
def residents(city):
    gc = CyGlobalContext()
    iCount = 0
    for szSpecialist in [{COUNTED}]:
        iSpecialist = gc.getInfoTypeForString(szSpecialist)
        if iSpecialist != -1:
            iCount = iCount + city.getAddedFreeSpecialistCount(iSpecialist)
    return iCount
'''
PY_TERRAIN = '''
        gc = CyGlobalContext()
        iTerrain = plot.getTerrainType()
        if iTerrain == -1:
            return False
        if iTerrain not in [gc.getInfoTypeForString('TERRAIN_'+t) for t in [{TERRAINS}]]:
            return False
'''
PY_EXCEPT = '''
    except:
        try:
            import traceback
            traceback.print_exc()
        except:
            pass
'''
# block slots ({MERRY} ...) stand on lines of their own and are replaced by a block or by nothing; value slots
# ({TURNS} ...) become regular-expression groups (a slot used twice must hold the same value both times)
PY_HOME = '''
from CvPythonExtensions import CyGlobalContext
{MERRY}
{RESIDENTS}
def isPossible(unit,plot):
    try:
        city = plot.getPlotCity()
        if city is None or city.getOwner() != unit.getOwner():
            return False
        if city.isDisorder() or city.isOccupation():
            return False
        if city.getHappinessTimer() > 0:
            return False
{TERRAIN}
        return True
    except:
        return False
def doOutcome(unit,plot,eDefPlayer, eDefUnitType):
    try:
        city = plot.getPlotCity()
        if city is None or city.getOwner() != unit.getOwner():
            return
        city.changeHappinessTimer(merryTurns())
{SETTLE}
{EXCEPT}
def getDisplay(unit,plot):
    try:
{DISPLAY}
    except:
        return u"a merry city"
def getAIValue(unit, plot):
    return 0
'''
PY_HOME_SETTLE = '''
        iSpecialist = CyGlobalContext().getInfoTypeForString('{SPEC}')
        if iSpecialist != -1 and {CAP} > residents(city):
            city.changeFreeSpecialistCount(iSpecialist, 1)
'''
PY_HOME_SHOW_ONLY = '''
        return u"+" + str(CyGlobalContext().getDefineINT('TEMP_HAPPY')) + u" happiness for " + str(merryTurns()) + u" turns; then the players move on to the next town"
'''
PY_HOME_SHOW_SETTLE = '''
        sText = u"+" + str(CyGlobalContext().getDefineINT('TEMP_HAPPY')) + u" happiness for " + str(merryTurns()) + u" turns"
        city = plot.getPlotCity()
        if city is not None and residents(city) >= {CAP}:
            return sText + u"; {CAPWORD} troupes already live here, so the players move on"
        return sText + u"; the players stay on as a resident {SPECNAME}"
'''
PY_TOUR = '''
from CvPythonExtensions import CyGlobalContext
{MERRY}
def showCulture():
    gc = CyGlobalContext()
    return {HOSTCULTURE} * gc.getGameSpeedInfo(gc.getGame().getGameSpeedType()).getSpeedPercent() // 100
def isPossible(unit,plot):
    try:
        city = plot.getPlotCity()
        if city is None or city.getOwner() == unit.getOwner():
            return False
        if city.isNPC() or city.isDisorder() or city.isOccupation():
            return False
        if city.getHappinessTimer() > 0:
            return False
        if CyGlobalContext().getTeam(unit.getTeam()).isAtWarWith(city.getTeam()):
            return False
{TERRAIN}
        return True
    except:
        return False
def doOutcome(unit,plot,eDefPlayer, eDefUnitType):
    try:
        city = plot.getPlotCity()
        if city is None or city.getOwner() == unit.getOwner():
            return
        iHost = city.getOwner()
        iGuest = unit.getOwner()
        city.changeCulture(iHost, showCulture(), True)
        city.changeHappinessTimer(merryTurns())
        host = CyGlobalContext().getPlayer(iHost)
        if {ATTCAP} > host.AI_getAttitudeExtra(iGuest):
            host.AI_changeAttitudeExtra(iGuest, {ATTSTEP})
{EXCEPT}
def getDisplay(unit,plot):
    try:
        sText = u"the host city gains " + str(showCulture()) + u" culture and +" + str(CyGlobalContext().getDefineINT('TEMP_HAPPY')) + u" happiness for " + str(merryTurns()) + u" turns"
        city = plot.getPlotCity()
        if city is not None and CyGlobalContext().getPlayer(city.getOwner()).AI_getAttitudeExtra(unit.getOwner()) >= {ATTCAP}:
            return sText + u"; shows cannot raise its ruler's opinion of you any further"
        return sText + u"; its ruler's opinion of you rises by {ATTSTEP}"
    except:
        return u"the host city celebrates"
def getAIValue(unit, plot):
    return 0
'''
PERFORM_SLOT = {'TURNS': r'\d+', 'MIN': r'\d+', 'COUNTED': r"'SPECIALIST_[A-Z_]+'(?:,'SPECIALIST_[A-Z_]+')*", 'TERRAINS': r"'[A-Z_]+'(?:,'[A-Z_]+')*",
                'SPEC': r'SPECIALIST_[A-Z_]+', 'CAP': r'\d+', 'CAPWORD': r'[a-z]+', 'SPECNAME': r'[A-Za-z ]+', 'HOSTCULTURE': r'\d+',
                'ATTCAP': r'-?\d+', 'ATTSTEP': r'\d+'}
def fill_blocks(t, blocks):
    """Replace each line that is only a block slot by that block (tab-indented) or, for None, drop the line."""
    out = []
    for l in t.split('\n'):
        m = re.fullmatch(r'\{([A-Z]+)\}', l)
        if m and m.group(1) in blocks:
            if blocks[m.group(1)] is not None: out.append(tabs(blocks[m.group(1)]))
        else: out.append(l)
    return '\n'.join(out)
def perform_templates(kind):
    """The tab-indented templates of one outcome (home: without / with a resident; each without / with the terrain test)."""
    out = []
    for terrain in (False, True):
        for settle in ((False, True) if kind == 'home' else (False,)):
            blocks = {'MERRY': PY_MERRY, 'EXCEPT': PY_EXCEPT, 'TERRAIN': PY_TERRAIN if terrain else None,
                      'RESIDENTS': PY_RESIDENTS if settle else None, 'SETTLE': PY_HOME_SETTLE if settle else None,
                      'DISPLAY': PY_HOME_SHOW_SETTLE if settle else PY_HOME_SHOW_ONLY}
            out.append((settle, terrain, fill_blocks(tabs(PY_HOME if kind == 'home' else PY_TOUR), blocks)))
    return out
def template_regex(t):
    out = []; seen = set(); pos = 0
    for m in re.finditer(r'\{([A-Z]+)\}', t):
        out.append(re.escape(t[pos:m.start()]))
        k = m.group(1)
        out.append('(?P=%s)' % k if k in seen else '(?P<%s>%s)' % (k, PERFORM_SLOT[k]))
        seen.add(k); pos = m.end()
    out.append(re.escape(t[pos:]))
    return re.compile(''.join(out))
PERFORM_RX = {k: [(s, tr, template_regex(t)) for s, tr, t in perform_templates(k)] for k in ('home', 'tour')}
def py_normal(code, T):
    """The embedded Python as the game's preparePython leaves it: the common indentation of the XML removed."""
    ls = [l.rstrip() for l in code.split('\n')]
    while ls and not ls[0].strip(): ls.pop(0)
    while ls and not ls[-1].strip(): ls.pop()
    if not ls or any(not l.strip() for l in ls): raise SystemExit('unhandled mission Python in %s: empty, or a blank line inside' % T)
    ind = min(len(l) - len(l.lstrip('\t')) for l in ls)
    if any(l[:ind].strip('\t') or ' ' in l[:len(l) - len(l.lstrip())] for l in ls): raise SystemExit('unhandled mission Python in %s: spaces in the indentation' % T)
    return '\n'.join(l[ind:] for l in ls)
def native_amount(o, T):
    """<Commerces> of an outcome -> (commerce index, amount); exactly one Adapt(ADAPT_DEFAULT, n), every other entry 0."""
    found = []
    for i, c in enumerate(o):
        if strip(c.tag) != 'iCommerce': raise SystemExit('unhandled commerce entry in an outcome of %s' % T)
        if len(c) == 0:
            if val(c) != '0': raise SystemExit('unhandled plain commerce %s in an outcome of %s' % (val(c), T))
            continue
        a = dict(kids(only_child(c, 'Adapt', T, 'outcome commerce')))
        if sorted(a) != ['Constant', 'ID'] or val(a['ID']) != 'ADAPT_DEFAULT': raise SystemExit('unhandled outcome commerce in %s' % T)
        found.append((i, int(val(a['Constant']))))
    if len(found) != 1: raise SystemExit('unhandled outcome commerces in %s: %s' % (T, found))
    return found[0]
def read_perform(act, T, d):
    ad = dict(kids(act))
    if set(ad) != {'MissionType', 'ActionOutcomes'}: raise SystemExit('unhandled action tags %s in %s' % (sorted(set(ad) - {'MissionType', 'ActionOutcomes'}), T))
    got = {}
    for o in ad['ActionOutcomes']:
        if strip(o.tag) != 'Outcome': raise SystemExit('unhandled entry in the outcomes of %s' % T)
        od = dict(kids(o)); ot = val(od['OutcomeType'])
        if set(od) != {'OutcomeType', 'iChance', 'Commerces', 'PythonName', 'Python'} or val(od['iChance']) != '100':
            raise SystemExit('unhandled outcome %s in %s' % (ot, T))
        if ot not in OUTCOMES or ot not in PERFORM_FLAGS or ot in got: raise SystemExit('unhandled outcome %s of the Perform action in %s' % (ot, T))
        if OUTCOMES[ot]['flags'] != PERFORM_FLAGS[ot]: raise SystemExit('the territory flags of %s changed: %s' % (ot, OUTCOMES[ot]['flags']))
        kind = 'home' if ot.endswith('_HOME') else 'tour'
        ci, amount = native_amount(od['Commerces'], T)
        if ci != (2 if kind == 'home' else 0): raise SystemExit('%s: the %s show pays %s, not %s' % (T, kind, CN[ci], 'culture' if kind == 'home' else 'gold'))
        code = py_normal(od['Python'].text or '', T)
        hit = [(settle, terr, m) for settle, terr, rx in PERFORM_RX[kind] for m in [rx.fullmatch(code)] if m]
        if len(hit) != 1: raise SystemExit('unhandled mission Python in %s (%s show): it is not one of the templates build_data.py knows' % (T, kind))
        settle, terr, m = hit[0]; s = m.groupdict()
        rec = {'amount': amount, 'turns': int(s['TURNS']), 'min': int(s['MIN'])}
        if terr: rec['terr'] = ['TERRAIN_' + x for x in py_list(s['TERRAINS'], T, 'terrain list')]
        if kind == 'home' and settle:
            counted = py_list(s['COUNTED'], T, 'list of counted specialists')
            if s['SPEC'] not in counted: raise SystemExit('%s: the troupe settles as %s, which its own count leaves out' % (T, s['SPEC']))
            rec.update({'spec': name(s['SPEC']), 'cap': int(s['CAP']), 'counted': [name(x) for x in counted]})
            if s['SPECNAME'] != rec['spec']: content_notes.append('%s: the button text says "a resident %s" but the troupe settles as %s' % (T, s['SPECNAME'], rec['spec']))
            if NUMBER_WORD.get(s['CAPWORD']) != rec['cap']: content_notes.append('%s: the button text says "%s troupes already live here" but the limit is %d' % (T, s['CAPWORD'], rec['cap']))
        if kind == 'tour':
            rec.update({'host': int(s['HOSTCULTURE']), 'attcap': int(s['ATTCAP']), 'att': int(s['ATTSTEP'])})
        rec.update({'n': OUTCOMES[ot]['n'], 'msg': OUTCOMES[ot]['msg']})
        OUTCOMES[ot]['used'].append(T)
        got[kind] = rec
    if set(got) != {'home', 'tour'}: raise SystemExit('%s: the Perform action needs a home and a tour outcome, it has %s' % (T, sorted(got)))
    h, t = got['home'], got['tour']
    if (h['turns'], h['min']) != (t['turns'], t['min']): raise SystemExit('%s: the festival lasts differently at home and on tour' % T)
    if h.get('terr') != t.get('terr'): raise SystemExit('%s: home and tour shows accept different terrains' % T)
    terr = h.get('terr', [])
    impass = [val(c) for c in d['TerrainImpassableTypes']] if 'TerrainImpassableTypes' in d else []
    if any(x in impass for x in terr) and not ('bCanMoveImpassable' in d and val(d['bCanMoveImpassable']) == '1'):
        raise SystemExit('%s: the troupe performs on a terrain it cannot enter' % T)
    rec = {'kind': 'perform', 'n': name(val(ad['MissionType'])), 'help': MISSIONS[val(ad['MissionType'])]['help'],
           'temp': TEMP_HAPPY, 'home': h, 'tour': t, 'terr': [name(x) for x in terr]}
    for k in ('home', 'tour'): rec[k].pop('terr', None)
    MISSIONS[val(ad['MissionType'])]['used'].append(T)
    # ---- the pack's own texts against the files: the unit's help text and its line on the guide page "Curiosities 3"
    helptext = TXT[val(d['Help'])] if 'Help' in d else ''
    def note(what): content_notes.append('%s: %s' % (T, what))
    m = re.search(r'Perform in one of your own (?:orbital )?cities[^:]*: (\d+) \[ICON_CULTURE\] at once(?:,| and) \+(\d+) \[ICON_HAPPY\] for (\d+) turns', helptext)
    if not m: note('the help text does not state the home show in the usual sentence')
    elif [int(x) for x in m.groups()] != [h['amount'], TEMP_HAPPY, h['turns']]:
        note('the help text says %s culture, +%s happiness for %s turns at home; the files give %d, +%d for %d' % (m.group(1), m.group(2), m.group(3), h['amount'], TEMP_HAPPY, h['turns']))
    if 'spec' in h:
        m = re.search(r'stay on as a free resident (\w+) \(at most (\w+) resident troupes per city\)', helptext)
        if not m or m.group(1) != h['spec'] or NUMBER_WORD.get(m.group(2)) != h['cap']:
            note('the help text and the files disagree about the resident (files: %s, at most %d per city)' % (h['spec'], h['cap']))
    elif not re.search(r'then the players move on', helptext): note('the help text does not say that this troupe leaves no resident')
    m = re.search(r'(\d+) \[ICON_GOLD\] in ticket money for you; (\d+) \[ICON_CULTURE\] and \+(\d+) \[ICON_HAPPY\] for (\d+) turns for the host city; its ruler thinks better of you \(\+(\d+) attitude, once per civilization\)', helptext)
    if not m: note('the help text does not state the show on tour in the usual sentence')
    elif [int(x) for x in m.groups()] != [t['amount'], t['host'], TEMP_HAPPY, t['turns'], t['att']]:
        note('the help text says %s gold, host %s culture, +%s happiness for %s turns, +%s attitude on tour; the files give %d, %d, +%d for %d, +%d'
             % (m.groups() + (t['amount'], t['host'], TEMP_HAPPY, t['turns'], t['att'])))
    if t['att'] != t['attcap']: note('a show raises the attitude by %d up to %d: "once per civilization" in the help text is not exact' % (t['att'], t['attcap']))
    gates = [name(val(c)) for c in d['PrereqOrBuildings']] if 'PrereqOrBuildings' in d else []
    m = re.search(r'Trained in (?:an orbital|a) city with an? (.*?)\[NEWLINE\]', helptext)
    said = [x.strip() for x in re.split(r',| or ', m.group(1))] if m else None
    if said != gates: note('the help text names the training buildings %s; the files have %s' % (said, gates))
    if terr:
        m = re.search(r'own orbital cities \((.*?)\)', helptext)
        if not m: note('the help text does not list the terrains the troupe can perform on')
    return [['Show at home', sg(h['amount']) + ' culture'], ['Show on tour', sg(t['amount']) + ' gold']], rec

# ---- round 6: the worldships' Depart action (MISSION_HZ_DEPART, batch AX)
# One Action, one outcome of the pack's own (OUTCOME_HZ_WORLDSHIP_DEPART) with a native culture amount (Adapt ADAPT_DEFAULT,
# paid by CvOutcome::execute to the owner's city the ship stands in) and embedded Python that does the rest. The six ships
# carry the same code: it is compared with the first ship's after the per-ship values (the slots) are replaced, and each
# number is read from the one statement that sets it. The ship is used up by the Action's default bKill.
DEPART_CALLS = {'isPossible', 'doOutcome', 'getDisplay', 'getAIValue', 'feastTurns', 'news', 'CyGlobalContext', 'CyInterface',
                'CyTranslator', 'getSpeedPercent', 'getGameSpeedInfo', 'getGame', 'getGameSpeedType', 'getText', 'getPlayer',
                'getCivilizationAdjective', 'getName', 'getInfoTypeForString', 'range', 'getMAX_PC_PLAYERS', 'isAlive', 'addMessage',
                'getX', 'getY', 'getPlotCity', 'getOwner', 'isDisorder', 'isOccupation', 'hasBuilding', 'getPopulation',
                'changePopulation', 'growthThreshold', 'getFood', 'setFood', 'changeHasBuilding', 'changeHappinessTimer', 'print_exc', 'str'}
DEPART_TEMPLATE = {}
def read_depart(act, T, d):
    ad = dict(kids(act))
    if set(ad) != {'MissionType', 'ActionOutcomes'}: raise SystemExit('unhandled action tags %s in %s' % (sorted(set(ad)), T))
    od = dict(kids(only_child(ad['ActionOutcomes'], 'Outcome', T, 'ActionOutcomes')))
    if set(od) != {'OutcomeType', 'iChance', 'Commerces', 'PythonName', 'Python'} or val(od['iChance']) != '100':
        raise SystemExit('unhandled outcome %s in %s' % (sorted(od), T))
    oT = val(od['OutcomeType'])
    if oT not in OUTCOMES or OUTCOMES[oT]['flags'] != ('1', '0', '0', '1'): raise SystemExit('%s: the Depart outcome is not an own-city outcome of the pack' % T)
    OUTCOMES[oT]['used'].append(T)
    com = list(od['Commerces'])
    if len(com) != 3 or any(len(c) or val(c) != '0' for c in com[:2]): raise SystemExit('unhandled Depart commerces in %s' % T)
    ad_ = dict(kids(only_child(com[2], 'Adapt', T, 'Depart culture')))
    if sorted(ad_) != ['Constant', 'ID'] or val(ad_['ID']) != 'ADAPT_DEFAULT': raise SystemExit('unhandled Depart culture in %s' % T)
    culture = int(val(ad_['Constant']))
    code = od['Python'].text or ''
    bare = re.sub(r'u?"[^"]*"|\'[^\']*\'', '""', code)   # string literals out: their words are not calls
    calls = set(re.findall(r'\b([A-Za-z_][A-Za-z0-9_]*)\s*\(', bare)) - {'if', 'for', 'in', 'not', 'and', 'or', 'return', 'u'}
    if calls - DEPART_CALLS: raise SystemExit('unhandled calls %s in the Depart Python of %s' % (sorted(calls - DEPART_CALLS), T))
    if re.search(r'\b(while|exec|eval|lambda|class|global)\b', code) or re.findall(r'\bimport\b', code) != ['import', 'import']:
        raise SystemExit('unhandled statement in the Depart Python of %s' % T)
    n_ = int(py_one(r'city\.changePopulation\(-(\d+)\)', code, T, 'population change'))
    a, stay = py_one(r'return city\.getPopulation\(\) - (\d+) >= (\d+)', code, T, 'population test')
    b, c = py_one(r'if (\d+) > city\.getPopulation\(\) - (\d+):\s*return\s', code, T, 'population guard')
    if int(a) != n_ or int(c) != n_ or int(b) != int(stay): raise SystemExit('%s: the Depart Python takes %d citizens but tests %s / %s / %s' % (T, n_, a, b, c))
    stay = int(stay)
    py_one(r"iYard = CyGlobalContext\(\)\.getInfoTypeForString\('BUILDING_HZ_WORLDSHIP_YARD'\)\s*if iYard == -1 or not city\.hasBuilding\(iYard\):\s*return False", code, T, 'yard test')
    py_one(r'if city is None or city\.getOwner\(\) != unit\.getOwner\(\):\s*return False', code, T, 'own-city test')
    py_one(r'if city\.isDisorder\(\) or city\.isOccupation\(\):\s*return False', code, T, 'disorder test')
    hall = py_one(r"iHall = CyGlobalContext\(\)\.getInfoTypeForString\('(BUILDING_HZ_[A-Z0-9_]+)'\)\s*if iHall != -1 and not city\.hasBuilding\(iHall\):\s*city\.changeHasBuilding\(iHall, True\)", code, T, 'hall statement')
    if hall not in HZB: raise SystemExit('%s: Depart grants %s, which the pack does not have' % (T, hall))
    py_one(r'iHalf = city\.growthThreshold\(\) // 2\s*if city\.getFood\(\) > iHalf:\s*city\.setFood\(iHalf\)', code, T, 'food cap')
    ft, fmin, fmin2 = py_one(r'iTurns = (\d+) \* gc\.getGameSpeedInfo\(gc\.getGame\(\)\.getGameSpeedType\(\)\)\.getSpeedPercent\(\) // 100\s*if iTurns > (\d+):\s*return iTurns\s*return (\d+)', code, T, 'festival length')
    if fmin != fmin2: raise SystemExit('%s: unhandled festival minimum' % T)
    py_one(r'city\.changeHappinessTimer\(feastTurns\(\)\)', code, T, 'festival')
    key, ship, n2, star, dist, years = py_one(r"tr\.getText\('(TXT_KEY_[A-Z0-9_]+)', \(gc\.getPlayer\(iOwner\)\.getCivilizationAdjective\(0\), tr\.getText\('(TXT_KEY_[A-Z0-9_]+)', \(\)\), city\.getName\(\), (\d+), u\"([^\"]*)\", u\"([^\"]*)\", (\d+)\)\)", code, T, 'news text')
    if ship != 'TXT_KEY_' + T or int(n2) != n_: raise SystemExit('%s: the news names %s with %s citizens' % (T, ship, n2))
    py_one(r'for i in range\(gc\.getMAX_PC_PLAYERS\(\)\):\s*if i != iOwner and gc\.getPlayer\(i\)\.isAlive\(\):\s*CyInterface\(\)\.addMessage\(i, False, 16, sText,', code, T, 'news loop')
    py_one(r'news\(unit\.getOwner\(\), city\)', code, T, 'news call')
    disp = py_one(r'return u"([^"]*)" \+ str\(feastTurns\(\)\) \+ u"([^"]*)"', code, T, 'getDisplay text')
    # the same code on every ship: replace the per-ship values and compare with the first ship's
    norm = code
    for v_, k_ in ((hall, 'HALL'), (ship, 'SHIP'), (u'u"%s"' % star, 'STAR'), (u'u"%s"' % dist, 'DIST')):
        norm = norm.replace(v_, '@' + k_ + '@')
    norm = re.sub(r'return u"[^"]*" \+ str\(feastTurns\(\)\) \+ u"[^"]*"', '@DISPLAY@', norm)
    norm = re.sub(r'return u"[^"]*"\n', '@DISPLAY2@\n', norm)
    norm = norm.replace('iTurns = %s *' % ft, 'iTurns = @FT@ *')   # the festival factor is the same on every ship: kept
    norm = re.sub(r'(?<![\w.])(%d|%d|%s)(?![\w.])' % (n_, stay, years), lambda m: '@N@' if m.group(1) == str(n_) else ('@STAY@' if m.group(1) == str(stay) else '@YEARS@'), norm)
    norm = norm.replace('@FT@', ft)
    norm = re.sub(r'\s+', ' ', norm.strip())
    if not DEPART_TEMPLATE: DEPART_TEMPLATE['code'] = norm; DEPART_TEMPLATE['by'] = T
    elif norm != DEPART_TEMPLATE['code']:
        raise SystemExit('the Depart Python of %s differs from that of %s in more than its per-ship values' % (T, DEPART_TEMPLATE['by']))
    MISSIONS['MISSION_HZ_DEPART']['used'].append(T)
    news = inline(TXT[key].replace('%s1_civ_adjective', '%s4_civ_adjective').replace('%s2_ship', TXT[ship]).replace('%s3_city', '%s2_city')
                  .replace('%d4_citizens', str(n_)).replace('%s5_star', star).replace('%s6_distance', dist).replace('%d7_years', years))
    rec = {'kind': 'depart', 'n': name('MISSION_HZ_DEPART'), 'help': MISSIONS['MISSION_HZ_DEPART']['help'], 'terr': [], 'never': [], 'tech': None,
           'display': disp[0] + ft + disp[1], 'temp': TEMP_HAPPY, 'pop': n_, 'stay': stay, 'hall': hall, 'culture': culture, 'feast': [int(ft), int(fmin)],
           'star': star, 'ly': dist, 'years': int(years), 'news': news, 'msg': OUTCOMES[oT]['msg']}
    return [['Takes', '%d citizens, for good' % n_], ['City keeps', 'at least %d citizens' % stay], ['Culture on departure', format(culture, ',') + ' (scaled by game speed)']], rec

def read_action(act, T, d):
    """One <Action> of a unit -> (stat rows, mission record or None)."""
    ad = dict(kids(act)); mission = val(ad['MissionType'])
    if mission == 'MISSION_HZ_PERFORM': return read_perform(act, T, d)
    if mission == 'MISSION_HZ_DEPART': return read_depart(act, T, d)
    outs = []
    for o in act.iter():
        if strip(o.tag) != 'Outcome': continue
        od = dict(kids(o)); k = [int(val(c)) for c in o.iter() if strip(c.tag) == 'Constant']
        outs.append((int(val(od['iChance'])) if 'iChance' in od else 100, k[0] if k else 0))
    if mission == 'MISSION_HURRY_PRODUCTION_CARAVAN':
        return [['Delivers', format(outs[0][1], ',') + ' production (scaled with game costs)']], None
    if mission == 'MISSION_ENTERTAIN_CITY':
        return [['Entertains a city', ', '.join('%d%%: +%d culture' % o for o in outs)]], None
    if mission not in ('MISSION_PLANET_LAND', 'MISSION_HZ_SETTLE_PASSENGERS'):
        raise SystemExit('unhandled unit action %s in %s' % (mission, T))
    # ---- the two outcome missions of round 3
    extra = set(ad) - {'MissionType', 'iCost', 'ActionOutcomes'}
    if extra: raise SystemExit('unhandled action tags %s in %s' % (sorted(extra), T))   # bKill absent: the unit is used up (the default)
    if 'iCost' in ad:
        cost = dict(kids(only_child(ad['iCost'], 'Adapt', T, 'action cost')))
        if sorted(cost) != ['Constant', 'ID'] or val(cost['ID']) != 'ADAPT_DEFAULT' or val(cost['Constant']) != '0':
            raise SystemExit('unhandled action cost in %s' % T)
    od = dict(kids(only_child(ad['ActionOutcomes'], 'Outcome', T, 'ActionOutcomes')))
    extra = set(od) - {'OutcomeType', 'iChance', 'PythonName', 'Python', 'iPopulationBoost'}
    if extra or val(od['iChance']) != '100': raise SystemExit('unhandled outcome %s in %s' % (sorted(extra) or 'chance', T))
    code = od['Python'].text or ''
    calls = set(re.findall(r'\b([A-Za-z_][A-Za-z0-9_]*)\s*\(', code)) - {'if', 'for', 'in', 'not', 'and', 'or', 'return', 'u'}
    if calls - PY_CALLS: raise SystemExit('unhandled calls %s in the mission Python of %s' % (sorted(calls - PY_CALLS), T))
    if re.search(r'\b(while|import (?!traceback)|exec|eval|lambda|class)\b', code.replace('from CvPythonExtensions import CyGlobalContext', '')):
        raise SystemExit('unhandled statement in the mission Python of %s' % T)
    out = live_info('outcomeinfo', val(od['OutcomeType']))
    terr = py_list(py_one(r"\[gc\.getInfoTypeForString\('TERRAIN_'\+t\) for t in \[(.*?)\]\]", code, T, 'terrain list'), T, 'terrain list')
    terr = ['TERRAIN_' + t for t in terr]
    impass = [val(c) for c in d['TerrainImpassableTypes']] if 'TerrainImpassableTypes' in d else []
    passable = {val(dict(kids(c))['TerrainType']): val(dict(kids(c))['PassableTech']) for c in d['TerrainPassableTechs']} if 'TerrainPassableTechs' in d else {}
    places = []
    for t in terr:
        if t in impass and t not in passable: raise SystemExit('%s: the mission lists %s, which the unit can never enter' % (T, t))
        places.append({'n': name(t), 'tech': name(passable[t]) if t in impass else None})
    rec = {'n': name(mission), 'help': MISSIONS[mission]['help'] if mission in MISSIONS else None,
           'terr': places, 'never': [name(t) for t in impass if t not in passable and t in OPEN_SPACE],
           'tech': name(val(out['PrereqTech'])) if 'PrereqTech' in out and val(out['PrereqTech']) != val(d['PrereqTech']) else None,
           'display': py_one(r'def getDisplay\(unit,\s*plot\):\s*return u"([^"]*)"', code, T, 'getDisplay text')}
    if mission in MISSIONS: MISSIONS[mission]['used'].append(T)
    helptext = TXT[val(d['Help'])] if 'Help' in d else ''
    if mission == 'MISSION_PLANET_LAND':
        if val(od['OutcomeType']) != 'OUTCOME_UPGRADE_TO_PLANET_SETTLER' or 'iPopulationBoost' in od or ('bCity' in out and val(out['bCity']) == '1'):
            raise SystemExit('unhandled outcome of the founding mission in %s' % T)
        py_one(r"if iTerrain not in \[gc\.getInfoTypeForString\('TERRAIN_'\+t\) for t in \[[^\]]*\]\]:\s*return False", code, T, 'terrain test')
        py_one(r'return gc\.getPlayer\(unit\.getOwner\(\)\)\.canFound\(plot\.getX\(\),\s*plot\.getY\(\)\)', code, T, 'canFound test')
        py_one(r'player\.found\(plot\.getX\(\),\s*plot\.getY\(\)\)', code, T, 'found call')
        a, b = py_one(r'if (\d+) > city\.getPopulation\(\):\s*city\.setPopulation\((\d+)\)', code, T, 'population statement')
        if a != b: raise SystemExit('unhandled mission Python in %s: population %s / %s' % (T, a, b))
        bl = py_list(py_one(r'for szBuilding in \[(.*?)\]:', code, T, 'building list'), T, 'building list')
        py_one(r'if iBuilding != -1 and not city\.hasBuilding\(iBuilding\):\s*city\.changeHasBuilding\(iBuilding, True\)', code, T, 'building statement')
        missing = [x for x in bl if x not in HZB]
        if missing: raise SystemExit('%s: the mission gives buildings the pack does not have: %s' % (T, missing))
        if calls & {'foodConsumption', 'getYieldRate', 'isDisorder', 'isOccupation'}: raise SystemExit('unhandled test in the founding mission of %s' % T)
        # open-space terrains the ship may cross but cannot found a city in
        rec.update({'kind': 'found', 'pop': int(a), 'free': bl, 'nothere': [name(t) for t in OPEN_SPACE if t not in terr and not (t in impass and t not in passable)]})
        # the pack's own texts against the code
        m = re.search(r'with (\d+) population and (\w+) habitat buildings', rec['display'])
        if not m or int(m.group(1)) != int(a) or NUMBER_WORD.get(m.group(2)) != len(bl):
            content_notes.append('%s: the button text says "%s" but the mission gives %s population and %d buildings' % (T, rec['display'], a, len(bl)))
        m = re.search(r'starts with (\d+) population and (\w+) habitat buildings: (.*?)(?:\[NEWLINE\]|$)', helptext)
        if not m: content_notes.append('%s: the help text does not state the starting population and buildings in the usual sentence' % T)
        else:
            said = [x.strip() for x in re.split(r',| and ', m.group(3)) if x.strip()]
            if int(m.group(1)) != int(a) or NUMBER_WORD.get(m.group(2)) != len(bl) or said != [HZB[x] for x in bl]:
                content_notes.append('%s: the help text says %s population and %s; the mission gives %s population and %s' % (T, m.group(1), said, a, [HZB[x] for x in bl]))
        return [['Founds a city of', '%s citizens' % a], ['Free buildings', str(len(bl))]], rec
    if val(od['OutcomeType']) != 'OUTCOME_JOIN_CITY_POPULATION' or 'iPopulationBoost' not in od or val(out['bCity']) != '1':
        raise SystemExit('unhandled outcome of the passenger mission in %s' % T)
    if 'doOutcome' in calls: raise SystemExit('unhandled doOutcome in the passenger mission of %s' % T)
    py_one(r'if city is None or city\.getOwner\(\) != unit\.getOwner\(\):\s*return False', code, T, 'own-city test')
    py_one(r'if city\.isDisorder\(\) or city\.isOccupation\(\):\s*return False', code, T, 'disorder test')
    py_one(r"return iTerrain in \[gc\.getInfoTypeForString\('TERRAIN_'\+t\) for t in \[[^\]]*\]\]", code, T, 'terrain test')
    n_ = int(val(od['iPopulationBoost']))
    if calls - PY_CALLS or calls & {'canFound', 'found', 'setPopulation', 'changeHasBuilding'}: raise SystemExit('unhandled call in the passenger mission of %s' % T)
    # optional food test: refused when the city's food would not cover what it eats with the newcomers
    # (CvCity::foodConsumption(bNoAngry, iExtra) against the food yield, yield number 0)
    fed = False
    if calls & {'foodConsumption', 'getYieldRate'}:
        extra_pop = py_one(r'if city\.foodConsumption\(False, (\d+)\) > city\.getYieldRate\(0\):\s*return False', code, T, 'food test')
        if int(extra_pop) != n_: raise SystemExit('%s: the food test counts %s newcomers but the mission adds %d' % (T, extra_pop, n_))
        fed = True
    rec.update({'kind': 'join', 'pop': n_, 'fed': fed})
    if fed != bool(re.search(r'could not feed the newcomers', helptext)):
        content_notes.append('%s: the help text and the mission disagree about the food test (mission: %s)' % (T, 'has one' if fed else 'has none'))
    if not re.search(r'(^|\D)%d population' % n_, rec['display']):
        content_notes.append('%s: the button text says "%s" but the mission adds %d population' % (T, rec['display'], n_))
    if not re.search(r'gains %d population' % n_, helptext):
        content_notes.append('%s: the help text does not say "gains %d population"' % (T, n_))
    return [['Adds to a city', '%s citizens' % sg(n_)]], rec

units = []
for f in hz_files('Horizons_*_CIV4UnitInfos.xml'):
    batch = batch_of(f)
    if rnd(batch) == 8: continue   # round 8: its units (every age, the Fleet of Sol, animals, culture units) are read by build_r8.py
    for e in ET.parse(f).getroot().iter():
        if strip(e.tag) != 'UnitInfo': continue
        d = dict(kids(e)); T = val(d['Type'])
        extra = set(d) - U_SHOWN - U_SKIP
        if extra: raise SystemExit('unhandled unit tags %s in %s' % (sorted(extra), T))
        g = lambda k, dflt=0: int(val(d[k])) if k in d else dflt
        tech = TECHS[val(d['PrereqTech'])]
        flags = []
        if g('bOnlyDefensive'): flags.append('Can only defend')
        if g('bIgnoreBuildingDefense'): flags.append('Ignores building defences')
        if g('bCanMoveImpassable'): flags.append('Crosses impassable plots')
        if g('bRivalTerritory'): flags.append('May enter rival territory')
        if g('bPillage'): flags.append('Can pillage')
        if g('bNoCapture'): flags.append('Cannot capture cities')
        if g('bMilitaryHappiness'): flags.append('Counts for military happiness')
        stats = []
        if g('iCombat'): stats.append(['Strength', str(g('iCombat'))])
        stats.append(['Moves', str(g('iMoves'))])
        stats.append(['Cost', format(g('iCost'), ',')])
        if g('iCityAttack'): stats.append(['City attack', sg(g('iCityAttack'), '%')])
        if g('iCityDefense'): stats.append(['City defence', sg(g('iCityDefense'), '%')])
        if g('iChanceFirstStrikes'): stats.append(['First-strike chances', str(g('iChanceFirstStrikes'))])
        if g('iCollateralDamage'): stats.append(['Collateral damage', '%d%% (max %d%%, %d units)' % (g('iCollateralDamage'), g('iCollateralDamageLimit'), g('iCollateralDamageMaxUnits'))])
        if g('iWithdrawalProb'): stats.append(['Withdrawal', '%d%%' % g('iWithdrawalProb')])
        if g('iEarlyWithdraw'): stats.append(['Early withdrawal', '%d%%' % g('iEarlyWithdraw')])
        if g('iPursuit'): stats.append(['Pursuit', '%d%%' % g('iPursuit')])
        if g('iCombatLimit') and g('iCombatLimit') != 100: stats.append(['Damage limit', '%d%%' % g('iCombatLimit')])
        if g('iBaseFoodChange'): stats.append(['Delivers', format(g('iBaseFoodChange'), ',') + ' food (scaled by game speed)'])
        if 'UnitCombatMods' in d:
            for c in d['UnitCombatMods']:
                x = dict(kids(c)); stats.append(['vs ' + ucname(val(x['UnitCombatType'])), sg(int(val(x['iUnitCombatMod'])), '%')])
        if 'FreePromotions' in d:
            stats.append(['Starts with', ', '.join(name(val(dict(kids(c))['PromotionType'])) for c in d['FreePromotions'])])
        missions = []
        if 'Actions' in d:
            for act in d['Actions']:
                rows, mrec = read_action(act, T, d)
                stats += rows
                if mrec: missions.append(mrec)
        if len(missions) > 1: raise SystemExit('unhandled: more than one outcome mission on %s' % T)
        built = []
        if 'PrereqAndBuildings' in d: built.append('needs ' + ', '.join(name(val(c)) for c in d['PrereqAndBuildings']))
        if 'PrereqOrBuildings' in d: built.append('one of ' + ', '.join(name(val(c)) for c in d['PrereqOrBuildings']))
        res = []
        if 'BonusType' in d: res.append(name(val(d['BonusType'])))
        if 'PrereqBonuses' in d: res.append('one of ' + ', '.join(name(val(c)) for c in d['PrereqBonuses']))
        if 'TrainCondition' in d: res.append(gom_list(d['TrainCondition']))
        aid = art_id(T)
        help_expected.append(T)
        gtext = game_html(T)
        if gtext: dump_used.add(T)
        units.append({
            'id': T, 'n': TXT[val(d['Description'])], 'ic': ic(aid), 'batch': batch, 'r': rnd(batch),
            'tech': tech['desc'], 'era': ERAS.index(tech['era']), 'tx': tech['x'], 'kind': ucname(val(d['Combat'])),
            'stats': stats, 'flags': flags, 'built': built, 'res': res, 'where': [name(val(c)) for c in d['MapCategoryTypes']],
            'obs': name(val(d['ObsoleteTech'])) if 'ObsoleteTech' in d else None,
            'up': [name(val(dict(kids(c))['UnitType']) if len(c) else val(c)) for c in d['UnitUpgrades']] if 'UnitUpgrades' in d else [],
            'max': g('iMaxPlayerInstances', 0) if g('iMaxPlayerInstances', 0) > 0 else 0,
            # round 6: CvGame::isUnitMaxedOut counts the units EVER created, so a limit of 1 means one in the whole game
            'gmax': g('iMaxGlobalInstances', 0) if g('iMaxGlobalInstances', 0) > 0 else 0,
            'help': rich(TXT[val(d['Help'])]) if 'Help' in d else '', 'game': gtext,
            'strat': inline(TXT.get('TXT_KEY_' + T + '_STRATEGY', '')), 'pedia': rich(TXT[val(d['Civilopedia'])]),
            'mission': missions[0] if missions else None,
            # bFood: while a city builds the unit its food surplus counts as production and the city does not grow
            # (CvCity::isFoodProduction, CvCity::foodDifference); the game's help text does not say so
            'food': bool(g('bFood')),
            '_builds': [val(c) for c in d['Builds']] if 'Builds' in d else [],
        })
units.sort(key=lambda u: (u['r'], u['era'], u['tx'], u['n']))
# round 6: a Departure Hall no city can build; the Depart action of its worldship puts it into the city the ship left from.
# It takes the era and technology column of that ship.
for u in units:
    m = u['mission']
    if not m or m['kind'] != 'depart': continue
    h = BIX[m['hall']]
    if h['cost'] != -1 or h['tech'] is not None or h.get('grant'): raise SystemExit('%s: the hall of %s is not an event-only building' % (h['id'], u['id']))
    h['era'] = u['era']; h['tx'] = u['tx']; h['grant'] = {'how': 'depart', 'unit': u['id'], 'un': u['n'], 'star': m['star'], 'pop': m['pop']}
for T, m in MISSIONS.items():
    if not m['used']: raise SystemExit('the mission %s is used by no unit of the pack: it would be left off the page' % T)
for T, o in OUTCOMES.items():
    # round 8 (DV): its outcome belongs to a unit of round 8, which build_r8.py reads and checks
    if not o['used'] and rnd(o['batch']) != 8: raise SystemExit('the outcome %s is used by no unit of the pack: it would be left off the page' % T)

# ---------------------------------------------------------------- tile improvements, their builds, and who builds them
# Not shown on purpose: ArtDefineTag; bExtraterresial (read by the engine but used by no code of this build);
# iAdvancedStartCost (-1 = cannot be bought in an advanced start, as every space improvement).
IMP_KNOWN = set('Type Description Civilopedia ArtDefineTag bExtraterresial YieldChanges PrereqTech iAdvancedStartCost iUpgradeTime '
                'iPillageGold TerrainMakesValids ImprovementUpgrade TechYieldChanges ImprovementPillage bOutsideBorders'.split())
BUILD_KNOWN = set('Type Description PrereqTech iTime iCost bKill ImprovementType EntityEvent HotKey iHotKeyPriority Button'.split())
improvements = []; IMPX = {}
for f in hz_files('Horizons_*_CIV4ImprovementInfos.xml'):
    batch = batch_of(f)
    if batch == 'TR': continue   # round 7: existing improvements that work the new map resources, read by build_r7.py
    if rnd(batch) == 8: continue   # round 8: improvements of Earth and of the living worlds (WI, WT), read by build_r8.py
    if batch == 'BR': continue     # round 9: the improvements of the resources of open space, read by build_r9.py
    if batch in ROUND10: continue  # round 10: complementary improvements, read by build_r10.py
    for e in ET.parse(f).getroot().iter():
        if strip(e.tag) != 'ImprovementInfo': continue
        d = dict(kids(e)); T = val(d['Type'])
        extra = set(d) - IMP_KNOWN
        if extra: raise SystemExit('unhandled improvement tags %s in %s' % (sorted(extra), T))
        if val(d['Description']) != 'TXT_KEY_' + T: raise SystemExit('unexpected text key of %s' % T)
        if val(d['iAdvancedStartCost']) != '-1': raise SystemExit('unhandled advanced-start cost of %s' % T)
        base = arr(d['YieldChanges'])
        if len(base) != 3: raise SystemExit('unhandled YieldChanges of %s' % T)
        rungs = []
        for c in (d['TechYieldChanges'] if 'TechYieldChanges' in d else []):
            x = dict(kids(c))
            if set(x) != {'PrereqTech', 'TechYields'}: raise SystemExit('unhandled TechYieldChange in %s' % T)
            ys = arr(x['TechYields'])
            if len(ys) != 3: raise SystemExit('unhandled TechYields of %s' % T)
            tk = val(x['PrereqTech'])
            rungs.append({'tech': name(tk), 'tx': TECHS[tk]['x'], 'era': ERAS.index(TECHS[tk]['era']), 'y': ys})
        if len(set(r['tech'] for r in rungs)) != len(rungs): raise SystemExit('%s names one technology twice (the game keeps only the last)' % T)
        rungs.sort(key=lambda r: r['tx'])
        terr = []; under = []
        for c in d['TerrainMakesValids']:
            x = dict(kids(c))
            if set(x) != {'TerrainType', 'bMakesValid'} or val(x['bMakesValid']) != '1': raise SystemExit('unhandled TerrainMakesValid in %s' % T)
            terr.append(name(val(x['TerrainType'])))
            # what the bare tile yields (the terrain is an entry of the mod, outside the pack); the improvement adds to it
            live = live_info('terraininfo', val(x['TerrainType']))
            under.append((arr(live['Yields']) + [0, 0, 0])[:3] if 'Yields' in live else [0, 0, 0])
        tech = TECHS[val(d['PrereqTech'])]
        aid = art_id(T)
        art_want['icon'].add(aid)
        rec = {
            'id': T, 'n': TXT[val(d['Description'])], 'ic': ic(aid), 'batch': batch, 'r': rnd(batch),
            'tech': tech['desc'], 'era': ERAS.index(tech['era']), 'tx': tech['x'],
            'y': base, 'rungs': rungs, 'full': [base[i] + sum(r['y'][i] for r in rungs) for i in range(3)],
            'terr': terr, 'out': 'bOutsideBorders' in d and val(d['bOutsideBorders']) == '1',
            'under': under[0] if all(u == under[0] for u in under) else None,   # the same on every terrain it may stand on, else left out
            'pgold': int(val(d['iPillageGold'])) if 'iPillageGold' in d else 0,
            'pedia': rich(TXT[val(d['Civilopedia'])]),
            # round 8: the help dump has the game's own text of improvements too (catalog\dump_r8.py, getImprovementHelp)
            'game': (help_expected.append(T) or dump_used.add(T) or game_html(T)) if T in DUMP else None,
            '_up': val(d['ImprovementUpgrade']) if 'ImprovementUpgrade' in d else None,
            '_time': int(val(d['iUpgradeTime'])) if 'iUpgradeTime' in d else 0,
            '_down': val(d['ImprovementPillage']) if 'ImprovementPillage' in d else None,
        }
        improvements.append(rec); IMPX[T] = rec
for r in improvements:
    up, down = r.pop('_up'), r.pop('_down'); t = r.pop('_time')
    if (up is None) != (t == 0): raise SystemExit('%s: ImprovementUpgrade and iUpgradeTime do not go together' % r['id'])
    for x in (up, down):
        if x and x not in IMPX: raise SystemExit('%s points at %s, which is not an improvement of the pack' % (r['id'], x))
    # growth: iUpgradeTime turns of being worked at Normal speed, and only once the next stage's own technology is known
    r['up'] = {'id': up, 'n': IMPX[up]['n'], 'turns': t, 'tech': IMPX[up]['tech']} if up else None
    r['down'] = {'id': down, 'n': IMPX[down]['n']} if down else None
    # buildings tied to it: 'need' = one must lie within the city's reach to build it, 'free' = free specialists per tile
    r['users'] = [{'id': b['id'], 'need': r['id'] in b['_impneed'], 'free': b['_impfree'].get(r['id'], 0)}
                  for b in buildings if r['id'] in b['_impneed'] or r['id'] in b['_impfree']]
    r['builds'] = []
for b in buildings:
    for x in list(b['_impneed']) + list(b['_impfree']):
        if x.startswith('IMPROVEMENT_HZ_') and x not in IMPX and x not in R8_IMPROVEMENTS: raise SystemExit('%s names the improvement %s, which the pack does not have' % (b['id'], x))
for r in improvements:   # 'from' needs every 'up' resolved first
    r['from'] = [{'id': o['id'], 'n': o['n']} for o in improvements if o['up'] and o['up']['id'] == r['id']]
builds = []; BUILDX = {}
for f in hz_files('Horizons_*_CIV4BuildInfos.xml'):
    batch = batch_of(f)
    if rnd(batch) == 8: continue   # round 8: builds of its improvements and routes (WI, WT), read by build_r8.py
    if batch == 'BR': continue     # round 9: the builds of BR's improvements, read by build_r9.py
    if batch in ROUND10: continue  # round 10: builds of its improvements, read by build_r10.py
    for e in ET.parse(f).getroot().iter():
        if strip(e.tag) != 'BuildInfo': continue
        d = dict(kids(e)); T = val(d['Type'])
        extra = set(d) - BUILD_KNOWN
        if extra: raise SystemExit('unhandled build tags %s in %s' % (sorted(extra), T))
        it = val(d['ImprovementType']) if 'ImprovementType' in d else None
        if it not in IMPX: raise SystemExit('unhandled build %s: it does not place an improvement of the pack' % T)
        if val(d['bKill']) != '0': raise SystemExit('unhandled build %s: it uses up the worker' % T)
        tech = TECHS[val(d['PrereqTech'])]
        rec = {'id': T, 'n': inline(TXT[val(d['Description'])]), 'imp': it, 'batch': batch, 'r': rnd(batch),
               'tech': tech['desc'], 'era': ERAS.index(tech['era']), 'tx': tech['x'],
               'work': int(val(d['iTime'])), 'gold': int(val(d['iCost'])), 'by': []}
        builds.append(rec); BUILDX[T] = rec; IMPX[it]['builds'].append(T)
for r in improvements:
    if not r['builds']: raise SystemExit('the improvement %s has no build: nothing could place it' % r['id'])

# Merge entries: a file named zDepend_* re-declares units that already exist, and the game merges what it carries into
# them. Two kinds exist: new unique names for great people (see "great-people names" below) and, since round 3, extra
# worker builds. Each entry must be exactly one of the two.
WORKER_MERGE_TAGS = {'Type', 'Builds', 'FormationType'}
NAME_MERGE_TAGS = {'Type', 'UniqueNames', 'FormationType'}
workers = []; name_merges = []
for f in hz_files('zDepend_Horizons_*_CIV4UnitInfos.xml'):
    batch = batch_of(f)
    if batch == 'TX': continue   # round 7: units moved onto a new technology (re-homes), read by build_r7.py
    # round 8: merge entries of live units (upgrade edges, sub-combats, missionaries, great people's buildings, worker
    # builds) are read by build_r8.py; the great-people names of the guide batch KY are read here like every round's
    if rnd(batch) == 8 and batch != 'KY': continue
    if batch == 'BR': continue     # round 9: BR's builds for the three space workers, read by build_r9.py
    if batch in ROUND10: continue  # round 10: the builds its workers gain, read by build_r10.py
    for e in ET.parse(f).getroot().iter():
        if strip(e.tag) != 'UnitInfo': continue
        d = dict(kids(e)); T = val(d['Type'])
        if '_HZ_' in T: raise SystemExit('the merge file %s declares a unit of the pack itself (%s)' % (os.path.basename(f), T))
        # FormationType is restated on purpose (review R2: a merge entry without it would clear it); it changes nothing visible
        if 'FormationType' in d and val(d['FormationType']) != 'FORMATION_TYPE_DEFAULT':
            raise SystemExit('unexpected FormationType %s in the merge entry %s' % (val(d['FormationType']), T))
        if 'UniqueNames' in d and not (set(d) - NAME_MERGE_TAGS): name_merges.append((batch, T, d))
        elif 'Builds' in d and not (set(d) - WORKER_MERGE_TAGS):
            live = live_info('unitinfo', T)
            if val(live['FormationType']) != 'FORMATION_TYPE_DEFAULT': raise SystemExit('%s: the merge entry restates a FormationType the unit does not have' % T)
            gains = [val(c) for c in d['Builds']]
            for b in gains:
                if b not in BUILDX: raise SystemExit('the merge entry %s adds %s, which is not a build of the pack' % (T, b))
                BUILDX[b]['by'].append(T)
            had = [val(c) for c in live['Builds']] if 'Builds' in live else []
            tech = TECHS[val(live['PrereqTech'])]
            workers.append({'id': T, 'n': name(T), 'batch': batch, 'r': rnd(batch), 'gains': gains, 'had': len(had),
                            'tech': tech['desc'], 'era': ERAS.index(tech['era']), 'tx': tech['x'],
                            'rate': int(val(live['iWorkRate'])), 'limit': int(val(live['iMaxPlayerInstances'])) if 'iMaxPlayerInstances' in live and int(val(live['iMaxPlayerInstances'])) > 0 else 0})
        else:
            raise SystemExit('unhandled tags %s in the merge entry %s' % (sorted(set(d) - {'Type', 'FormationType'}), T))
# units of the pack itself that carry one of these builds
for u in units:
    for b in u.pop('_builds'):
        if b in BUILDX: BUILDX[b]['by'].append(u['id'])
for b in builds:
    if not b['by']: raise SystemExit('no unit can perform %s' % b['id'])
    b['by'] = [{'id': t, 'n': name(t)} for t in b['by']]
workers.sort(key=lambda w: w['tx'])
# CvPlot::getBuildTime multiplies the work of every build by the build percentage of the era the GAME STARTED in (not the
# current era): 140 for the usual start in the first era. The page needs it to turn work into worker turns.
_era0 = live_info('erainfo', ERAS[0])
start_build = {'era': ERA_NAME[ERAS[0]], 'pct': int(val(_era0['iBuildPercent'])) if 'iBuildPercent' in _era0 else 100}

# ---------------------------------------------------------------- round 6: the names of the stories, reports and letters
# Their XML has no title text. The in-game guide (batch AG) names them from tables in its generator, tools\gen_ag.py
# (AW_TITLE, AO_TITLE, AX_TITLE) and, for the Earth stories, from the story table of batch AV (staging\AV\_work\gen_av.py,
# story(name, era, techs, obsolete, title, ...)). The page uses the same tables, so both show the same names; the
# cross-check compares them with the installed guide pages.
R6_TITLE = {}
def _literal_dicts(path, names):
    out = {}
    if os.path.exists(path):
        for node in ast.parse(open(path, encoding='utf-8').read()).body:
            if isinstance(node, ast.Assign) and len(node.targets) == 1 and getattr(node.targets[0], 'id', None) in names:
                out[node.targets[0].id] = ast.literal_eval(node.value)
    return out
_ag = _literal_dicts(os.path.join(DEV, 'tools', 'gen_ag.py'), ('AW_TITLE', 'AO_TITLE', 'AX_TITLE'))
for _k, _v in _ag.get('AO_TITLE', {}).items(): R6_TITLE['EVENTTRIGGER_HZ_AO_' + _k] = _v
for _k, _v in _ag.get('AX_TITLE', {}).items(): R6_TITLE['EVENTTRIGGER_HZ_AX_' + _k] = _v
for _k, _v in _ag.get('AW_TITLE', {}).items(): R6_TITLE['FEATURE_PLATY_HZ_NW_' + _k] = _v   # a story: keyed by its wonder
_gav = os.path.join(STAGING, 'AV', '_work', 'gen_av.py')
if os.path.exists(_gav):
    for _n in ast.walk(ast.parse(open(_gav, encoding='utf-8').read())):
        if isinstance(_n, ast.Call) and getattr(_n.func, 'id', '') == 'story' and len(_n.args) >= 5:
            R6_TITLE['FEATURE_PLATY_HZ_NW_' + ast.literal_eval(_n.args[0])] = ast.literal_eval(_n.args[4])
def r6_title(key, text):
    """The guide's name for a report, a letter or a wonder story, with a capital first letter; without one, the opening
    words of the event's own text (and a line in the build log)."""
    t = R6_TITLE.get(key)
    if t: return t[:1].upper() + t[1:]
    words = re.sub(r'<[^>]+>', '', text).split()
    print('no guide name for %s: the page uses the opening words of its text' % key)
    return ' '.join(words[:6]).rstrip('.,;:') + ' …'

# ---------------------------------------------------------------- round 6: the story pacer of HzAtlas.py (read at the top)
PACED = {}   # trigger -> pacing record, filled by the event reader for every trigger with PythonCanDo hzAtlasStoryTurn
_pace_rank = collections.Counter()
def story_pace(T):
    """What hzAtlasStoryTurn (HzAtlas.storyTurn) does for trigger T. Ranks follow the trigger index order, which is the
    order of the module files and of the triggers inside them; this builder reads both in the same order."""
    if T in ATLAS['AX_LETTERS']:
        r = list(ATLAS['AX_LETTERS']).index(T)
        return {'k': 'letter', 'rank': r + 1, 'after': ATLAS['AX_SPACING'] * (r + 1)}
    for prefix, period, step in ATLAS['STORY_PACE']:
        if T.startswith(prefix):
            r = _pace_rank[prefix]; _pace_rank[prefix] += 1
            return {'k': 'cycle', 'period': period, 'slot': (r * step) % period}
    return {'k': 'free'}

# ---------------------------------------------------------------- events
EV = {}; TRIG = []; TRIG5 = []   # TRIG5: the world races and sagas of round 5, read by their own reader below
TRIG_AY = []                     # round 6: the Great Survey (batch AY), read by its own reader in the round-6 part
TRIG_TX = []                     # round 7: the Old Books and the Prospectors (batch TX), read by build_r7.py
TRIG8 = []                       # round 8: stories, the destinies' events, the Great Filters, DA's core - read by build_r8.py
TRIG9 = []                       # round 9: the Lodes survey (batch BA), read by build_r9.py
EV_BATCH = {}
for f in hz_files('Horizons_*_CIV4EventInfos.xml'):
    for e in ET.parse(f).getroot().iter():
        if strip(e.tag) == 'EventInfo':
            T = val(dict(kids(e))['Type'])
            if T in EV: raise SystemExit('the event %s is defined twice' % T)
            EV[T] = e; EV_BATCH[T] = batch_of(f)
for f in hz_files('Horizons_*_CIV4EventTriggerInfos.xml'):
    for e in ET.parse(f).getroot().iter():
        if strip(e.tag) == 'EventTriggerInfo': (TRIG5 if rnd(batch_of(f)) == 5 else TRIG8 if rnd(batch_of(f)) == 8 else TRIG9 if rnd(batch_of(f)) == 9 else TRIG_AY if batch_of(f) == 'AY' else TRIG_TX if batch_of(f) == 'TX' else TRIG).append((batch_of(f), e))
YIELD_WORD = {'YIELD_FOOD': 'food', 'YIELD_PRODUCTION': 'production', 'YIELD_COMMERCE': 'commerce'}
def att(n): return ('+%d' % n) if n > 0 else '−%d' % -n
def ev_effects(e, depth=0, side=None):
    """An event's effects as plain lines. side (a dict) collects what the page shows with a link or as a quote: 'grant'
    = buildings the event puts into the city, 'fu' = follow-ups that show a message, 'msg' = the message of this event."""
    d = dict(kids(e)); out = []; T = val(d['Type'])
    if side is None: side = {}
    g = lambda k: int(val(d[k])) if k in d else 0
    if g('iGold'):
        # CvPlayer::applyEvent: a gain is iGold plus up to iRandomGold; a loss is iGold minus up to |iRandomGold|, so the
        # second figure of a loss is the larger loss (the game says "Subtract between 12000 and 16000"). The pack writes
        # iRandomGold with the sign of iGold; the other sign is not something this builder can word.
        a = g('iGold'); r = g('iRandomGold')
        if r and (r > 0) != (a > 0): raise SystemExit('unhandled event gold in %s: iGold %d with iRandomGold %d of the other sign' % (T, a, r))
        s = (sg(a) if not r else ('%s to %s' % (sg(a), sg(a + r)))) + ' gold'
        if g('bGameSpeedScale'): s += ' (scaled by game speed)'
        # bGoldToPlayer: the other civilization's gold changes by the opposite amount (CvPlayer::applyEvent), and
        # CvPlayer::canDoEvent offers the choice only if the paying side has the gold
        if g('bGoldToPlayer'): s += ', paid to the other civilization' if a < 0 else ', paid by the other civilization (offered only if it has the gold)'
        out.append(s)
    elif g('iRandomGold'):
        raise SystemExit('unhandled event gold in %s: iRandomGold without iGold does nothing in this engine' % T)
    elif g('bGoldToPlayer'): raise SystemExit('unhandled event %s: bGoldToPlayer without gold' % T)
    if g('iCulture'): out.append(sg(g('iCulture')) + ' culture in the city')
    if g('iEspionagePoints'): out.append('%s espionage points against the other civilization' % sg(g('iEspionagePoints')) + (' (scaled by game speed)' if g('bGameSpeedScale') and not g('iGold') else ''))
    if g('iHappy'): out.append(sg(g('iHappy')) + ' happiness in the city, permanently')
    if g('iHealth'): out.append(sg(g('iHealth')) + ' health in the city, permanently')
    if g('iHappyTurns'): out.append('%s happiness in the city for %d turns' % (sg(TEMP_HAPPY), g('iHappyTurns')))   # CvCity::changeHappinessTimer
    if g('iHurryAnger'): out.append('%d dose%s of hurry anger in the city' % (g('iHurryAnger'), 's' if g('iHurryAnger') > 1 else ''))
    if g('iPopulationChange'): out.append(sg(g('iPopulationChange')) + ' population')
    if g('iRevoltTurns'): out.append('%d turn%s of disorder in the city' % (g('iRevoltTurns'), 's' if g('iRevoltTurns') > 1 else ''))
    # CvPlayer::getBestEventTech: the event's own Tech, or else the technology being researched (no event of the pack has
    # tech flavours); isValidEventTech offers the choice only while that technology can be researched
    if g('iTechPercent'):
        if 'Tech' in d: out.append('%s%% of the cost of %s (offered only while it can be researched)' % (sg(g('iTechPercent')), name(val(d['Tech']))))
        else: out.append('%s%% of the cost of the technology you are researching' % sg(g('iTechPercent')))
    elif 'Tech' in d: raise SystemExit('unhandled event %s: Tech without iTechPercent' % T)
    if g('bGoldenAge'): out.append('Starts a golden age')
    # CvPlot::applyEvent puts the resource on the event's plot; CvPlot::canApplyEvent offers the choice only if it fits there
    if 'BonusType' in d or g('iBonusChange'):
        if g('iBonusChange') != 1 or 'BonusType' not in d: raise SystemExit('unhandled resource change in %s' % T)
        out.append('%s appears on the plot the event picked (offered only if that plot can hold it)' % name(val(d['BonusType'])))
    # CvCity::applyEvent -> changeHasBuilding; CvCity::canApplyEvent offers it only to a city without the building
    if 'Building' in d or g('iBuildingChange'):
        if g('iBuildingChange') != 1 or 'Building' not in d or val(d['Building']) not in HZB:
            raise SystemExit('unhandled building change in %s (only a building of the pack, given once, is known)' % T)
        if depth: raise SystemExit('unhandled: the follow-up event %s grants a building' % T)
        side.setdefault('grant', []).append(val(d['Building']))
    # LocalInfoText: CvPlayer::applyEvent shows it as a message once the event has happened (the pack: follow-ups only)
    if 'LocalInfoText' in d:
        if not depth: raise SystemExit('unhandled LocalInfoText on the choice %s' % T)
        side['msg'] = inline(TXT[val(d['LocalInfoText'])])
    if 'FreeUnit' in d:
        n = g('iNumFreeUnits') or 1; out.append(('1 free %s' % name(val(d['FreeUnit']))) if n == 1 else ('%d free units: %s' % (n, name(val(d['FreeUnit'])))))
    if 'BuildingExtraCommerces' in d:
        for c in d['BuildingExtraCommerces']:
            x = dict(kids(c)); out.append('%s %s from the %s in the city' % (sg(int(val(x['iExtraCommerce']))), val(x['CommerceType']).split('_')[1].lower(), name(val(x['Building']))))
    if 'BuildingExtraYields' in d:
        for c in d['BuildingExtraYields']:
            x = dict(kids(c)); out.append('%s %s from the %s in the city' % (sg(int(val(x['iExtraYield']))), val(x['YieldType']).split('_')[1].lower(), name(val(x['Building']))))
    if 'PlotExtraYields' in d:
        for c in d['PlotExtraYields']:
            x = dict(kids(c)); out.append('%s %s on the plot the event picked, permanently' % (sg(int(val(x['iExtraYield']))), YIELD_WORD[val(x['YieldType'])]))
    if 'FreeSpecialistCounts' in d:
        for c in d['FreeSpecialistCounts']:
            x = dict(kids(c)); n = int(val(x['iFreeSpecialistCount'])); out.append('%d free %s%s in the city' % (n, name(val(x['SpecialistType'])), 's' if n > 1 else ''))
    if 'UnitCombatPromotions' in d:
        for c in d['UnitCombatPromotions']:
            x = dict(kids(c)); out.append('All your %s units get %s, also those built later' % (ucname(val(x['UnitCombat'])), name(val(x['Promotion']))))
    a, o = g('iAttitudeModifier'), g('iOurAttitudeModifier')
    if a and a == o: out.append('Relations with the other civilization %s, both ways' % att(a))
    else:
        if a: out.append('%s attitude of the other civilization towards you' % att(a))
        if o: out.append('%s in how the other civilization remembers you' % att(o))
    if 'AdditionalEvents' in d:
        if depth: raise SystemExit('unhandled: the follow-up event %s has follow-ups of its own' % T)
        for c in d['AdditionalEvents']:
            x = dict(kids(c)); sub_side = {}; sub = ev_effects(EV[val(x['Event'])], 1, sub_side)
            out.append('%s%% chance of a follow-up: %s' % (val(x['iEventChance']), '; '.join(sub) if sub else 'no further effect'))
            if 'msg' in sub_side: side.setdefault('fu', []).append({'p': int(val(x['iEventChance'])), 'msg': sub_side['msg']})
    if 'PrereqTech' in d: out.append('Offered only with ' + name(val(d['PrereqTech'])))
    known = set('Type Description bPickCity Button iAIValue LocalInfoText OtherPlayerPopup iGold iRandomGold bGameSpeedScale iCulture '
                'iEspionagePoints iHappy iHealth iHappyTurns iHurryAnger iPopulationChange iRevoltTurns iTechPercent bGoldenAge FreeUnit '
                'iNumFreeUnits BuildingExtraCommerces BuildingExtraYields PlotExtraYields FreeSpecialistCounts UnitCombatPromotions '
                'iAttitudeModifier iOurAttitudeModifier AdditionalEvents PrereqTech Tech BonusType iBonusChange Building iBuildingChange '
                'bGoldToPlayer'.split())
    extra = set(d) - known
    if extra: raise SystemExit('unhandled event tags %s in %s' % (extra, T))
    return out
SMALL = set('a an and at by for in of on or the to with'.split())
def title_of(T):
    # the batch code that rounds 2 and 4 put into some Types (EVENTTRIGGER_HZ_EL_..., EVENTTRIGGER_HZ_QZ_...) is not a word
    t = re.sub(r'^EVENTTRIGGER_HZ_((E[EL]|Q[AHZ])_)?', '', T).replace('_', ' ').lower().split()
    w = ' '.join(x if (i and x in SMALL) else x[:1].upper() + x[1:] for i, x in enumerate(t))
    return w.replace('Habitat Ai', 'Habitat AI').replace('Helium3', 'Helium-3').replace('Fools Gold', "Fool's Gold").replace('Durer Rhinoceros', "Dürer's Rhinoceros")
PLOT_TYPE = {0: 'a peak', 1: 'a hill', 2: 'flat land', 3: 'water'}
TRIG_KNOWN = set('Type WorldNewsTexts TriggerTexts EventArt iPercentGamesActive iWeight bRecurring bGlobal bPickCity bPickPlayer bShowPlot '
                 'bOwnPlot iNumPlotsRequired iPlotType TerrainsRequired FeaturesRequired ImprovementsRequired BonusesRequired BuildingsRequired '
                 'iNumBuildings iMinPopulation AndPreReqs ObsoleteTechs OtherPlayerHasTech iOtherPlayerShareBorders Events '
                 'OrPreReqs PythonCanDo'.split())   # round 6: the era gateways of the Spirit of the Age, the story pacer
OTHER_PLAYER_TAGS = ('OtherPlayerPopup', 'iAttitudeModifier', 'iOurAttitudeModifier', 'bGoldToPlayer', 'iEspionagePoints')
GRANTS = collections.defaultdict(list)   # building -> [(trigger, number of the choice)] of the events that put it into a city
events = []
for batch, e in TRIG:
    d = dict(kids(e)); T = val(d['Type'])
    extra = set(d) - TRIG_KNOWN
    if extra: raise SystemExit('unhandled trigger tags %s in %s' % (sorted(extra), T))
    g = lambda k: int(val(d[k])) if k in d else 0
    art = os.path.splitext(os.path.basename(val(d['EventArt'])))[0] if 'EventArt' in d else None
    if art: art_want['event'].add(art)
    reqb = [val(c) for c in d['BuildingsRequired']] if 'BuildingsRequired' in d else []
    techs = [val(c) for c in d['AndPreReqs']] if 'AndPreReqs' in d else []
    ortechs = [val(c) for c in d['OrPreReqs']] if 'OrPreReqs' in d else []   # round 6 (AA): any one of them
    if ortechs and techs: raise SystemExit('%s: AndPreReqs and OrPreReqs together are unhandled' % T)
    obs = [val(c) for c in d['ObsoleteTechs']] if 'ObsoleteTechs' in d else []
    pace = None
    if 'PythonCanDo' in d and rnd(batch) == 7:   # round 7: the stories' pacer of HzTapestry.py (build_r7.story_pace)
        pace = build_r7.story_pace(T, val(d['PythonCanDo']))
    elif 'PythonCanDo' in d:
        if val(d['PythonCanDo']) != 'hzAtlasStoryTurn' or not ATLAS: raise SystemExit('%s: unhandled PythonCanDo %s' % (T, val(d['PythonCanDo'])))
        pace = story_pace(T)
        if pace['k'] == 'free': raise SystemExit('%s calls the story pacer, which does not pace it' % T)
    text = None
    for c in d['TriggerTexts'].iter():
        if strip(c.tag) == 'Text': text = TXT[val(c)]
    # The popup text of a trigger fills %s1 with the OTHER civilization's adjective (CvPlayer::initTriggeredData; world
    # news and follow-up messages use %s1 for the player's own), so on the page it is "(foreign)". Without a picked
    # civilization it would be empty in the game.
    if re.search(r'%s(?![125]_)\d', text): raise SystemExit('%s: unhandled placeholder in the trigger text: %s' % (T, re.findall(r'%s\d+\w*', text)))
    if '%s1_civ_adjective' in text:
        if not g('bPickPlayer'): raise SystemExit('%s: the trigger text names another civilization (%%s1), but the trigger picks none' % T)
        text = text.replace('%s1_civ_adjective', '%s4_civ_adjective')
    if 'WorldNewsTexts' not in d and rnd(batch) < 6: raise SystemExit('%s: a trigger without world news is unhandled before round 6' % T)
    news = TXT[val(list(d['WorldNewsTexts'])[0])] if 'WorldNewsTexts' in d else ''   # round 6 (AA): no world news
    # world news: %s1 the player's own adjective, %s2 the city, %s4 the other civilization's adjective
    if re.search(r'%s(?![124]_)\d', news) or ('%s4_civ_adjective' in news and not g('bPickPlayer')):
        raise SystemExit('%s: unhandled placeholder in the world news text: %s' % (T, re.findall(r'%s\d+\w*', news)))
    w = g('iWeight')
    # round 6: stories of the natural wonders (AV, AW), the Spirit of the Age (AA), reports from afar (AO), worldship letters (AX)
    R6_KIND = {'AV': 'story', 'AW': 'story', 'AA': 'age', 'AO': 'report', 'AX': 'letter'}
    if rnd(batch) == 6 and batch not in R6_KIND: raise SystemExit('%s: an event of round 6 in batch %s, which has no kind on the page' % (T, batch))
    # round 7: the true stories of the threads (ZA, ZB, ZC), one technology each
    R7_KIND = {'ZA': 'tale', 'ZB': 'tale', 'ZC': 'tale'}
    if rnd(batch) == 7 and (batch not in R7_KIND or not pace): raise SystemExit('%s: an event of round 7 in batch %s, which has no kind on the page or no pacer' % (T, batch))
    kind = R7_KIND[batch] if batch in R7_KIND else R6_KIND[batch] if batch in R6_KIND else'chronicle' if w == -1 else ('wonder' if all(('_HZ_' in b or '_FB' in b) for b in reqb) and len(reqb) == 1 and (BIX.get(reqb[0], {}).get('cls') in ('WW', 'NW') or RB.get(reqb[0], {}).get('cls') in ('WW', 'NW')) else 'hazard')
    # era: the latest of the prerequisites (techs, and the earliest of the buildings that can trigger it)
    cand = [TECHS[t] for t in techs]
    if ortechs: cand.append(min((TECHS[t] for t in ortechs), key=lambda x: x['x']))
    if reqb:
        bt = [({'x': BIX[b]['tx'], 'era': ERAS[BIX[b]['era']]} if BIX[b]['era'] is not None else None) if b in BIX else TECHS.get((RB.get(b) or {}).get('tech') or '', None) for b in reqb]
        bt = [x for x in bt if x]
        if bt: cand.append(min(bt, key=lambda x: x['x']))
    if cand: ev_era = ERAS.index(max(cand, key=lambda x: x['x'])['era']); ev_x = max(cand, key=lambda x: x['x'])['x']
    elif obs: ev_era = max(0, ERAS.index(min((TECHS[t] for t in obs), key=lambda x: x['x'])['era']) - 1); ev_x = None
    else: ev_era = None; ev_x = None
    cond = []
    if reqb: cond.append((('A city with one of: ' if len(reqb) > 1 else 'A city with: ') + ', '.join(name(b) for b in reqb)))
    if g('iMinPopulation'): cond.append('City population %d or more' % g('iMinPopulation'))
    plots = []
    if 'TerrainsRequired' in d: plots.append(' or '.join(name(val(c)) for c in d['TerrainsRequired']))
    if 'FeaturesRequired' in d: plots.append(' or '.join(name(val(c)) for c in d['FeaturesRequired']))
    if 'ImprovementsRequired' in d: plots.append(' or '.join(name(val(c)) for c in d['ImprovementsRequired']))
    if 'BonusesRequired' in d: plots.append(' or '.join(name(val(c)) for c in d['BonusesRequired']))   # round 4: the dancing goats' coffee
    if 'iPlotType' in d: plots.append(PLOT_TYPE.get(g('iPlotType'), 'plot type %d' % g('iPlotType')))
    if plots or g('iNumPlotsRequired'):
        cond.append('A plot of %s in the city\'s radius%s' % (', '.join(plots) if plots else 'any kind', ' that you own' if g('bOwnPlot') else ''))
    if techs: cond.append('You know ' + ' and '.join(name(t) for t in techs))
    if ortechs: cond.append('You know ' + ' or '.join(name(t) for t in ortechs))
    if pace and pace['k'] == 'cycle':
        cond.append('Paced: it can begin only on every %s turn (turn number divided by %d leaves %d)' % (
            {12: '12th', 30: '30th'}.get(pace['period'], '%dth' % pace['period']), pace['period'], pace['slot']))
    if pace and pace['k'] == 'tapestry':
        cond.append('Paced: the %d stories of its era take turns, each on its own turn in a round of %d turns, so that at most one of them can begin every %d turns' % (
            pace['n'], pace['period'], pace['spacing']))
    if pace and pace['k'] == 'letter':
        cond.append('Letter %d of %d: no sooner than %d turns after your first worldship departed' % (pace['rank'], len(ATLAS['AX_LETTERS']), pace['after']))
    if g('bPickPlayer'):
        s = 'Another civilization you have met and are at peace with'
        if 'OtherPlayerHasTech' in d: s += ', that knows ' + name(val(d['OtherPlayerHasTech']))
        if g('iOtherPlayerShareBorders'): s += ', sharing a border with you'
        cond.append(s)
    if g('bGlobal'): cond.append('Happens only once in the whole world')
    if 'iPercentGamesActive' in d and g('iPercentGamesActive') != 100: cond.append('Active in %d%% of games' % g('iPercentGamesActive'))
    choices = []
    for c in d['Events']:
        ev = EV[val(c)]; ed = dict(kids(ev)); side = {}
        ch = {'t': inline(TXT[val(ed['Description'])]), 'eff': ev_effects(ev, 0, side)}
        if 'OtherPlayerPopup' in ed: ch['other'] = inline(TXT[val(ed['OtherPlayerPopup'])])
        if side.get('grant'):
            ch['grant'] = side['grant']
            for b in side['grant']: GRANTS[b].append((T, len(choices)))
        if side.get('fu'): ch['fu'] = side['fu']
        # an effect on another civilization needs one picked by the trigger; a plot effect needs a plot picked by it
        # (without one, the event's plot is the city's own tile and "the plot the event picked" would mislead)
        subs = [ed] + [dict(kids(EV[val(dict(kids(x))['Event'])])) for x in (ed['AdditionalEvents'] if 'AdditionalEvents' in ed else [])]
        if not g('bPickPlayer') and any(k in s for s in subs for k in OTHER_PLAYER_TAGS):
            raise SystemExit('%s: a choice acts on another civilization, but the trigger picks none' % T)
        if not g('iNumPlotsRequired') and any(k in s for s in subs for k in ('PlotExtraYields', 'BonusType')):
            # round 7: CvPlayer::initTriggeredData - a trigger that picks a city but no plot uses the city's own plot
            if rnd(batch) == 7 and g('bPickCity') and not any('BonusType' in s for s in subs):
                ch['eff'] = [x.replace('on the plot the event picked, permanently', 'on the city\'s own plot, permanently') for x in ch['eff']]
            else:
                raise SystemExit('%s: a choice changes "the plot the event picked", but the trigger picks no plot' % T)
        choices.append(ch)
    # round 6 titles: a wonder's story is named after its wonder, a Spirit of the Age trigger after its era
    if kind == 'story':
        feats = [val(c) for c in d['FeaturesRequired']] if 'FeaturesRequired' in d else []
        if len(feats) != 1: raise SystemExit('%s: a wonder story must require exactly one wonder' % T)
        title = name(feats[0])
    elif kind == 'age':
        title = 'The %s Age' % ERA_NAME[ERAS[ev_era]] if ev_era is not None else title_of(T)
    elif kind in ('report', 'letter'):
        title = r6_title(T, inline(text))
    elif kind == 'tale':
        title = pace['title']
    else:
        title = title_of(T)
    rec = {
        'id': T, 'title': title, 'art': art if art and has_art(art, 'event') else None, 'kind': kind,
        'batch': batch, 'r': rnd(batch), 'era': ev_era, '_x': ev_x,
        'text': inline(text), 'news': inline(news) if news else '', 'weight': w, 'recurring': bool(g('bRecurring')),
        'obs': [name(t) for t in obs], 'cond': cond, 'choices': choices,
    }
    if pace: rec['pace'] = pace
    if kind == 'story': rec['nw'] = feats[0]; rec['sub'] = r6_title(feats[0], inline(text))   # the story's own name
    rec['_gate'] = [name(t) for t in ortechs]; rec['_reqb'] = reqb   # round 6 tables (Spirit of the Age, Outbound); removed later
    events.append(rec)

# ---------------------------------------------------------------- round 5: world races and sagas (SR, SA, SB)
# How the engine runs them (DLL source, see content\ROUND5_GUIDE.md for line numbers): a quest is an event with bQuest; when
# it occurs its Description, "Title[PARAGRAPH:1]Goal", becomes the player's quest-log line and stays until it is cleared or
# expires. A race: an opening trigger (iWeight -1, the joining technology, no city) whose only choice OPEN opens the quest at
# 100 percent; the done trigger (iWeight -1, bGlobal, PrereqEvents = the quest, the goal) offers three global choices that
# each clear the quest at 100 percent - for every civilization, with the quest's fail text for all but the winner. A saga:
# an opening trigger whose only choice is the quest of chapter 1; chapter k is quest k plus the trigger that needs it and
# tests the goal; its three choices clear quest k and open quest k+1; the last chapter's choices grant the crown, directly
# or through one follow-up event at 100 percent. Every effect is worded by where the engine applies it: an event with
# bPickCity acts on the city the trigger recorded (CvPlayer::applyEvent -> CvCity::applyEvent), one without acts on the
# player: every city, a free unit in the capital (CvPlayer::applyEvent). Anything outside these shapes stops the run.
EPIC_TRIG_KNOWN = set('Type WorldNewsTexts TriggerTexts EventArt iPercentGamesActive iWeight bGlobal bPickCity bShowPlot '
                      'iNumPlotsRequired iPlotType TerrainsRequired FeaturesRequired BuildingsRequired iNumBuildings iMinPopulation '
                      'AndPreReqs PrereqEvents UnitsRequired iNumUnits bUnitsOnPlot iNumReligions iAngry iUnhealthy Events'.split())
EPIC_EVENT_KNOWN = set('Type Description Button iAIValue bGlobal bPickCity bQuest QuestFailText LocalInfoText ClearEvents '
                       'AdditionalEvents Building iBuildingChange FreeUnit iNumFreeUnits bGoldenAge iHappyTurns iHappy iHealth iCulture '
                       'FreeSpecialistCounts BuildingExtraHappies BuildingExtraHealths BuildingExtraCommerces UnitCombatPromotions'.split())
def and_list(xs, word='and'):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' ' + word + ' ' + xs[-1]
def flag(d, k): return k in d and val(d[k]) == '1'
def ev_chances(ed, tag, T):
    """ClearEvents / AdditionalEvents of an event -> [(event, chance)]."""
    out = []
    for c in (ed[tag] if tag in ed else []):
        x = dict(kids(c))
        if strip(c.tag) != 'EventChance' or set(x) != {'Event', 'iEventChance'}: raise SystemExit('unhandled %s entry in %s' % (tag, T))
        if val(x['Event']) not in EV: raise SystemExit('%s names %s, which is not an event of the module' % (T, val(x['Event'])))
        out.append((val(x['Event']), int(val(x['iEventChance']))))
    return out
def epic_text(d, T):
    ts = [val(c) for c in d['TriggerTexts'].iter() if strip(c.tag) == 'Text']
    if len(ts) != 1: raise SystemExit('%s: unhandled number of trigger texts (%d)' % (T, len(ts)))
    return TXT[ts[0]]
NATION = '\x0bNATION\x0b'
def epic_inline(t, T, what):
    """Pack text of round 5 -> HTML. %s1_civ_adjective (world news only: the adjective of the civilization that did it) is
    shown as "(nation)"; the popups and quest lines may only use %s2_city."""
    if '%s1_civ_adjective' in t:
        if what != 'news': raise SystemExit('%s: %%s1_civ_adjective in the %s, where the engine gives it no value' % (T, what))
        t = t.replace('%s1_civ_adjective', NATION)
    return inline(t).replace(NATION, '<i>(nation)</i>')
def epic_art(d, T):
    if 'EventArt' not in d: return None
    a = os.path.splitext(os.path.basename(val(d['EventArt'])))[0]
    art_want['event'].add(a)
    return a if has_art(a, 'event') else None
def epic_quest(Q, T):
    """A quest event -> its quest-log line split into title and goal, its fail text and its notice."""
    qd = dict(kids(EV[Q]))
    extra = set(qd) - {'Type', 'Description', 'Button', 'iAIValue', 'bQuest', 'QuestFailText', 'LocalInfoText'}
    if extra: raise SystemExit('unhandled tags %s on the quest %s' % (sorted(extra), Q))
    if not flag(qd, 'bQuest') or 'QuestFailText' not in qd: raise SystemExit('%s, opened by %s, is not a quest with a fail text' % (Q, T))
    parts = TXT[val(qd['Description'])].split('[PARAGRAPH:1]')
    if len(parts) != 2: raise SystemExit('the quest line of %s is not "Title[PARAGRAPH:1]Goal"' % Q)
    return {'id': Q, 'line': parts[0].strip(), 'goal': epic_inline(parts[1], Q, 'quest line'), '_goal': parts[1].strip(),
            'fail': epic_inline(TXT[val(qd['QuestFailText'])], Q, 'fail text'),
            'notice': epic_inline(TXT[val(qd['LocalInfoText'])], Q, 'notice') if 'LocalInfoText' in qd else None}
def epic_tech_list(d):
    return [val(c) for c in d['AndPreReqs']] if 'AndPreReqs' in d else []
def latest(techs):
    """The technology furthest along the tree (column) of a list -> (era index, column)."""
    t = max((TECHS[x] for x in techs), key=lambda x: x['x'])
    return ERAS.index(t['era']), t['x']
PLOT_WORD5 = {0: 'a Peak', 1: 'a hill', 2: 'flat land', 3: 'water'}
def epic_goal(d, T):
    """The conditions of a done or chapter trigger as the engine tests them -> (lines, city, units). city: 'city' when the
    trigger picks a city that meets the city conditions (bPickCity), 'nearest' when it picks a plot (the player's city
    nearest to it is recorded, CvPlayer::initTriggeredData), None for an empire goal (no city recorded)."""
    g = lambda k: int(val(d[k])) if k in d else 0
    lines = []
    techs = epic_tech_list(d)
    if techs: lines.append('You know ' + and_list([name(t) for t in techs]))
    blds = [val(c) for c in d['BuildingsRequired']] if 'BuildingsRequired' in d else []
    if bool(blds) != bool(g('iNumBuildings')): raise SystemExit('%s: BuildingsRequired and iNumBuildings do not go together' % T)
    units = [val(c) for c in d['UnitsRequired']] if 'UnitsRequired' in d else []
    plots = g('iNumPlotsRequired')
    city = None
    if flag(d, 'bPickCity'):
        if plots or flag(d, 'bUnitsOnPlot'): raise SystemExit('%s: a city goal that also searches plots is unhandled' % T)
        city = 'city'; parts = []
        if g('iMinPopulation'): parts.append('has at least %d citizens' % g('iMinPopulation'))
        if blds:   # CvCity::isEventTriggerPossible: an ACTIVE building of the list
            if g('iNumBuildings') != 1: raise SystemExit('%s: a city goal with iNumBuildings %d is unhandled' % (T, g('iNumBuildings')))
            parts.append('has a working %s (a replaced one does not count)' % and_list([name(b) for b in blds], 'or'))
        if g('iNumReligions'): parts.append('has at least %d religions' % g('iNumReligions'))
        if g('iAngry'):
            if g('iAngry') > 0: raise SystemExit('%s: a positive iAngry is unhandled' % T)
            parts.append('has at least %d more happy than unhappy citizens' % -g('iAngry'))
        if g('iUnhealthy'):
            if g('iUnhealthy') > 0: raise SystemExit('%s: a positive iUnhealthy is unhandled' % T)
            parts.append('has at least %d more health than unhealthiness' % -g('iUnhealthy'))
        if not parts: raise SystemExit('%s picks a city but asks nothing of it' % T)
        lines.append('One of your cities ' + and_list(parts))
    else:
        if g('iMinPopulation') or g('iAngry') or g('iUnhealthy'): raise SystemExit('%s: an empire goal with population, happiness or health is unhandled' % T)
        if blds:   # CvPlayer::initTriggeredData: getBuildingCount summed over the list (copies in every city, replaced ones too)
            n = g('iNumBuildings'); ns = [name(b) for b in blds]
            if n == 1: lines.append('Your cities own at least one of these: %s' % and_list(ns, 'or'))
            elif len(ns) == 1 and RB.get(blds[0], {}).get('cls') == 'B':   # an ordinary building: one per city
                lines.append('At least %d of your cities have %s %s' % (n, 'an' if ns[0][:1] in 'AEIO' else 'a', ns[0]))
            else: lines.append('Your cities own at least %d buildings of these kinds, counted together: %s' % (n, and_list(ns)))
        if g('iNumReligions'): lines.append('At least %d religions are present in your cities' % g('iNumReligions'))
    if units:
        if g('iNumUnits') != 1: raise SystemExit('%s: iNumUnits %d is unhandled' % (T, g('iNumUnits')))
        if flag(d, 'bUnitsOnPlot'):   # CvPlot::canTrigger: one of the player's units of the list stands on the plot
            if plots != 1 or city: raise SystemExit('%s: unhandled unit-on-plot shape' % T)
            place = []
            if 'iPlotType' in d:
                if g('iPlotType') not in PLOT_WORD5: raise SystemExit('%s: unhandled iPlotType' % T)
                place.append(PLOT_WORD5[g('iPlotType')])
            else: place.append('a plot')
            ters = [name(val(c)) for c in d['TerrainsRequired']] if 'TerrainsRequired' in d else []
            feats = [name(val(c)) for c in d['FeaturesRequired']] if 'FeaturesRequired' in d else []
            if ters: place.append(('on ' if 'iPlotType' in d else 'of ') + and_list(ters, 'or') + (' terrain' if 'iPlotType' in d else ''))
            if feats: place.append('covered by ' + and_list(feats, 'or'))
            if not (ters or feats or 'iPlotType' in d): raise SystemExit('%s: a plot goal without terrain, feature or plot type' % T)
            lines.append('One of your units of the listed kinds (%d unit types) stands on %s, anywhere on the map' % (len(units), ' '.join(place)))
            city = 'nearest'
        else:              # CvPlayer::pickTriggerUnit without a plot test: any unit of the list the player owns
            if plots: raise SystemExit('%s: unhandled unit shape' % T)
            lines.append('You own at least one unit of the listed kinds (%d unit types), anywhere' % len(units))
    elif plots or flag(d, 'bUnitsOnPlot') or 'TerrainsRequired' in d or 'FeaturesRequired' in d or 'iPlotType' in d:
        raise SystemExit('%s: a plot goal without units is unhandled' % T)
    return lines, city, units
def epic_effects(ed, E, trig_city):
    """The effects of one choice (or crown follow-up) -> (lines, buildings granted)."""
    g = lambda k: int(val(ed[k])) if k in ed else 0
    at_city = flag(ed, 'bPickCity')
    if at_city and not trig_city: raise SystemExit('%s acts on a city, but its trigger records none: the engine would apply nothing' % E)
    where = 'in the city' if at_city else 'in every city'
    out = []; grant = []
    if 'Building' in ed or g('iBuildingChange'):
        if g('iBuildingChange') != 1 or not at_city or val(ed['Building']) not in HZB:
            raise SystemExit('unhandled building change in %s (only a building of the pack, given once to the city, is known)' % E)
        grant.append(val(ed['Building']))
    if 'FreeUnit' in ed:   # a unit (a great person to use as the player likes), unlike the settled specialists below
        n = g('iNumFreeUnits') or 1; u = name(val(ed['FreeUnit']))
        out.append(('A free %s unit' % u if n == 1 else '%d free %s units' % (n, u)) + (' in the city' if at_city else ', in your capital'))
    elif g('iNumFreeUnits'): raise SystemExit('unhandled iNumFreeUnits without FreeUnit in %s' % E)
    if g('bGoldenAge'): out.append('Starts a golden age')
    for k, w in (('iHappy', 'happiness'), ('iHealth', 'health')):   # CvCity / CvPlayer::changeExtraHappiness, changeExtraHealth
        if g(k): out.append('%s %s %s, permanently' % (sg(g(k)), w, where))
    if g('iHappyTurns'): out.append('%s happiness %s for %d turns' % (sg(TEMP_HAPPY), where, g('iHappyTurns')))   # changeHappinessTimer
    if g('iCulture'):   # on a player event the culture would go to every city, scaled by game speed only with bGameSpeedScale
        if not at_city: raise SystemExit('unhandled culture for every city in %s' % E)
        out.append('%s culture in the city' % sg(g('iCulture')))
    if 'FreeSpecialistCounts' in ed:   # CvCity::applyEvent only: on a player event the engine does nothing with it
        if not at_city: raise SystemExit('%s: free specialists on an event without a city do nothing in this engine' % E)
        for c in ed['FreeSpecialistCounts']:
            x = dict(kids(c)); n = int(val(x['iFreeSpecialistCount'])); sn = name(val(x['SpecialistType']))
            if sn.startswith('Great '): out.append('%d %s%s settled in the city as %s, for good' % (n, sn, 's' if n > 1 else '', 'a free specialist' if n == 1 else 'free specialists'))
            else: out.append('%d free %s%s in the city, for good' % (n, sn, 's' if n > 1 else ''))
    for tag, sub, k, w in (('BuildingExtraHappies', 'BuildingExtraHappy', 'iHappy', 'happiness'), ('BuildingExtraHealths', 'BuildingExtraHealth', 'iHealth', 'health')):
        if tag in ed:   # CvPlayer::changeExtraBuildingHappiness / Health: a lasting bonus of the player, for every copy
            if at_city: raise SystemExit('%s: %s on a city event would set, not add (CvCity::applyEvent): unhandled' % (E, tag))
            by = collections.OrderedDict()
            for c in ed[tag]:
                x = dict(kids(c))
                if strip(c.tag) != sub or set(x) != {'Building', k}: raise SystemExit('unhandled %s entry in %s' % (tag, E))
                by.setdefault(int(val(x[k])), []).append(name(val(x['Building'])))
            for n, bs in by.items(): out.append('%s %s from every %s in your cities, also those built later' % (sg(n), w, and_list(bs)))
    if 'BuildingExtraCommerces' in ed:   # CvPlayer::applyEvent: changeBuildingCommerceChange in each city the player has now
        if at_city: raise SystemExit('%s: BuildingExtraCommerces on a city event is unhandled' % E)
        by = collections.OrderedDict()
        for c in ed['BuildingExtraCommerces']:
            x = dict(kids(c))
            if set(x) != {'Building', 'CommerceType', 'iExtraCommerce'}: raise SystemExit('unhandled BuildingExtraCommerce in %s' % E)
            by.setdefault((int(val(x['iExtraCommerce'])), val(x['CommerceType']).split('_')[1].lower()), []).append(name(val(x['Building'])))
        for (n, cm), bs in by.items():
            out.append('%s %s from every %s in the cities you own now (cities founded or won later do not get it)' % (sg(n), cm, and_list(bs)))
    if 'UnitCombatPromotions' in ed:   # CvPlayer::applyEvent: every unit of the combat class now, and setFreePromotion for later ones
        for c in ed['UnitCombatPromotions']:
            x = dict(kids(c)); out.append('All your %s units get %s, also those built later' % (ucname(val(x['UnitCombat'])), name(val(x['Promotion']))))
    return out, grant
GRANTS5 = collections.defaultdict(list)   # building -> [(chapter or race id, choice number, 'direct' or the follow-up event)]
TRIGX5 = collections.OrderedDict()
for batch, e in TRIG5:
    d = dict(kids(e)); T = val(d['Type'])
    extra = set(d) - EPIC_TRIG_KNOWN
    if extra: raise SystemExit('unhandled trigger tags %s in %s' % (sorted(extra), T))
    if val(d['iWeight']) != '-1': raise SystemExit('%s: every trigger of round 5 is tested every turn (iWeight -1); this one is not' % T)
    if val(d['iPercentGamesActive']) != '100': raise SystemExit('%s is active in only some games: unhandled' % T)
    if batch not in ('SR', 'SA', 'SB'): raise SystemExit('unknown batch %s of a round-5 trigger (add it to the round-5 reader and the page)' % batch)
    TRIGX5[T] = (batch, d)
BY_QUEST = {}   # quest -> the trigger that needs it (PrereqEvents)
for T, (batch, d) in TRIGX5.items():
    pre = [val(c) for c in d['PrereqEvents']] if 'PrereqEvents' in d else []
    if len(pre) > 1: raise SystemExit('%s needs several events: unhandled' % T)
    if pre:
        if pre[0] in BY_QUEST: raise SystemExit('%s and %s both need %s: unhandled' % (BY_QUEST[pre[0]], T, pre[0]))
        BY_QUEST[pre[0]] = T
used5 = set()
def epic_opener(T, d):
    """Checks shared by the opening triggers of races and sagas; returns (joining tech, extra joining conditions, its one event)."""
    for k in ('bGlobal', 'bPickCity', 'iNumPlotsRequired', 'iMinPopulation', 'iNumReligions', 'iAngry', 'iUnhealthy', 'iPlotType',
              'bUnitsOnPlot', 'iNumUnits'):
        if k in d and val(d[k]) != '0': raise SystemExit('the opening trigger %s has %s: unhandled' % (T, k))
    for k in ('UnitsRequired', 'TerrainsRequired', 'FeaturesRequired', 'WorldNewsTexts', 'PrereqEvents'):
        if k in d: raise SystemExit('the opening trigger %s has %s: unhandled' % (T, k))
    if ('BuildingsRequired' in d) != ('iNumBuildings' in d): raise SystemExit('%s: BuildingsRequired and iNumBuildings do not go together' % T)
    techs = epic_tech_list(d)
    if len(techs) != 1: raise SystemExit('the opening trigger %s needs %d technologies: unhandled' % (T, len(techs)))
    join = []
    if 'BuildingsRequired' in d:   # an empire count with no city recorded (initTriggeredData): the space races
        if val(d['iNumBuildings']) != '1': raise SystemExit('%s: unhandled iNumBuildings on an opening trigger' % T)
        join.append('You own a ' + and_list([name(val(c)) for c in d['BuildingsRequired']], 'or a'))
    evs = [val(c) for c in d['Events']]
    if len(evs) != 1: raise SystemExit('the opening trigger %s has %d choices: unhandled' % (T, len(evs)))
    return techs[0], join, evs[0]
races = []; sagas = []
for T, (batch, d) in TRIGX5.items():
    if 'PrereqEvents' in d: continue
    tech, join, ev0 = epic_opener(T, d); used5.add(T)
    ti = TECHS[tech]
    if batch == 'SR':
        # ---- a world race
        od = dict(kids(EV[ev0]))
        if set(od) - {'Type', 'Description', 'AdditionalEvents', 'Button', 'iAIValue'}: raise SystemExit('the OPEN event %s has effects: unhandled' % ev0)
        adds = ev_chances(od, 'AdditionalEvents', ev0)
        if len(adds) != 1 or adds[0][1] != 100: raise SystemExit('%s does not open exactly one quest at 100 percent' % ev0)
        Q = adds[0][0]; q = epic_quest(Q, T)
        if Q not in BY_QUEST: raise SystemExit('no trigger finishes the race quest %s' % Q)
        D_ = BY_QUEST[Q]; db, dd = TRIGX5[D_]; used5.add(D_)
        if db != batch or not flag(dd, 'bGlobal'): raise SystemExit('the done trigger %s of a race is not global' % D_)
        gcond, gcity, gunits = epic_goal(dd, D_)
        dtechs = epic_tech_list(dd)
        won_era, won_x = latest([tech] + dtechs)
        gchoices = []
        for n_, c in enumerate(dd['Events']):
            E = val(c); ed = dict(kids(EV[E]))
            extra = set(ed) - EPIC_EVENT_KNOWN
            if extra: raise SystemExit('unhandled event tags %s in %s' % (sorted(extra), E))
            if not flag(ed, 'bGlobal') or 'bQuest' in ed or 'AdditionalEvents' in ed or 'LocalInfoText' in ed:
                raise SystemExit('%s is not a plain global choice of a race: unhandled' % E)
            if ev_chances(ed, 'ClearEvents', E) != [(Q, 100)]: raise SystemExit('%s does not clear exactly the quest %s at 100 percent' % (E, Q))
            eff, gr = epic_effects(ed, E, gcity)
            for b in gr: GRANTS5[b].append((T, n_, 'direct'))
            gchoices.append({'t': epic_inline(TXT[val(ed['Description'])], E, 'button'), 'eff': eff, 'grant': gr})
        if len(gchoices) != 3: raise SystemExit('%s offers %d choices: the page expects three' % (D_, len(gchoices)))
        trophies = [b for c in gchoices for b in c['grant']]
        if len(trophies) != 1: raise SystemExit('the race %s grants %d buildings: the page expects one trophy' % (T, len(trophies)))
        gnews = [TXT[val(c)] for c in dd['WorldNewsTexts']] if 'WorldNewsTexts' in dd else []
        if len(gnews) != 1: raise SystemExit('%s: the page expects one world news text' % D_)
        races.append({
            'id': T, 'done': D_, 'batch': batch, 'r': rnd(batch), 'title': epic_inline(q['line'], Q, 'quest line'), 'goal': q['goal'],
            'fail': q['fail'], 'tech': ti['desc'], 'tx': ti['x'], 'era': ERAS.index(ti['era']), 'won': won_era, '_x': won_x,
            'wtech': [name(t) for t in dtechs if t != tech], 'join': join,
            'story': epic_inline(epic_text(d, T), T, 'popup'), 'open': epic_inline(TXT[val(od['Description'])], ev0, 'button'), 'art': epic_art(d, T),
            'doneText': epic_inline(epic_text(dd, D_), D_, 'popup'), 'news': epic_inline(gnews[0], D_, 'news'), 'artDone': epic_art(dd, D_),
            'cond': gcond, 'units': sorted(set(name(u) for u in gunits)), 'nunits': len(gunits), 'city': gcity,
            'choices': gchoices, 'trophy': trophies[0], '_q': q,
        })
        continue
    # ---- a saga: the opening trigger's only choice is the quest of chapter 1
    # a chapter's era: the latest technology the saga has needed up to and including that chapter
    chapters = []; Q = ev0; k = 0; prev_city = None; crown_via = None; seen_techs = [tech]
    while True:
        k += 1; q = epic_quest(Q, T)
        if Q not in BY_QUEST: raise SystemExit('no trigger finishes the saga quest %s' % Q)
        C = BY_QUEST[Q]; cb, cd = TRIGX5[C]; used5.add(C)
        if cb != batch or flag(cd, 'bGlobal'): raise SystemExit('%s: a saga chapter of another batch, or a global one: unhandled' % C)
        gcond, gcity, gunits = epic_goal(cd, C)
        if gunits: raise SystemExit('%s: a saga chapter that asks for units is unhandled' % C)
        ctechs = epic_tech_list(cd)
        if not ctechs: raise SystemExit('the saga chapter %s needs no technology: unhandled' % C)
        seen_techs += ctechs
        cera, era_x = latest(seen_techs)
        gchoices = []; nexts = set()
        for n_, c in enumerate(cd['Events']):
            E = val(c); ed = dict(kids(EV[E]))
            extra = set(ed) - EPIC_EVENT_KNOWN
            if extra: raise SystemExit('unhandled event tags %s in %s' % (sorted(extra), E))
            if 'bQuest' in ed or 'LocalInfoText' in ed or flag(ed, 'bGlobal'): raise SystemExit('%s is not a plain choice of a saga chapter: unhandled' % E)
            if ev_chances(ed, 'ClearEvents', E) != [(Q, 100)]: raise SystemExit('%s does not clear exactly the quest %s at 100 percent' % (E, Q))
            adds = ev_chances(ed, 'AdditionalEvents', E)
            if len(adds) > 1 or any(p != 100 for e_, p in adds): raise SystemExit('%s: unhandled follow-ups %s' % (E, adds))
            nexts.add(adds[0][0] if adds else None)
            eff, gr = epic_effects(ed, E, gcity)
            for b in gr: GRANTS5[b].append((C, n_, 'direct'))
            ch = {'t': epic_inline(TXT[val(ed['Description'])], E, 'button'), 'eff': eff, 'grant': gr}
            if adds and not flag(dict(kids(EV[adds[0][0]])), 'bQuest'):
                # the crown follow-up of batch SB: one event, applied at once at 100 percent, that only grants the crown
                F = adds[0][0]; fd = dict(kids(EV[F]))
                if set(fd) - {'Type', 'Description', 'Button', 'iAIValue', 'bPickCity', 'Building', 'iBuildingChange', 'LocalInfoText'}:
                    raise SystemExit('the follow-up %s does more than grant a building: unhandled' % F)
                feff, fgr = epic_effects(fd, F, gcity)
                if feff or len(fgr) != 1: raise SystemExit('the follow-up %s does not grant exactly one building' % F)
                for b in fgr: GRANTS5[b].append((C, n_, F))
                ch['grant'] = ch['grant'] + fgr
                ch['via'] = epic_inline(TXT[val(fd['LocalInfoText'])], F, 'notice') if 'LocalInfoText' in fd else ''
                crown_via = F
            gchoices.append(ch)
        if len(gchoices) != 3: raise SystemExit('%s offers %d choices: the page expects three' % (C, len(gchoices)))
        if len(nexts) != 1: raise SystemExit('the choices of %s lead on to different events: %s' % (C, nexts))
        nxt = list(nexts)[0]
        gnews = [TXT[val(c)] for c in cd['WorldNewsTexts']] if 'WorldNewsTexts' in cd else []
        if len(gnews) > 1: raise SystemExit('%s: unhandled number of world news texts' % C)
        chapters.append({'id': C, 'k': k, 'q': q, 'techs': [name(t) for t in ctechs], 'era': cera, '_x': era_x,
                         'text': epic_inline(epic_text(cd, C), C, 'popup'), 'art': epic_art(cd, C),
                         'news': epic_inline(gnews[0], C, 'news') if gnews else None, 'cond': gcond, 'city': gcity,
                         'canFail': prev_city is not None, 'choices': gchoices})
        prev_city = gcity
        if nxt is None or not flag(dict(kids(EV[nxt])), 'bQuest'): break
        Q = nxt
        if k > 20: raise SystemExit('the saga %s does not end' % T)
    # the quest lines number the chapters "Saga (k of n): Title"
    sname = None
    for ch in chapters:
        m = re.match(r'^(.+?) \((\d+) of (\d+)\): (.+)$', ch['q']['line'])
        if not m: raise SystemExit('the quest line of %s does not start "Saga (k of n): Title"' % ch['q']['id'])
        if sname is None: sname = m.group(1)
        if m.group(1) != sname or int(m.group(2)) != ch['k'] or int(m.group(3)) != len(chapters):
            content_notes.append('%s: the quest line says "%s (%s of %s)", but it is chapter %d of %d of the saga %s' % (ch['q']['id'], m.group(1), m.group(2), m.group(3), ch['k'], len(chapters), sname))
        ch['title'] = epic_inline(m.group(4), ch['q']['id'], 'quest line')
        if ch['q']['notice'] and plain_of(ch['title']).strip() not in plain_of(ch['q']['notice']):
            content_notes.append('%s: the notice "%s" does not name the chapter it opens, %s' % (ch['q']['id'], plain_of(ch['q']['notice']), plain_of(ch['title'])))
    for i, ch in enumerate(chapters):
        ch['opens'] = chapters[i + 1]['title'] if i + 1 < len(chapters) else None
    last = chapters[-1]
    crowns = set(b for c in last['choices'] for b in c['grant'])
    if len(crowns) != 1 or not all(c['grant'] == [list(crowns)[0]] for c in last['choices']):
        raise SystemExit('not every choice of the last chapter %s grants the same one crown' % last['id'])
    for ch in chapters[:-1]:
        if sum(len(c['grant']) for c in ch['choices']) > 1: raise SystemExit('%s grants more than one relic' % ch['id'])
    sagas.append({'id': T, 'batch': batch, 'r': rnd(batch), 'name': sname, 'tech': ti['desc'], 'tx': ti['x'], 'era': ERAS.index(ti['era']),
                  'story': epic_inline(epic_text(d, T), T, 'popup'), 'art': epic_art(d, T), 'crown': list(crowns)[0], 'via': crown_via,
                  'relics': [b for ch in chapters[:-1] for c in ch['choices'] for b in c['grant']], 'chapters': chapters})
unused5 = [T for T in TRIGX5 if T not in used5]
if unused5: raise SystemExit('round-5 triggers that belong to no race or saga: %s' % unused5)
# every event of the round-5 batches must have been met on the way (choices, quests, OPEN events, crown follow-ups)
met5 = set()
for r_ in races:
    met5.update([r_['_q']['id']]); met5.update(val(c) for c in TRIGX5[r_['id']][1]['Events']); met5.update(val(c) for c in TRIGX5[r_['done']][1]['Events'])
for s_ in sagas:
    met5.update(val(c) for c in TRIGX5[s_['id']][1]['Events'])
    for ch in s_['chapters']:
        met5.add(ch['q']['id']); met5.update(val(c) for c in TRIGX5[ch['id']][1]['Events'])
    if s_['via']: met5.add(s_['via'])
stray5 = sorted(E for E, b in EV_BATCH.items() if rnd(b) == 5 and E not in met5)
if stray5: raise SystemExit('round-5 events that no race or saga uses: %s' % stray5)
races.sort(key=lambda r_: (r_['tx'], r_['title']))
# the trophies, relics and crowns: each is granted by exactly one race choice, one chapter choice, or every choice of the
# last chapter of one saga; it takes the era of what grants it
EPIC_OF = {}
for r_ in races: EPIC_OF[r_['id']] = ('race', r_)
for s_ in sagas:
    for ch in s_['chapters']: EPIC_OF[ch['id']] = ('chapter', s_, ch)
for b in buildings:
    gr = GRANTS5.get(b['id'], [])
    if b['r'] != 5:
        if gr: raise SystemExit('%s of round %d is granted by a race or saga of round 5: unhandled' % (b['id'], b['r']))
        continue
    if b['tech'] is not None: raise SystemExit('%s of round 5 can be built: the page has no place for it' % b['id'])
    if not gr: raise SystemExit('%s of round 5 is granted by no race or saga' % b['id'])
    srcs = set(x[0] for x in gr)
    if len(srcs) != 1: raise SystemExit('%s is granted by several races or chapters: %s' % (b['id'], sorted(srcs)))
    src = EPIC_OF[list(srcs)[0]]
    if src[0] == 'race':
        r_ = src[1]
        if len(gr) != 1 or r_['trophy'] != b['id']: raise SystemExit('%s: unhandled grant by the race %s' % (b['id'], r_['id']))
        b['era'], b['tx'] = r_['won'], r_['_x']
        b['grant'] = {'ev': r_['id'], 'title': r_['title'], 'c': r_['choices'][gr[0][1]]['t'], 'how': 'race'}
        b['coll'] = 'trophy'
    else:
        s_, ch = src[1], src[2]
        b['era'], b['tx'] = ch['era'], ch['_x']
        if b['id'] == s_['crown']:
            if len(gr) != len(ch['choices']) or ch is not s_['chapters'][-1]: raise SystemExit('%s: unhandled crown grant' % b['id'])
            b['grant'] = {'ev': ch['id'], 'title': ch['title'], 'how': 'crown', 'saga': s_['name'], 'k': ch['k'], 'n': len(s_['chapters']), 'via': bool(s_['via'])}
            b['coll'] = 'crown'
        else:
            if len(gr) != 1: raise SystemExit('%s is granted by %d choices of %s: unhandled' % (b['id'], len(gr), ch['id']))
            b['grant'] = {'ev': ch['id'], 'title': ch['title'], 'c': ch['choices'][gr[0][1]]['t'], 'how': 'relic', 'saga': s_['name'], 'k': ch['k'], 'n': len(s_['chapters'])}
            b['coll'] = 'relic'
for r_ in races: r_['quest'] = r_.pop('_q')['id']; r_.pop('_x')
for s_ in sagas:
    for ch in s_['chapters']: ch['goal'] = ch['q']['goal']; ch['fail'] = ch['q']['fail']; ch['quest'] = ch['q']['id']; ch.pop('q'); ch.pop('_x')
epics = {'races': races, 'sagas': sagas, 'guide': None} if (races or sagas) else None
# Round 4: the memorials of batch QZ. A building with no technology must be put into cities by exactly one event choice
# (else it could never appear in a game, or the page would have to name several events); it takes that event's era.
EVX = {e['id']: e for e in events}
for b in buildings:
    if b['r'] == 8: continue   # round 8: its markers, rewards, shrines and levels are placed by build_r8.py
    gr = GRANTS.get(b['id'], [])
    if b.get('grant'):   # round 5: placed by the race or saga that grants it (above)
        if gr: raise SystemExit('%s is granted by a race or saga and by the event %s: unhandled' % (b['id'], gr))
        continue
    if b['tech'] is None:
        if len(gr) != 1: raise SystemExit('%s has no technology and %d event choices grant it: the page cannot place it' % (b['id'], len(gr)))
        tid, ci = gr[0]; ev = EVX[tid]
        if ev['era'] is None or ev['_x'] is None: raise SystemExit('%s is granted by %s, which has no era' % (b['id'], tid))
        b['era'], b['tx'] = ev['era'], ev['_x']
        b['grant'] = {'ev': tid, 'title': ev['title'], 'c': ev['choices'][ci]['t']}
        if ev['kind'] == 'age': b['grant'].update({'how': 'spirit', 'k': ci + 1})   # round 6: chosen in the capital
    elif gr: raise SystemExit('%s can be built and is also granted by %s: unhandled' % (b['id'], gr))
for e in events: del e['_x']
buildings.sort(key=bsort_key)
by_art = collections.defaultdict(list)
for e in events:
    if e['art']: by_art[e['art']].append(e['id'])
for e in events:
    e['share'] = [x for x in by_art.get(e['art'], []) if x != e['id']] if e['art'] else []

# ---------------------------------------------------------------- projects
PJ_KNOWN = set('Type Description Civilopedia Button MovieDefineTag MapCategoryTypes TechPrereq iCost iMaxGlobalInstances '
               'iMaxTeamInstances CommerceModifiers iGlobalHappiness iGlobalHealth iWorldHealth iGlobalMaintenanceModifier '
               'iNumCitiesMaintenanceModifier iNukeInterception BonusProductionModifiers '
               'Strategy PrereqProjects iWorldHappiness iWorldTradeRoutes'.split())   # round 8
projects = []
for f in hz_files('Horizons_*_CIV4ProjectInfo.xml'):
    batch = batch_of(f)
    for e in ET.parse(f).getroot().iter():
        if strip(e.tag) != 'ProjectInfo': continue
        d = collections.OrderedDict(kids(e)); T = val(d['Type'])
        extra = set(d) - PJ_KNOWN
        if extra: raise SystemExit('unhandled project tags %s in %s' % (sorted(extra), T))
        g = lambda k: int(val(d[k])) if k in d else 0
        eff = []; notes = []
        if 'CommerceModifiers' in d: eff.append(fmt_arr(arr(d['CommerceModifiers']), CN, True) + ' in all your cities')
        if g('iGlobalHappiness'): eff.append(sg(g('iGlobalHappiness')) + ' happiness in all your cities')
        if g('iGlobalHealth'): eff.append(sg(g('iGlobalHealth')) + ' health in all your cities')
        if g('iWorldHealth'): eff.append(sg(g('iWorldHealth')) + ' health in every city in the world')
        if g('iGlobalMaintenanceModifier'): eff.append(sg(g('iGlobalMaintenanceModifier'), '%') + ' maintenance in all your cities')
        if g('iNumCitiesMaintenanceModifier'): eff.append(sg(g('iNumCitiesMaintenanceModifier'), '%') + ' maintenance from the number of cities')
        if g('iNukeInterception'): eff.append(sg(g('iNukeInterception'), '%') + ' chance to shoot down nuclear missiles')
        # round 8: CvTeam::processProject gives every player of the world the happiness and the trade routes
        if g('iWorldHappiness'): eff.append(sg(g('iWorldHappiness')) + ' happiness in every city in the world')
        if g('iWorldTradeRoutes'): eff.append(sg(g('iWorldTradeRoutes')) + ' trade route%s in every city in the world' % ('' if g('iWorldTradeRoutes') == 1 else 's'))
        pre = []
        for c in (d['PrereqProjects'] if 'PrereqProjects' in d else []):
            x = dict(kids(c))
            if set(x) != {'ProjectType', 'iNeeded'}: raise SystemExit('unhandled PrereqProject in %s' % T)
            pre.append({'id': val(x['ProjectType']), 'n': name(val(x['ProjectType'])), 'k': int(val(x['iNeeded']))})
        if 'BonusProductionModifiers' in d:
            for c in d['BonusProductionModifiers']:
                x = dict(kids(c)); notes.append('Built %s%% faster with %s' % (val(x['iProductonModifier']), name(val(x['BonusType']))))
        scope = 'world' if g('iMaxGlobalInstances') > 0 else ('team' if g('iMaxTeamInstances') > 0 else 'any')
        btn = os.path.splitext(os.path.basename(val(d['Button'])))[0].lower() if 'Button' in d else None
        aid = art_id(T) or btn
        if btn and btn != aid: aid = btn if has_art(btn, 'icon') or btn in REQ_IDS else aid
        tech = TECHS[val(d['TechPrereq'])]
        help_expected.append(T)
        gtext = game_html(T)
        if gtext: dump_used.add(T)
        projects.append({
            'id': T, 'n': TXT[val(d['Description'])], 'batch': batch, 'r': rnd(batch), 'ic': ic(aid), 'sp': splash(aid),
            'tech': tech['desc'], 'era': ERAS.index(tech['era']), 'tx': tech['x'], 'cost': g('iCost'), 'scope': scope,
            'where': [name(val(c)) for c in d['MapCategoryTypes']] if 'MapCategoryTypes' in d else [],
            'eff': eff, 'notes': notes, 'game': gtext, 'pedia': rich(TXT[val(d['Civilopedia'])]),
        })
        if pre: projects[-1]['pre'] = pre
        if 'Strategy' in d: projects[-1]['strat'] = inline(TXT[val(d['Strategy'])])
projects.sort(key=lambda p: (p['era'], p['tx'], p['n']))

# ---------------------------------------------------------------- great-people names
# The merge entries were read above (name_merges). Years and a short description of each person come from the authors'
# lists: staging\PJ\gp_names_PJ.tsv (round 2) and staging\OG\_work\gp_names_OG.tsv (round 3).
gp_rows = {}
for tsv in sorted(glob.glob(os.path.join(STAGING, '*', 'gp_names_*.tsv')) + glob.glob(os.path.join(STAGING, '*', '_work', 'gp_names_*.tsv'))):
    lines = open(tsv, encoding='utf-8').read().splitlines()
    head = [h.strip().lower() for h in lines[0].split('\t')] if lines else []
    if head[:4] == ['unit_type', 'name', 'why'] or head == ['unit_type', 'name', 'why']:
        # round 5 (staging\SG\_work\gp_names_SG.tsv): type, name and a description, no years
        for line in lines[1:]:
            p = line.split('\t')
            if len(p) >= 3: gp_rows[(p[0], p[1].strip())] = ('', p[2].strip())
        continue
    for line in lines[1:]:
        p = line.split('\t')
        if len(p) >= 4: gp_rows[(p[0], p[1].strip())] = (p[2].strip(), p[3].strip())
people = []; gp_unmatched = []; PEOPLEX = {}
for batch, T, d in name_merges:
    grp = PEOPLEX.get(T)
    if grp is None:
        grp = PEOPLEX[T] = {'id': T, 't': gp_name(T), 'names': []}; people.append(grp)
    for c in d['UniqueNames']:
        n = TXT[val(c)]
        if any(x['n'] == n for x in grp['names']): raise SystemExit('the great-people name %s is added twice to %s' % (n, T))
        yrs, who = gp_rows.get((T, n), ('', ''))
        if not who: gp_unmatched.append(n)
        grp['names'].append({'n': n, 'y': yrs, 'w': who, 'r': rnd(batch)})
installed_names = set((p['id'], x['n']) for p in people for x in p['names'])
gp_not_installed = [k for k in gp_rows if k not in installed_names]
people.sort(key=lambda p: p['t'])
for p in people: p['names'].sort(key=lambda x: x['r'])   # stable: the order of the files inside each round

# ---------------------------------------------------------------- leaders and civilizations
COLORS = {}
def read_colors(f):
    for e in ET.parse(f).getroot().iter():
        if strip(e.tag) == 'ColorVal':
            d = dict(kids(e))
            COLORS[val(d['Type'])] = '#%02x%02x%02x' % tuple(max(0, min(255, round(float(val(d[k])) * 255))) for k in ('fRed', 'fGreen', 'fBlue'))
read_colors(os.path.join(A, 'XML', 'Interface', 'CIV4ColorVals.xml'))
for f in hz_files('Horizons_*_CIV4ColorVals.xml'): read_colors(f)
PCOL = {}
for f in hz_files('Horizons_*_CIV4PlayerColorInfos.xml'):
    for e in ET.parse(f).getroot().iter():
        if strip(e.tag) == 'PlayerColorInfo':
            d = dict(kids(e)); PCOL[val(d['Type'])] = (COLORS[val(d['ColorTypePrimary'])], COLORS[val(d['ColorTypeSecondary'])], COLORS[val(d['TextColorType'])])
CIV_KNOWN = set('Type Description ShortDescription Adjective Civilopedia DefaultPlayerColor ArtDefineTag ArtStyleType UnitArtStyleType '
                'bPlayable bAIPlayable Cities FreeBuildings InitialCivics CivilizationSelectionSound CivilizationActionSound Leaders'.split())
civs = []; merges = []; LEADER_CIV = {}
for f in hz_files('Horizons_*_CIV4CivilizationInfos.xml'):
    batch = batch_of(f)
    for e in ET.parse(f).getroot().iter():
        if strip(e.tag) != 'CivilizationInfo': continue
        d = dict(kids(e)); T = val(d['Type'])
        extra = set(d) - CIV_KNOWN
        if extra: raise SystemExit('unhandled civilization tags %s in %s' % (sorted(extra), T))
        leaders = [val(dict(kids(c))['LeaderName']) for c in d['Leaders']] if 'Leaders' in d else []
        if '_HZ_' not in T:   # merge entry: attaches new leaders to an existing civilization
            if set(d) - {'Type', 'InitialCivics', 'Leaders'}: raise SystemExit('merge entry %s carries more than Type / InitialCivics / Leaders' % T)
            merges.append({'id': T, 'n': name(T), 'leaders': leaders})
            for l in leaders: LEADER_CIV[l] = (T, name(T), False)
            continue
        aid = art_id(T)
        art_want['flag'].add(aid); art_want['icon'].add(aid)
        cols = PCOL.get(val(d['DefaultPlayerColor']))
        help_expected.append(T)
        gtext = game_html(T, drop_title=TXT[val(d['Description'])])
        if T in DUMP: dump_used.add(T)
        cities = [TXT[val(c)] for c in d['Cities']] if 'Cities' in d else []
        civs.append({
            'id': T, 'n': TXT[val(d['Description'])], 'short': TXT[val(d['ShortDescription'])], 'adj': TXT[val(d['Adjective'])],
            'batch': batch, 'r': rnd(batch), 'ic': ic(aid), 'fl': aid if has_art(aid, 'flag') else None,
            'c1': cols[0] if cols else None, 'c2': cols[1] if cols else None,
            'cities': cities, 'free': [name(val(c)) for c in d['FreeBuildings']] if 'FreeBuildings' in d else [],
            'leaders': leaders, 'game': gtext, 'pedia': rich(TXT[val(d['Civilopedia'])]),
        })
        for l in leaders: LEADER_CIV[l] = (T, TXT[val(d['Description'])], True)
LEADER_SHOWN = set('Type Description Civilopedia ArtDefineTag FavoriteCivic FavoriteReligion Traits'.split())
leaders = []
for f in hz_files('Horizons_*_CIV4LeaderHeadInfos.xml'):
    batch = batch_of(f)
    for e in ET.parse(f).getroot().iter():
        if strip(e.tag) != 'LeaderHeadInfo': continue
        d = dict(kids(e)); T = val(d['Type'])
        # everything else in a leader entry is AI personality, diplomacy music or attitude tuning; it is not shown
        tl = [val(dict(kids(c))['TraitType']) for c in d['Traits']]
        base = [t for t in tl if not (t.endswith('1') and t[:-1] in tl)]
        help_expected.append(T)
        secs = {(h or '').lower(): x for h, x in sections(T)}
        if T in DUMP: dump_used.add(T)
        traits = []
        for t in base:
            n = name(t); info = TRAIT.get(t, {})
            # The core trait Civilopedia texts are informal notes from the base game ("doesn't seem to be very
            # well-thought out"), so what a trait does is shown from the game's own help text only.
            traits.append({'id': t, 'n': n, 'neg': bool(info.get('neg')), 'pedia': [],
                           'game': secs.get(n.lower())})
        civ = LEADER_CIV.get(T)
        fc = val(d['FavoriteCivic']) if 'FavoriteCivic' in d else 'NONE'
        fr = val(d['FavoriteReligion']) if 'FavoriteReligion' in d else 'NONE'
        aid = art_id(T); art_want['portrait'].add(aid)
        leaders.append({
            'id': T, 'n': TXT[val(d['Description'])], 'batch': batch, 'r': rnd(batch),
            'civ': civ[0] if civ else None, 'civn': civ[1] if civ else None, 'newciv': bool(civ and civ[2]),
            'pt': aid if has_art(aid, 'portrait') else None, 'traits': traits,
            'civic': name(fc) if fc != 'NONE' else None, 'rel': name(fr) if fr != 'NONE' else None,
            'pedia': rich(TXT[val(d['Civilopedia'])]),
        })
leaders.sort(key=lambda l: (l['newciv'], l['civn'] or '', l['n']))

# ---------------------------------------------------------------- pedia pages and hints
pages = []
for f in hz_files('Horizons_*_CIV4NewConceptInfos.xml'):
    batch = batch_of(f)
    for e in ET.parse(f).getroot().iter():
        if strip(e.tag) != 'NewConceptInfo': continue
        d = dict(kids(e))
        extra = set(d) - {'Type', 'Description', 'Civilopedia'}
        if extra: raise SystemExit('unhandled concept tags %s in %s' % (sorted(extra), val(d['Type'])))
        # PD = the Sol endgame guide, OG = the guide to orbital megacities, QG = the guide to the curiosities of round 4,
        # SG = the guide to the world races and sagas of round 5; every other batch lists the contents of the pack
        # round 8: the generated guide (KY) and the destinies' own pages (DS DV DG DC DK DA) are groups of their own
        pages.append({'id': val(d['Type']), 'grp': batch if batch in ('PD', 'OG', 'QG', 'SG', 'AG', 'TY', 'KY', 'BK', 'GK') else 'DA' if batch in ('DS', 'DV', 'DG', 'DC', 'DK', 'DA') else 'XX', 'batch': batch, 'r': rnd(batch),
                      't': TXT[val(d['Description'])], 'h': rich(TXT[val(d['Civilopedia'])])})
pages.sort(key=lambda p: (p['grp'], p['r']))   # stable: keeps file order inside each group
if epics:   # the first guide page of round 5, for the Epics view's "read on" link
    sgp = [p['id'] for p in pages if p['grp'] == 'SG']
    epics['guide'] = sgp[0] if sgp else None
hints = []
for f in hz_files('Horizons_*_CIV4Hints.xml'):
    batch = batch_of(f)
    for e in ET.parse(f).getroot().iter():
        # round 10: its hints break lines ([NEWLINE]); the page runs them on as one paragraph
        if strip(e.tag) == 'Description': hints.append({'t': inline(TXT[val(e)].replace('[NEWLINE]', ' ') if rnd(batch) == 10 else TXT[val(e)]), 'r': rnd(batch)})
hints.sort(key=lambda h: h['r'] > 2)   # stable: rounds 1 and 2 keep the order of their files, later rounds follow

# ================================================================ round 6 "Atlas"
# Everything the Atlas tab shows that is not already a building, unit, event, leader or civilization card: the natural
# wonders (FeatureInfos of AN, AS, with their art defines), the Great Survey (AY: trigger, events, texts and HzAtlas.py),
# the Spirit of the Age table (AA), the outbound summary (AO, AX), the culture-link places of the new civilizations and
# the Automate button of the round-4 troupes (an AutomateInfo of batch QP, added after round 5 with the rebuilt engine).

# ---- QP: "Automate Tour" (CIV4AutomateInfos): one button; the engine side (AUTOMATE_PERFORM) is in the game DLL
AUTO_KNOWN = set('Description Help HotKey bAltDown bShiftDown bCtrlDown iHotKeyPriority HotKeyAlt bAltDownAlt bShiftDownAlt '
                 'bCtrlDownAlt iHotKeyPriorityAlt Command Automate bVisible Button'.split())
automates = []
for f in hz_files('Horizons_*_CIV4AutomateInfos.xml'):
    for e in ET.parse(f).getroot().iter():
        if strip(e.tag) != 'AutomateInfo': continue
        d = dict(kids(e))
        if set(d) - AUTO_KNOWN: raise SystemExit('unhandled AutomateInfo tags %s' % sorted(set(d) - AUTO_KNOWN))
        if val(d['Command']) != 'COMMAND_AUTOMATE' or val(d['Automate']) != 'AUTOMATE_PERFORM':
            raise SystemExit('unhandled AutomateInfo %s / %s (only the troupes\' AUTOMATE_PERFORM is known)' % (val(d['Command']), val(d['Automate'])))
        automates.append({'n': TXT[val(d['Description'])], 'help': inline(TXT[val(d['Help'])]), 'batch': batch_of(f)})
if len(automates) > 1: raise SystemExit('more than one AutomateInfo of the pack: unhandled')
for u in units:
    if u['mission'] and u['mission']['kind'] == 'perform' and automates: u['mission']['auto'] = automates[0]

atlas = None
nw_files = hz_files('Horizons_*_CIV4FeatureInfos.xml')
if nw_files:
    if not ATLAS: raise SystemExit('natural wonders are installed but HzAtlas.py is not: the Great Survey part of the page needs it')
    # ---- the art defines: which model each wonder shows (a new model of the pack, or an existing model of the mod)
    FEAT_ART = {}
    for f in hz_files('Horizons_*_CIV4ArtDefines_Feature.xml'):
        for e in ET.parse(f).getroot().iter():
            if strip(e.tag) != 'FeatureArtInfo': continue
            models = [val(c) for c in e.iter() if strip(c.tag) == 'ModelFile']
            FEAT_ART[val(dict(kids(e))['Type'])] = models
    # ---- the natural wonders (AN Earth, AS Solar System)
    FEAT_KNOWN = set('Type Description Civilopedia ArtDefineTag YieldChanges iMovement iSeeThrough bNoCity bNoImprovement bNoBonus '
                     'bNukeImmune bIgnoreTerrainCulture TerrainBooleans WorldSoundscapeAudioScript bRequiresFlatlands bNoCoast '
                     'bCoastalOnly bNoRiver iDefense iHealthPercent bCountsAsPeak iTurnDamage iAppearance'.split())
    WATER_WORDS = ('COAST', 'SEA', 'OCEAN', 'LAKE')
    nws = []
    for f in nw_files:
        batch = batch_of(f)
        for e in ET.parse(f).getroot().iter():
            if strip(e.tag) != 'FeatureInfo': continue
            d = dict(kids(e)); T = val(d['Type'])
            if set(d) - FEAT_KNOWN: raise SystemExit('unhandled feature tags %s in %s' % (sorted(set(d) - FEAT_KNOWN), T))
            if not T.startswith(ATLAS['PREFIX']): raise SystemExit('%s: a natural wonder of the pack must start with %s' % (T, ATLAS['PREFIX']))
            short = T[len(ATLAS['PREFIX']):]
            where = 'earth' if short in ATLAS['EARTH_NAMES'] else 'space' if short in ATLAS['SPACE_NAMES'] else None
            if (where, batch) not in (('earth', 'AN'), ('space', 'AS')):
                raise SystemExit('%s of batch %s is in HzAtlas.py as %s: the survey would treat it differently from its batch' % (T, batch, where))
            g = lambda k: int(val(d[k])) if k in d else 0
            y = [int(val(c)) for c in d['YieldChanges']] if 'YieldChanges' in d else [0, 0, 0]
            if len(y) != 3: raise SystemExit('%s: unhandled YieldChanges' % T)
            terr = []
            for c in d['TerrainBooleans']:
                x = dict(kids(c))
                if set(x) != {'TerrainType', 'bTerrain'} or val(x['bTerrain']) != '1': raise SystemExit('unhandled TerrainBoolean in %s' % T)
                terr.append(val(x['TerrainType']))
            water = [t for t in terr if any(w in t for w in WATER_WORDS)]
            if water and len(water) != len(terr) and where == 'earth': raise SystemExit('%s mixes land and water terrains: unhandled wording' % T)
            if g('iAppearance') != -1: raise SystemExit('%s: iAppearance is not -1 (the start normaliser would plant it near every capital)' % T)
            # placement and play rules in plain words (ENGINE_FACTS_R6 A2, A3, A6)
            rules = []
            if g('bCountsAsPeak'): rules.append('Counts as a peak: impassable, and yields nothing, for a civilization without Mountaineering (unless a route runs over it)')
            if g('bRequiresFlatlands'): rules.append('Placed on flat land only, never on hills')
            if g('bCoastalOnly'): rules.append('Placed only on a plot next to %s' % ('land' if water else 'water'))
            if g('bNoCoast'): rules.append('Never placed next to %s' % ('land' if water else 'water'))
            if g('bNoRiver'): rules.append('Never placed beside a river')
            for k, s in (('bNoCity', 'No city can be founded on it'), ('bNoImprovement', 'No improvement can be built on it'),
                         ('bNoBonus', 'Never on a resource'), ('bNukeImmune', 'Nuclear strikes do not destroy it'),
                         ('bIgnoreTerrainCulture', 'Culture spreads over it as over open land')):
                if g(k): rules.append(s)
            if g('iDefense'): rules.append('%s defence for units on it' % sg(g('iDefense'), '%'))
            if g('iMovement'): rules.append('Costs %d more movement point%s to enter' % (g('iMovement'), '' if g('iMovement') == 1 else 's'))
            if g('iTurnDamage'): rules.append('Units that stay on it lose %d%% of their health each turn' % g('iTurnDamage'))
            if g('iHealthPercent'):
                hp = g('iHealthPercent')
                rules.append('%s health in every city within two plots of it, whoever owns the plot' % sgf(hp / 100.0) if hp % 100 == 0 else
                             '%s health (in hundredths: %d) in every city within two plots of it, whoever owns the plot' % (sgf(hp / 100.0), hp))
            if g('iSeeThrough'): pass   # a sight detail (units see past it); not worded
            aid = art_id(T)
            models = FEAT_ART.get(val(d['ArtDefineTag']), [])
            if not models: raise SystemExit('%s: its art define %s is not in the module' % (T, val(d['ArtDefineTag'])))
            own_model = all(m.lower().startswith('art/terrain/horizons/%s/' % aid) for m in models)
            # the in-game screenshot of the wonder: the close frame (z08) of the bench run r6pic_nw4, or the same file name in
            # the --ingame folder (a re-shoot), which then wins. A wonder without a frame stops the run.
            shot_name = 'nw_%s_z08.png' % short.lower()
            shot = next((p for p in [os.path.join(d_, shot_name) for d_ in INGAME_DIRS[::-1]] if os.path.exists(p)), None)
            if not shot: raise SystemExit('%s: no in-game screenshot %s in %s' % (T, shot_name, INGAME_DIRS))
            SHOT_SRC[aid] = shot
            won = [b for b in buildings if b['_feat'] == [T]]
            if len(won) != 1: raise SystemExit('%s: %d Wonder of Nature buildings name it alone (expected one)' % (T, len(won)))
            story = [e_['id'] for e_ in events if e_.get('nw') == T]
            if len(story) != 1: raise SystemExit('%s: %d stories (expected one)' % (T, len(story)))
            # the game's own feature help, when the dump has feature rows (then every wonder must have one)
            fgame = None
            if DUMP_KINDS['feature']:
                help_expected.append(T); fgame = game_html(T, drop_title=name(T))
                if T in DUMP: dump_used.add(T)
            nws.append({
                'id': T, 'n': name(T), 'game': fgame, 'where': where, 'batch': batch, 'r': rnd(batch), 'ic': ic(aid), 'art': aid,
                'paint': aid if has_art(aid, 'splash') else None, 'shot': aid, 'shotDay': __import__('time').strftime('%d %B %Y', __import__('time').localtime(os.path.getmtime(shot))).lstrip('0'),
                'shotRun': os.path.basename(os.path.dirname(os.path.dirname(shot))) if os.path.basename(os.path.dirname(shot)) == 'shots' else os.path.basename(os.path.dirname(shot)),
                'model': 'own' if own_model else 'mod', 'y': y, 'terr': [name(t) for t in terr], 'water': bool(water),
                'rules': rules, 'won': won[0]['id'], 'story': story[0], 'pedia': rich(TXT[val(d['Civilopedia'])]),
            })
    NWX = {x['id']: x for x in nws}
    # ---- the Wonder of Nature buildings and the landmark line (AB): a building that names one wonder belongs to it; one
    # that names several is a landmark of the line any city near a natural wonder can build
    old_platy = set()
    landmarks = []
    for b in buildings:
        if b['batch'] != 'AB': continue
        if len(b['_feat']) == 1 and b['_feat'][0] in NWX: continue
        if len(b['_feat']) < 2: raise SystemExit('%s of batch AB names %s: neither a Wonder of Nature nor a landmark' % (b['id'], b['_feat']))
        b['coll'] = 'landmark'
        ours = [t for t in b['_feat'] if t in NWX]; others = [t for t in b['_feat'] if t not in NWX]
        old_platy.update(others)
        landmarks.append({'id': b['id'], 'earth': sum(1 for t in ours if NWX[t]['where'] == 'earth'),
                          'space': sum(1 for t in ours if NWX[t]['where'] == 'space'), 'old': len(others), 'nw': ours,
                          'oldn': sorted(name(t) for t in others)})
    for b in buildings:
        if b['batch'] == 'AB' and b['coll'] == 'nature': b['nw'] = b['_feat'][0]
    # ---- the Great Survey (AY)
    if len(TRIG_AY) != 1: raise SystemExit('batch AY must have exactly one trigger, the Great Survey')
    d = dict(kids(TRIG_AY[0][1])); T = val(d['Type'])
    SV_KNOWN = set('Type TriggerTexts EventArt iPercentGamesActive iWeight Events bRecurring bGlobal bShowPlot PythonCanDo'.split())
    if set(d) - SV_KNOWN: raise SystemExit('unhandled survey trigger tags %s' % sorted(set(d) - SV_KNOWN))
    if (val(d['iWeight']), val(d['bRecurring']), val(d['bGlobal']), val(d['PythonCanDo'])) != ('-1', '0', '1', 'hzAtlasCanDoSurvey'):
        raise SystemExit('%s: the survey trigger is not the once-per-world Python-gated trigger the page describes' % T)
    sv_text = [TXT[val(c)] for c in d['TriggerTexts'].iter() if strip(c.tag) == 'Text']
    sv_art = os.path.splitext(os.path.basename(val(d['EventArt'])))[0]; art_want['event'].add(sv_art)
    sv_choices = []
    for c in d['Events']:
        ET_ = val(c); ed = dict(kids(EV[ET_]))
        if set(ed) - set('Type Description bGlobal PythonCallback PythonCanDo PythonHelp Button iAIValue'.split()):
            raise SystemExit('unhandled survey event tags in %s' % ET_)
        py = {k: val(ed[k]) for k in ('PythonCallback', 'PythonCanDo', 'PythonHelp') if k in ed}
        if py and py != {'PythonCallback': 'hzAtlasDoSurvey', 'PythonCanDo': 'hzAtlasCanCommission', 'PythonHelp': 'hzAtlasSurveyHelp'}:
            raise SystemExit('%s: unhandled survey hooks %s' % (ET_, py))
        if ET_ == ATLAS['EVENT_RESERVES']: k = 'reserves'
        elif ET_ == ATLAS['EVENT_COMMISSION']: k = 'commission'
        elif not py: k = 'leave'
        else: raise SystemExit('%s calls the survey but HzAtlas.py knows it neither as the commission nor as the reserves choice' % ET_)
        hk = {'commission': 'TXT_KEY_EVENT_HZ_GREAT_SURVEY_HELP', 'reserves': 'TXT_KEY_EVENT_HZ_GREAT_SURVEY_3_HELP'}.get(k)
        sv_choices.append({'id': ET_, 'k': k, 't': inline(TXT[val(ed['Description'])]),
                           'help': inline(TXT[hk].replace('%d1', 'QQN')).replace('QQN', '<i>N</i>') if hk else None})
    if [c['k'] for c in sv_choices].count('commission') != 1: raise SystemExit('the survey has no commission choice')
    # the page says who is asked and when; these statements of HzAtlas.py must be there for that to stay true
    _src = re.sub(r'#[^\n]*', '', open(ATLAS_PY, encoding='latin-1').read())   # comments out (the file has no '#' in strings that matter here)
    for _pat, _what in ((r'def _isSurveyPlayer\(ePlayer\):.*?return GC\.getPlayer\(ePlayer\)\.isHuman\(\)', 'only human players are asked'),
                        (r'if GAME\.GetWorldBuilderMode\(\):\s*return False', 'never in WorldBuilder'),
                        (r'scan = _scan\(True\)\s*if scan is None:\s*return False', 'only while no new wonder is on the map'),
                        (r'if n > 0:\s*return True', 'when at least one wonder can be placed'),
                        (r'if pPlot\.getBonusType\(-1\) >= 0:\s*continue\s*if pPlot\.getRouteType\(\) >= 0:\s*continue\s*if pPlot\.isCity\(\):\s*continue\s*if pPlot\.getNumUnits\(\) > 0:\s*continue', 'open plots: no resource, road, city or unit')):
        if not re.search(_pat, _src, re.S): raise SystemExit('HzAtlas.py no longer says: %s - the Great Survey text of the page needs new words' % _what)
    # Every sentence of the survey's placement rules is built here from HzAtlas.py: each fact it states is pinned to the
    # statement of the code that makes it true, and a fact that is switched by a constant is worded from that constant.
    # A change of the code without a change here stops the run (no hand-written rule on the page).
    def _func(nm):
        m = re.search(r'\ndef %s\(.*?(?=\ndef |\Z)' % nm, _src, re.S)
        if not m: raise SystemExit('HzAtlas.%s not found: the survey rules of the page cannot be read' % nm)
        return m.group(0)
    def _pin(pat, text, what):
        if not re.search(pat, text, re.S): raise SystemExit('HzAtlas.py no longer says: %s - the survey rules of the page need new words' % what)
    _sc = _func('_scan')
    _pin(r'if iFeature < 0:\s*free\.append\(iIndex\)', _sc, 'only plots without a feature are open')
    _pin(r'if pPlot\.canHaveFeature\(iFeature\):', _sc, 'the engine decides the rest (terrain, improvement, peak, flags)')
    _pm = _func('_placeMissing')
    _pin(r'batch\.append\(pool\.pop\(GAME\.getSorenRandNum\(len\(pool\), "HzAtlas quota"\)\)\)', _pm, 'the Earth wonders are chosen at random')
    _pin(r'while pool and nEarth \+ len\(batch\) < iQuota:', _pm, 'a wonder without room leaves its place to another')
    _pin(r'batch = batch \+ scan\["othersMissing"\]', _pm, 'every missing space wonder is placed')
    _rs = _func('_reservable'); _rv = _func('_reserveScan'); _ia = _func('_improvementAllowed'); _ps = _func('_personalised')
    _pin(r'EARTH_NAMES', _rs, 'reserves serve the Earth wonders')
    _pin(r'RESERVE_SPACE and sName in SPACE_NAMES', _rs, 'RESERVE_SPACE switches the space wonders in')
    _pin(r'if pPlot\.getBonusType\(-1\) >= 0 or pPlot\.isCity\(\) or pPlot\.getNumUnits\(\) > 0 or pPlot\.isPeak\(\):\s*continue', _rv, 'a reserve is never a resource, city, unit or peak plot')
    _pin(r'if iFeat >= 0 and iFeat not in veg:\s*continue', _rv, 'only plain vegetation is cleared')
    _pin(r'if iImp >= 0:\s*if not RESERVE_IMPROVED or not _improvementAllowed\(iImp\):\s*continue\s*iGroup = 1', _rv, 'improved plots form the second group')
    _pin(r'res\[iFeature\] = \(\[\], \[\]\)', _rv, 'two groups, plots without an improvement first')
    _pin(r'not info\.isActsAsCity\(\) and not info\.isGoody\(\)', _ia, 'forts and goody huts are never removed')
    _personal = 'GAMEOPTION_MAP_PERSONALIZED' in _ps and bool(re.search(r'if _personalised\(\):\s*veg = \{\}', _rv))
    if 'setRouteType' in _src: raise SystemExit('HzAtlas.py now changes routes: "roads stay" needs new words')
    _rp = _func('_report')
    _pin(r'isRevealed\(iTeam, False\)', _rp, 'only wonders in known lands are named at once')
    _space_res = bool(ATLAS['RESERVE_SPACE']); _impr = bool(ATLAS['RESERVE_IMPROVED'])
    # the choice's own help line says whether a reserve may lie in another nation's land; the code must not ask the owner
    _anywhere = 'another nation' in TXT.get('TXT_KEY_EVENT_HZ_GREAT_SURVEY_3_HELP', '')
    if _anywhere and re.search(r'getOwner\(\)', _rv): raise SystemExit('the reserves help says "another nation\'s land" but _reserveScan tests the owner')
    def listor(xs): return xs[0] if len(xs) < 2 else ', '.join(xs[:-1]) + ' or ' + xs[-1]
    def _core_text(key):
        for dp, dn, fn in os.walk(os.path.join(A, 'XML', 'GameText')):
            for n in fn:
                if n.lower().endswith('.xml'):
                    m = re.search(r'<Tag>%s</Tag>\s*<English>(.*?)</English>' % key, open(os.path.join(dp, n), encoding='utf-8', errors='replace').read(), re.S)
                    if m: return html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip()
        raise SystemExit('%s not found in the game text' % key)
    _veg_names = [name(t) for t in ATLAS['RESERVE_VEGETATION']]
    sv_rules = [
        'Each missing new wonder gets one copy, on a random plot that it can stand on: one of its terrains, no feature, no resource, '
        'no city, road, improvement or unit, and no other natural wonder within %d plots.' % ATLAS['SPACING'],
        'Of the %d wonders of the Earth, the map gets at most the share of its size below, chosen at random. A wonder that finds '
        'no room leaves its place to another.' % len(ATLAS['EARTH_NAMES']),
        'All %d wonders of the Solar System, wherever their bodies are on the map.' % len(ATLAS['SPACE_NAMES']),
        'The reserves choice may also use, for a wonder %sthat finds no open plot, a plot %swith plain vegetation (%s)%s. %s; '
        'roads stay. A reserve is never a resource, a city, a peak or a plot with units, never a fort or another improvement '
        'that acts as a city, and never a goody hut; other features are never touched%s.%s%s' % (
            'of the Earth or of the Solar System ' if _space_res else 'of the Earth ',
            'in your land or another nation\'s ' if _anywhere else '', html.escape(listor(_veg_names)),
            ', an improvement and / or a road' if _impr else ' and / or a road',
            'The improvement is removed and the woods are cleared' if _impr else 'The woods are cleared',
            ', and plots without an improvement are used first' if _impr else '',
            '' if _space_res else ' Space wonders never take reserves.',
            (' With the game option %s on, no plot with vegetation is used: only plots with an improvement or a road.' %
             html.escape(_core_text('TXT_KEY_GAMEOPTION_MAP_PERSONALIZED'))) if _personal else ''),
    ]
    # maps made after the install get the wonders from the patched natural-wonder script (NaturalWonders.py, installed;
    # before the install: the AY patch script that writes that call)
    _nw = py_file(os.path.join('Platyping', 'NaturalWonders.py'))
    _ay_patch = os.path.join(STAGING, 'AY', '_work', 'apply_core_patch_ay.py')
    map_patch = bool(_nw and 'earthPlan' in open(_nw, encoding='latin-1').read()) or ('AY' in STAGED and os.path.exists(_ay_patch) and 'earthPlan' in open(_ay_patch, encoding='latin-1').read())
    def sv_msg(k):
        """A message of the survey with its numbers as placeholders (a, b, c ... in the order of the game's arguments)."""
        t = re.sub(r'%d(\d)', lambda m: 'QQ' + 'abcdefghi'[int(m.group(1)) - 1], TXT[k]).replace('%s1', 'QQW')
        t = inline(t)
        return re.sub(r'QQ([a-i])', r'<i>\1</i>', t.replace('QQW', '<i>the wonder</i>'))
    survey = {
        'id': T, 'text': inline(sv_text[0]), 'art': sv_art if has_art(sv_art, 'event') else None, 'choices': sv_choices,
        'quota': [[name(k), v] for k, v in sorted(ATLAS['EARTH_QUOTA'].items(), key=lambda kv: kv[1])],
        'all': [name(k) for k in ATLAS['EARTH_ALL_SIZES']], 'unknown': ATLAS['QUOTA_UNKNOWN_SIZE'], 'spacing': ATLAS['SPACING'],
        'earth': len(ATLAS['EARTH_NAMES']), 'space': len(ATLAS['SPACE_NAMES']),
        'veg': [name(t) for t in ATLAS['RESERVE_VEGETATION']], 'improved': bool(ATLAS['RESERVE_IMPROVED']),
        'msgs': [sv_msg(k) for k in ('TXT_KEY_HZ_ATLAS_SURVEY_DONE', 'TXT_KEY_HZ_ATLAS_SURVEY_DONE_RESERVES', 'TXT_KEY_HZ_ATLAS_SURVEY_NONE', 'TXT_KEY_HZ_ATLAS_CHARTED')],
        'pace': [[p, per, st] for p, per, st in ATLAS['STORY_PACE']], 'axSpacing': ATLAS['AX_SPACING'],
        'rules': sv_rules, 'spaceReserves': _space_res, 'personal': _personal, 'mapPatch': map_patch,
    }
    # ---- Spirit of the Age (AA): one trigger per era, three choices, each granting one spirit
    ages = []
    for e_ in events:
        if e_['kind'] != 'age': continue
        cs = []
        for c in e_['choices']:
            if len(c.get('grant', [])) != 1 or c['eff']: raise SystemExit('%s: a Spirit of the Age choice must grant exactly one spirit and do nothing else' % e_['id'])
            cs.append({'t': c['t'], 'b': c['grant'][0]})
        ages.append({'ev': e_['id'], 'era': e_['era'], 'gate': e_['_gate'], 'obs': e_['obs'], 'choices': cs})
    ages.sort(key=lambda a: a['era'])
    # ---- Outbound (AO, AX)
    reports = [e_ for e_ in events if e_['kind'] == 'report']
    out_wonders = [b['id'] for b in buildings if b['batch'] == 'AO']
    for e_ in reports:
        if not e_['_reqb']: raise SystemExit('%s: a report without the wonder that makes it possible' % e_['id'])
    ships = [u['id'] for u in units if u['mission'] and u['mission']['kind'] == 'depart']
    yard = [b['id'] for b in buildings if b['batch'] == 'AX' and not b.get('grant')]
    if len(yard) != 1: raise SystemExit('batch AX must have exactly one buildable building, the Worldship Yard')
    letters = sorted((e_ for e_ in events if e_['kind'] == 'letter'), key=lambda e_: e_['pace']['rank'])
    if [e_['id'] for e_ in letters] != list(ATLAS['AX_LETTERS']): raise SystemExit('the letters of batch AX and AX_LETTERS of HzAtlas.py disagree')
    halls_py = list(ATLAS['AX_HALLS'])
    halls = [UIX_[s]['mission']['hall'] for UIX_ in [{u['id']: u for u in units}] for s in ships]
    if sorted(halls) != sorted(halls_py): raise SystemExit('the halls the worldships grant and AX_HALLS of HzAtlas.py disagree')
    atlas = {'nw': nws, 'landmarks': landmarks, 'survey': survey, 'ages': ages,
             'outbound': {'wonders': out_wonders, 'reports': [{'ev': e_['id'], 'b': e_['_reqb'], 'bn': [name(x) for x in e_['_reqb']]} for e_ in reports],
                          'yard': yard[0], 'ships': ships, 'halls': halls, 'letters': [e_['id'] for e_ in letters]},
             'guide': next((p['id'] for p in pages if p['grp'] == 'AG'), None)}
for e_ in events:
    e_.pop('_gate', None); e_.pop('_reqb', None)
# ---- the story order as the game itself sees it: HzAtlas._stories() written by a test run of the installed game
# (story_order.tsv: Type, cycle | ax, period | rank, slot, [trigger index]). The ranks above follow the order in which this
# builder reads the module files; the game's own order must give the same slots, or the page would state wrong turns.
STORY_ORDER = os.path.join(HERE, 'story_order.tsv')
pace_source = None
if atlas:
    if os.path.exists(STORY_ORDER) and not STAGED:
        game = {}
        for line in open(STORY_ORDER, encoding='utf-8').read().splitlines():
            p = line.split('\t')
            if len(p) < 3 or not p[0].startswith('EVENTTRIGGER_'): continue
            game[p[0]] = {'k': 'cycle', 'period': int(p[2]), 'slot': int(p[3])} if p[1] == 'cycle' else {'k': 'ax', 'rank': int(p[2])}
        mine = {e_['id']: e_['pace'] for e_ in events if e_.get('pace') and e_['r'] == 6}   # round 7 has its own pacer (HzTapestry.py)
        diff = []
        for T in sorted(set(game) | set(mine)):
            g, m = game.get(T), mine.get(T)
            if g is None or m is None: diff.append('%s: game %s, builder %s' % (T, g, m)); continue
            if g['k'] == 'cycle' and (m['k'] != 'cycle' or (m['period'], m['slot']) != (g['period'], g['slot'])): diff.append('%s: game %s, builder %s' % (T, g, m))
            if g['k'] == 'ax' and (m['k'] != 'letter' or m['rank'] != g['rank'] + 1): diff.append('%s: game %s, builder %s' % (T, g, m))
        if diff: raise SystemExit('the story order of the game (story_order.tsv) differs from the builder\'s:\n  ' + '\n  '.join(diff))
        pace_source = 'game'
    elif STAGED or '--allow-missing-help' in FLAGS:
        print('story_order.tsv not used: the pacing slots on the page follow the order of the module files as this builder reads them')
        pace_source = 'files'
    else:
        raise SystemExit('story_order.tsv is missing: a test run of the game writes it (HzAtlas._stories()); pass --allow-missing-help to build without it')
    atlas['paceSource'] = pace_source

# ---- culture-linked starts: the place each civilization of the pack stands for (CvCultureLinkInterface.py, as patched
# by the pack's core patches; with --staging, a staged batch's core_patch_<B>.tsv supplies what is not installed yet)
GEO = {}
_cl = py_file(os.path.join('Contrib', 'CvCultureLinkInterface.py')) or next(iter(glob.glob(os.path.join(A, 'Python', '**', 'CvCultureLinkInterface.py'), recursive=True)), None)
if _cl:
    for m in re.finditer(r'GeographicalCoordinate\("(CIVILIZATION_HZ_[A-Z0-9_]+)",\s*(-?[\d.]+),\s*(-?[\d.]+)\)', open(_cl, encoding='latin-1').read()):
        GEO[m.group(1)] = [float(m.group(2)), float(m.group(3))]
for b_ in STAGED:
    tsv = os.path.join(STAGING, b_, 'core_patch_%s.tsv' % b_)
    if os.path.exists(tsv):
        for line in open(tsv, encoding='utf-8').read().splitlines():
            p = line.split('\t')
            if p[0] == 'coord': GEO.setdefault(p[1], [float(p[2]), float(p[3])])
for c in civs:
    if c['id'] in GEO: c['geo'] = GEO[c['id']]
    elif c['r'] == 6: raise SystemExit('%s has no place for culturally linked starts' % c['id'])

# ---------------------------------------------------------------- FutureBuildings wonders that gained a splash
fb = [{'id': e['id'], 'n': e['name'], 'cls': e['cls']} for e in man if e['kind'] == 'splash_only' and splash(e['id'])]

# ---------------------------------------------------------------- the generated Sol map (Standard, seed 1)
rows = [l.rstrip('\n') for l in open(os.path.join(DEV, 'mapfix', 'v2', 'proofs', 'map_standard_seed1.txt'), encoding='utf-8')]
maprows = [l for l in rows[-152:]]
assert len(maprows) == 152 and all(len(l) <= 152 for l in maprows), (len(maprows), max(len(l) for l in maprows))
maprows = [l.ljust(152) for l in maprows]
# round 6 installs revision 3 of the script (two guarded calls into HzAtlas.py). The picture above stays valid only while
# the offline proof says that revision 3 generates byte-identical maps; its job count is read from the proof.
mapv3 = None
_v3 = os.path.join(DEV, 'mapfix', 'v3', 'C2C_Sol.py'); _pr = os.path.join(DEV, 'mapfix', 'v3', 'proofs', 'compare_v2_v3.txt')
_inst = os.path.join(MOD, 'PrivateMaps', 'C2C_Sol.py')
if os.path.exists(_v3) and (('AY' in STAGED) or (os.path.exists(_inst) and open(_inst, 'rb').read() == open(_v3, 'rb').read())):
    _t = open(_pr, encoding='utf-8').read()
    _jobs = re.findall(r'(\d+) jobs, (\d+) runs written, 0 exceptions', _t)
    if not _jobs or _t.count('byte-identical') < 3: raise SystemExit('the proof of the Sol map revision 3 no longer says byte-identical maps: the Sol map text needs new words')
    mapv3 = {'jobs': int(_jobs[0][0])}

# ---------------------------------------------------------------- orbital megacities: the chains of batch OH
# The page's summary of round 3 is built from these numbers only. Every building of batch OH must fall into exactly one
# group: the hull chain (happiness per citizen), the life-support chain (health per citizen), a district line that pays
# one yield per citizen, the civic line (removes crime per citizen) or the citizens line (pays per Citizen specialist).
def oh_kind(b):
    x = b.get('x', {})
    if 'spec' in x: return 'citizens'
    if any(p == NAME_OVERRIDE['PROPERTY_CRIME'] for p, n in x.get('prop', [])): return 'civic'
    if 'pp' in x:
        if len(x['pp']) != 1: raise SystemExit('%s pays several yields per citizen: it fits no district line' % b['id'])
        return list(x['pp'])[0]
    if 'hap' in x: return 'hull'
    if 'hea' in x: return 'life'
    return None
OH = sorted((b for b in buildings if b['batch'] == 'OH'), key=lambda b: (b['tx'], b['cost']))
oh_group = {b['id']: oh_kind(b) for b in OH}
for b in OH:   # a building with no per-citizen number of its own belongs to the chain that is built on it (Bernal Sphere)
    if oh_group[b['id']] is None:
        nxt = set(oh_group[o['id']] for o in OH if b['id'] in o['_incity'] and oh_group[o['id']])
        if len(nxt) != 1: raise SystemExit('%s of batch OH fits no group of the Orbital megacities summary' % b['id'])
        oh_group[b['id']] = list(nxt)[0]
def oh_members(kind): return [b for b in OH if oh_group[b['id']] == kind]
def in_line_pre(b, members):
    pre = [o['id'] for o in members if o['id'] in b['_incity']]
    if len(pre) > 1: raise SystemExit('%s needs two buildings of its own line' % b['id'])
    return pre[0] if pre else None
def strict_chain(members, what):
    for i, b in enumerate(members):
        if in_line_pre(b, members) != (members[i - 1]['id'] if i else None):
            raise SystemExit('the %s of batch OH is not a chain in which each building needs the one before it (%s)' % (what, b['id']))
orbital = None
if OH:
    hulls, life = oh_members('hull'), oh_members('life')
    strict_chain(hulls, 'hull chain'); strict_chain(life, 'life-support chain')
    def food_more(b):
        out = []
        for t in b.get('x', {}).get('techy', []):
            if t['y'][1] or t['y'][2]: raise SystemExit('%s gains a yield other than food with a technology' % b['id'])
            out.append([t['tech'], t['y'][0], t['tx']])
        return sorted(out, key=lambda t: t[2])
    orbital = {'hulls': [], 'life': [], 'lines': []}
    for b in hulls:
        x = b.get('x', {})
        if x.get('pp') or x.get('prop') or x.get('hea'): raise SystemExit('%s: unexpected per-citizen effect on a hull' % b['id'])
        orbital['hulls'].append({'id': b['id'], 'food': b['_flat']['food'], 'more': [t[:2] for t in food_more(b)], 'hap': x.get('hap', 0),
                                 'happy': b['_flat']['happy'], 'gate': x.get('gate'), 'free': x.get('free')})
    for b in life:
        x = b.get('x', {})
        if x.get('pp') or x.get('hap') or x.get('techy') or x.get('gate'): raise SystemExit('%s: unexpected effect on a life-support building' % b['id'])
        orbital['life'].append({'id': b['id'], 'hea': x.get('hea', 0), 'health': b['_flat']['health'], 'food': b['_flat']['food'],
                                'per': x.get('prop', []), 'flat': x.get('propflat', []), 'free': x.get('free')})
    orbital['hullSum'] = {'food': sum(h['food'] for h in orbital['hulls']),
                          'foodAll': sum(h['food'] + sum(m[1] for m in h['more']) for h in orbital['hulls']),
                          'hap': sum(h['hap'] for h in orbital['hulls']), 'happy': sum(h['happy'] for h in orbital['hulls'])}
    per = collections.OrderedDict()
    for l in orbital['life']:
        for pn, n in l['per']: per[pn] = per.get(pn, 0) + n
    orbital['lifeSum'] = {'hea': sum(l['hea'] for l in orbital['life']), 'health': sum(l['health'] for l in orbital['life']),
                          'per': [[k, v] for k, v in per.items()]}
    LINES = ['production', 'research', 'gold', 'culture', 'civic', 'citizens']
    stray = set(oh_group.values()) - set(LINES) - {'hull', 'life'}
    if stray: raise SystemExit('batch OH has a district line the page does not know: %s' % sorted(stray))
    citizen = name('SPECIALIST_CITIZEN')
    for k in LINES:
        members = oh_members(k)
        if not members: continue
        steps = []
        for b in members:
            x = b['x']; st = {'id': b['id'], 'pre': in_line_pre(b, members), 'free': x.get('free')}
            if k == 'civic': st['v'] = sum(n for p, n in x['prop'] if p == NAME_OVERRIDE['PROPERTY_CRIME'])
            elif k == 'citizens':   # what every working specialist of a kind adds in this city; the plain Citizen first
                st['v'] = [[s, [[y, x['spec'][s][y]] for y in YN + CN if y in x['spec'][s]]]
                           for s in sorted(x['spec'], key=lambda s: (s != citizen, s))]
            else: st['v'] = x['pp'][k]
            # Whatever else the building does per citizen stands beside the figure of its line, so that the summary
            # leaves no per-citizen number out: other yields per citizen ('') and other properties per citizen a turn
            # ('turn'). Hull Warden Network: espionage; Freefall Institutes: education; Vocation Exchange: gold, research.
            also = [[y, x['pp'][y], ''] for y in YN + CN if y in x.get('pp', {}) and y != k]
            also += [[p, n, 'turn'] for p, n in x.get('prop', []) if not (k == 'civic' and p == NAME_OVERRIDE['PROPERTY_CRIME'])]
            if also: st['also'] = also
            stray = sorted(set(x) & {'hap', 'hea', 'gate', 'techy'})
            if stray:
                raise SystemExit('%s stands in the district line "%s" of the Orbital megacities summary and also has %s: the '
                                 'summary has no place for that, it needs one in build_data.py and template.html' % (b['id'], k, stray))
            steps.append(st)
        if k == 'citizens':
            tot = collections.OrderedDict()
            for st in steps:
                for s, ys in st['v']:
                    for y, n in ys: tot.setdefault(s, collections.OrderedDict()); tot[s][y] = tot[s].get(y, 0) + n
            line = {'k': k, 'steps': steps,
                    'sum': [[s, [[y, tot[s][y]] for y in YN + CN if y in tot[s]]] for s in sorted(tot, key=lambda s: (s != citizen, s))]}
        else:
            line = {'k': k, 'steps': steps, 'sum': sum(st['v'] for st in steps),
                    'unit': NAME_OVERRIDE['PROPERTY_CRIME'] if k == 'civic' else k}
        also_sum = collections.OrderedDict()
        for st in steps:
            for a_name, a_n, a_per in st.get('also', []): also_sum[(a_name, a_per)] = also_sum.get((a_name, a_per), 0) + a_n
        if also_sum: line['also'] = [[a_name, a_n, a_per] for (a_name, a_per), a_n in also_sum.items()]
        orbital['lines'].append(line)
    orbital['count'] = len(OH)
    # buildings a newly founded orbital city receives free, by the technology that switches the gift on
    free = collections.OrderedDict()
    for b in sorted((b for b in OH if 'free' in b.get('x', {})), key=lambda b: (b['x']['freex'], b['tx'])):
        free.setdefault(b['x']['free'], []).append(b['id'])
    orbital['free'] = [{'tech': t, 'ids': ids} for t, ids in free.items()]
    # the first of the guide pages about orbital cities, for the summary's "read on" link
    og = [p['id'] for p in pages if p['grp'] == 'OG']
    orbital['guide'] = og[0] if og else None

# NEW CITY GIFTS. The game does not ask a new city for the buildings a free building requires in the city (see the
# NewCityFree line above). The page's sentence stays true only if every such requirement is itself handed out to new
# cities, by a technology that is not later in the tree (column of the technology; for round 3 the earlier technology
# is a real prerequisite of the later one: Orbital Megastructures before Colony Arcology).
_by_id = {b['id']: b for b in buildings}
for b in buildings:
    x = b.get('x', {})
    if 'free' not in x: continue
    for pid in b['_incity']:
        px = _by_id[pid].get('x', {}) if pid in _by_id else {}
        if 'free' not in px or px['freex'] > x['freex']:
            raise SystemExit('%s is free in new cities once %s is known, but it requires %s in the city, which new cities do not '
                             'receive by then. The game hands it out anyway (it ignores required buildings for this gift), so '
                             '"every new city that could build it starts with it" would be wrong: the sentence needs new words '
                             'in build_data.py' % (b['id'], x['free'], pid))
for b in buildings:
    for k in ('_amount', '_gives', '_uses', '_incity', '_impneed', '_impfree', '_flat', '_feat'): del b[k]
    b.pop('_s', None); b.pop('x', None)

# ---------------------------------------------------------------- round 7 "Tapestry" (build_r7.py)
tapestry = build_r7.build(globals())
# ---------------------------------------------------------------- round 8 "Crescendo" (build_r8.py)
crescendo = build_r8.build(globals())
# ---------------------------------------------------------------- round 9 "Firmament" (build_r9.py)
import build_r9
firmament = build_r9.build(globals())
# ---------------------------------------------------------------- round 10 "Strata" (build_r10.py)
import build_r10
strata = build_r10.build(globals())
for b in buildings:
    for k in ('_slots', '_frees', '_pm', '_r8', '_r9'): b.pop(k, None)

# ---------------------------------------------------------------- picture inventory (found / still missing)
splash_ids =sorted(set([b['sp'] for b in buildings if b['sp']] + [x['id'] for x in fb] + [p['sp'] for p in projects if p['sp']]))
epic_art_ids = []   # round 5: the pictures of the races (opening and finish) and of the sagas (opening and chapters)
if epics:
    for r_ in epics['races']: epic_art_ids += [r_['art'], r_['artDone']]
    for s_ in epics['sagas']: epic_art_ids += [s_['art']] + [ch['art'] for ch in s_['chapters']]
event_ids = sorted(set([e['art'] for e in events if e['art']] + [a for a in epic_art_ids if a]))
portrait_ids = sorted(l['pt'] for l in leaders if l['pt'])
flag_ids = sorted(c['fl'] for c in civs if c['fl'])
# ---- every picture goes into a sheet (round 8: the published page may hold at most 511 files; before, rounds 6 and 7
# had sheets of their own and every other picture was a file of its own). A sheet is a grid of equal cells; D.pics maps
# 'kind:id' to [sheet, x, y, w, h] in sheet pixels, and the page shows that rectangle as a CSS background. Pictures are
# ordered by the round that added them, so that a round's pictures share as few sheets as possible. A story picture of
# AV / AW is the centred square of its wonder's painting (the art tools cut the game's picture the same way).
# build_images.py draws the sheets in exactly this order.
R6_SHEETS = collections.OrderedDict()   # key -> {'file', 'cell': [w, h], 'cols', 'ids', 'kind'}
def pic_round(rounds, aid, r):
    if aid: rounds[aid] = min(rounds.get(aid, 99), r)
SHEET_SPEC = {'splash': ('sp', [720, 480], 4, 24), 'event': ('ev', [256, 256], 8, 48), 'portrait': ('pt', [352, 452], 4, 16),
              'flag': ('fl', [128, 128], 6, 24), 'glyph': ('gl', [20, 20], 16, 64)}
def sheets_of(kind, rounds):
    """rounds: picture id -> the round that added it. Cells in the order (round, id), SHEET_SPEC[kind][3] per sheet."""
    pre, cell, cols, per = SHEET_SPEC[kind]
    ids = sorted(rounds, key=lambda a: (rounds[a], a))
    # round 9 on: each later round starts a sheet of its own, so that the published sheets of the earlier rounds keep their
    # pictures and their size (rounds 1-8 fill their sheets exactly as before)
    groups = [[a for a in ids if rounds[a] < 9]] + [[a for a in ids if rounds[a] == r] for r in sorted(set(rounds.values())) if r >= 9]
    n = 0
    for g in groups:
        for i in range(0, len(g), per):
            R6_SHEETS['%s%d' % (pre, n)] = {'file': 'img/%s/%d.webp' % (pre, n), 'cell': cell, 'cols': cols, 'ids': g[i:i + per], 'kind': kind}
            n += 1
rs = {}
for b_ in buildings: pic_round(rs, b_['sp'], b_['r'])
for p_ in projects: pic_round(rs, p_['sp'], p_['r'])
for x_ in fb: pic_round(rs, x_['id'], 1)
if atlas:
    for x_ in atlas['nw']: pic_round(rs, x_['paint'], 6)
sheets_of('splash', rs)
re_ = {}
for e_ in events:
    if e_['art'] and e_['art'] not in ALIAS: pic_round(re_, e_['art'], e_['r'])
for a_ in epic_art_ids: pic_round(re_, a_, 5)
if atlas and atlas['survey']['art']: pic_round(re_, atlas['survey']['art'], 6)
if firmament['survey']['art']: pic_round(re_, firmament['survey']['art'], 9)   # round 9: the Lodes survey's picture
sheets_of('event', re_)
sheets_of('portrait', {l_['pt']: l_['r'] for l_ in leaders if l_['pt']})
sheets_of('flag', {c_['fl']: c_['r'] for c_ in civs if c_['fl']})
gl_ = {x_['gl']: 7 for x_ in tapestry['res']}
for x_ in crescendo['rels'] + crescendo['corps'] + crescendo['props']:
    if x_['gl']: gl_[x_['gl']] = 8
for x_ in firmament['res']:   # round 9: the signs of the resources of open space
    if x_['gl']: gl_[x_['gl']] = 9
sheets_of('glyph', gl_)
if atlas:   # the in-game screenshots of round 6's natural wonders: one sheet, cut from 1600 x 900 game frames
    R6_SHEETS['ig0'] = {'file': 'img/ig/0.webp', 'cell': list(INGAME_CELL), 'cols': 8, 'ids': [x['shot'] for x in atlas['nw']], 'kind': 'ingame',
                        'q': 74}   # WebP quality: keeps the sheet of 46 game frames near 1 MB
    R6_SHEETS['ig0']['src'] = {a: SHOT_SRC[a] for a in R6_SHEETS['ig0']['ids']}
    R6_SHEETS['ig0']['crop'] = list(INGAME_CROP)
for k_, s_ in build_r9.ingame_sheets(globals()).items(): R6_SHEETS[k_] = s_   # round 9: real game pictures (img/ig/1, 2)
for k_, s_ in build_r10.sheets(globals()).items(): R6_SHEETS[k_] = s_   # round 10: real game pictures (img/ig/3) and the buttons (img/bt/0)
art_count_r7 = {'glyph': len(tapestry['res'])}
PICS = {}; SHEETS = {}
PIC_PREFIX = {'splash': 'p', 'ingame': 'g', 'event': 'e', 'portrait': 'pt', 'flag': 'f', 'glyph': 'gl', 'button': 'bt'}   # bt: round 10's buttons
for key, s in R6_SHEETS.items():
    cw, ch = s['cell']; n = len(s['ids']); rows = (n + s['cols'] - 1) // s['cols']
    SHEETS[key] = [s['file'], cw * min(n, s['cols']), ch * rows]
    for i, aid in enumerate(s['ids']):
        k = PIC_PREFIX[s['kind']] + ':' + aid
        if k in PICS: raise SystemExit('the picture %s is on two sheets' % k)
        PICS[k] = [key, (i % s['cols']) * cw, (i // s['cols']) * ch, cw, ch]
for e in events:   # the stories of AV / AW: the centred square of the wonder's painting
    if e['r'] == 6 and e['art'] and e['art'] in ALIAS:
        tgt = 'p:' + ALIAS[e['art']]['event']
        if tgt not in PICS: e['art'] = None; continue
        sk, x0, y0, w0, h0 = PICS[tgt]
        PICS['e:' + e['art']] = [sk, x0 + (w0 - h0) // 2, y0, h0, h0]
# no picture is written as a file of its own any more
splash_ids = []; event_ids = []; portrait_ids = []; flag_ids = []
# the icons: atlases of ICON_ATLAS icons each (16 columns of 64 x 64), in the order of icon_ids
ICON_ATLAS = 1024
art_count = {}
for k in ('icon', 'splash', 'event', 'portrait', 'flag'):
    want = set(x for x in art_want[k] if x)
    if k == 'icon': want |= set(icon_order)
    found = [x for x in want if has_art(x, k)]
    art_count[k] = {'found': len(found), 'missing': sorted(want - set(found))}

# ---------------------------------------------------------------- nothing may be left out without a word
unread = sorted(os.path.basename(f) for f in set(files_seen) - files_read)
if unread: raise SystemExit('module files that no part of this builder read: %s' % unread)
missing_help = [T for T in help_expected if T not in DUMP]
stale_help = sorted(set(DUMP) - set(help_expected))
R7_TYPES = set(b['id'] for b in buildings if b['r'] == 7) | set(x['id'] for x in tapestry['res']) | set(x['id'] for x in tapestry['techs']) | set(x['id'] for x in tapestry['civics'])
r7_pending = sorted(T for T in missing_help if T in R7_TYPES)
if '--r7-help-pending' in FLAGS:   # round-7 items without a row are shown from the files and named as pending on the page
    missing_help = [T for T in missing_help if T not in R7_TYPES]
tapestry['pending'] = r7_pending
# round 8: every Type of a round-8 batch (its own files, the technologies, the buildings and projects the shared readers read)
R8_TYPES = set(R8_NAMES) | set(b['id'] for b in buildings if b['r'] == 8) | set(p['id'] for p in projects if p['r'] == 8)
r8_pending = sorted(T for T in missing_help if T in R8_TYPES)
if '--r8-help-pending' in FLAGS:
    missing_help = [T for T in missing_help if T not in R8_TYPES]
crescendo['pending'] = r8_pending
R9_TYPES = set(b['id'] for b in buildings if b['r'] == 9) | set(x['id'] for x in firmament['res']) | set(x['id'] for x in firmament['impr']) | set(g['id'] for g in bonuses if g['r'] == 9)
r9_pending = sorted(T for T in missing_help if T in R9_TYPES)
if '--r9-help-pending' in FLAGS:
    missing_help = [T for T in missing_help if T not in R9_TYPES]
firmament['pending'] = r9_pending
if (missing_help or stale_help) and '--allow-missing-help' not in FLAGS:
    raise SystemExit('help_dump.tsv does not match the installed files: no row for %s; rows for Types that are not installed: %s\n'
                     'Let the game write it again (bench.py ... ctl:dump=...), or pass --allow-missing-help to build the page '
                     'with file-derived text for the items without a row.' % (missing_help, stale_help))
for u in units:
    if u['mission']:
        for t in u['mission'].get('free', []):
            if t not in BIX: raise SystemExit('%s gives %s, which has no card' % (u['id'], t))

def per_round(items): return {r: n for r, n in sorted(collections.Counter(x['r'] for x in items).items())}
data = {
    'eras': [ERA_NAME[e] for e in ERAS[:11]],
    'buildings': buildings, 'sets': sets, 'bonuses': bonuses, 'units': units, 'events': events,
    'projects': projects, 'people': people, 'leaders': leaders, 'civs': civs, 'merges': merges,
    'improvements': improvements, 'builds': builds, 'workers': workers, 'startBuild': start_build, 'orbital': orbital, 'epics': epics,
    'pages': pages, 'hints': hints, 'fb': fb, 'map': maprows, 'atlas': atlas, 'sheets': SHEETS, 'pics': PICS, 'mapv3': mapv3,
    'tapestry': tapestry, 'crescendo': crescendo, 'firmament': firmament,
    'strata': strata,   # round 10 (build_r10.py); "strata":{"installed":...} is the one value the page variants differ in
    # the status line: staged batches read before an install, or the day the newest module file was installed
    'stage': ('read from the staged files of batches %s, before the install' % ', '.join(STAGED)) if STAGED else None,
    'installed': __import__('time').strftime('%d %B %Y', __import__('time').localtime(max(os.path.getmtime(f) for f in glob.glob(os.path.join(HZ, '*'))))).lstrip('0'),
    'icons': {'cols': 16, 'n': len(icon_ids), 'per': ICON_ATLAS, 'files': ['img/ic/%d.webp' % i for i in range((len(icon_ids) + ICON_ATLAS - 1) // ICON_ATLAS)]},
    'art': {k: {'found': v['found'], 'missing': len(v['missing'])} for k, v in art_count.items()},
    'textKeys': len(TXT), 'dump': {'items': len(DUMP), 'used': len(dump_used), 'legend': len(LEGEND), 'missing': len(missing_help)},
}
json.dump(data, open(os.path.join(HERE, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
json.dump({'icons': icon_ids, 'iconAtlas': ICON_ATLAS, 'splash': splash_ids, 'event': event_ids, 'portrait': portrait_ids, 'flag': flag_ids,
           'sheets': R6_SHEETS}, open(os.path.join(HERE, 'images.json'), 'w'))
print('buildings', len(buildings), dict(collections.Counter(b['cls'] for b in buildings)), dict(collections.Counter(b['coll'] for b in buildings)), 'by round:', per_round(buildings))
print('  by batch', dict(sorted(collections.Counter(b['batch'] for b in buildings).items())))
print('  with game text', sum(1 for b in buildings if b['game']), 'without', [b['id'] for b in buildings if not b['game']])
print('  with a line the game text leaves out', [(b['id'], b['extra']) for b in buildings if b.get('extra')])
print('sets', len(sets), 'bonuses', len(bonuses), per_round(bonuses), 'units', len(units), dict(collections.Counter(u['batch'] for u in units)), per_round(units))
print('  missions', [(u['id'], u['mission']['kind'], u['mission']['pop'], len(u['mission'].get('free', [])), [(p['n'], p['tech']) for p in u['mission']['terr']]) for u in units if u['mission'] and u['mission']['kind'] != 'perform'])
print('  Perform', [(u['n'], u['mission']['home']['amount'], u['mission']['home'].get('spec'), u['mission']['home'].get('cap'), u['mission']['tour']['amount'], u['mission']['tour']['host'],
                     u['mission']['home']['turns'], u['mission']['tour']['att'], u['mission']['terr']) for u in units if u['mission'] and u['mission']['kind'] == 'perform'])
print('improvements', len(improvements), [(i['n'], i['y'], i['full'], (i['up'] or {}).get('turns'), i['terr'], i['out'], i['under']) for i in improvements])
print('  builds', [(b['n'], b['work'], b['gold'], [x['n'] for x in b['by']]) for b in builds])
print('  workers', [(w['n'], w['tech'], w['rate'], w['had'], len(w['gains'])) for w in workers], 'build work in a game started in the first era:', start_build)
if orbital:
    print('orbital: hulls', [(BIX[h['id']]['n'], h['food'], h['more'], h['hap'], h['gate'], h['free']) for h in orbital['hulls']], orbital['hullSum'])
    print('  life', [(BIX[l['id']]['n'], l['hea'], l['per'], l['flat'], l['free']) for l in orbital['life']], orbital['lifeSum'])
    print('  lines', [(l['k'], [(BIX[s['id']]['n'], s['v'], bool(s['pre'])) for s in l['steps']], l['sum']) for l in orbital['lines']])
print('events', len(events), dict(collections.Counter(e['batch'] for e in events)), dict(collections.Counter(e['kind'] for e in events)),
      'choices', sum(len(e['choices']) for e in events), 'by batch', {b: sum(len(e['choices']) for e in events if e['batch'] == b) for b in sorted(set(e['batch'] for e in events))})
print('  event eras', dict(collections.Counter((e['batch'], data['eras'][e['era']] if e['era'] is not None else None) for e in events)))
print('  events without picture', [e['id'] for e in events if not e['art']])
print('  events by round', per_round(events), 'choices by round', {r: sum(len(e['choices']) for e in events if e['r'] == r) for r in sorted(set(e['r'] for e in events))})
if epics:
    print('epics: races', len(epics['races']), [(plain_of(r_['title']), data['eras'][r_['era']], r_['tech'], data['eras'][r_['won']], r_['city'], r_['nunits'], BIX[r_['trophy']]['n']) for r_ in epics['races']])
    print('  sagas', [(s_['name'], s_['tech'], len(s_['chapters']), [(c['k'], data['eras'][c['era']], c['techs'], c['city'], c['canFail']) for c in s_['chapters']], BIX[s_['crown']]['n'], 'via ' + str(s_['via'])) for s_ in epics['sagas']])
    print('  granted buildings', dict(collections.Counter(b['coll'] for b in buildings if b['r'] == 5)), [(b['n'], data['eras'][b['era']]) for b in buildings if b['r'] == 5])
    print('  choices', sum(len(r_['choices']) for r_ in epics['races']) + sum(len(c['choices']) for s_ in epics['sagas'] for c in s_['chapters']),
          'pictures', len([a for a in epic_art_ids if a]), 'missing', [a for a in epic_art_ids if not a])
print('projects', len(projects), 'people', len(people), 'names', sum(len(p['names']) for p in people), dict(sorted(collections.Counter(x['r'] for p in people for x in p['names']).items())), 'names without a catalogue row', gp_unmatched, 'catalogue rows not installed', gp_not_installed)
print('leaders', len(leaders), 'civs', len(civs), 'merges', len(merges), 'leaders without civ', [l['id'] for l in leaders if not l['civ']])
print('  traits without game text', [(l['id'], t['id']) for l in leaders for t in l['traits'] if not t['game']], 'negative traits', sorted(set(t['n'] for l in leaders for t in l['traits'] if t['neg'])))
print('pages', len(pages), dict(collections.Counter(p['batch'] for p in pages)), 'hints', len(hints), dict(collections.Counter(h['r'] for h in hints)), 'fb', len(fb), 'text keys', len(TXT))
print('help dump', DUMP_PATH, 'items', len(DUMP), dict(DUMP_KINDS), 'used', len(dump_used), 'rows with no text or no item', sorted(set(DUMP) - dump_used), 'items without a row', missing_help, 'legend', len(LEGEND), 'bullet', repr(BULLET))
print('  rows for Types the installed files do not have', sorted(set(DUMP) - set(help_expected)))
print('  glyphs seen', len(glyph_seen), 'inferred', {'%s U+%04X' % (k, ord(k)): v for k, v in GLYPH_INFERRED.items()}, 'conflicting votes', {'U+%04X' % ord(k): dict(v) for k, v in votes.items() if len(v) > 1})
print('  dropped (no legend entry)', sum(glyph_dropped.values()), {'U+%04X' % ord(k): n for k, n in glyph_dropped.items()})
print('art', {k: (v['found'], len(v['missing'])) for k, v in art_count.items()})
for k, v in art_count.items():
    if v['missing']: print('  missing', k, v['missing'])
T7_ = tapestry
print('tapestry: threads', len(T7_['threads']), 'techs', len(T7_['techs']), 'civics', len(T7_['civics']), 'categories', len(T7_['cats']), [c['n'] for c in T7_['cats'] if c['new']],
      'resources', len(T7_['res']), 'stories', sum(len(s['ids']) for s in T7_['stories']), 'weave', T7_['weave'],
      'buildings', dict(collections.Counter(b['cls'] for b in buildings if b['r'] == 7)), 'help pending', len(T7_['pending']), T7_['pending'][:10])
for f_ in build_r7.FINDINGS: print('  FINDING (round 7, not on the page):', f_)
print('  per thread', [(t['id'], len(t['techs']), t['nB'], t['nWW'], BIX[t['cap']]['n'], t['moved']) for t in T7_['threads']])
print('unresolved names:', sorted(set(unresolved)))
print('texts of the pack that disagree with its files:', len(content_notes))
for n in content_notes: print('  ' + n)
print('size', os.path.getsize(os.path.join(HERE, 'data.json')))
