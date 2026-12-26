# -*- coding: utf-8 -*-
"""pack_models - put the finished landmark models of round 6 into the staging batches AN (Earth) and AS (space).

    python art3d/pack_models.py              every out/hz_nw_<name>/ that passes nifkit.verify (+ its textures and
                                             button) is copied to staging/<AN|AS>/Assets/art/Terrain/Horizons/
                                             hz_nw_<name>/; Horizons_<AN|AS>_CIV4ArtDefines_Feature.xml is written with
                                             one entry per wonder of the batch; a wonder without a good model gets its
                                             FALLBACK entry (an existing, proven model of the mod), so the batch is
                                             always installable
    python art3d/pack_models.py --fallback   every wonder on its fallback model (the safety net)
    python art3d/pack_models.py --status     table of all wonders: model present / verified, triangles, textures,
                                             bytes, previews; nothing is written
    python art3d/pack_models.py --only AN    (or AS) one batch; bare batch codes work too: --fallback AN AS
    python art3d/pack_models.py --check      one line per wonder: "AN GRAND_CANYON model" / "fallback uluru" /
                                             "missing" (no model and no fallback chosen); writes nothing, exit 0

Buttons (decision 2026-11-13): Button and VarietyButton of every entry - new model or fallback - point at the painted
icon Art/Interface/Buttons/Horizons/hz_nw_<name>.dds, which build_art.py packs (r6-tools uses the model's render
out/hz_nw_<name>/hz_nw_<name>_button.png as stand-in when no icon is painted). No button file is copied into the
staging art folders. Exit code 1 on any failure (missing fallback, schema error).

The wonder lists come from the staged FeatureInfos (staging/<B>/Modules/Horizons/Horizons_<B>_CIV4FeatureInfos.xml,
Types FEATURE_PLATY_HZ_NW_<NAME>) when they exist, else from the AN / AS tables of content/ROUND6_GUIDE.md.
Per-model settings: optional out/hz_nw_<name>/meta.json, e.g. {"fScale": 1.0, "fallback": true} ("fallback": true
forces the fallback for that one wonder). The art folder of the batch is rebuilt from scratch on every run, so it
always mirrors what the art define file says. Art-define files are checked against Caveman2Cosmos.xsd before they
are written. tools/integrate.py and tools/assemble.py are not touched (gather picks up staging/<B>/Assets/art).
"""
import io
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEV = os.path.dirname(HERE)
MOD = os.path.dirname(DEV)
sys.path.insert(0, HERE)
import nifkit  # noqa: E402
import terrains  # noqa: E402  (fetch: finds art the way the game does - loose files, FPKs)
import texkit  # noqa: E402

GUIDE = os.path.join(DEV, 'content', 'ROUND6_GUIDE.md')
OUT = os.path.join(HERE, 'out')
BATCHES = ('AN', 'AS')

