"""Production art build for the Horizons pack.

    python build_art.py status                      what is needed, which scenes exist, which are missing
    python build_art.py render [--all] [--procs N] [--r7 | --batch=TL,TH] [ids...]
                                                    render the scenes needed in the CURRENT mode (PAINT_MODE = icon | splash | event)
                                                    into prod/<mode>/<id>.png; by default only scenes whose png is missing or older
                                                    than its scene module.  At most N scenes at a time (default 4; also
                                                    HZ_ART_PROCS=N): every render process loads numpy / scipy and a supersampled
                                                    canvas, and about twenty at once exhausted the page file on 2026-11-14.  A
                                                    scene that fails is rendered once more, alone.  --r7 = only the round-7
                                                    batches, --batch=XX,YY = only those batches: the way to render a round's
                                                    pictures without touching a master of an earlier round (a master older
                                                    than its scene module would otherwise be rendered again).
    python build_art.py pack <out_assets_dir> [--no-manifest] [--standins]   (round 8: --standins = a neutral stand-in
                                                    for every unpainted round-8 picture, listed in STANDINS.txt)
                                                    convert prod pngs to .dds and write art-define xml under <out_assets_dir>.
                                                    The DXT compression (splashes, event and leader pictures: nearly all of a
                                                    pack's time) goes through a cache, prod/.packcache: the same picture bytes
                                                    packed the same way by the same dxt.py are compressed once, so an assembly
                                                    after a text fix repacks nothing (HZ_NO_PACKCACHE=1 switches it off;
                                                    the folder can be deleted at any time).  --no-manifest: do not rewrite
                                                    prod/manifest.json (trial packs).
    python build_art.py sheets                      review montages of everything in prod/

    python build_art.py status --r6 [batches] [--tsv <file>]
                                                    round 6 only: every picture per batch and kind, present / missing,
                                                    every missing id listed; --tsv writes one row per picture
    python build_art.py crop <ids or id-list files> the 256 x 256 centred square of each splash master (what the
                                                    natural wonder's story event shows) -> out/crop_<id>.png + out/crop_sheet.png

The manifest is assembled from the content tables written by the authors (see load_manifest).
Scene functions are looked up in every icons_*.py module of this folder (ICONS dict: scene id -> function).

Round 6 "Atlas" (2026-11-13): request tables staging/<B>/art_<B>.tsv (id, kind, subject, brief) for the batches in
R6_BATCHES. New item kind `feature` (natural wonder FEATURE_PLATY_HZ_NW_<NAME>): its painted icon is packed like any
button, its splash becomes the discovery picture ART_DEF_MOVIE_HZ_NW_<NAME> (Art/Movies/Horizons/hz_nw_<name>.dds,
the popup looks the define up by the text after _PLATY_); its 3D model, textures, model button and feature art define
are made by art3d/pack_models.py, not here (`model` rows are only reported by status). ALIAS rows (subject or brief
starting with "= <other id>") are not painted: an icon alias of a building points the building's art define at the
target's button (the <Button> of the target feature's generated art define when there is one, else the target's
painted button); any other icon / splash alias is a copy of the target's picture; an event alias is the centred
square crop of the target's splash master scaled to 256 x 256 (a painted prod/event/<id>.png overrides the crop).
HZ_ART_PROD=<folder> makes every command use another prod folder (for sandbox tests).

Round 7 "Tapestry" (2026-11-14): the same request tables staging/<B>/art_<B>.tsv for the batches in R7_BATCHES. What an
id is comes from its name (ROUND7_GUIDE "Naming"):
    hz_tech_<name>    technology TECH_HZ_<NAME>   icon -> Art/Interface/Buttons/Horizons/hz_tech_<name>.dds (the path the
                                                  weave's tech file names)
    hz_civic_<name>   civic CIVIC_HZ_<NAME>       icon -> .../Buttons/Horizons/hz_civic_<name>.dds (the civic's <Button>)
    hz_bonus_<name>   map resource BONUS_HZ_<NAME>  icon -> .../Buttons/Horizons/hz_bonus_<name>.dds. The resource's art
                                                  define is the batch's OWN file (model, glyph cell): none is generated
                                                  here, and its <Button> must be exactly that path (pack and status say
                                                  so when it is not).
    hz_<name>         building / unit / event as in round 6; a wonder's splash -> ART_DEF_MOVIE_HZ_<NAME>
    hz_glyph_<name>   kind `glyph`: the painted font glyph of BONUS_HZ_<NAME> (batch TR's own id for it), master
                      prod/glyph/hz_glyph_<name>.png - square RGBA with a transparent background, 80 x 80 recommended
                      (reduced to 20 x 20 and 16 x 16; an optional hz_glyph_<name>_16.png is taken as the small one).
                      Without it the font cell gets the resource's icon with the frame cut off, reduced. The cells are
                      painted into the font textures by `python tools/integrate.py fonts` (tools/core_units.py), not
                      by pack. Which cell: the <FontButtonIndex> of the batch's art define.
    hz_bn_<name>      kind `model`: the 3D model of BONUS_HZ_<NAME> on the map, staged by its modeller in
                      staging/TR/Assets/art/Terrain/Horizons/hz_bn_<name>/ (only reported here)
    python build_art.py status --r7 [batches] [--tsv <file>]     as --r6, for the round-7 batches
    python build_art.py status --r8 [batches] [--tsv <file>]     round 8 (tools/R8_TOOLS.md: id kinds, _D twins, stand-ins)
    python build_art.py status --r9 [batches] [--tsv <file>]     round 9 (tools/R9_TOOLS.md): per batch and kind, with the
                                                  painter module of each batch (R9_PAINTERS) and BR's models / glyphs
    python build_art.py render --r9 | --batch=BS,BL               only the round-9 batches (or those)
    python build_art.py status --r11 [batches] | render --r11      round 11 (2026-11-28; tools/R11_TOOLS.md): R11_BATCHES from
                                                  content/r11/BATCHES_R11.tsv, painters per kind (icons_r11_*.py), the
                                                  collision base = the round-10 game; --no-r11 / HZ_NO_R11=1 leaves the
                                                  round out of the manifest
Round 9 "Firmament" (2026-11-16): the same request tables for R9_BATCHES; an id whose BONUS_<ID> Type the batch stages (BI's
trade goods) is a `bonus` item: its icon is packed and its art define generated (Art/Empty.nif, the shared trade-goods
glyph 104), as round 3's goods. Stand-ins (pack --standins) and the collision rule (no round-9 picture may have the path
of a file of the ROUND-8 game) as round 8.
The glyph masters are drawn by art/glyphs_r7.py (20 x 20 and 16 x 16, each for itself), not by a scene function.
Round 12 "Worldwright", Act II (r12-tools 2026-12-01; tools/R12_TOOLS.md):
    python build_art.py pack <out_assets_dir> ... --skyline=VK[,VL,VM]      (or HZ_SKYLINE=VK,VL)
                                                  the wonders of the named model batches get their 3D model in the city:
                                                  <LSystem>, <fScale>, <fInterfaceScale>, <NIF> of their building art
                                                  define from staging/<B>/_work/models_<B>.tsv (skyline_models(); a row
                                                  only with its NIF + DDS staged in that batch). Without the option the
                                                  generated files are byte-identical to before (proof R12_TOOLS.md).
Round 13 "Deep Time" (tools 2026-12-05; tools/R13_TOOLS.md): status / render / promote --r13 (painters art/icons_r13_*.py,
masters art/out/r13_*/<mode>/), the codes of content/r13/BATCHES_R13.tsv; --no-r13 / HZ_NO_R13=1 leaves the round out.
Round 14 "Cavalcade" (r14-tools 2026-12-06; content/r14/INSTALL_R14.md): status / promote --r14 (painters
art/icons_r14_*.py, masters art/out/r14_<b>/<mode>/), the content codes of content/r14/BATCHES_R14.tsv (tools/hz_r14.UNIT:
reserved codes left out); the request table is staging/<B>/art_<B>.tsv or, where the author kept it there,
staging/<B>/_work/art_<B>.tsv; the technologies of content/r14/TECH_PLAN_R14.tsv are technologies (hz_tech_ ids);
--no-r14 / HZ_NO_R14=1 leaves the round out.
Round 15 "The Long Voyages" (r14-tools; content/r15/INSTALL_R15.md): status / render / promote --r15 (masters
art/out/r15_<b>/<mode>/), the eight codes of tools/hz_r15.UNIT, tables in staging/<B>/_work/art_<B>.tsv, the
technologies of content/r15/TECH_PLAN_R15.tsv; --no-r15 / HZ_NO_R15=1 leaves the round out. NEW kind "plate" (round 15
only): a 512 x 512 screen plate, master art/out/r15_<b>/<id>.png or .../plate/<id>.png, promoted to prod/plate/<id>.png,
packed as opaque DXT1 to Art/Interface/Screens/Horizons/<id>.dds (the batch's own art define names it).
Round 16 "sunward" (r16-census; content/r16/INSTALL_R16.md): status / render / promote --r16 (masters
art/out/r16_<b>/<mode>/), the six codes of tools/hz_r16.UNIT, tables in staging/<B>/ or staging/<B>/_work/art_<B>.tsv;
--no-r16 / HZ_NO_R16=1 leaves the round out. No new kind; MF's models are carried by integrate, not packed here.
Round 17 "Mosaic" (r17-tools; content/r17/INSTALL_R17.md): status / promote --r17 (masters art/out/r17_<b>/<mode>/,
the painters' own modules render), the twelve codes of tools/hz_r17.UNIT, tables in staging/<B>/_work/art_<B>.tsv;
--no-r17 / HZ_NO_R17=1 leaves the round out. Buttons and splashes only; movie defines for World AND National Wonders.
A building whose ART_DEF_<Type> the batch defines in its OWN staged *_CIV4ArtDefines_Building.xml (DT's markers) gets
its picture packed but no second define in Horizons_CIV4ArtDefines_Building.xml (own_building_defines()).
"""
import csv, glob, importlib, json, math, os, re, sys, time, traceback
DEFAULT_PROCS = 4       # render processes at a time (--procs N / HZ_ART_PROCS=N): "4 or fewer" - see render_procs()

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
PROD = os.environ.get('HZ_ART_PROD') or os.path.join(HERE, 'prod')
sys.path.insert(0, HERE)
R6_BATCHES = ('AN', 'AS', 'AB', 'AV', 'AW', 'AY', 'AP', 'AQ', 'AA', 'AO', 'AX', 'AG')
# round 7 (keep in step with R7_BATCHES of tools/integrate.py; status says so when the two differ)
R7_BATCHES = ('TX', 'TL', 'TH', 'TN', 'TC', 'TK', 'TQ', 'TM', 'TS', 'TJ', 'TP', 'TA', 'TF', 'TG', 'TW', 'TU', 'TB', 'TE', 'TO',
              'TD', 'TV', 'TI', 'TR', 'ZA', 'ZB', 'ZC', 'TY')
# round 8 "Crescendo" (2026-11-15; keep in step with R8_BATCHES of tools/integrate.py; status --r8 says so when they differ)
R8_BATCHES = ('CA', 'CB', 'CS', 'CT', 'CI', 'CL', 'CF', 'CM', 'CW', 'CV', 'CD', 'CH', 'CR', 'CU', 'CP', 'CZ', 'CG', 'CC', 'CO',
              'CN', 'DS', 'DV', 'DG', 'DC', 'DK', 'DF', 'DA', 'VP', 'VA', 'VB', 'ZD', 'ZE', 'ZF', 'ZG', 'MA', 'MB', 'MC', 'MD',
              'MS', 'MU', 'NS', 'NT', 'NV', 'FA', 'FB', 'FC', 'YP', 'YS', 'YE', 'WA', 'WC', 'WI', 'WT', 'JA', 'XA', 'KY')
# Round 8 stand-ins (pack --standins / HZ_ART_STANDINS=1): a neutral picture for every round-8 icon, splash or event
# picture whose master is not painted yet, so that a test stage and a first install can run before the painters finish.
# Drawn once into art/prod_standin/<mode>/<id>.png (never into prod/, where a painter would take it for a render);
# pack lists every one it used (STANDINS line, <out_assets>/../STANDINS.txt).
STANDIN_DIR = os.environ.get('HZ_ART_STANDIN_DIR') or os.path.join(HERE, 'prod_standin')
# round 9 "Firmament" (2026-11-16; keep in step with R9_BATCHES of tools/integrate.py; status --r9 says so when they differ)
R9_BATCHES = ('BS', 'BL', 'BM', 'BI', 'BE', 'BH', 'BC', 'BG', 'BZ', 'BR', 'BX', 'BY', 'BQ', 'BA', 'BK')
# the eight painter modules of round 9 (content/r9/ART_BRIEF_R9.md): art/icons_r9_<name>.py paints these batches
R9_PAINTERS = (('science', ('BS', 'BL')), ('guard', ('BM', 'BI')), ('port', ('BE', 'BH')), ('agora', ('BC', 'BZ')),
               ('charter', ('BG', 'BR')), ('wonders_x', ('BX',)), ('wonders_y', ('BY',)), ('wonders_q', ('BQ',)))
STANDIN_BATCHES = None          # set below: round 8 + round 9 (the rounds whose unpainted pictures may get stand-ins)
# round 11 "Grandeur" (2026-11-28, tools-B; content/r11/ART_BRIEF_R11.md section 9): the codes of content/r11/BATCHES_R11.tsv
# in its order, "dropped" rows left out (tools/integrate.py R11_BATCHES keeps them, never staged). Painter modules are per
# KIND (art/icons_r11_<kind>_<x>.py; r11kit.py is the kit, not scanned): status --r11 names each id's module from
# scene_registry(). The round's items are loaded unless --no-r11 / HZ_NO_R11=1 (a round-10 assembly), and `pack` takes
# only those of batches whose files are in the assembled folder (so an assembly without round 11 packs what it did).
R11_FALLBACK = ('RW', 'RP', 'RH', 'RC', 'RF', 'RM', 'RG', 'RB', 'RU', 'RJ', 'RK', 'RO', 'RD', 'RA', 'RT', 'RE', 'RL', 'RY',
                'RN', 'RZ', 'RX', 'RR', 'RV', 'RQ', 'LB', 'LF', 'LQ', 'LE', 'LM', 'LA', 'UB', 'UC', 'UD', 'UE', 'UM', 'UR',
                'NA', 'NB', 'PA', 'PB', 'PC', 'PF', 'PG', 'PH', 'IA', 'IB', 'IC', 'ID', 'IE', 'JB', 'JC', 'EA', 'EB', 'EC',
                'WM', 'WN', 'LG', 'KZ')


