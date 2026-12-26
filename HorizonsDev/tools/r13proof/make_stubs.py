# -*- coding: utf-8 -*-
"""Round 13 proof (tools, 2026-12-05): STAND-IN batches DT, DM, FD (+ a map v4 stand-in) in a scratch staging root, for
the validator test and the sandbox install proof. Nothing here is round-13 content: entries are copies of live ones
renamed (TERRAIN_TUNDRA -> TERRAIN_HZ_SHELF, a KB marker -> BUILDING_HZ_MARK_ICE_AGE, a KB building -> a FD wonder).

    python tools/r13proof/make_stubs.py <staging root> [--bad]      --bad adds entries that break every R13 rule

The map stand-in (= mapfix/v3 + one comment line) goes to <staging root>/../mapfix/v4/C2C_Sol.py (the real mapfix/v4
belongs to r13-map; prove_act1_r13.py puts the stand-in into its shadow HZ).
"""
import os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(HERE))
MOD = os.path.dirname(HZ)
HEAD = "<?xml version='1.0' encoding='UTF-8'?>\n"


def blank(s):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)


def entry(path, tag, typ):
    raw = open(path, encoding='utf-8', errors='replace').read()
    b = blank(raw)
    for m in re.finditer(r'<%s>.*?</%s>' % (tag, tag), b, re.S):
        if '<Type>%s</Type>' % typ in m.group(0):
            return raw[m.start():m.end()]
    raise SystemExit('%s not found in %s' % (typ, path))


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='latin-1', newline='\n') as f:
        f.write(text)