# Fallback: the closest EXISTING model of the mod that the game already draws (path as in the live art defines) and
# a scale that makes it fill about one plot. Paths are checked to exist (loose or in an FPK) on every run.
NW = 'Art/Terrain/Natural_Wonders/'
FALLBACK_MODELS = {
    'everest': (NW + 'Everest/peak_single.nif', 1.4),            # 239 x 246, peak 114
    'fuji': (NW + 'Fuji/Fuji.nif', 6.0),                         # 164 x 156, h 42, snow cone
    'kilimanjaro': (NW + 'kilimanjaro/kilimanjaro.nif', 6.0),     # 217 x 215, h 57
    'uluru': (NW + 'Uluru/Uluru.nif', 4.0),                       # 152 x 102, h 17, red monolith
    'devils_table': (NW + "Devil's_Table/table.nif", 0.2),        # 74 x 74, h 94, tower / butte
    'basalt': (NW + 'Basalt/varhany.nif', 2.0),                   # 84 x 75, h 57, columns
    'victoria_falls': (NW + 'Victoria_Falls/falls03.nif', 0.7),   # waterfall
    'sugarloaf': (NW + 'Sugarloaf_Mountain/Sugarloaf.nif', 0.002),  # sea rock (water)
    'nukuoro': (NW + 'Nukuoro/atolus.nif', 0.8),                  # ring under water (water)
    'krakatoa': (NW + 'Krakatoa/sopka7.nif', 0.7),                # volcanic island, lava, smoke
    'barringer': (NW + 'Barringer_Crater/Barringer_Crater.nif', 1.0),   # crater rim, flat
    'ngorongoro': (NW + 'Ngorongoro/ngorongoro.nif', 1.0),        # caldera
    'dead_sea': (NW + 'Dead_Sea/mrtvemore.nif', 1.5),             # flat oval (salt water)
    'pamukkale': (NW + 'Pamukkale/pamukkale.nif', 3.4),           # white terraces
    'sinai': (NW + 'Sinai/pousthora.nif', 4.0),                   # desert ridges
    'pravcicka': (NW + 'Pravcicka_Brana/Brana.nif', 4.0),         # sandstone arch
    'sopka': (NW + 'sopka/sopka3new.nif', 2.5),                   # round hill
    'auyantepui': (NW + 'Auyantepui/tepui_autana.nif', 1.5),      # table mountain
    'lunar_crater': ('Art/Terrain/Features/LunarCrater/crater.nif', 6.0),       # as FEATURE_CRATER_LARGE
    'icepack': ('Art/Terrain/Features/IcePack/Ice15_01.nif', 1.0),              # as FEATURE_SEDNOID's full piece
    'asteroids': ('Art/Terrain/Features/Asteroids/Asteroids_15_01.nif', 1.0),   # as FEATURE_ASTEROIDS' full piece
    'dark_rock': ('Art/Terrain/Features/rockforms_dark/rockform1.nif', 1.0),    # as FEATURE_SMALL_MOON
    'forest': ('Art/Terrain/Features/TreeLeafy/Leafy15_01.nif', 1.0),           # a full leafy forest piece
}
FALLBACK = {
    # AN
    'GRAND_CANYON': 'uluru', 'MONUMENT_VALLEY': 'devils_table', 'BEAR_LODGE': 'basalt', 'GIANT_SEQUOIAS': 'forest',
    'GREAT_GEYSIR': 'pamukkale', 'TORRES_DEL_PAINE': 'everest', 'SALAR_DE_UYUNI': 'dead_sea',
    'IGUAZU_FALLS': 'victoria_falls', 'PERITO_MORENO': 'icepack', 'GALAPAGOS': 'krakatoa', 'MATTERHORN': 'everest',
    'MAELSTROM': 'nukuoro', 'CAPPADOCIA': 'pravcicka', 'TSINGY': 'basalt', 'RICHAT': 'barringer', 'DALLOL': 'pamukkale',
    'SOSSUSVLEI': 'sinai', 'BAOBABS': 'forest', 'ZHANGJIAJIE': 'devils_table', 'ZHANGYE_DANXIA': 'sinai',
    'KAILASH': 'fuji', 'HA_LONG_BAY': 'sugarloaf', 'CHOCOLATE_HILLS': 'sopka', 'HEAVEN_LAKE': 'ngorongoro',
    'BUNGLE_BUNGLE': 'uluru', 'TWELVE_APOSTLES': 'sugarloaf', 'EREBUS': 'kilimanjaro', 'GREAT_BLUE_HOLE': 'nukuoro',
    # AS
    'TYCHO': 'lunar_crater', 'SHACKLETON': 'lunar_crater', 'CALORIS': 'lunar_crater', 'MAXWELL_MONTES': 'everest',
    'OLYMPUS_MONS': 'kilimanjaro', 'VALLES_MARINERIS': 'uluru', 'GREAT_RED_SPOT': 'dead_sea', 'LOKI_PATERA': 'krakatoa',
    'CONAMARA_CHAOS': 'icepack', 'VALHALLA': 'lunar_crater', 'SATURN_HEXAGON': 'dead_sea', 'SHANGRI_LA': 'sinai',
    'TIGER_STRIPES': 'icepack', 'WUNDA': 'lunar_crater', 'GREAT_DARK_SPOT': 'dead_sea', 'TRITON_GEYSERS': 'pamukkale',
    'HALLEY': 'asteroids', 'ARROKOTH': 'dark_rock',
}