def _r11_batches():
    p = os.path.join(os.environ.get('HZ_R11_DIR') or os.path.join(S, 'content', 'r11'), 'BATCHES_R11.tsv')
    if not os.path.isfile(p):
        return R11_FALLBACK
    out = []
    with open(p, encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            c = (r.get('code') or '').strip().upper()
            if re.match(r'^[A-Z]{2}$', c) and c not in out and not (r.get('status') or '').strip().lower().startswith('dropped'):
                out.append(c)
    return tuple(out)


R11_BATCHES = _r11_batches()


def r11_wanted():
    return '--no-r11' not in sys.argv and os.environ.get('HZ_NO_R11') != '1'


# round 12 "Worldwright" (r12-tools, 2026-12-01): the codes of content/r12/BATCHES_R12.tsv (tools/hz_r12.py), "dropped"
# rows left out; the same request tables staging/<B>/art_<B>.tsv and id kinds as round 11. Loaded unless --no-r12 /
# HZ_NO_R12=1 (or --no-r11); `pack` takes only the batches the assembled folder carries (module files, pack files or
# staged art), so an assembly without round 12 - or with some acts only - packs what it would have packed before.
def _r12_batches():
    p = os.path.join(os.environ.get('HZ_R12_DIR') or os.path.join(S, 'content', 'r12'), 'BATCHES_R12.tsv')
    if not os.path.isfile(p):
        return ()
    out = []
    with open(p, encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            c = (r.get('code') or '').strip().upper()
            if re.match(r'^[A-Z]{2}$', c) and c not in out and not (r.get('status') or '').strip().lower().startswith('dropped'):
                out.append(c)
    return tuple(out)


R12_BATCHES = _r12_batches()


def r12_wanted():
    return r11_wanted() and '--no-r12' not in sys.argv and os.environ.get('HZ_NO_R12') != '1'


# round 13 "Deep Time" (tools, 2026-12-05): the codes of content/r13/BATCHES_R13.tsv (tools/hz_r13.py), as round 12
def _r13_batches():
    p = os.path.join(os.environ.get('HZ_R13_DIR') or os.path.join(S, 'content', 'r13'), 'BATCHES_R13.tsv')
    if not os.path.isfile(p):
        return ()
    out = []
    with open(p, encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            c = (r.get('code') or '').strip().upper()
            if re.match(r'^[A-Z]{2}$', c) and c not in out and not (r.get('status') or '').strip().lower().startswith('dropped'):
                out.append(c)
    return tuple(out)


R13_BATCHES = _r13_batches()


def r13_wanted():
    return r12_wanted() and '--no-r13' not in sys.argv and os.environ.get('HZ_NO_R13') != '1'


# round 14 "Cavalcade" (r14-tools, 2026-12-06): the content codes of content/r14/BATCHES_R14.tsv (tools/hz_r14.UNIT)
def _r14_batches():
    sys.path.insert(0, os.path.join(S, 'tools'))
    try:
        import hz_r14
    except SystemExit:
        return ()
    return tuple(hz_r14.UNIT)


R14_BATCHES = _r14_batches()


def r14_wanted():
    return r13_wanted() and '--no-r14' not in sys.argv and os.environ.get('HZ_NO_R14') != '1'


# round 15 "The Long Voyages" (r14-tools): the eight codes of the install unit (tools/hz_r15.UNIT)
def _r15_batches():
    import importlib.util               # by path: content/r15/tools has an hz_r15 of its own
    try:
        sp = importlib.util.spec_from_file_location('hz_r15_tools', os.path.join(S, 'tools', 'hz_r15.py'))
        hz_r15 = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(hz_r15)
    except (SystemExit, ImportError, OSError):
        return ()
    return tuple(hz_r15.UNIT)


R15_BATCHES = _r15_batches()
R15_MODES = ('plate',)        # round 15: the kinds only round 15's tables may name (on top of round 8's)
PLATE_FOLDER = 'art/interface/screens/horizons/'


def r15_wanted():
    return r14_wanted() and '--no-r15' not in sys.argv and os.environ.get('HZ_NO_R15') != '1'


# round 16 "sunward" (r16-census): the six codes of the install unit (tools/hz_r16.UNIT)
def _r16_batches():
    import importlib.util               # by path: content/r16/tools has an hz_r16 of its own
    try:
        sp = importlib.util.spec_from_file_location('hz_r16_tools', os.path.join(S, 'tools', 'hz_r16.py'))
        hz_r16 = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(hz_r16)
    except (SystemExit, ImportError, OSError):
        return ()
    return tuple(hz_r16.UNIT)


R16_BATCHES = _r16_batches()


def r16_wanted():
    return r15_wanted() and '--no-r16' not in sys.argv and os.environ.get('HZ_NO_R16') != '1'


# round 17 "Mosaic" (r17-tools): the twelve codes of the install unit (tools/hz_r17.UNIT)
def _r17_batches():
    import importlib.util               # by path: content/r17/tools has an hz_r17 of its own
    try:
        sp = importlib.util.spec_from_file_location('hz_r17_tools', os.path.join(S, 'tools', 'hz_r17.py'))
        hz_r17 = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(hz_r17)
    except (SystemExit, ImportError, OSError):
        return ()
    return tuple(hz_r17.UNIT)


R17_BATCHES = _r17_batches()


def r17_wanted():
    return r16_wanted() and '--no-r17' not in sys.argv and os.environ.get('HZ_NO_R17') != '1'


def r13_carried(out_assets, batch):
    """True when the assembled folder carries round-13 batch `batch`: a module / text file of it or one of its pack
    files (tools/hz_r13.PACK_FILES)."""
    for sub in (('Modules', 'Horizons'), ('XML', 'GameText', 'Modules', 'Horizons')):
        d = os.path.join(out_assets, *sub)
        if os.path.isdir(d) and any(re.match(r'^(?:zDepend_)?Horizons_%s_' % batch, f, re.I) for f in os.listdir(d)):
            return True
    sys.path.insert(0, os.path.join(S, 'tools'))
    import hz_r13
    return any(b == batch and os.path.isfile(os.path.join(out_assets, *rel.split('/'))) for rel, b in hz_r13.PACK_FILES.items())


_own_defs = {}


def own_building_defines(batch):
    """Round 13: the ART_DEF_BUILDING_* Types a batch defines in its OWN staged *_CIV4ArtDefines_Building.xml (DT's
    climate markers): pack writes their pictures but no second define in the shared file."""
    if batch not in _own_defs:
        out = set()
        d = os.path.join(S, 'staging', batch, 'Modules', 'Horizons')
        for fn in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if fn.lower().endswith('_civ4artdefines_building.xml'):
                text = re.sub(r'<!--.*?-->', '', open(os.path.join(d, fn), encoding='latin-1').read(), flags=re.S)
                out |= set(re.findall(r'<Type>\s*(ART_DEF_BUILDING_[A-Z0-9_]+)\s*</Type>', text))
        _own_defs[batch] = out
    return _own_defs[batch]


def r12_carried(out_assets, batch):
    """True when the assembled folder carries round-12 batch `batch`: a module / text file of it, one of its pack files
    (tools/hz_r12.PACK_FILES) or one of its staged art files."""
    for sub in (('Modules', 'Horizons'), ('XML', 'GameText', 'Modules', 'Horizons')):
        d = os.path.join(out_assets, *sub)
        if os.path.isdir(d) and any(re.match(r'^(?:zDepend_)?Horizons_%s_' % batch, f, re.I) for f in os.listdir(d)):
            return True
    sys.path.insert(0, os.path.join(S, 'tools'))
    import hz_r12
    if any(b == batch and os.path.isfile(os.path.join(out_assets, *rel.split('/'))) for rel, b in hz_r12.PACK_FILES.items()):
        return True
    art = os.path.join(S, 'staging', batch, 'Assets', 'art')
    for base, dirs, files in os.walk(art):
        for f in files:
            if os.path.isfile(os.path.join(out_assets, 'art', os.path.relpath(os.path.join(base, f), art))):
                return True
    return False


def painter_of(batch):
    for name, bs in R9_PAINTERS:
        if batch in bs:
            return 'icons_r9_%s' % name
    return None


def _tsv(path, fields=None):
    if not os.path.exists(path):
        return []
    with open(path, encoding='utf-8-sig', newline='') as f:
        if fields:
            rows = []
            for line in f:
                line = line.rstrip('\r\n')
                if not line.strip() or line.lower().startswith('id\t'):
                    continue
                parts = line.split('\t')
                rows.append(dict(zip(fields, parts + [''] * (len(fields) - len(parts)))))
            return rows
        return list(csv.DictReader(f, delimiter='\t'))


def load_manifest():
    """-> list of dicts: id, kind (building|bonus|unit|event|splash_only), type, name, cls, icon, splash, event."""
    items = []

    def add(id_, kind, type_, name, cls='', icon=False, splash=False, event=False, src=''):
        items.append(dict(id=id_.strip().lower(), kind=kind, type=type_.strip(), name=name.strip(), cls=cls, icon=icon, splash=splash, event=event, src=src))

    # Earth wonders and buildings (history batches + legacy sets): columns batch, class, type, name, ...
    for fn in ('assignments_costed.tsv', 'legacy_costed.tsv'):
        for r in _tsv(os.path.join(S, 'content', fn)):
            t = r['type']
            add(t.lower().replace('building_', '', 1), 'building', t, r['name'], r['class'], icon=True, splash=r['class'] in ('WW', 'NW'), src=fn)
    # earlier FutureBuildings wonders that get a splash only
    for r in _tsv(os.path.join(S, 'content', 'fb_wonders_no_splash.tsv')):
        t = r['type']
        add(t.lower().replace('building_', '', 1), 'splash_only', t, r['name'], r['class'], splash=True, src='fb_wonders_no_splash.tsv')
    # resource web / ice giants: id, kind, name, place, brief [, class]
    for batch in ('RS', 'IG'):
        for r in _tsv(os.path.join(S, 'staging', batch, 'art_%s.tsv' % batch), ['id', 'kind', 'name', 'place', 'brief', 'cls']):
            kind = r['kind'].strip().lower()
            pref = 'BONUS_' if kind == 'bonus' else 'BUILDING_'
            cls = r['cls'].strip().upper()
            add(r['id'], kind, pref + r['id'].strip().upper(), r['name'], cls, icon=True, splash=cls in ('WW', 'NW'), src='art_%s.tsv' % batch)
    # units: id, name, brief
    for r in _tsv(os.path.join(S, 'staging', 'UN', 'art_UN.tsv'), ['id', 'name', 'brief']):
        add(r['id'], 'unit', 'UNIT_' + r['id'].strip().upper(), r['name'], icon=True, src='art_UN.tsv')
    # events: id, trigger type, brief
    for r in _tsv(os.path.join(S, 'staging', 'EV', 'event_art.tsv'), ['id', 'type', 'brief']):
        add(r['id'], 'event', r['type'], r['id'], event=True, src='event_art.tsv')
    # ---- round 2 (2026-11-11): one request table per batch, columns id, kind, title, subject, notes;
    #      kind = icon | splash | event | portrait | flag.  Rows with the same id are merged into one item.
    R2 = (('EE', 'event', 'EVENTTRIGGER_'), ('EL', 'event', 'EVENTTRIGGER_'), ('LD', 'leader', 'LEADER_'),
          ('FW', 'building', 'BUILDING_'), ('UA', 'unit', 'UNIT_'), ('PJ', 'project', 'PROJECT_'))
    for batch, kind, pref in R2:
        merged = {}
        order = []
        for r in _tsv(os.path.join(S, 'staging', batch, 'art_requests_%s.tsv' % batch), ['id', 'kind', 'title', 'subject', 'notes']):
            k = r['id'].strip().lower()
            if k not in merged:
                merged[k] = dict(title=r['title'], kinds=set())
                order.append(k)
            merged[k]['kinds'].add(r['kind'].strip().lower())
        for k in order:
            ks = merged[k]['kinds']
            it_kind = 'civ' if 'flag' in ks else kind
            add(k, it_kind, pref + k.upper(), merged[k]['title'], icon=('icon' in ks) or ('flag' in ks), splash='splash' in ks,
                event='event' in ks, src='art_requests_%s.tsv' % batch)
            items[-1]['portrait'] = 'portrait' in ks
            items[-1]['flag'] = 'flag' in ks
    # ---- round 3 "Orbitals" (2026-11-12): same request tables plus an optional sixth column `item` that says what the
    #      picture belongs to when a batch mixes kinds: building | bonus | unit | button (improvement / build button) |
    #      event.  Only `building` and `bonus` get a generated art define; the others are packed as plain buttons that
    #      the author's own art-define XML points at.
    R3 = (('OH', 'building'), ('OW', 'building'), ('OP', 'building'), ('OT', 'button'), ('OU', 'unit'), ('OE', 'event'),
          # round 4 "Curiosities" (2026-11-12): follies, cabinets, travelling players, three event batches (QZ also has
          # memorial buildings, marked `building` in the item column)
          ('QF', 'building'), ('QC', 'building'), ('QP', 'unit'), ('QA', 'event'), ('QH', 'event'), ('QZ', 'event'))
    R3_PREF = {'building': 'BUILDING_', 'bonus': 'BONUS_', 'unit': 'UNIT_', 'button': 'IMPROVEMENT_', 'event': 'EVENTTRIGGER_'}
    for batch, default_kind in R3:
        merged = {}
        order = []
        for r in _tsv(os.path.join(S, 'staging', batch, 'art_requests_%s.tsv' % batch), ['id', 'kind', 'title', 'subject', 'notes', 'item']):
            k = r['id'].strip().lower()
            if k not in merged:
                merged[k] = dict(title=r['title'], kinds=set(), item=default_kind)
                order.append(k)
            merged[k]['kinds'].add(r['kind'].strip().lower())
            if r['item'].strip():
                merged[k]['item'] = r['item'].strip().lower()
        for k in order:
            ks = merged[k]['kinds']
            item = merged[k]['item']
            if item not in R3_PREF:
                raise SystemExit('art_requests_%s.tsv: unknown item kind %r for %s' % (batch, item, k))
            add(k, item, R3_PREF[item] + k.upper(), merged[k]['title'], icon='icon' in ks, splash='splash' in ks,
                event='event' in ks, src='art_requests_%s.tsv' % batch)
    # ---- round 5 "Epics" (2026-11-12): world races (SR) and sagas (SA, SB). Same request tables; when the `item` column is
    #      empty the kind is taken from the batch's own XML: an id whose BUILDING_<ID> / UNIT_<ID> Type is staged in that
    #      batch is a building (trophy, relic, crown) or a unit, everything else is an event picture.
    import re as _re
    for batch in ('SR', 'SA', 'SB'):
        mdir = os.path.join(S, 'staging', batch, 'Modules', 'Horizons')
        staged = set()
        if os.path.isdir(mdir):
            for fn in os.listdir(mdir):
                if fn.lower().endswith('.xml'):
                    staged.update(_re.findall(r'<Type>((?:BUILDING|UNIT)_[A-Z0-9_]+)</Type>', open(os.path.join(mdir, fn), encoding='utf-8', errors='replace').read()))
        merged = {}
        order = []
        for r in _tsv(os.path.join(S, 'staging', batch, 'art_requests_%s.tsv' % batch), ['id', 'kind', 'title', 'subject', 'notes', 'item']):
            k = r['id'].strip().lower()
            if k not in merged:
                merged[k] = dict(title=r['title'], kinds=set(), item='')
                order.append(k)
            merged[k]['kinds'].add(r['kind'].strip().lower())
            if r['item'].strip():
                merged[k]['item'] = r['item'].strip().lower()
        for k in order:
            ks = merged[k]['kinds']
            item = merged[k]['item']
            if not item:
                if 'BUILDING_' + k.upper() in staged:
                    item = 'building'
                elif 'UNIT_' + k.upper() in staged:
                    item = 'unit'
                else:
                    item = 'event'
            if item not in R3_PREF:
                raise SystemExit('art_requests_%s.tsv: unknown item kind %r for %s' % (batch, item, k))
            add(k, item, R3_PREF[item] + k.upper(), merged[k]['title'], icon='icon' in ks, splash='splash' in ks,
                event='event' in ks, src='art_requests_%s.tsv' % batch)
    # ---- round 6 "Atlas" (2026-11-13): staging/<B>/art_<B>.tsv, columns id, kind, subject, brief.
    for batch in R6_BATCHES:
        items.extend(load_r6_batch(batch))
    # ---- round 7 "Tapestry" (2026-11-14): the same tables; technologies, civics and map resources by their id
    for batch in R7_BATCHES:
        items.extend(load_r6_batch(batch, r7=True))
    # ---- round 8 "Crescendo" (2026-11-15): the same tables; projects, promotions, unit combats, religions,
    #      corporations, specialists and improvements by their id; kinds promo (an icon) and reskin (reported only)
    for batch in R8_BATCHES:
        items.extend(load_r6_batch(batch, r7=True, r8=True))
    # ---- round 9 "Firmament" (2026-11-16): the same tables; BI's trade goods (BONUS_<ID> staged) are bonus items
    for batch in R9_BATCHES:
        items.extend(load_r6_batch(batch, r7=True, r8=True, r9=True))
    # ---- round 11 "Grandeur" (2026-11-28): the same tables and id kinds as round 9 (unless --no-r11 / HZ_NO_R11=1)
    if r11_wanted():
        for batch in R11_BATCHES:
            items.extend(load_r6_batch(batch, r7=True, r8=True, r9=True))
    # ---- round 12 "Worldwright" (2026-12-01): the same (unless --no-r12 / HZ_NO_R12=1)
    if r12_wanted():
        for batch in R12_BATCHES:
            items.extend(load_r6_batch(batch, r7=True, r8=True, r9=True))
    # ---- round 13 "Deep Time" (2026-12-05): the same (unless --no-r13 / HZ_NO_R13=1)
    if r13_wanted():
        for batch in R13_BATCHES:
            items.extend(load_r6_batch(batch, r7=True, r8=True, r9=True))
    # ---- round 14 "Cavalcade" (2026-12-06): the same (unless --no-r14 / HZ_NO_R14=1); tables also in _work
    if r14_wanted():
        for batch in R14_BATCHES:
            items.extend(load_r6_batch(batch, r7=True, r8=True, r9=True))
    # ---- round 15 "The Long Voyages" (2026-12-06): the same (unless --no-r15 / HZ_NO_R15=1); tables in _work; kind plate
    if r15_wanted():
        for batch in R15_BATCHES:
            items.extend(load_r6_batch(batch, r7=True, r8=True, r9=True))
    # ---- round 16 "sunward" (2026-12-07): the same (unless --no-r16 / HZ_NO_R16=1); tables at the batch root or in _work
    if r16_wanted():
        for batch in R16_BATCHES:
            items.extend(load_r6_batch(batch, r7=True, r8=True, r9=True))
    # ---- round 17 "Mosaic" (2026-12-19): the same (unless --no-r17 / HZ_NO_R17=1); tables in _work
    if r17_wanted():
        for batch in R17_BATCHES:
            items.extend(load_r6_batch(batch, r7=True, r8=True, r9=True))
    for it in items:
        it.setdefault('reskin', False)
        it.setdefault('glyph', False)
        it.setdefault('portrait', False)
        it.setdefault('flag', False)
        it.setdefault('model', False)
        it.setdefault('alias', {})
        it.setdefault('batch', '')
        it.setdefault('subject', '')
        it.setdefault('plate', False)     # round 15
    seen = {}
    for it in items:
        if it['id'] in seen:
            raise SystemExit('duplicate scene id in manifest: %s (%s and %s)' % (it['id'], seen[it['id']], it['src']))
        seen[it['id']] = it['src']
    return items


R6_MODES = ('icon', 'splash', 'event', 'portrait', 'flag', 'model')
R7_MODES = R6_MODES + ('glyph',)
# round 7: what an id is, by its name (ROUND7_GUIDE "Naming") - checked before the Type prefixes below
R7_ID_KINDS = (('hz_tech_', 'tech', 'TECH_HZ_'), ('hz_civic_', 'civic', 'CIVIC_HZ_'), ('hz_bonus_', 'resource', 'BONUS_HZ_'),
               ('hz_glyph_', 'glyph', 'BONUS_HZ_'), ('hz_bn_', 'resmodel', 'BONUS_HZ_'))
R6_TYPE_PREFIXES = (('FEATURE_PLATY_', 'feature'), ('BUILDING_', 'building'), ('UNIT_', 'unit'), ('LEADER_', 'leader'),
                    ('CIVILIZATION_', 'civ'), ('PROJECT_', 'project'), ('MISSION_', 'button'), ('EVENTTRIGGER_', 'event'))
# round 8: kinds of request row and what an id is by its name (ROUND8_GUIDE 1.3 / 14). hz_proj_<name> is PROJECT_HZ_<NAME>
# (batch PJ's house rule): its splash define is then ART_DEF_MOVIE_HZ_<NAME> (movie_suffix), never ..._PROJ_<NAME>.
R8_MODES = R7_MODES + ('promo', 'reskin')
R8_ID_KINDS = (('hz_proj_', 'project', 'PROJECT_HZ_'), ('hz_promo_', 'promotion', 'PROMOTION_HZ_'),
               ('hz_ucombat_', 'unitcombat', 'UNITCOMBAT_HZ_'), ('hz_rel_', 'religion', 'RELIGION_HZ_'),
               ('hz_corp_', 'corporation', 'CORPORATION_HZ_'), ('hz_spec_', 'specialist', 'SPECIALIST_HZ_'),
               ('hz_impr_', 'improvement', 'IMPROVEMENT_HZ_'))


def staged_types(batch):
    """Every <Type> in staging/<batch>/Modules/Horizons/*.xml (comments included - good enough for kind lookup)."""
    mdir = os.path.join(S, 'staging', batch, 'Modules', 'Horizons')
    out = set()
    if os.path.isdir(mdir):
        for fn in os.listdir(mdir):
            if fn.lower().endswith('.xml'):
                out.update(re.findall(r'<Type>([A-Z0-9_]+)</Type>', open(os.path.join(mdir, fn), encoding='utf-8', errors='replace').read()))
    return out


def _alias_target(r):
    for col in ('subject', 'brief'):
        v = (r.get(col) or '').strip()
        if v.startswith('='):
            return v[1:].strip().split()[0].lower() if v[1:].strip() else ''
    return None


_plan_types = []


def plan_techs():
    """The Types of content/r7/TECH_PLAN_R7.tsv (the weave's plan: the technologies the tech file will hold)."""
    if not _plan_types:
        _plan_types.append(set(r.get('type', '').strip() for r in _tsv(os.path.join(S, 'content', 'r7', 'TECH_PLAN_R7.tsv'))) |
                           set(r.get('type', '').strip() for r in _tsv(os.path.join(S, 'content', 'r8', 'TECH_PLAN_R8.tsv'))) |
                           # round 11: the round-11 plan (it repeats rounds 7-8's rows; a Type there is a technology)
                           (set(r.get('type', '').strip() for r in _tsv(os.path.join(S, 'content', 'r11', 'TECH_PLAN_R11.tsv')))
                            if r11_wanted() else set()) |
                           # round 12: the plan of the Earthworks thread (content/r12/plan/techs.tsv, column type)
                           (set(r.get('type', '').strip() for r in _tsv(os.path.join(S, 'content', 'r12', 'plan', 'techs.tsv')))
                            if r12_wanted() else set()) |
                           # round 14: the generation-r14 plan (it repeats every earlier round's rows)
                           (set(r.get('type', '').strip() for r in _tsv(os.path.join(S, 'content', 'r14', 'TECH_PLAN_R14.tsv')))
                            if r14_wanted() else set()) |
                           # round 15: the generation-r15 plan
                           (set(r.get('type', '').strip() for r in _tsv(os.path.join(S, 'content', 'r15', 'TECH_PLAN_R15.tsv')))
                            if r15_wanted() else set()))
    return _plan_types[0]


def load_r6_batch(batch, r7=False, r8=False, r9=False):
    """Items of one round-6 / round-7 request table. Rows with the same id are merged; the item kind comes from the
    batch's own staged XML (FEATURE_PLATY_ / BUILDING_ / UNIT_ / LEADER_ / CIVILIZATION_ / PROJECT_ + the upper-case
    id), else from the requested kinds (portrait -> leader, flag -> civilization, model or hz_nw_ -> natural wonder,
    else event). Round 7: hz_tech_ / hz_civic_ / hz_bonus_ ids are a technology / civic / map resource."""
    fn = 'art_%s.tsv' % batch
    p = os.path.join(S, 'staging', batch, fn)
    if (batch in R14_BATCHES or batch in R15_BATCHES or batch in R16_BATCHES or batch in R17_BATCHES) and \
            not os.path.isfile(p):   # rounds 14-17: _work
        p = os.path.join(S, 'staging', batch, '_work', fn)
    rows = _tsv(p, ['id', 'kind', 'subject', 'brief'])
    if not rows:
        return []
    staged = staged_types(batch)
    modes = R8_MODES if r8 else (R7_MODES if r7 else R6_MODES)
    if batch in R15_BATCHES:
        modes = modes + R15_MODES    # round 15: + plate
    merged, order = {}, []
    for r in rows:
        k = r['id'].strip().lower()
        kind = r['kind'].strip().lower()
        if not k:
            continue
        if kind not in modes:
            raise SystemExit('%s: unknown kind %r for %s (%s)' % (fn, kind, k, ' | '.join(modes)))
        if k not in merged:
            merged[k] = dict(subject=r['subject'].strip(), kinds=set(), alias={})
            order.append(k)
        merged[k]['kinds'].add(kind)
        tgt = _alias_target(r)
        if tgt is not None:
            if not tgt:
                raise SystemExit('%s: alias row of %s names no target' % (fn, k))
            merged[k]['alias'][kind] = tgt
    out = []
    for k in order:
        m = merged[k]
        ks = m['kinds']
        up = k.upper()
        item = typ = None
        typed = None
        if r7:
            for idp, kind, pref in (R8_ID_KINDS if r8 else ()) + R7_ID_KINDS:
                if k.startswith(idp):
                    item, typ = kind, pref + k[len(idp):].upper()
                    typed = typ in (plan_techs() if kind == 'tech' else staged)
                    break
        for pref, kind in (R6_TYPE_PREFIXES + ((('BONUS_', 'bonus'),) if r9 else ())) if item is None else ():
            if pref + up in staged:
                item, typ = kind, pref + up
                break
        if item is None:
            if 'portrait' in ks:
                item = 'leader'
            elif 'flag' in ks:
                item = 'civ'
            elif 'model' in ks or k.startswith('hz_nw_'):
                item = 'feature'
            else:
                item = 'event'
            typ = dict((v, p) for p, v in R6_TYPE_PREFIXES)[item] + up
        out.append(dict(id=k, kind=item, type=typ, name=m['subject'], cls='', subject=m['subject'],
                        # a civilization's button is painted as an icon (as LD); round 8: a promo is an icon too
                        icon=('icon' in ks) or ('promo' in ks) or item == 'civ',
                        splash='splash' in ks, event='event' in ks, portrait='portrait' in ks, flag='flag' in ks,
                        model='model' in ks, glyph='glyph' in ks, reskin='reskin' in ks, alias=m['alias'], batch=batch,
                        plate='plate' in ks,     # round 15: a screen plate (an untyped item, kind event)
                        src=fn, typed=(item is not None and typ in staged) if typed is None else typed))
    return out


def resource_buttons(batch):
    """Round 7: ART_DEF_BONUS_HZ_* -> <Button> of the batch's OWN bonus art defines (staging/<batch>/Modules/Horizons)."""
    out = {}
    d = os.path.join(S, 'staging', batch, 'Modules', 'Horizons')
    if os.path.isdir(d):
        for fn in sorted(os.listdir(d)):
            if fn.lower().endswith('_civ4artdefines_bonus.xml'):
                text = re.sub(r'<!--.*?-->', '', open(os.path.join(d, fn), encoding='latin-1').read(), flags=re.S)
                for m in re.finditer(r'<BonusArtInfo>(.*?)</BonusArtInfo>', text, re.S):
                    t = re.search(r'<Type>\s*([A-Z0-9_]+)\s*</Type>', m.group(1))
                    bt = re.search(r'<Button>\s*([^<]+?)\s*</Button>', m.group(1))
                    if t:
                        out[t.group(1)] = bt.group(1) if bt else ''
    return out


def resource_button_problems(items):
    """Round 7: a map resource's own art define must name the button pack writes for its icon."""
    out = []
    cache = {}
    for it in items:
        if it['kind'] != 'resource' or not it['icon']:
            continue
        if it['batch'] not in cache:
            cache[it['batch']] = resource_buttons(it['batch'])
        want = 'Art/Interface/Buttons/Horizons/%s.dds' % it['id']
        got = cache[it['batch']].get('ART_DEF_' + it['type'])
        if got is None:
            if cache[it['batch']]:
                out.append('%s: no art define ART_DEF_%s in the batch\'s *_CIV4ArtDefines_Bonus.xml (a resource without one '
                           'crashes the game at start)' % (it['id'], it['type']))
        elif got.replace('\\', '/').lower() != want.lower():
            out.append('%s: its art define names <Button>%s</Button>, the icon is packed as %s' % (it['id'], got, want))
    return out


def model_button(k):
    """The 64 x 64 render of a natural wonder's 3D model (art3d/landmark.py) - the stand-in for its unpainted icon."""
    return os.path.join(S, 'art3d', 'out', k, k + '_button.png')


def model_state(it):
    """Round 6 natural wonders: 'built' (pack_models' output staged), 'art3d' (a model in art3d/out, not packed yet),
    'none' (pack_models will fall back to a game model)."""
    k = it['id']
    if it['kind'] == 'resource':                # round 7: the model folder of BONUS_HZ_<NAME> is hz_bn_<name>
        k = 'hz_bn_' + k[len('hz_bonus_'):]
    p = os.path.join(S, 'staging', it['batch'], 'Assets', 'art', 'Terrain', 'Horizons', k, k + '.nif')
    if os.path.exists(p):
        return 'built'
    if os.path.exists(os.path.join(S, 'art3d', 'out', k, k + '.nif')):
        return 'art3d'
    return 'none'


def picture_state(it, mode, reg=None):
    """'rendered' | 'scene' (scene written, not rendered) | 'missing' | 'alias ok' | 'alias waits for <target>'."""
    if mode == 'glyph':
        if os.path.exists(os.path.join(PROD, 'glyph', it['id'] + '.png')):
            return 'rendered'
        return 'missing'
    tgt = it['alias'].get(mode)
    if tgt:
        src_mode = 'splash' if mode == 'event' else mode
        if mode == 'event' and os.path.exists(os.path.join(PROD, 'event', it['id'] + '.png')):
            return 'rendered'
        return 'alias ok' if os.path.exists(os.path.join(PROD, src_mode, tgt + '.png')) else 'alias waits for %s' % tgt
    if os.path.exists(os.path.join(PROD, mode, it['id'] + '.png')):
        return 'rendered'
    if reg is not None and it['id'] in reg:
        return 'scene'
    if mode == 'icon' and it['kind'] == 'feature' and os.path.exists(model_button(it['id'])):
        return 'missing (model render stands in)'
    return 'missing'


def scene_registry():
    """scene id -> module name, from every icons_*.py here."""
    reg, mtime = {}, {}
    for p in sorted(glob.glob(os.path.join(HERE, 'icons_*.py'))):
        modname = os.path.splitext(os.path.basename(p))[0]
        try:
            mod = importlib.import_module(modname)
        except Exception:
            print('!! cannot import %s:\n%s' % (modname, traceback.format_exc()))
            continue
        PORTRAIT_BUTTON_CROP.update(getattr(mod, 'PORTRAIT_BUTTON_CROP', {}))
        for k in getattr(mod, 'ICONS', {}):
            if k in reg:
                print('!! scene id %s defined in both %s and %s (using %s)' % (k, reg[k], modname, reg[k]))
                continue
            reg[k] = modname
            mtime[k] = os.path.getmtime(p)
    return reg, mtime


def _render(args):
    modname, key, out = args
    try:
        sys.path.insert(0, HERE)
        mod = importlib.import_module(modname)
        cv = mod.ICONS[key]()
        im = cv.render()
        import paint
        if paint.MODE != 'icon':
            im = im.convert('RGB')
        im.save(out)
        return key, None
    except Exception:
        return key, traceback.format_exc()


def render_procs(argv):
    """(how many scenes render at a time, argv without the option): --procs N or --procs=N, else HZ_ART_PROCS, else
    DEFAULT_PROCS. Every render process loads numpy and scipy and paints on a supersampled canvas (splash mode: 1440 x
    960 floats in several layers). About twenty at once - several painters, twelve processes each - exhausted the page
    file on 2026-11-14 ("the paging file is too small for this operation to complete")."""
    argv = list(argv)
    n = os.environ.get('HZ_ART_PROCS', '')
    for i, a in enumerate(argv):
        if a == '--procs' and i + 1 < len(argv):
            n = argv[i + 1]
            del argv[i:i + 2]
            break
        if a.startswith('--procs='):
            n = a.split('=', 1)[1]
            del argv[i]
            break
    try:
        n = int(n)
    except ValueError:
        n = DEFAULT_PROCS
    return max(1, n), argv


def run_jobs(jobs, procs):
    """Render jobs (module, scene id, output png) in at most `procs` processes -> {scene id: error text or None}.
    A job whose process died (out of memory: the pool breaks) counts as failed, like every job still waiting then."""
    from concurrent.futures import ProcessPoolExecutor, as_completed
    res = {}
    try:
        with ProcessPoolExecutor(max_workers=max(1, min(procs, len(jobs)))) as ex:
            futs = dict((ex.submit(_render, j), j) for j in jobs)
            for f in as_completed(futs):
                j = futs[f]
                try:
                    key, e = f.result()
                except BaseException as exc:
                    key, e = j[1], 'the render process died (%s: %s)' % (type(exc).__name__, exc)
                res[key] = e
    except BaseException as exc:
        if isinstance(exc, KeyboardInterrupt):
            raise
        for j in jobs:
            res.setdefault(j[1], 'the render pool broke (%s: %s)' % (type(exc).__name__, exc))
    for j in jobs:
        res.setdefault(j[1], 'no result')
    return res


def _mem(fn, *a, **kw):
    """Call fn; on a MemoryError (numpy's "Unable to allocate" is one) wait and try again, up to six times: the PC
    runs many renders beside a pack, and a pack that dies after twenty minutes helps nobody."""
    for i in range(6):
        try:
            return fn(*a, **kw)
        except MemoryError:
            if i == 5:
                raise
            print('  (out of memory in %s - waiting 15 s, attempt %d of 6)' % (getattr(fn, '__name__', 'a step'), i + 2))
            sys.stdout.flush()
            time.sleep(15)


PACK_CACHE = os.path.join(PROD, '.packcache')
_dxt_state = {'sig': None, 'hit': 0, 'miss': 0}


def _dxt1(im, path, **kw):
    """dxt.save_dxt1 through the cache prod/.packcache/<key>.dds, key = sha256 of (dxt.py itself, size, options, the
    RGB bytes of the picture). A hit is a file copy; a miss compresses (with the memory retry) and files the result.
    The cache is only a shortcut: any trouble with it and the picture is simply compressed."""
    import hashlib, shutil
    import dxt
    im = im.convert('RGB')
    c = None
    if not os.environ.get('HZ_NO_PACKCACHE'):
        try:
            if _dxt_state['sig'] is None:
                with open(os.path.join(HERE, 'dxt.py'), 'rb') as f:
                    _dxt_state['sig'] = hashlib.sha256(f.read()).hexdigest()[:16]
            head = '%s|%dx%d|%r|' % (_dxt_state['sig'], im.size[0], im.size[1], sorted(kw.items()))
            key = hashlib.sha256(head.encode('ascii') + im.tobytes()).hexdigest()
            c = os.path.join(PACK_CACHE, key[:2], key + '.dds')
            if os.path.isfile(c) and os.path.getsize(c) > 128:
                shutil.copyfile(c, path)
                _dxt_state['hit'] += 1
                return
        except (OSError, MemoryError):
            c = None
    _mem(dxt.save_dxt1, im, path, **kw)
    _dxt_state['miss'] += 1
    if c:
        try:
            os.makedirs(os.path.dirname(c), exist_ok=True)
            shutil.copyfile(path, c + '.tmp')
            os.replace(c + '.tmp', c)
        except OSError:
            pass


def needed(items, mode, painted_only=True):
    """Items that need a picture of this mode; alias pictures (made at pack time) only when painted_only is False."""
    flag = {'icon': 'icon', 'splash': 'splash', 'event': 'event', 'portrait': 'portrait', 'flag': 'flag'}[mode]
    return [it for it in items if it[flag] and not (painted_only and it['alias'].get(mode))]


def cmd_status(argv=()):
    if '--r6' in argv:
        return cmd_status_r6(argv)
    if '--r7' in argv:
        return cmd_status_r6(argv, R7_BATCHES, R7_MODES, 'round 7')
    if '--r8' in argv:
        return cmd_status_r6(argv, R8_BATCHES, R8_MODES, 'round 8')
    if '--r9' in argv:
        return cmd_status_r6(argv, R9_BATCHES, R8_MODES, 'round 9')
    if '--r13' in argv:             # round 13 (tools): the request tables of content/r13/BATCHES_R13.tsv
        return cmd_status_r6(argv, R13_BATCHES, R8_MODES, 'round 13')
    if '--r15' in argv:             # round 15 (r14-tools): the request tables of the round-15 unit (+ kind plate)
        return cmd_status_r6(argv, R15_BATCHES, R8_MODES + R15_MODES, 'round 15')
    if '--r16' in argv:             # round 16 (r16-census): the request tables of the round-16 unit
        return cmd_status_r6(argv, R16_BATCHES, R8_MODES, 'round 16')
    if '--r17' in argv:             # round 17 (r17-tools): the request tables of the round-17 unit
        return cmd_status_r6(argv, R17_BATCHES, R8_MODES, 'round 17')
    if '--r14' in argv:             # round 14 (r14-tools): the request tables of the round-14 unit
        return cmd_status_r6(argv, R14_BATCHES, R8_MODES, 'round 14')
    if '--r12' in argv:             # round 12 (r12-tools): the request tables of content/r12/BATCHES_R12.tsv
        return cmd_status_r6(argv, R12_BATCHES, R8_MODES, 'round 12')
    if '--r11' in argv:
        return cmd_status_r6(argv, R11_BATCHES, R8_MODES, 'round 11')
    items = load_manifest()
    reg, _ = scene_registry()
    print('manifest: %d items' % len(items))
    for mode in ('icon', 'splash', 'event', 'portrait', 'flag'):
        need = needed(items, mode)
        miss = [it['id'] for it in need if it['id'] not in reg]
        have_png = sum(1 for it in need if os.path.exists(os.path.join(PROD, mode, it['id'] + '.png')))
        nal = len(needed(items, mode, False)) - len(need)
        print('%-8s needed %3d | scene function missing %3d | rendered %3d%s' % (mode, len(need), len(miss), have_png,
              (' | + %d aliases made at pack time' % nal) if nal else ''))
        if miss:
            print('        missing scenes: ' + ', '.join(miss[:60]) + (' ...' if len(miss) > 60 else ''))
    unused = sorted(set(reg) - set(it['id'] for it in items))
    if unused:
        print('scene functions not in the manifest (%d): %s' % (len(unused), ', '.join(unused[:40])))
    print('round 6 / 7 per batch and kind: python build_art.py status --r6 | --r7 [batches] [--tsv <file>]')


def cmd_status_r6(argv, batches=None, modes=None, label='round 6'):
    """Every round-6 (or round-7) picture per batch and kind: rendered / scene written / missing, aliases and models."""
    batches = batches or R6_BATCHES
    modes = modes or R6_MODES
    want = [a.upper() for a in argv if not a.startswith('--') and a.upper() in batches]
    tsv = argv[list(argv).index('--tsv') + 1] if '--tsv' in argv else None
    items = [it for it in load_manifest() if it['batch'] in batches and (not want or it['batch'] in want)]
    reg, _ = scene_registry()
    fbtn = feature_buttons()
    rows = []
    print('%s pictures (rendered = master in %s; scene = scene function written, not rendered; alias = made at '
          'pack time from its target)' % (label, os.path.relpath(PROD, S)))
    if batches is R7_BATCHES or batches is R8_BATCHES or batches is R9_BATCHES or batches is R11_BATCHES:
        name = {id(R7_BATCHES): 'R7_BATCHES', id(R8_BATCHES): 'R8_BATCHES', id(R9_BATCHES): 'R9_BATCHES',
                id(R11_BATCHES): 'R11_BATCHES'}[id(batches)]
        try:
            sys.path.insert(0, os.path.join(S, 'tools'))
            import integrate
            theirs = set(getattr(integrate, name))
            if batches is R11_BATCHES:          # integrate keeps dropped codes (never staged); here they are left out
                theirs -= set(getattr(integrate, 'R11_DROPPED', ()))
            if theirs != set(batches):
                print('NOTE: %s here and in tools/integrate.py differ: %s' % (name, ' '.join(sorted(set(getattr(integrate, name)) ^ set(batches)))))
        except Exception as e:
            print('NOTE: tools/integrate.py could not be asked for its batch codes (%s)' % e)
    if batches is R8_BATCHES or batches is R9_BATCHES:
        print('stand-ins: pack --standins fills every %s icon / splash / event picture that is missing below with a '
              'neutral stand-in (art/prod_standin; final/STANDINS.txt lists them)' % label)
    if batches is R9_BATCHES:
        print('painter modules (content/r9/ART_BRIEF_R9.md): ' + '; '.join(
            '%s.py %s (%s)' % ('icons_r9_' + n, '+'.join(bs), 'exists' if os.path.exists(os.path.join(HERE, 'icons_r9_%s.py' % n))
                                                      else 'not written yet') for n, bs in R9_PAINTERS))
    for b in batches:
        bi = [it for it in items if it['batch'] == b]
        if not bi:
            if not want or b in want:
                print('\n%s  (no art_%s.tsv yet)' % (b, b))
            continue
        untyped = [it['id'] for it in bi if not it['typed'] and it['kind'] != 'event']     # an event picture belongs to no Type
        print('\n%s  %d ids%s' % (b, len(bi), ('  - %d ids have no matching Type in the batch XML yet (kind guessed): %s'
                                             % (len(untyped), ', '.join(untyped[:8]) + (' ...' if len(untyped) > 8 else ''))) if untyped else ''))
        if batches is R9_BATCHES and painter_of(b):
            pm = painter_of(b)
            mine = sum(1 for it in bi if reg.get(it['id']) == pm)
            print('  painter  %s.py: %d of the batch\'s %d ids have a scene there%s' % (
                pm, mine, len(bi), '' if os.path.exists(os.path.join(HERE, pm + '.py')) else ' (module not written yet)'))
        if batches is R11_BATCHES:
            # round 11: painters work per KIND, so one batch's ids live in several modules (scene_registry)
            per = {}
            for it in bi:
                per[reg.get(it['id'], '-')] = per.get(reg.get(it['id'], '-'), 0) + 1
            print('  painters ' + ', '.join('%s %d' % ((k + '.py') if k != '-' else 'no scene yet', v)
                                          for k, v in sorted(per.items())))
        for mode in modes:
            if mode == 'promo':
                continue                # round 8: a promo row is an icon request (counted there)
            mi = [it for it in bi if it.get(mode)]
            if not mi:
                continue
            if mode == 'model' and batches is R9_BATCHES:
                # round 9: BR's resource models - delivered into staging/BR/Assets/art/Terrain/Horizons/hz_bn_<name>/
                # by the modeller; until then gather --standins points the art define at a donor (tools/integrate.py
                # DONOR_MODELS; final/MODEL_STANDINS.txt), without --standins the art check reports them
                st = dict((it['id'], model_state(it)) for it in mi)
                for it in mi:
                    rows.append((b, it['id'], mode, {'built': 'staged', 'art3d': 'in art3d/out', 'none': 'donor stand-in'}[st[it['id']]], '', it['subject']))
                none = [k for k, v in st.items() if v != 'built']
                print('  %-8s %3d | staged in staging/%s/Assets/art %d | not delivered (donor stand-in with --standins) %d'
                      % (mode, len(mi), b, len(mi) - len(none), len(none)))
                if none:
                    print('           not delivered: ' + ', '.join(none))
                continue
            if mode == 'reskin' or (mode == 'model' and batches is R8_BATCHES):
                # round 8: models / reskins are not painted; until they are delivered the batch's art define must
                # point at an existing donor model (tools/integrate.py artcheck lists every model path and its state)
                for it in mi:
                    rows.append((b, it['id'], mode, 'donor model until delivered', '', it['subject']))
                print('  %-8s %3d | not painted: the art define keeps a donor model until a model is delivered '
                      '(integrate.py artcheck checks every model path)' % (mode, len(mi)))
                continue
            if mode == 'model' and all(it['kind'] in ('resource', 'resmodel') for it in mi):
                # round 7: resource models are staged by their modeller (no game-model fallback exists)
                st = dict((it['id'], model_state(it)) for it in mi)
                for it in mi:
                    rows.append((b, it['id'], mode, {'built': 'staged', 'art3d': 'in art3d/out', 'none': 'not made'}[st[it['id']]], '', it['subject']))
                none = [k for k, v in st.items() if v != 'built']
                print('  %-8s %3d | staged in staging/%s/Assets/art %d | not staged yet %d' % (mode, len(mi), b, len(mi) - len(none), len(none)))
                if none:
                    print('           not staged: ' + ', '.join(none))
                continue
            if mode == 'model':
                st = dict((it['id'], model_state(it)) for it in mi)
                for it in mi:
                    rows.append((b, it['id'], mode, st[it['id']], '', it['subject']))
                built = [k for k, v in st.items() if v == 'built']
                art3d = [k for k, v in st.items() if v == 'art3d']
                none = [k for k, v in st.items() if v == 'none']
                print('  %-8s %3d | packed %d | in art3d/out, not packed %d | not made yet (game-model fallback) %d'
                      % (mode, len(mi), len(built), len(art3d), len(none)))
                if none:
                    print('           not made: ' + ', '.join(none))
                continue
            st = {}
            for it in mi:
                s = picture_state(it, mode, reg)
                fb = fbtn.get('ART_DEF_FEATURE_' + it['alias'].get(mode, '').upper()) if mode == 'icon' and it['kind'] == 'building' else None
                if fb:                  # the building shows the target wonder's own button (pack_models' art define)
                    s = 'alias ok' if button_ready(fb) else 'alias waits for %s' % fb.replace('\\', '/').split('/')[-1].rsplit('.', 1)[0]
                st[it['id']] = s
                rows.append((b, it['id'], mode, s, reg.get(it['id'], ''), it['subject']))
            cnt = {}
            for s in st.values():
                key = 'alias waits' if s.startswith('alias waits') else s
                cnt[key] = cnt.get(key, 0) + 1
            sk = 'missing (model render stands in)'
            print('  %-8s %3d | rendered %d | scene not rendered %d | missing %d%s | aliases ready %d, waiting %d'
                  % (mode, len(mi), cnt.get('rendered', 0), cnt.get('scene', 0), cnt.get('missing', 0) + cnt.get(sk, 0),
                     (' (%d with the model render as stand-in)' % cnt[sk]) if cnt.get(sk) else '',
                     cnt.get('alias ok', 0), cnt.get('alias waits', 0)))
            for label, key in (('missing', 'missing'), ('missing, model render stands in', sk), ('scene, not rendered', 'scene')):
                ids = [k for k, s in st.items() if s == key]
                if ids:
                    print('           %s: %s' % (label, ', '.join(ids)))
            waits = sorted(set(s[len('alias waits for '):] for s in st.values() if s.startswith('alias waits')))
            if waits:
                print('           aliases wait for (%s of): %s' % ('splash' if mode == 'event' else mode, ', '.join(waits)))
        # round 7: the font glyph of every map resource (tools/core_units.py paints the cells)
        res = [it for it in bi if it['kind'] == 'resource']
        if res:
            g = [it['id'] for it in res if any(os.path.exists(os.path.join(PROD, 'glyph', k + '.png'))
                                               for k in ('hz_glyph_' + it['id'][len('hz_bonus_'):], it['id']))]
            ic = [it['id'] for it in res if it['id'] not in g and os.path.exists(os.path.join(PROD, 'icon', it['id'] + '.png'))]
            no = [it['id'] for it in res if it['id'] not in g and it['id'] not in ic]
            print('  font glyphs for %d resources | painted glyph %d | from the reduced icon %d | no picture yet %d'
                  % (len(res), len(g), len(ic), len(no)))
            if no:
                print('           no picture yet: ' + ', '.join(no))
            for l in resource_button_problems(res):
                print('  WARN     ' + l)
    if tsv:
        with open(tsv, 'w', encoding='utf-8', newline='') as f:
            f.write('batch\tid\tkind\tstate\tscene_module\tsubject\n')
            for r in rows:
                f.write('\t'.join(r) + '\n')
        print('\nwrote %s (%d rows)' % (tsv, len(rows)))
    print('\nPainters: put scenes in art/icons_r%s_<name>.py (ICONS = {id: function}); render one id with\n'
          '    PAINT_MODE=<icon|splash|event|portrait|flag> python build_art.py render <id>\n' % label[-1] +
          'and look at prod/<mode>/<id>.png (or python r2_sheet.py <mode> <id> out\\<sheet>.png).')


def button_ready(path, out_assets=None):
    """Will the button file of a generated art define exist after packing? Painted Horizons buttons: their master png
    is rendered; other Horizons art (3D model buttons): staged in a batch or already in out_assets; anything else is
    the game's own art (pack_models.py checks that it exists)."""
    p = path.replace('\\', '/')
    low = p.lower()
    if low.startswith('art/interface/buttons/horizons/'):
        stem = os.path.splitext(p.split('/')[-1])[0]
        return os.path.exists(os.path.join(PROD, 'icon', stem + '.png')) or \
            (stem.startswith('hz_nw_') and os.path.exists(model_button(stem)))
    if '/horizons/' in low:
        rel = p.split('/', 1)[1]            # below Art/
        cands = [os.path.join(S, 'staging', b, 'Assets', 'art', *rel.split('/')) for b in R6_BATCHES]
        if out_assets:
            cands.append(os.path.join(out_assets, 'art', *rel.split('/')))
        return any(os.path.exists(c) for c in cands)
    return True


def feature_buttons(extra_dirs=()):
    """ART_DEF_FEATURE_HZ_* -> <Button> from the feature art defines art3d/pack_models.py wrote into the staged batches
    (and from extra folders, e.g. the pack's output Modules/Horizons)."""
    out = {}
    dirs = [os.path.join(S, 'staging', b, 'Modules', 'Horizons') for b in R6_BATCHES] + list(extra_dirs)
    for d in dirs:
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if fn.lower().endswith('_civ4artdefines_feature.xml'):
                text = open(os.path.join(d, fn), encoding='latin-1').read()
                text = re.sub(r'<!--.*?-->', '', text, flags=re.S)
                for m in re.finditer(r'<FeatureArtInfo>(.*?)</FeatureArtInfo>', text, re.S):
                    t = re.search(r'<Type>\s*([A-Z0-9_]+)\s*</Type>', m.group(1))
                    bt = re.search(r'<Button>\s*([^<]+?)\s*</Button>', m.group(1))
                    if t and bt:
                        out[t.group(1)] = bt.group(1)
    return out


def cmd_render_glyphs(argv):
    """Round 7: the font glyphs are not scenes of the painter kit. art/glyphs_r7.py draws all of them, each size for
    itself, into prod/glyph/hz_glyph_<name>.png (20 x 20) and hz_glyph_<name>_16.png (16 x 16)."""
    print('PAINT_MODE=glyph: the font glyphs are drawn by art\\glyphs_r7.py (python art\\glyphs_r7.py), not by a scene\n'
          'function: 20 x 20 masters prod\\glyph\\hz_glyph_<name>.png and 16 x 16 masters hz_glyph_<name>_16.png.\n'
          'python tools\\integrate.py fonts paints them into the game font textures; build_art.py status --r7 TR lists them.')
    have = sorted(f for f in os.listdir(os.path.join(PROD, 'glyph'))) if os.path.isdir(os.path.join(PROD, 'glyph')) else []
    print('masters in %s: %d' % (os.path.join(PROD, 'glyph'), len(have)))


def cmd_render(argv):
    if os.environ.get('PAINT_MODE', '').lower() == 'glyph':
        return cmd_render_glyphs(argv)
    import paint
    mode = paint.MODE
    procs, argv = render_procs(argv)
    only = set(R7_BATCHES) if '--r7' in argv else (set(R9_BATCHES) if '--r9' in argv else
                                                   (set(R11_BATCHES) if '--r11' in argv else
                                                    (set(R12_BATCHES) if '--r12' in argv else
                                                     (set(R13_BATCHES) if '--r13' in argv else
                                                      (set(R14_BATCHES) if '--r14' in argv else
                                                       (set(R15_BATCHES) if '--r15' in argv else
                                                        (set(R16_BATCHES) if '--r16' in argv else None)))))))  # rounds 12-16
    for a in argv:
        if a.startswith('--batch='):
            only = set(x.strip().upper() for x in a.split('=', 1)[1].split(',') if x.strip())
    items = load_manifest()
    reg, mtime = scene_registry()
    force = '--all' in argv
    ids = [a for a in argv if not a.startswith('--')]
    os.makedirs(os.path.join(PROD, mode), exist_ok=True)
    jobs = []
    for it in needed(items, mode):
        k = it['id']
        if ids and k not in ids:
            continue
        if only is not None and it['batch'] not in only:
            continue
        if k not in reg:
            continue
        out = os.path.join(PROD, mode, k + '.png')
        if not force and not ids and os.path.exists(out) and os.path.getmtime(out) >= mtime[k]:
            continue
        jobs.append((reg[k], k, out))
    # say why a requested id is not rendered (round 6: painters render single ids)
    by_id = dict((it['id'], it) for it in items)
    for k in ids:
        if any(j[1] == k for j in jobs):
            continue
        it = by_id.get(k)
        if it is None:
            print('  %s: not in the manifest (no request row in any art table)' % k)
        elif it['alias'].get(mode):
            print('  %s: %s is an alias of %s - made at pack time, nothing to paint' % (k, mode, it['alias'][mode]))
        elif not it.get(mode):
            print('  %s: needs no %s picture (requested: %s) - set PAINT_MODE' % (
                k, mode, ', '.join(m for m in R7_MODES if it.get(m)) or 'nothing'))
        elif k not in reg:
            print('  %s: no scene function - add it to ICONS in an icons_*.py module' % k)
    print('mode %s: %d scenes to render%s, %d at a time (--procs N or HZ_ART_PROCS=N changes that)'
          % (mode, len(jobs), (' in batches ' + ' '.join(sorted(only))) if only is not None else '', min(procs, max(1, len(jobs)))))
    sys.stdout.flush()
    t0 = time.time()
    errs = []
    if jobs:
        res = run_jobs(jobs, procs)
        again = [j for j in jobs if res[j[1]]]
        for j in again:             # once more, alone: most failures on this PC are a moment without memory
            last = (res[j[1]].strip().splitlines() or ['?'])[-1][:200]
            print('  %s failed (%s) - rendering it once more, alone' % (j[1], last))
            sys.stdout.flush()
            time.sleep(3)
            res[j[1]] = run_jobs([j], 1)[j[1]]
            if not res[j[1]]:
                print('  %s: rendered at the second attempt' % j[1])
        for j in jobs:
            if res[j[1]]:
                errs.append(j[1])
                print('ERROR in %s (failed twice)\n%s' % (j[1], res[j[1]]))
    print('done in %.0f s, %d errors%s' % (time.time() - t0, len(errs), (': ' + ', '.join(errs)) if errs else ''))
    if ids:
        for modname, k, out in jobs:
            if k not in errs:
                print('  wrote %s' % out)
    return 1 if errs else 0


# 64 x 64 leader buttons are cut from the 352 x 452 picture: (left, top, size) in picture pixels.  The default takes
# the upper middle; a scene module can override it per picture with its own PORTRAIT_BUTTON_CROP dict.
PORTRAIT_BUTTON_CROP = {}

ART_HEAD = '<?xml version="1.0"?>\n<!-- Horizons module: %s (generated by build_art.py - do not edit by hand) -->\n<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">\n'


# ---- round 8: no round-8 picture may replace a file the round-7 game has (coordinator 2026-11-15, after the Sol Assembly
#      define clash): a building icon or a splash - whose art define is GENERATED here - gets the file name
#      <id>_<batch>.dds and its define points at it; any other picture (its path is written in the batch's own XML:
#      units, promotions, religions, events ...) is a BAD line - the batch must rename its id.
PIC_FOLDER = {'icon': 'art/interface/buttons/horizons/', 'splash': 'art/movies/horizons/', 'event': 'art/event_images/horizons/'}
_r7_files = []


def r7_game_files():
    """Lower-case 'art/...' paths of every file of the round-7 game: its loose files (tools/fingerprint_after_install_r7.json)
    and what the archives and the base game hold (tools/art_catalog.json) - a loose file would override those too."""
    if not _r7_files:
        out = set()
        fp = os.path.join(S, 'tools', 'fingerprint_after_install_r7.json')
        if os.path.isfile(fp):
            out |= set(k[len('Assets/'):].lower() for k in json.load(open(fp, encoding='utf-8')) if k.lower().startswith('assets/art/'))
        cat = os.path.join(S, 'tools', 'art_catalog.json')
        if os.path.isfile(cat):
            out |= set(k.lower() for k in json.load(open(cat, encoding='utf-8')))
        _r7_files.append(out)
    return _r7_files[0]


_r8_files = []


def r8_game_files():
    """Round 9: lower-case 'art/...' paths of every file of the round-8 game (the newest round-8 fingerprint of the
    real game) and of the archives and the base game (tools/art_catalog.json)."""
    if not _r8_files:
        out = set()
        for fn in ('fingerprint_after_update2_r8.json', 'fingerprint_after_update_r8.json', 'fingerprint_after_install_r8.json'):
            fp = os.path.join(S, 'tools', fn)
            if os.path.isfile(fp):
                out |= set(k[len('Assets/'):].lower() for k in json.load(open(fp, encoding='utf-8')) if k.lower().startswith('assets/art/'))
                break
        cat = os.path.join(S, 'tools', 'art_catalog.json')
        if os.path.isfile(cat):
            out |= set(k.lower() for k in json.load(open(cat, encoding='utf-8')))
        _r8_files.append(out)
    return _r8_files[0]


_r10_files = []


def r10_game_files():
    """Round 11: lower-case 'art/...' paths of every file of the ROUND-10 game as it is before the round-11 install
    (tools/fingerprint_before_install_r11.json; until that is taken fingerprint_after_install_r10.json) and of the
    archives and the base game (tools/art_catalog.json)."""
    if not _r10_files:
        out = set()
        for fn in ('fingerprint_before_install_r11.json', 'fingerprint_after_install_r10.json'):
            fp = os.path.join(S, 'tools', fn)
            if os.path.isfile(fp):
                out |= set(k[len('Assets/'):].lower() for k in json.load(open(fp, encoding='utf-8')) if k.lower().startswith('assets/art/'))
                break
        cat = os.path.join(S, 'tools', 'art_catalog.json')
        if os.path.isfile(cat):
            out |= set(k.lower() for k in json.load(open(cat, encoding='utf-8')))
        _r10_files.append(out)
    return _r10_files[0]


def game_files_before(it):
    """The files of the game the item's round is installed onto: round 8 items -> the round-7 game, round 9 items ->
    the round-8 game, round 11 items -> the round-10 game; None for earlier rounds (no rule)."""
    if it.get('batch') in R8_BATCHES:
        return r7_game_files()
    if it.get('batch') in R9_BATCHES:
        return r8_game_files()
    if it.get('batch') in R11_BATCHES:
        return r10_game_files()
    return None


def out_stem(it, mode):
    """The file stem a picture of this item and mode is written under (without .dds); None = it would replace a file
    of the game its round is installed onto (round 8: the round-7 game; round 9: the round-8 game) and only the batch
    can rename it."""
    k = it['id']
    have = game_files_before(it)
    if have is None or mode not in PIC_FOLDER or (mode == 'icon' and it['kind'] == 'civ'):
        return k
    names = [k] + ([k + '_d'] if mode == 'icon' and it['kind'] == 'religion' else [])
    if not any(PIC_FOLDER[mode] + x + '.dds' in have for x in names):
        return k
    if (mode == 'icon' and it['kind'] == 'building') or mode == 'splash':
        new = '%s_%s' % (k, it['batch'].lower())
        if not any(PIC_FOLDER[mode] + x + '.dds' in have for x in (new,)):
            return new
    return None


def collisions(items=None):
    """[(batch, id, mode, path, 'renamed to <stem>' | 'BAD')] for every round-8 picture whose own path is a file of
    the round-7 game (painted or stand-in: the path is the same)."""
    out = []
    for it in items or load_manifest():
        if it.get('batch') not in STANDIN_BATCHES:
            continue
        for mode in ('icon', 'splash', 'event'):
            if not it.get(mode) or it['alias'].get(mode):
                continue
            st = out_stem(it, mode)
            if st != it['id']:
                out.append((it['batch'], it['id'], mode, PIC_FOLDER[mode] + it['id'] + '.dds',
                            ('renamed to %s.dds (the generated define points at it)' % st) if st else 'BAD'))
    return out


def cmd_collisions(argv=()):
    items = load_manifest()
    have = r7_game_files()
    found = collisions(items)
    n8 = sum(1 for it in items if it.get('batch') in R8_BATCHES for m in ('icon', 'splash', 'event') if it.get(m) and not it['alias'].get(m))
    n9 = sum(1 for it in items if it.get('batch') in R9_BATCHES for m in ('icon', 'splash', 'event') if it.get(m) and not it['alias'].get(m))
    print('round-8 pictures checked: %d (their paths, painted or stand-in, against %d files of the round-7 game and its '
          'archives); round-9 pictures: %d (against %d files of the round-8 game and its archives)'
          % (n8, len(have), n9, len(r8_game_files())))
    for b, k, mode, p, what in found:
        print('  %s %-40s %-6s %s: %s' % (b, k, mode, p, what))
    # the models and other art files the round-8 batches deliver themselves (staging/<B>/Assets/art)
    nm, bad_m = 0, []
    for b in R8_BATCHES:
        art = os.path.join(S, 'staging', b, 'Assets', 'art')
        for base, dirs, files in os.walk(art):
            for f in files:
                nm += 1
                r = 'art/' + os.path.relpath(os.path.join(base, f), art).replace(os.sep, '/').lower()
                if r in have:
                    bad_m.append('%s %s' % (b, r))
    print('round-8 delivered art files checked: %d; replacing a file of the round-7 game: %d %s' % (nm, len(bad_m), ', '.join(bad_m[:10])))
    nm9 = 0
    have8 = r8_game_files()
    for b in R9_BATCHES:
        art = os.path.join(S, 'staging', b, 'Assets', 'art')
        for base, dirs, files in os.walk(art):
            for f in files:
                nm9 += 1
                r = 'art/' + os.path.relpath(os.path.join(base, f), art).replace(os.sep, '/').lower()
                if r in have8:
                    bad_m.append('%s %s' % (b, r))
    print('round-9 delivered art files checked: %d; replacing a file of the round-8 game: %d' % (nm9, len([x for x in bad_m if x[:2] in R9_BATCHES])))
    # round 11 (2026-11-28): pictures against the round-10 game (above, in `found`), delivered files likewise
    n11 = sum(1 for it in items if it.get('batch') in R11_BATCHES for m in ('icon', 'splash', 'event') if it.get(m) and not it['alias'].get(m))
    nm11 = 0
    have10 = r10_game_files()
    for b in R11_BATCHES:
        art = os.path.join(S, 'staging', b, 'Assets', 'art')
        for base, dirs, files in os.walk(art):
            for f in files:
                nm11 += 1
                r = 'art/' + os.path.relpath(os.path.join(base, f), art).replace(os.sep, '/').lower()
                if r in have10:
                    bad_m.append('%s %s' % (b, r))
    print('round-11 pictures checked: %d (against %d files of the round-10 game and its archives); delivered art files: %d, '
          'replacing a file of the round-10 game: %d' % (n11, len(have10), nm11, len([x for x in bad_m if x[:2] in R11_BATCHES])))
    print('result: %d renamed, %d BAD' % (sum(1 for x in found if x[4] != 'BAD'), sum(1 for x in found if x[4] == 'BAD') + len(bad_m)))
    return 1 if [x for x in found if x[4] == 'BAD'] or bad_m else 0


def pack_subset(batches, out_assets, all_techs=False):
    """Round 8 test stages: only the PAINTED pictures of these batches (no stand-ins, no aliases of unpainted
    targets), packed exactly as `pack` packs them, into out_assets/art/... -> {'files': [paths below out_assets, '/'],
    'buttons': {ART_DEF_<building Type>: 'Art/Interface/Buttons/Horizons/<stem>.dds'},
    'movies': {ART_DEF_MOVIE_HZ_...: 'Art/Movies/Horizons/<stem>.dds'}}. Nothing else is written."""
    from PIL import Image
    import ddsio
    out = {'files': [], 'buttons': {}, 'movies': {}}
    items = load_manifest()
    for it in items:                    # every splash define in manifest order: the names exactly as `pack` gives them
        if it['splash']:
            movie_define(it)
    for it in items:
        # all_techs: the button of every round-8 technology too - the round-8 tech unit names all of them
        # (round 11: with a round-11 batch the stage's unit is round 11's - every round-11 technology button too)
        if it.get('batch') not in batches and not (all_techs and it['kind'] == 'tech' and (
                it.get('batch') in R8_BATCHES or (it.get('batch') in R11_BATCHES and any(b in R11_BATCHES for b in batches)))):
            continue
        if it.get('plate') and os.path.exists(os.path.join(PROD, 'plate', it['id'] + '.png')):     # round 15
            dst = os.path.join(out_assets, *(PLATE_FOLDER + it['id'] + '.dds').split('/'))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            _dxt1(Image.open(os.path.join(PROD, 'plate', it['id'] + '.png')).convert('RGB'), dst)
            out['files'].append(PLATE_FOLDER + it['id'] + '.dds')
        for mode in ('icon', 'splash', 'event'):
            if not it.get(mode):
                continue
            src = it['id']
            if it['alias'].get(mode):
                src = it['alias'][mode]
                if mode == 'event' and os.path.exists(os.path.join(PROD, 'event', it['id'] + '.png')):
                    src = it['id']
            m = 'splash' if mode == 'event' and src != it['id'] else mode
            p = os.path.join(PROD, m, src + '.png')
            stem = out_stem(it, mode)
            if not os.path.exists(p) or not stem:
                continue
            folder = PIC_FOLDER[mode]
            dst = os.path.join(out_assets, *(folder + stem + '.dds').split('/'))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if mode == 'icon':
                im = Image.open(p).convert('RGBA')
                _mem(ddsio.save_a8r8g8b8, im, dst)
                if it['kind'] == 'religion':
                    _mem(ddsio.save_a8r8g8b8, greyed(im), dst[:-4] + '_D.dds')
                    out['files'].append(folder + stem + '_D.dds')
                if it['kind'] in ('building', 'bonus'):       # round 9: BI's goods (generated bonus defines) too
                    out['buttons']['ART_DEF_' + it['type']] = 'Art/Interface/Buttons/Horizons/%s.dds' % stem
            elif mode == 'splash':
                _dxt1(Image.open(p).convert('RGB'), dst, splash_header=True)
                out['movies'][movie_define(it)] = 'Art/Movies/Horizons/%s.dds' % stem
            else:
                im = Image.open(p).convert('RGB')
                _dxt1(square_crop(im) if m == 'splash' else im, dst)
            out['files'].append(folder + stem + '.dds')
    return out


STANDIN_BATCHES = R8_BATCHES + R9_BATCHES + R11_BATCHES + R12_BATCHES + R13_BATCHES + R14_BATCHES + R15_BATCHES + \
    R16_BATCHES + R17_BATCHES   # rounds 11-17


def standins_on():
    return '--standins' in sys.argv or os.environ.get('HZ_ART_STANDINS') == '1'


def standin_or(p, it, mode, used):
    """p if the master exists; else, with stand-ins switched on and for a round-8 item, its stand-in master (drawn
    once into STANDIN_DIR) - recorded in `used`; else p (missing, as before)."""
    if os.path.exists(p) or not standins_on() or it.get('batch') not in STANDIN_BATCHES:
        return p
    q = os.path.join(STANDIN_DIR, mode, it['id'] + '.png')
    if not os.path.exists(q):
        draw_standin(it, mode, q)
    used.append('%s:%s' % (mode, it['id']))
    return q


# neutral colours per kind of thing, so that a screen full of stand-ins can still be told apart
_STANDIN_TINT = {'tech': (70, 90, 120), 'civic': (95, 80, 120), 'building': (90, 95, 85), 'unit': (110, 85, 70),
                 'project': (70, 105, 105), 'promotion': (120, 100, 60), 'unitcombat': (120, 100, 60),
                 'religion': (110, 95, 60), 'corporation': (80, 100, 80), 'specialist': (100, 80, 100),
                 'improvement': (85, 100, 70), 'event': (90, 90, 95)}


def draw_standin(it, mode, path):
    """A plain placeholder: a muted field in the tint of the kind, a light ring (icon) or frame, and the id's initials.
    Not art: it only has to load, be the right size and say "not painted yet"."""
    from PIL import Image, ImageDraw
    size = {'icon': (64, 64), 'splash': (720, 480), 'event': (256, 256)}[mode]
    r, g, b = _STANDIN_TINT.get(it.get('kind'), (90, 90, 95))
    im = Image.new('RGBA' if mode == 'icon' else 'RGB', size, (r, g, b, 255) if mode == 'icon' else (r, g, b))
    d = ImageDraw.Draw(im)
    w, h = size
    light = (min(255, r + 90), min(255, g + 90), min(255, b + 90))
    if mode == 'icon':
        d.ellipse((8, 8, w - 9, h - 9), outline=light, width=3)
    else:
        d.rectangle((6, 6, w - 7, h - 7), outline=light, width=4)
    words = [x for x in it['id'].split('_')[1:] if x not in ('tech', 'civic', 'proj', 'promo', 'ucombat', 'rel', 'corp',
                                                             'spec', 'impr')] or ['x']
    text = ''.join(x[0] for x in words[:3]).upper()
    d.text((w // 2 - 3 * len(text), h // 2 - 5), text, fill=light)
    if mode != 'icon':
        d.text((14, h - 22), 'stand-in: ' + it['id'], fill=light)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path)


def greyed(im):
    """The disabled twin of a button: grey, darker, alpha kept."""
    from PIL import Image
    a = im.getchannel('A')
    g = im.convert('L').point(lambda v: int(v * 0.6))
    return Image.merge('RGBA', (g, g, g, a))


# ---- round 12 Act II "Skylines" (r12-tools 2026-12-01, from staging/VK/_work/build_art_patch.md): wonders drawn as a
# 3D model in their city. Opt-in: without --skyline=<batches> (or HZ_SKYLINE) every art define is written as before.
SKYLINE_LOTS = ('LSYSTEM_2x2', 'LSYSTEM_3x3', 'LSYSTEM_4x4')


def skyline_names():
    """The model batches named by --skyline=VK,VL (the last one given) or HZ_SKYLINE=VK,VL; [] when none."""
    arg = [a.split('=', 1)[1] for a in sys.argv if a.startswith('--skyline=')]
    return [x.strip().upper() for x in (arg[-1] if arg else os.environ.get('HZ_SKYLINE', '')).split(',') if x.strip()]


def skyline_models(names=None):
    """Round 12 Act II: for every model batch B (names, else skyline_names()) read
    staging/<B>/_work/models_<B>.tsv (building_type, art_define, nif, lsystem, fscale, finterfacescale). A row is used
    only when art_define == ART_DEF_<building_type>, the lot is 2x2 / 3x3 / 4x4, both scales are numbers and fscale > 0,
    the path is Art/...nif and the NIF and the DDS beside it are staged in that batch (an art define never points at a
    model that is not shipped - ENGINE_MAP_SKYLINE U7). Returns ({building type: row}, [problems])."""
    names = skyline_names() if names is None else names
    out, bad = {}, []
    for bt in names:
        p = os.path.join(S, 'staging', bt, '_work', 'models_%s.tsv' % bt)
        if not os.path.isfile(p):
            bad.append('skyline %s: no table %s' % (bt, p))
            continue
        with open(p, encoding='ascii', newline='') as fh:
            rows = list(csv.DictReader(fh, delimiter='\t'))
        for r in rows:
            t, nif = (r.get('building_type') or '').strip(), (r.get('nif') or '').strip()
            f = os.path.join(S, 'staging', bt, 'Assets', *nif.split('/'))
            try:
                scales = float(r['fscale']) > 0 and float(r['finterfacescale']) >= 0
            except (KeyError, TypeError, ValueError):
                scales = False
            ok = (scales and r.get('art_define') == 'ART_DEF_' + t and r.get('lsystem') in SKYLINE_LOTS
                  and nif.startswith('Art/') and nif.endswith('.nif') and os.path.isfile(f) and os.path.isfile(f[:-4] + '.dds'))
            if not ok or t in out:
                bad.append('skyline %s: row %s refused (art define, lot, scale, path, staged nif + dds, duplicate)' % (bt, t))
            else:
                out[t] = dict(r, batch=bt)
    return out, bad


def building_art_define(btype, button, mo=None):
    """One <BuildingArtInfo> of the generated Horizons_CIV4ArtDefines_Building.xml, exactly as pack writes it. mo: a
    skyline_models() row (the wonder's 3D model in its city; static, so bAnimated 0 and no KFM - round 10 decision 40)."""
    art = (('<LSystem>%s</LSystem>' % mo['lsystem'], mo['fscale'], mo['finterfacescale'], '<NIF>%s</NIF>' % mo['nif'])
           if mo else ('<LSystem/>', '0', '0', '<NIF/>'))
    return ('\t\t<BuildingArtInfo>\n\t\t\t<Type>ART_DEF_%s</Type>\n\t\t\t%s\n\t\t\t<bAnimated>0</bAnimated>\n\t\t\t<fScale>%s</fScale>\n'
            '\t\t\t<fInterfaceScale>%s</fInterfaceScale>\n\t\t\t%s\n\t\t\t<KFM/>\n\t\t\t<Button>%s</Button>\n\t\t</BuildingArtInfo>\n'
            % ((btype,) + art + (button,)))


def cmd_pack(out_assets):
    from PIL import Image
    import ddsio, dxt
    items = load_manifest()
    used_standins = []
    mod_dir = os.path.join(out_assets, 'Modules', 'Horizons')
    # round 11 (2026-11-28): a round-11 picture is packed only for a batch the assembled folder carries (an assembly
    # without round 11 - or with part of it - packs exactly what it would have packed before)
    if os.path.isdir(mod_dir):
        carried = set(m.group(1).upper() for f in os.listdir(mod_dir)
                      for m in [re.match(r'^(?:zDepend_)?Horizons_([A-Z]{2})_', f, re.I)] if m)
        items = [it for it in items if it.get('batch') not in R11_BATCHES or it['batch'] in carried]
    # round 12: the same for round 12's batches (also models-only and Python-only batches: r12_carried)
    c12 = dict((b, r12_carried(out_assets, b)) for b in set(it.get('batch') for it in items) if b in R12_BATCHES)
    items = [it for it in items if it.get('batch') not in R12_BATCHES or c12.get(it['batch'])]
    # round 13: the same for round 13's batches
    c13 = dict((b, r13_carried(out_assets, b)) for b in set(it.get('batch') for it in items) if b in R13_BATCHES)
    items = [it for it in items if it.get('batch') not in R13_BATCHES or c13.get(it['batch'])]
    # round 14: the same for round 14's batches (module / text files only - round 14 has no pack files)
    def _c14(b):
        for sub in (('Modules', 'Horizons'), ('XML', 'GameText', 'Modules', 'Horizons')):
            d = os.path.join(out_assets, *sub)
            if os.path.isdir(d) and any(re.match(r'^(?:zDepend_)?Horizons_%s_' % b, f, re.I) for f in os.listdir(d)):
                return True
        return False
    c14 = dict((b, _c14(b)) for b in set(it.get('batch') for it in items) if b in R14_BATCHES)
    items = [it for it in items if it.get('batch') not in R14_BATCHES or c14.get(it['batch'])]
    # round 15: the same for round 15's batches (each carries a module or text file of its own)
    c15 = dict((b, _c14(b)) for b in set(it.get('batch') for it in items) if b in R15_BATCHES)
    items = [it for it in items if it.get('batch') not in R15_BATCHES or c15.get(it['batch'])]
    # round 16: the same for round 16's batches (each carries a module or text file of its own)
    c16 = dict((b, _c14(b)) for b in set(it.get('batch') for it in items) if b in R16_BATCHES)
    items = [it for it in items if it.get('batch') not in R16_BATCHES or c16.get(it['batch'])]
    # round 17: the same for round 17's batches (each carries a module or text file of its own)
    c17 = dict((b, _c14(b)) for b in set(it.get('batch') for it in items) if b in R17_BATCHES)
    items = [it for it in items if it.get('batch') not in R17_BATCHES or c17.get(it['batch'])]
    btn_dir = os.path.join(out_assets, 'art', 'Interface', 'Buttons', 'Horizons')
    mov_dir = os.path.join(out_assets, 'art', 'Movies', 'Horizons')
    evt_dir = os.path.join(out_assets, 'art', 'Event_Images', 'Horizons')
    lh_dir = os.path.join(out_assets, 'art', 'LeaderHeads', 'Horizons')
    tc_dir = os.path.join(out_assets, 'art', 'Interface', 'TeamColor', 'Horizons')
    for d in (mod_dir, btn_dir, mov_dir, evt_dir, lh_dir, tc_dir):
        os.makedirs(d, exist_ok=True)
    missing = []
    bad = []            # masters that cannot be read or have the wrong size: named at the end, exit code 1
    n = dict(icon=0, splash=0, event=0, portrait=0, flag=0)
    for it in items:
        k = it['id']
        stem = dict((m, out_stem(it, m)) for m in ('icon', 'splash', 'event'))
        for m in ('icon', 'splash', 'event'):
            if it[m] and not it['alias'].get(m) and stem[m] is None:
                bad.append('%s %s: %s%s.dds is a file of the round-7 game - the batch must rename the id (its own XML names '
                           'the path)' % (k, m, PIC_FOLDER[m], k))
        try:
            if it['portrait']:
                # leader picture 352 x 452 (opaque DXT1) and a 64 x 64 button cut from its head-and-shoulders area
                p = os.path.join(PROD, 'portrait', k + '.png')
                if os.path.exists(p):
                    im = Image.open(p).convert('RGB')
                    assert im.size == (352, 452), (k, im.size)
                    _dxt1(im, os.path.join(lh_dir, k + '.dds'))
                    x0, y0, s = PORTRAIT_BUTTON_CROP.get(k, (36, 18, 280))
                    btn = im.crop((x0, y0, x0 + s, y0 + s)).resize((64, 64), Image.LANCZOS).convert('RGBA')
                    _mem(ddsio.save_a8r8g8b8, btn, os.path.join(lh_dir, k + '_btn.dds'))
                    n['portrait'] += 1
                else:
                    missing.append('portrait:' + k)
            if it['flag']:
                # flag emblem 128 x 128: painted white on black; brightness becomes alpha, colour is pure white
                p = os.path.join(PROD, 'flag', k + '.png')
                if os.path.exists(p):
                    g = Image.open(p).convert('L')
                    assert g.size == (128, 128), (k, g.size)
                    white = Image.new('L', g.size, 255)
                    _mem(ddsio.save_a8r8g8b8, Image.merge('RGBA', (white, white, white, g)), os.path.join(tc_dir, k + '_flag.dds'))
                    n['flag'] += 1
                else:
                    missing.append('flag:' + k)
            if it['icon'] and not it['alias'].get('icon') and stem['icon']:
                p = os.path.join(PROD, 'icon', k + '.png')
                if not os.path.exists(p) and it['kind'] == 'feature' and os.path.exists(model_button(k)):
                    p = model_button(k)            # stand-in until the painted icon exists: the 3D model's own render
                    n['standin'] = n.get('standin', 0) + 1
                    missing.append('icon:%s (model render used as stand-in)' % k)
                p = standin_or(p, it, 'icon', used_standins)
                if os.path.exists(p):
                    im = Image.open(p).convert('RGBA')
                    assert im.size == (64, 64), (k, im.size)
                    if it['kind'] == 'civ':
                        _mem(ddsio.save_a8r8g8b8, im, os.path.join(tc_dir, k + '_btn.dds'))
                    else:
                        _mem(ddsio.save_a8r8g8b8, im, os.path.join(btn_dir, stem['icon'] + '.dds'))
                    if it['kind'] == 'religion':
                        # round 8: the religion advisor shows <Button>'s _D twin for a religion not founded yet
                        # (CvReligionInfo::getButtonDisabled, CvInfos.cpp 17417: the path without ".dds" + "_D.dds")
                        _mem(ddsio.save_a8r8g8b8, greyed(im), os.path.join(btn_dir, stem['icon'] + '_D.dds'))
                        n['disabled'] = n.get('disabled', 0) + 1
                    n['icon'] += 1
                else:
                    missing.append('icon:' + k)
            if it['splash'] and not it['alias'].get('splash') and stem['splash']:
                p = standin_or(os.path.join(PROD, 'splash', k + '.png'), it, 'splash', used_standins)
                if os.path.exists(p):
                    im = Image.open(p).convert('RGB')
                    assert im.size == (720, 480), (k, im.size)
                    _dxt1(im, os.path.join(mov_dir, stem['splash'] + '.dds'), splash_header=True)
                    n['splash'] += 1
                else:
                    missing.append('splash:' + k)
            if it['event'] and stem['event'] and not (it['alias'].get('event') and not os.path.exists(os.path.join(PROD, 'event', k + '.png'))):
                p = standin_or(os.path.join(PROD, 'event', k + '.png'), it, 'event', used_standins)
                if os.path.exists(p):
                    im = Image.open(p).convert('RGB')
                    assert im.size == (256, 256), (k, im.size)
                    _dxt1(im, os.path.join(evt_dir, stem['event'] + '.dds'))
                    n['event'] += 1
                else:
                    missing.append('event:' + k)
            if it.get('plate'):
                # round 15: a screen plate 512 x 512 (opaque DXT1) where the batch's own art define points
                p = os.path.join(PROD, 'plate', k + '.png')
                if os.path.exists(p):
                    im = Image.open(p).convert('RGB')
                    assert im.size == (512, 512), (k, im.size)
                    scr_dir = os.path.join(out_assets, 'art', 'Interface', 'Screens', 'Horizons')
                    os.makedirs(scr_dir, exist_ok=True)
                    _dxt1(im, os.path.join(scr_dir, k + '.dds'))
                    n['plate'] = n.get('plate', 0) + 1
                else:
                    missing.append('plate:' + k)
        except (AssertionError, OSError, ValueError, SyntaxError) as e:
            bad.append('%s (%s: %s)' % (k, type(e).__name__, str(e)[:120]))
    # ---- round 6: alias pictures (made from their target, never painted)
    n['alias'] = 0
    fbtn = feature_buttons([mod_dir])
    btn_path = {}       # building id -> <Button> of its generated art define, when it is not its own packed icon
    for it in items:
        k = it['id']
        for mode, tgt in sorted(it['alias'].items()):
            try:
                if mode == 'icon':
                    if it['kind'] == 'building':
                        fb = fbtn.get('ART_DEF_FEATURE_' + tgt.upper())
                        if fb:
                            btn_path[k] = fb                         # the wonder's own button (art3d/pack_models.py)
                            if button_ready(fb, out_assets):
                                n['alias'] += 1
                            else:
                                missing.append('icon:%s (alias of %s: its button %s)' % (k, tgt, fb))
                        else:
                            btn_path[k] = 'Art/Interface/Buttons/Horizons/%s.dds' % tgt     # the target's packed icon
                            if os.path.exists(os.path.join(PROD, 'icon', tgt + '.png')):
                                n['alias'] += 1
                            else:
                                missing.append('icon:%s (alias of %s)' % (k, tgt))
                        continue
                    p = standin_or(os.path.join(PROD, 'icon', tgt + '.png'), dict(it, id=tgt), 'icon', used_standins)
                    if os.path.exists(p):
                        im = Image.open(p).convert('RGBA')
                        _mem(ddsio.save_a8r8g8b8, im, os.path.join(tc_dir if it['kind'] == 'civ' else btn_dir,
                                                             k + ('_btn' if it['kind'] == 'civ' else '') + '.dds'))
                        n['alias'] += 1
                    else:
                        missing.append('icon:%s (alias of %s)' % (k, tgt))
                elif mode == 'event':
                    if os.path.exists(os.path.join(PROD, 'event', k + '.png')):
                        continue                                     # a painted picture overrides the crop (packed above)
                    p = standin_or(os.path.join(PROD, 'splash', tgt + '.png'), dict(it, id=tgt), 'splash', used_standins)
                    if os.path.exists(p):
                        _dxt1(square_crop(Image.open(p).convert('RGB')), os.path.join(evt_dir, k + '.dds'))
                        n['alias'] += 1
                    else:
                        missing.append('event:%s (crop of the splash %s)' % (k, tgt))
                elif mode == 'splash':
                    p = standin_or(os.path.join(PROD, 'splash', tgt + '.png'), dict(it, id=tgt), 'splash', used_standins)
                    if os.path.exists(p):
                        _dxt1(Image.open(p).convert('RGB'), os.path.join(mov_dir, k + '.dds'), splash_header=True)
                        n['alias'] += 1
                    else:
                        missing.append('splash:%s (alias of %s)' % (k, tgt))
                else:
                    missing.append('%s:%s (alias of %s - aliases of this kind are not supported)' % (mode, k, tgt))
            except (AssertionError, OSError, ValueError, SyntaxError) as e:
                bad.append('%s, %s alias (%s: %s)' % (k, mode, type(e).__name__, str(e)[:120]))
    # ---- art define xml
    models, sky_bad = skyline_models()      # round 12 Act II: wonder models (none unless --skyline=<batches>)
    bad += sky_bad
    b = [ART_HEAD % 'building buttons', '\t<BuildingArtInfos>\n']
    for it in items:
        if it['kind'] == 'building' and 'ART_DEF_' + it['type'] in own_building_defines(it.get('batch', '')):
            continue                    # round 13: the batch's own art define names the packed button (DT's markers)
        if it['kind'] == 'building':
            b.append(building_art_define(it['type'], btn_path.get(it['id'], 'Art/Interface/Buttons/Horizons/%s.dds' % (out_stem(it, 'icon') or it['id'])),
                                         models.pop(it['type'], None)))
    for t in sorted(models):
        bad.append('skyline model for %s: no such building in the manifest' % t)
    if skyline_names():
        print('SKYLINE: %d wonder models written into the building art defines (batches %s)'
              % (len(skyline_models()[0]) - len(models), ','.join(skyline_names())))
    b.append('\t</BuildingArtInfos>\n</Civ4ArtDefines>\n')
    open(os.path.join(mod_dir, 'Horizons_CIV4ArtDefines_Building.xml'), 'w', encoding='ascii', newline='\n').write(''.join(b))
    m = [ART_HEAD % 'wonder splash screens', '\t<MovieArtInfos>\n']
    for it in items:
        if it['splash']:
            m.append('\t\t<MovieArtInfo>\n\t\t\t<Type>%s</Type>\n\t\t\t<Path>Art/Movies/Horizons/%s.dds</Path>\n\t\t</MovieArtInfo>\n'
                     % (movie_define(it), out_stem(it, 'splash') or it['id']))
    for l in movie_define_notes():
        print('MOVIE DEFINE: ' + l)
    for l in movie_define_problems():
        bad.append(l)
    m.append('\t</MovieArtInfos>\n</Civ4ArtDefines>\n')
    open(os.path.join(mod_dir, 'Horizons_CIV4ArtDefines_Movie.xml'), 'w', encoding='ascii', newline='\n').write(''.join(m))
    bo = [ART_HEAD % 'resource buttons', '\t<BonusArtInfos>\n']
    nb = 0
    for it in items:
        if it['kind'] == 'bonus':
            nb += 1
            bo.append('\t\t<BonusArtInfo>\n\t\t\t<Type>ART_DEF_%s</Type>\n\t\t\t<fScale>1.0</fScale>\n\t\t\t<fInterfaceScale>1.0</fInterfaceScale>\n'
                      '\t\t\t<NIF>Art/Empty.nif</NIF>\n\t\t\t<KFM/>\n\t\t\t<Button>Art/Interface/Buttons/Horizons/%s.dds</Button>\n\t\t\t<FontButtonIndex>104</FontButtonIndex>\n\t\t</BonusArtInfo>\n'
                      % (it['type'], it['id']))
    bo.append('\t</BonusArtInfos>\n</Civ4ArtDefines>\n')
    if nb:
        open(os.path.join(mod_dir, 'Horizons_CIV4ArtDefines_Bonus.xml'), 'w', encoding='ascii', newline='\n').write(''.join(bo))
    if '--no-manifest' not in sys.argv:
        json.dump(items, open(os.path.join(PROD, 'manifest.json'), 'w', encoding='utf-8'), indent=1)
    for l in resource_button_problems(items):       # round 7: map resources ship their own art define
        print('RESOURCE ART DEFINE: ' + l)
    print('packed: %(icon)d icons, %(splash)d splashes, %(event)d event pictures, %(portrait)d leader pictures, %(flag)d flags, '
          '%(alias)d alias pictures' % n)
    if n.get('plate'):
        print('packed: %d screen plates (round 15)' % n['plate'])
    if _dxt_state['hit'] or _dxt_state['miss']:
        print('DXT pictures: %d compressed, %d taken from the cache %s' % (_dxt_state['miss'], _dxt_state['hit'], os.path.relpath(PACK_CACHE, S)))
    if missing:
        print('MISSING renders (%d): %s' % (len(missing), ', '.join(missing[:80])))
    # round 8: what stands in for unpainted pictures (none without --standins)
    sl = os.path.join(os.path.dirname(os.path.abspath(out_assets)), 'STANDINS.txt')
    if used_standins:
        with open(sl, 'w', encoding='ascii', newline='\n') as f:
            f.write('# round-8 / round-9 pictures packed from a STAND-IN master (art/build_art.py pack --standins): not painted yet\n')
            f.write('\n'.join(sorted(used_standins)) + '\n')
        by = {}
        for s in used_standins:
            by[s.split(':')[0]] = by.get(s.split(':')[0], 0) + 1
        print('STANDINS (%d, listed in %s): %s' % (len(used_standins), sl, ', '.join('%s %d' % kv for kv in sorted(by.items()))))
    elif os.path.isfile(sl):
        os.remove(sl)
    if n.get('disabled'):
        print('religion buttons: %d greyed _D twins' % n['disabled'])
    if bad:
        print('BAD MASTERS (%d) - not packed (unreadable or of the wrong size): %s' % (len(bad), '; '.join(bad[:40])))
    return 1 if bad else 0


_movie_names = {}
_movie_notes, _movie_bad = [], []


def movie_define(it):
    """The splash's art define: ART_DEF_MOVIE_HZ_<movie_suffix>. Round 8: when that name is taken by an EARLIER item
    (2026-11-15: DC's BUILDING_HZ_SOL_ASSEMBLY and FutureBuildings' BUILDING_SOL_ASSEMBLY, retrofitted with
    ART_DEF_MOVIE_HZ_SOL_ASSEMBLY, both give SOL_ASSEMBLY), a round-8 item gets ART_DEF_MOVIE_HZ_<suffix>_<BATCH> and its
    batch must name that define (notes say so); any other clash is a problem (two entries with one Type: one wonder
    would show the other's splash, and a removal could not tell them apart)."""
    if it['id'] in _movie_names.values():
        return [n for n, k in _movie_names.items() if k == it['id']][0]
    name = 'ART_DEF_MOVIE_HZ_' + movie_suffix(it)
    if name in _movie_names:
        if it.get('batch') in STANDIN_BATCHES:
            new = '%s_%s' % (name, it['batch'])
            _movie_notes.append('%s: %s is taken by %s - this splash is %s (the batch\'s MovieDefineTag must say so)'
                                % (it['id'], name, _movie_names[name], new))
            name = new
        else:
            _movie_bad.append('duplicate movie define %s (%s and %s)' % (name, _movie_names[name], it['id']))
    _movie_names[name] = it['id']
    return name


def movie_define_notes():
    return list(_movie_notes)


def movie_define_problems():
    return list(_movie_bad)


def movie_suffix(it):
    """ART_DEF_MOVIE_HZ_<suffix>: the building Type without BUILDING_ and without a leading HZ_."""
    t = it['type']
    for pref in ('BUILDING_', 'PROJECT_', 'FEATURE_PLATY_'):    # round 6: FEATURE_PLATY_HZ_NW_X -> ART_DEF_MOVIE_HZ_NW_X
        if t.startswith(pref):
            t = t[len(pref):]
    if t.startswith('HZ_'):
        t = t[len('HZ_'):]
    return t


def square_crop(im, size=256):
    """The centred square of a splash scaled to the event format - exactly what pack makes for an event alias."""
    w, h = im.size
    s = min(w, h)
    from PIL import Image
    return im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s)).resize((size, size), Image.LANCZOS)


def cmd_crop(argv):
    """Review aid for natural-wonder painters: write the 256 x 256 square crop of each splash master to
    out/crop_<id>.png (the picture the wonder's story event will show) and, for several ids, one sheet
    out/crop_sheet.png. Ids may be given directly or as a file with one id per line (e.g. r6_ids_landa_splash.txt)."""
    from PIL import Image, ImageDraw
    ids = []
    for a in argv:
        if os.path.isfile(a):
            ids += [l.strip() for l in open(a) if l.strip()]
        elif os.path.isfile(os.path.join(HERE, a)):
            ids += [l.strip() for l in open(os.path.join(HERE, a)) if l.strip()]
        else:
            ids.append(a.strip().lower())
    out_dir = os.path.join(HERE, 'out')
    os.makedirs(out_dir, exist_ok=True)
    done = []
    for k in ids:
        p = os.path.join(PROD, 'splash', k + '.png')
        if not os.path.exists(p):
            print('  %s: no splash master %s' % (k, p))
            continue
        im = square_crop(Image.open(p).convert('RGB'))
        o = os.path.join(out_dir, 'crop_%s.png' % k)
        im.save(o)
        done.append((k, im))
        print('  wrote %s' % o)
    if len(done) > 1:
        cols = 4
        rows = (len(done) + cols - 1) // cols
        sh = Image.new('RGB', (cols * 264 + 8, rows * 280 + 8), (44, 44, 48))
        d = ImageDraw.Draw(sh)
        for i, (k, im) in enumerate(done):
            x, y = 8 + (i % cols) * 264, 8 + (i // cols) * 280
            sh.paste(im, (x, y))
            d.text((x, y + 260), k[:40], fill=(215, 215, 215))
        o = os.path.join(out_dir, 'crop_sheet.png')
        sh.save(o)
        print('  sheet %s' % o)


def cmd_sheets():
    from PIL import Image, ImageDraw
    items = load_manifest()
    # icons, grouped by source table
    groups = {}
    for it in items:
        if it['icon'] and os.path.exists(os.path.join(PROD, 'icon', it['id'] + '.png')):
            groups.setdefault(it['src'], []).append(it)
    allicons = [it for g in groups.values() for it in g]
    cols = 16
    per = cols * 8
    for si in range(0, len(allicons), per):
        chunk = allicons[si:si + per]
        rows = math.ceil(len(chunk) / cols)
        sh = Image.new('RGB', (cols * 100 + 8, rows * 112 + 8), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, it in enumerate(chunk):
            im = Image.open(os.path.join(PROD, 'icon', it['id'] + '.png')).convert('RGB').resize((96, 96), Image.NEAREST)
            x, y = 8 + (i % cols) * 100, 8 + (i // cols) * 112
            sh.paste(im, (x, y))
            d.text((x, y + 97), it['id'][3:19], fill=(210, 210, 210))
        out = os.path.join(PROD, 'review_icons_%d.png' % (si // per + 1))
        sh.save(out)
        print(out)
    sp = [it for it in items if it['splash'] and os.path.exists(os.path.join(PROD, 'splash', it['id'] + '.png'))]
    per = 12
    for si in range(0, len(sp), per):
        chunk = sp[si:si + per]
        sh = Image.new('RGB', (3 * 368 + 8, 4 * 260 + 8), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, it in enumerate(chunk):
            im = Image.open(os.path.join(PROD, 'splash', it['id'] + '.png')).convert('RGB').resize((360, 240), Image.LANCZOS)
            x, y = 8 + (i % 3) * 368, 8 + (i // 3) * 260
            sh.paste(im, (x, y))
            d.text((x, y + 242), it['id'][:50], fill=(210, 210, 210))
        out = os.path.join(PROD, 'review_splash_%d.png' % (si // per + 1))
        sh.save(out)
        print(out)
    ev = [it for it in items if it['event'] and os.path.exists(os.path.join(PROD, 'event', it['id'] + '.png'))]
    per = 24
    for si in range(0, len(ev), per):
        chunk = ev[si:si + per]
        sh = Image.new('RGB', (6 * 200 + 8, 4 * 214 + 8), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, it in enumerate(chunk):
            im = Image.open(os.path.join(PROD, 'event', it['id'] + '.png')).convert('RGB').resize((192, 192), Image.LANCZOS)
            x, y = 8 + (i % 6) * 200, 8 + (i // 6) * 214
            sh.paste(im, (x, y))
            d.text((x, y + 194), it['id'][:30], fill=(210, 210, 210))
        out = os.path.join(PROD, 'review_event_%d.png' % (si // per + 1))
        sh.save(out)
        print(out)


def cmd_promote(argv):
    """Round 11 (tools-B, 2026-11-28): the round-11 painters render with art/r11kit.py run() into
    art/out/r11_<painter>/<mode>/<id>.png (ART_BRIEF_R11 7), not into art/prod, where `pack` reads masters. promote
    copies every such master of a round-11 manifest item (icon, splash, event) to art/prod/<mode>/<id>.png when it is
    missing there or differs (same size checked: 64x64 icons, 720x480 splashes); an id rendered by two painters with
    different bytes takes the newer file and is listed. --check: report only, write nothing (exit 1 when a copy is due).
    -> 0, or 1 on --check with work to do / a master of the wrong size."""
    from PIL import Image
    import shutil
    check = '--check' in argv
    # round 12 (r12-tools): promote --r12 = the same for round 12's painters (art/out/r12_<painter>/<mode>/<id>.png,
    # modules art/icons_r12_*.py on round 11's contract) and the round-12 manifest items
    # round 15 (r14-tools): promote --r15, + the kind plate (a master may sit at the top of art/out/r15_<b>/)
    # round 16 (r16-census): promote --r16 (masters art/out/r16_<b>/<mode>/<id>.png; event pictures 256 x 256 as round 15)
    # round 17 (r17-tools): promote --r17 (masters art/out/r17_<b>/<mode>/<id>.png: icons and splashes)
    rnd = 'r17' if '--r17' in argv else 'r16' if '--r16' in argv else 'r15' if '--r15' in argv else ('r14' if '--r14' in argv else ('r13' if '--r13' in argv else ('r12' if '--r12' in argv else 'r11')))
    items = [it for it in load_manifest() if it.get('batch') in {'r17': R17_BATCHES, 'r16': R16_BATCHES, 'r15': R15_BATCHES,
                                                                 'r14': R14_BATCHES,
                                                                 'r13': R13_BATCHES,
                                                                 'r12': R12_BATCHES}.get(rnd, R11_BATCHES)]
    # r12-tools: --batch=JK[,KB] limits a promote to those batches (other painters may still be re-rendering theirs)
    only = [a.split('=', 1)[1] for a in argv if a.startswith('--batch=')]
    if only:
        keep = set(x.strip().upper() for x in only[-1].split(',') if x.strip())
        items = [it for it in items if it.get('batch') in keep]
    want = {}
    pmodes = ('icon', 'splash', 'event') + (R15_MODES if rnd == 'r15' else ())
    for it in items:
        for mode in pmodes:
            if it.get(mode) and not it['alias'].get(mode):
                want[(mode, it['id'])] = it['batch']
    found = {}
    for d in sorted(glob.glob(os.path.join(HERE, 'out', rnd + '_*'))):
        if os.path.basename(d).lower().startswith(rnd + '_sample'):
            continue                    # the art lead's sample sheets (ART_BRIEF_R11 10), never a master
        for mode in ('icon', 'splash', 'event'):
            for p in glob.glob(os.path.join(d, mode, '*.png')):
                k = (mode, os.path.splitext(os.path.basename(p))[0].lower())
                found.setdefault(k, []).append(p)
        if rnd == 'r15':                # round 15: plates in <d>/plate/ or at the top of <d> (only ids asked for as plates)
            for p in glob.glob(os.path.join(d, 'plate', '*.png')) + glob.glob(os.path.join(d, '*.png')):
                k = ('plate', os.path.splitext(os.path.basename(p))[0].lower())
                if k in want:
                    found.setdefault(k, []).append(p)
    size = {'icon': (64, 64), 'splash': (720, 480)}
    if rnd == 'r15':
        size.update({'event': (256, 256), 'plate': (512, 512)})   # what pack asserts
    if rnd == 'r16':
        size.update({'event': (256, 256)})                         # round 16: what pack asserts
    todo, same, missing, dup, bad = [], 0, [], [], []
    for k in sorted(want):
        ps = found.get(k)
        if not ps:
            missing.append('%s:%s' % k)
            continue
        ps = sorted(ps, key=os.path.getmtime)
        if len(set(open(p, 'rb').read() for p in ps)) > 1:
            dup.append('%s:%s (%s)' % (k[0], k[1], ', '.join(os.path.basename(os.path.dirname(os.path.dirname(p))) for p in ps)))
        src = ps[-1]
        if k[0] in size and Image.open(src).size != size[k[0]]:
            bad.append('%s %s' % (os.path.relpath(src, HERE), Image.open(src).size))
            continue
        dst = os.path.join(PROD, k[0], k[1] + '.png')
        if os.path.isfile(dst) and open(dst, 'rb').read() == open(src, 'rb').read():
            same += 1
            continue
        todo.append((src, dst))
    if not check:
        for src, dst in todo:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
    print('round %s masters: %d requested pictures; %d already in art/prod, %d %s, %d not painted yet (stand-ins at pack '
          'time with --standins)%s' % (rnd[1:], len(want), same, len(todo), 'to copy' if check else
                                       'copied from art/out/%s_*' % rnd, len(missing),
                                       (', %d of the wrong size' % len(bad)) if bad else ''))
    for x in dup[:20]:
        print('  rendered twice with different bytes (the newer taken): ' + x)
    for x in bad:
        print('  WRONG SIZE (not copied): ' + x)
    if missing:
        print('  not painted: ' + ' '.join(missing[:60]) + (' ...' if len(missing) > 60 else ''))
    return 1 if bad or (check and todo) else 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] == 'status':
        cmd_status(a[1:])
    elif a[0] == 'promote':
        sys.exit(cmd_promote(a[1:]))
    elif a[0] == 'render':
        sys.exit(cmd_render(a[1:]) or 0)        # exit code 1 when a scene failed twice
    elif a[0] == 'collisions':
        sys.exit(cmd_collisions(a[1:]))
    elif a[0] == 'pack':
        sys.exit(cmd_pack(a[1]) or 0)           # exit code 1 when a master could not be packed
    elif a[0] == 'sheets':
        cmd_sheets()
    elif a[0] == 'crop':
        cmd_crop(a[1:])
    else:
        print(__doc__)