def main(root, bad=False):
    if os.path.isdir(root):
        shutil.rmtree(root)
    md = lambda b: os.path.join(root, b, 'Modules', 'Horizons')
    td = lambda b: os.path.join(root, b, 'XML', 'GameText', 'Modules', 'Horizons')
    # ---- DT: the shelf terrain + art define, the Ice Age marker, one question trigger, texts, Python, payload
    ter = entry(os.path.join(MOD, 'Assets', 'XML', 'Terrain', 'CIV4TerrainInfos.xml'), 'TerrainInfo', 'TERRAIN_TUNDRA')
    ter = ter.replace('TERRAIN_TUNDRA', 'TERRAIN_HZ_SHELF').replace('ART_DEF_TERRAIN_TUNDRA', 'ART_DEF_TERRAIN_HZ_SHELF')
    put(os.path.join(md('DT'), 'Horizons_DT_CIV4TerrainInfos.xml'), HEAD +
        '<Civ4TerrainInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">\n\t<TerrainInfos>\n\t\t' + ter +
        '\n\t</TerrainInfos>\n</Civ4TerrainInfos>\n')
    art = entry(os.path.join(MOD, 'Assets', 'XML', 'Art', 'CIV4ArtDefines_Terrain.xml'), 'TerrainArtInfo', 'ART_DEF_TERRAIN_TUNDRA')
    art = art.replace('ART_DEF_TERRAIN_TUNDRA', 'ART_DEF_TERRAIN_HZ_SHELF')
    put(os.path.join(md('DT'), 'Horizons_DT_CIV4ArtDefines_Terrain.xml'), HEAD +
        '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\XML\\Schema\\Caveman2Cosmos.xsd">\n'
        '\t<TerrainArtInfos>\n\t\t' + art + '\n\t</TerrainArtInfos>\n</Civ4ArtDefines>\n')
    kb = os.path.join(HZ, 'staging', 'KB', 'Modules', 'Horizons', 'Horizons_KB_CIV4BuildingInfos.xml')
    kbraw = blank(open(kb, encoding='utf-8', errors='replace').read())
    mk = re.search(r'<Type>(BUILDING_HZ_MARK_[A-Z0-9_]+)</Type>', kbraw).group(1)
    mark = entry(kb, 'BuildingInfo', mk).replace(mk, 'BUILDING_HZ_MARK_ICE_AGE')
    put(os.path.join(md('DT'), 'Horizons_DT_CIV4BuildingInfos.xml'), HEAD +
        '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">\n\t<BuildingInfos>\n\t\t' + mark +
        '\n\t</BuildingInfos>\n</Civ4BuildingInfos>\n')
    put(os.path.join(td('DT'), 'Horizons_DT_CIV4GameText.xml'), HEAD + '<Civ4GameText xmlns="http://www.firaxis.com">\n' +
        ''.join('\t<TEXT>\n\t\t<Tag>%s</Tag>\n\t\t<English>%s</English>\n\t</TEXT>\n' % kv for kv in (
            ('TXT_KEY_TERRAIN_HZ_SHELF', 'Shelf Plain'), ('TXT_KEY_TERRAIN_HZ_SHELF_PEDIA', 'Stand-in text of the tools proof.'))) +
        '</Civ4GameText>\n')
    py = os.path.join(root, 'DT', 'Python')
    put(os.path.join(py, 'Contrib', 'HzDeepTime.py'), '# stand-in of the tools proof (round 13)\nimport HzDeepTimeData\n'
        'def canDo(argsList):\n\treturn False\n')
    put(os.path.join(py, 'Contrib', 'HzDeepTimeData.py'), '# stand-in of the tools proof (round 13)\nSTATES = ()\n')
    put(os.path.join(py, 'wrappers_DT.py'), '# horizons-deeptime begin - Deep Time (round 13, batch DT): stand-in of the tools proof\n'
        'def hzDeepTimeCanDo(argsList):\n\ttry:\n\t\timport HzDeepTime\n\texcept:\n\t\treturn False\n'
        '\treturn HzDeepTime.canDo(argsList)\n# horizons-deeptime end\n')
    put(os.path.join(py, 'patch_init_DT.md'), '# DT init line (stand-in)\n\n```\n\t<!-- horizons-deeptime begin - Deep Time '
        '(round 13, batch DT) -->\n\t<events module="HzDeepTime"/>\n\t<!-- horizons-deeptime end -->\n```\n')
    put(os.path.join(py, 'patch_history_DT.md'), '# DT World tab (stand-in)\n\n```file\nAssets/Python/Contrib/HzHistory.py\n'
        '```\n\n```anchor\n\tdef drawTabs(self):\n```\n\n```insert-before\n\t# horizons-deeptime begin - the World tab '
        '(stand-in)\n\tdef hzDeepTimeWorldTab(self):\n\t\treturn None\n\t# horizons-deeptime end\n```\n')
    # ---- DM: the rules module (the map stand-in goes to mapfix/v4 of the proof)
    put(os.path.join(root, 'DM', 'Python', 'Contrib', 'HzDeepTimeRules.py'), '# stand-in of the tools proof (round 13)\n'
        'def coldShift(f):\n\treturn 0\n')
    mf = os.path.join(os.path.dirname(os.path.abspath(root)), 'mapfix')
    os.makedirs(os.path.join(mf, 'v4'), exist_ok=True)      # (v4 only: a proof links the real v3 beside it)
    with open(os.path.join(mf, 'v4', 'C2C_Sol.py'), 'wb') as f:
        f.write(open(os.path.join(HZ, 'mapfix', 'v3', 'C2C_Sol.py'), 'rb').read() + b'\n# round 13 tools proof: v4 stand-in\n')
    # ---- FD: one Ice-Age-gated building (a KB building renamed; its gate added)
    bt = [t for t in re.findall(r'<Type>(BUILDING_HZ_[A-Z0-9_]+)</Type>', kbraw) if '_MARK_' not in t][0]
    b = entry(kb, 'BuildingInfo', bt).replace(bt, 'BUILDING_HZ_FD_STANDIN')
    if '<PrereqInCityBuildings>' in b:
        b = re.sub(r'<PrereqInCityBuildings>.*?</PrereqInCityBuildings>',
                   '<PrereqInCityBuildings>\n\t\t\t\t<BuildingType>%s</BuildingType>\n\t\t\t</PrereqInCityBuildings>'
                   % 'BUILDING_HZ_MARK_ICE_AGE', b, flags=re.S)
    else:
        raise SystemExit('the KB building %s has no PrereqInCityBuildings to re-use' % bt)
    extra = ''
    if bad:
        extra = '\n\t\t' + entry(kb, 'BuildingInfo', bt).replace(bt, 'BUILDING_HZ_FD_UNGATED')
    put(os.path.join(md('FD'), 'Horizons_FD_CIV4BuildingInfos.xml'), HEAD +
        '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">\n\t<BuildingInfos>\n\t\t' + b +
        extra + '\n\t</BuildingInfos>\n</Civ4BuildingInfos>\n')
    tk = re.findall(r'<(?:Description|Civilopedia|Help|Strategy)>(TXT_KEY_[A-Z0-9_]+)<', b + extra)
    put(os.path.join(td('FD'), 'Horizons_FD_CIV4GameText.xml'), HEAD + '<Civ4GameText xmlns="http://www.firaxis.com">\n' +
        ''.join('\t<TEXT>\n\t\t<Tag>%s</Tag>\n\t\t<English>Stand-in %d</English>\n\t</TEXT>\n' % (k, i) for i, k in enumerate(sorted(set(tk)))) +
        ('\t<TEXT>\n\t\t<Tag>TXT_KEY_HZ_FD_BAD</Tag>\n\t\t<English>Fifty % caf\xe9 Doggerland</English>\n\t</TEXT>\n' if bad else '') +
        '</Civ4GameText>\n')
    # ---- YA: one building gated by a SEEN marker (AND list); with --bad one whose OR list mixes an epoch marker with
    #      an ordinary building (the gate would open without the marker)
    ya = b.replace('BUILDING_HZ_FD_STANDIN', 'BUILDING_HZ_YA_STANDIN').replace('BUILDING_HZ_MARK_ICE_AGE', 'BUILDING_HZ_MARK_SEEN_L4')
    if bad:
        yb = b.replace('BUILDING_HZ_FD_STANDIN', 'BUILDING_HZ_YA_MIXED_OR')
        yb = re.sub(r'<PrereqInCityBuildings>.*?</PrereqInCityBuildings>',
                    '<PrereqOrBuildings>\n\t\t\t\t<BuildingType>BUILDING_HZ_MARK_EPOCH_L4</BuildingType>\n\t\t\t\t'
                    '<BuildingType>BUILDING_PALACE</BuildingType>\n\t\t\t</PrereqOrBuildings>', yb, flags=re.S)
        ya += '\n\t\t' + yb
    put(os.path.join(md('YA'), 'Horizons_YA_CIV4BuildingInfos.xml'), HEAD +
        '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">\n\t<BuildingInfos>\n\t\t' + ya +
        '\n\t</BuildingInfos>\n</Civ4BuildingInfos>\n')
    if bad:
        # a trigger with a plot condition and no PythonCanDo; a pack file DT imports from DM; a taken story shift
        put(os.path.join(md('FD'), 'Horizons_FD_CIV4EventTriggerInfos.xml'), HEAD +
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">\n\t<EventTriggerInfos>\n'
            '\t\t<EventTriggerInfo>\n\t\t\t<Type>EVENTTRIGGER_HZ_FD_BAD</Type>\n\t\t\t<bPickPlot>1</bPickPlot>\n'
            '\t\t\t<TerrainsRequired>\n\t\t\t\t<TerrainType>TERRAIN_HZ_SHELF</TerrainType>\n\t\t\t</TerrainsRequired>\n'
            '\t\t</EventTriggerInfo>\n\t</EventTriggerInfos>\n</Civ4EventTriggerInfos>\n')
        with open(os.path.join(py, 'Contrib', 'HzDeepTime.py'), 'a') as f:
            f.write('import HzDeepTimeRules\nSTORY_SHIFT = 3\n')
    print('stand-ins written: %s (DT DM FD YA%s); map stand-ins in %s' % (root, ', with --bad entries' if bad else '', mf))


if __name__ == '__main__':
    main(sys.argv[1], '--bad' in sys.argv)