HEAD = ('<?xml version="1.0" encoding="iso-8859-1"?>\n'
        '<!-- Horizons round 6 (Atlas), batch %s: natural-wonder art defines. GENERATED by HorizonsDev/art3d/pack_models.py '
        '- do not edit. Header and element order as in Assets/XML/Art/CIV4ArtDefines_Feature.xml. New models are built in '
        'world units (plot = 180, fScale 1); FALLBACK entries point at an existing model of the mod. -->\n'
        '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">\n'
        '\t<FeatureArtInfos>\n')


def wonders():
    """{'AN': [NAME, ...], 'AS': [...]} from the staged FeatureInfos when present, else from the guide's tables."""
    out = {}
    for b in BATCHES:
        p = os.path.join(DEV, 'staging', b, 'Modules', 'Horizons', 'Horizons_%s_CIV4FeatureInfos.xml' % b)
        if os.path.exists(p):
            s = re.sub(r'<!--.*?-->', '', open(p, encoding='utf-8', errors='replace').read(), flags=re.S)
            names = re.findall(r'<Type>FEATURE_PLATY_HZ_NW_([A-Z0-9_]+)</Type>', s)
            if names:
                out[b] = (names, 'staged FeatureInfos')
                continue
        out[b] = (_guide_table(b), 'ROUND6_GUIDE.md')
    return out


def _guide_table(b):
    s = open(GUIDE, encoding='utf-8').read()
    m = re.search(r'^### %s - .*?$(.*?)(?=^### )' % b, s, re.S | re.M)
    return re.findall(r'^\| ([A-Z][A-Z0-9_]+) \|', m.group(1), re.M) if m else []


def _art_buttons():
    """ModelFile (lower case) -> (Button, bAnimated) of the live art define that uses it (core + Pepper2000)."""
    res = {}
    for p in (os.path.join(MOD, 'Assets', 'XML', 'Art', 'CIV4ArtDefines_Feature.xml'),
              os.path.join(MOD, 'Assets', 'Modules', 'Pepper2000', 'P2K_CIV4ArtDefines_Feature.xml')):
        s = re.sub(r'<!--.*?-->', '', open(p, encoding='utf-8', errors='replace').read(), flags=re.S)
        for e in re.findall(r'<FeatureArtInfo>(.*?)</FeatureArtInfo>', s, re.S):
            btn = re.search(r'<Button>([^<]*)</Button>', e)
            anim = re.search(r'<bAnimated>([^<]*)</bAnimated>', e)
            for mf in re.findall(r'<ModelFile>([^<]*)</ModelFile>', e):
                for one in mf.split():
                    res.setdefault(one.lower(), (btn.group(1).strip() if btn else None, anim.group(1).strip() if anim else '0'))
    return res


def fallback_entry(name, buttons):
    key = FALLBACK[name]
    model, scale = FALLBACK_MODELS[key]
    if terrains.fetch(model)[0] is None:
        raise SystemExit('fallback model %s for %s does not exist' % (model, name))
    btn, anim = buttons.get(model.lower(), (None, '0'))
    if not btn or (',' not in btn and terrains.fetch(btn)[0] is None):
        btn = 'Art/Terrain/Natural_Wonders/Everest/button.dds'
    return dict(model=model, scale=scale, button=btn, fallback=key, animated=anim)


def model_state(name):
    art = 'hz_nw_' + name.lower()
    d = os.path.join(OUT, art)
    st = dict(art=art, dir=d, present=os.path.exists(os.path.join(d, art + '.nif')), verified=False, tris=0,
              textures=[], bytes=0, preview=os.path.exists(os.path.join(d, art + '_preview.png')),
              button=os.path.exists(os.path.join(d, art + '_button.dds')), meta={}, problem='')
    if os.path.exists(os.path.join(d, 'meta.json')):
        st['meta'] = json.load(open(os.path.join(d, 'meta.json')))
    if not st['present']:
        st['problem'] = 'no model yet'
        return st
    try:
        r = nifkit.verify(os.path.join(d, art + '.nif'))
        st['tris'] = r['tris']
        st['textures'] = sorted(r['textures'])
        for t in st['textures']:
            texkit.verify_dds(nifkit.find_texture(os.path.join(d, art + '.nif'), t))
        st['bytes'] = sum(os.path.getsize(os.path.join(d, f)) for f in [art + '.nif'] + st['textures'])
        st['verified'] = True
    except (AssertionError, Exception) as e:  # noqa: BLE001
        st['problem'] = str(e).replace('\n', ' ')[:200]
    return st


def icon(name):
    """The painted icon every feature art define points at (packed by build_art.py)."""
    return 'Art/Interface/Buttons/Horizons/hz_nw_%s.dds' % name.lower()


def check():
    lists = wonders()
    for b in BATCHES:
        names, src = lists[b]
        for name in names:
            st = model_state(name)
            if st['verified'] and not st['meta'].get('fallback'):
                print('%s %s model' % (b, name))
            elif name in FALLBACK:
                print('%s %s fallback %s' % (b, name, FALLBACK[name]))
            else:
                print('%s %s missing' % (b, name))


def entry_xml(name, model, scale, button, animated='0'):
    return ('\t\t<FeatureArtInfo>\n'
            '\t\t\t<Type>ART_DEF_FEATURE_HZ_NW_%s</Type>\n'
            '\t\t\t<bAnimated>' + animated + '</bAnimated>\n'
            '\t\t\t<bRiverArt>0</bRiverArt>\n'
            '\t\t\t<TileArtType>TILE_ART_TYPE_NONE</TileArtType>\n'
            '\t\t\t<LightType>LIGHT_TYPE_SUN</LightType>\n'
            '\t\t\t<fScale>%s</fScale>\n'
            '\t\t\t<fInterfaceScale>1.0</fInterfaceScale>\n'
            '\t\t\t<Button>%s</Button>\n'
            '\t\t\t<FeatureVariety>\n'
            '\t\t\t\t<FeatureArtPieces>\n'
            '\t\t\t\t\t<FeatureArtPiece>\n'
            '\t\t\t\t\t\t<ModelFile>%s</ModelFile>\n'
            '\t\t\t\t\t\t<Connections />\n'
            '\t\t\t\t\t</FeatureArtPiece>\n'
            '\t\t\t\t</FeatureArtPieces>\n'
            '\t\t\t\t<FeatureDummyNodes />\n'
            '\t\t\t\t<bGenerateRotations>0</bGenerateRotations>\n'
            '\t\t\t\t<VarietyButton>%s</VarietyButton>\n'
            '\t\t\t</FeatureVariety>\n'
            '\t\t</FeatureArtInfo>\n') % (name, ('%g' % scale) if scale != int(scale) else '%.1f' % scale, button, model, button)


def _validate(text):
    from lxml import etree
    xsd = etree.XMLSchema(etree.parse(os.path.join(MOD, 'Assets', 'XML', 'Schema', 'Caveman2Cosmos.xsd')))
    doc = etree.fromstring(text.encode('iso-8859-1'))
    if not xsd.validate(doc):
        raise SystemExit('art define does not validate: %s' % [str(e) for e in xsd.error_log][:5])


def pack(force_fallback=False, only=None):
    buttons = _art_buttons()
    lists = wonders()
    summary = []
    for b in BATCHES:
        if only and b != only:
            continue
        names, src = lists[b]
        if not names:
            print('%s: no wonders found (%s) - skipped' % (b, src))
            continue
        art_root = os.path.join(DEV, 'staging', b, 'Assets', 'art', 'Terrain', 'Horizons')
        if os.path.isdir(art_root):
            shutil.rmtree(art_root)
        parts = [HEAD % b]
        n_new = n_fb = 0
        for name in names:
            if name not in FALLBACK:
                raise SystemExit('%s: no fallback chosen for %s - add it to FALLBACK in pack_models.py' % (b, name))
            st = model_state(name)
            use_new = st['verified'] and not force_fallback and not st['meta'].get('fallback')
            if use_new:
                art = st['art']
                dst = os.path.join(art_root, art)
                os.makedirs(dst)
                for f in [art + '.nif'] + st['textures']:
                    shutil.copy2(os.path.join(st['dir'], f), os.path.join(dst, f))
                nifkit.verify(os.path.join(dst, art + '.nif'))
                path = 'Art/Terrain/Horizons/%s/' % art
                parts.append(entry_xml(name, path + art + '.nif', float(st['meta'].get('fScale', 1.0)), icon(name)))
                n_new += 1
                summary.append((b, name, 'NEW', '%s, %d tris' % (art, st['tris'])))
            else:
                fb = fallback_entry(name, buttons)
                parts.append(entry_xml(name, fb['model'], fb['scale'], icon(name), fb['animated']))
                n_fb += 1
                why = 'forced' if force_fallback or st['meta'].get('fallback') else st['problem']
                summary.append((b, name, 'fallback', '%s (%s) - %s' % (fb['fallback'], fb['model'].split('/')[-1], why)))
        parts.append('\t</FeatureArtInfos>\n</Civ4ArtDefines>\n')
        text = ''.join(parts)
        _validate(text)
        mdir = os.path.join(DEV, 'staging', b, 'Modules', 'Horizons')
        os.makedirs(mdir, exist_ok=True)
        p = os.path.join(mdir, 'Horizons_%s_CIV4ArtDefines_Feature.xml' % b)
        io.open(p, 'w', encoding='iso-8859-1', newline='\n').write(text)
        print('%s: %d wonders (%s): %d new models, %d fallbacks -> %s (schema-valid)' % (b, len(names), src, n_new, n_fb, os.path.relpath(p, DEV)))
    for row in summary:
        print('  %s %-18s %-8s %s' % row)
    return summary


def status():
    lists = wonders()
    print('| batch | wonder | model | verified | triangles | textures | bytes | preview | note |')
    print('|---|---|---|---|---|---|---|---|---|')
    for b in BATCHES:
        names, src = lists[b]
        for name in names:
            st = model_state(name)
            print('| %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
                b, name, 'yes' if st['present'] else '-', 'yes' if st['verified'] else '-', st['tris'] or '-',
                ', '.join(st['textures']) or '-', st['bytes'] or '-', 'yes' if st['preview'] else '-',
                (st['problem'] if not st['verified'] else '') + (' meta %s' % st['meta'] if st['meta'] else '') +
                ('' if st['verified'] else ' -> fallback %s' % FALLBACK.get(name, '(none!)'))))
        print('| %s | (%d wonders from %s) | | | | | | | |' % (b, len(names), src))


if __name__ == '__main__':
    a = sys.argv[1:]
    codes = [x.upper() for x in a if x.upper() in BATCHES]
    only = codes[0] if len(codes) == 1 else None
    if '--status' in a:
        status()
    elif '--check' in a:
        check()
    else:
        try:
            pack(force_fallback='--fallback' in a, only=only)
        except SystemExit as e:
            print('pack_models FAILED: %s' % e)
            sys.exit(1)
