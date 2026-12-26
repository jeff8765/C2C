# -*- coding: ascii -*-
"""Round 10 "Strata", batch GX: writes R10\\LAYERS_R10.tsv version 2 = version 1 + the diff of CONTENT_PLAN_R10.md
section 8, with decision 24 applied over the plan where they differ (item 4: the Solar Fuel Array carries SOLAR).
Keeps version 1 as R10\\LAYERS_R10.v1.tsv (written once; never overwritten).

    python make_layers_v2.py            (re-runnable: v2 is always rebuilt from v1)

Column order of version 1 is kept (make_layer_lsystem.py reads columns by POSITION 0-7); four columns are appended:
    upgrade_to, upgrade_time, pillage_to   an edge GX ADDS to a live Type (empty = the live edges stay as they are)
    entry                                  the batch whose generator writes the merge entry (GX, or GS for the three
                                           solar Types GS retunes / re-tags)
"""
import io, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
R10 = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(R10, 'engine', 'core2'))
import make_layer_merge as M  # noqa: E402  (read-only helpers: live improvement files in load order)

V1 = os.path.join(R10, 'LAYERS_R10.v1.tsv')
V2 = os.path.join(R10, 'LAYERS_R10.tsv')
COLS = ['type', 'file', 'layer', 'home', 'family', 'carries', 'refuses', 'note',
        'upgrade_to', 'upgrade_time', 'pillage_to', 'entry']

# ---- the diff (plan section 8 + decision 24) ------------------------------------------------------------------
HOME = {'WATERMILL': 'CN', 'HYDRO_DAM': 'CN', 'ARCHEOLOGICAL_SITE': 'CN', 'FOSSIL_DIG_SITE': 'CN',
        'TIDAL_HARNESS': 'CN', 'HZ_TIDE_MILL': 'CN', 'GROUNDWATER_WELL': 'CW'}
ADD_CARRIES = {'WINDMILL': 'WIND', 'MODERN_WINDMILL': 'WIND'}
ADD_REFUSES = {'SOLAR_PANELS': 'WATER_SURFACE', 'COLONY_SOLAR_ARRAY': 'PRESERVE WATER_SURFACE',
               'SPACE_SOLAR_ARRAY': 'SPACE_COLLECTOR', 'SOLAR_CONCENTRATOR': 'SPACE_COLLECTOR',
               'HZ_MIRROR_SWARM': 'SPACE_COLLECTOR'}
EDGES = {'SEA_MILL': ('HZ_OFFSHORE_WIND_FARM', '20', ''),          # target: batch GW
         'HZ_TIDE_MILL': ('TIDAL_HARNESS', '20', ''),
         'TIDAL_HARNESS': ('', '', 'HZ_TIDE_MILL'),
         'SOLAR_PANELS': ('HZ_PHOTOVOLTAIC_PARK', '20', '')}          # written by GS (full entry)
ENTRY_GS = ('SOLAR_PANELS', 'COLONY_SOLAR_ARRAY', 'HZ_SOLAR_FUEL_ARRAY')
NOTES = {
    'WINDMILL': 'v2: carries WIND (the Shelterbelt refuses it)',
    'MODERN_WINDMILL': 'the "Wind Turbine"; refuses nothing; v2: carries WIND (the Shelterbelt refuses it)',
    'GROUNDWATER_WELL': 'carries irrigation; v2: home C -> CW (CN is the mills\' place)',
    'SEA_MILL': 'v2: upgrade edge -> HZ_OFFSHORE_WIND_FARM (batch GW), 20 turns; on deep sea it stays a Sea Mill',
    'HZ_TIDE_MILL': 'v2: upgrade edge -> TIDAL_HARNESS, 20 turns (harness valid on COAST and COAST_POLAR)',
    'TIDAL_HARNESS': 'v2: pillage edge -> HZ_TIDE_MILL (closes the family "tide")',
    'SOLAR_PANELS': 'rung 1 of the solar ladder; v2: refuses WATER_SURFACE too; entry written by GS (full overwrite)',
    'COLONY_SOLAR_ARRAY': 'v2: refuses PRESERVE WATER_SURFACE too; entry written by GS',
    'SPACE_SOLAR_ARRAY': 'v2: carries AND refuses SPACE_COLLECTOR: one collector per tile (decision 24 item 7); PENDING decision 16',
    'SOLAR_CONCENTRATOR': 'v2: one collector per tile; PENDING decision 16',
    'HZ_MIRROR_SWARM': 'v2: one collector per tile; PENDING decision 16',
}
NEW_ROWS = [  # (type, layer, home, family, carries, refuses, note)
    ('LISTENING_NODE', 'C', 'NW', 'lookout_space', '', '',
     'v2 NEW: complementary lookout of space (no acts-as-city, no ZOC); its build goes to the three space workers (GX, decision 24 item 9)'),
    ('HZ_GEOSTATIONARY_PLATFORM', 'P', '-', '', 'SPACE_COLLECTOR', '', 'v2: round 9; the tile\'s collector'),
    ('MERCURY_SOLAR_ARRAY', 'P', '-', '', 'SPACE_COLLECTOR', '', 'v2: stays primary; the tile\'s collector'),
    ('HZ_SOLAR_FUEL_ARRAY', 'P', '-', '', 'SOLAR INDUSTRY', 'SOLAR',
     'v2: decision 24 item 4 (against plan section 8): a blanket of collectors - carries SOLAR and refuses it (the conflict '
     'test is symmetric, so carrying alone would not keep the ladder off), carries INDUSTRY; retuned by GS'),
]
for t in ('WORKSHOP', 'FACTORY', 'MANUFACTURING_COMPLEX', 'GEOTHERMAL_FACTORY', 'HYDROCARBON_WELL', 'TAR_GATHERER',
          'HZ_REGOLITH_BRICKWORKS', 'COLONY_MANUFACTORY'):
    NEW_ROWS.append((t, 'P', '-', '', 'INDUSTRY', '', 'v2: Apiary, shrine, inn, hedges, Terraces, pivot refuse it'))
for t in ('PEAT_CUTTER', 'SALT_GATHERER', 'STONE_TOOLS_WORKSHOP', 'LUNAR_MINE', 'LUNAR_MINING_OUTPOST', 'MARTIAN_MINE',
          'VENUS_SURFACE_MINE', 'ASTEROID_MINE', 'COLONY_EXTRACTION_FACILITY', 'HZ_REPLICATOR_MINE', 'HZ_ICE_BOREHOLE',
          'HZ_DUNE_QUARRY'):
    NEW_ROWS.append((t, 'P', '-', '', 'MINING', '', 'v2: the mine rule'))
for t in ('DESERT_CAMP', 'WETLANDS_CAMP'):
    NEW_ROWS.append((t, 'P', '-', '', 'CROPLAND', '', 'v2: plants gathered from open ground'))
NEW_ROWS.append(('HZ_PIONEER_CRUST', 'P', '-', '', 'PASTURE', '', 'v2: living ground cover (grows into Tundra Meadow)'))
for t in ('GEOGLYPH', 'MOAI', 'MACHU_PICCHU'):
    NEW_ROWS.append((t, 'P', '-', '', 'PRESERVE', '', 'v2: heritage ground'))
for t in ('HZ_CRATER_LAKE', 'HZ_SALT_PANS'):
    NEW_ROWS.append((t, 'P', '-', '', 'WATER_SURFACE', '', 'v2: the solar family refuses it'))
for t in ('OFFSHORE_PLATFORM', 'EXTRACTION_FACILITY'):
    NEW_ROWS.append((t, 'P', '-', '', 'SEABED INDUSTRY', '', 'v2: the Artificial Reef refuses SEABED'))
NEW_ROWS.append(('SUBMERGED_TOWN', 'P', '-', '', 'SEABED SETTLEMENT', '', 'v2: the Artificial Reef refuses SEABED'))
for t in ('COLONY_HABITAT_SMALL', 'COLONY_HABITAT_MEDIUM', 'COLONY_HABITAT_LARGE', 'COLONY_HABITAT_HUGE', 'LUNAR_ARCOLOGY'):
    NEW_ROWS.append((t, 'P', '-', '', 'SETTLEMENT', '', 'v2: the Rectenna Field refuses it'))


def label(path):
    b = os.path.basename(path)
    if b == 'CIV4ImprovementInfos.xml' and os.sep + 'Terrain' + os.sep in path:
        return 'core'
    if b.startswith('P2K_'):
        return 'P2K'
    m = re.match(r'(?:zDepend_)?(Horizons_[A-Z0-9]+)_', b)
    return m.group(1) if m else b


def main():
    if not os.path.isfile(V1):
        shutil.copyfile(V2, V1)
        print('kept version 1 as %s' % V1)
    first_file = {}
    for p, lab in M.improvement_files():
        if os.path.isfile(p):
            for typ, b, raw in M.entries(p):
                first_file.setdefault(typ, label(p))
    head, rows, seen = [], [], set()
    for line in io.open(V1, encoding='utf-8').read().splitlines():
        if line.startswith('#'):
            head.append(line)
            continue
        if not line.strip():
            continue
        p = line.split('\t')
        if p[0] == 'type':
            continue
        p += [''] * (8 - len(p))
        r = dict(zip(COLS[:8], p[:8]))
        rows.append(r)
    for t, layer, home, fam, car, ref, note in NEW_ROWS:
        rows.append({'type': t, 'file': first_file.get('IMPROVEMENT_' + t, 'NOT FOUND'), 'layer': layer, 'home': home,
                     'family': fam, 'carries': car, 'refuses': ref, 'note': note})
    out_rows = []
    for r in rows:
        t = r['type']
        assert t not in seen, 'duplicate row %s' % t
        seen.add(t)
        if t in HOME:
            r['home'] = HOME[t]
        if t in ADD_CARRIES:
            r['carries'] = ' '.join(r['carries'].split() + [m for m in ADD_CARRIES[t].split() if m not in r['carries'].split()])
        if t in ADD_REFUSES:
            r['refuses'] = ' '.join(r['refuses'].split() + [m for m in ADD_REFUSES[t].split() if m not in r['refuses'].split()])
        if t in NOTES:
            r['note'] = NOTES[t]
        r['upgrade_to'], r['upgrade_time'], r['pillage_to'] = EDGES.get(t, ('', '', ''))
        r['entry'] = 'GS' if t in ENTRY_GS else 'GX'
        out_rows.append(r)
    head = [h for h in head if not h.startswith('# Round 10 "Strata" - layer and land-use table')]
    text = ['# Round 10 "Strata" - layer and land-use table of the LIVE improvements, VERSION 2 (2026-11-16, batch GX, agent',
            '# r10-wr-xs; written by content\\r10\\stage4\\r10-wr-xs\\make_layers_v2.py from LAYERS_R10.v1.tsv + plan section 8 +',
            '# decision 24). Columns 1-8 as version 1; appended: upgrade_to / upgrade_time / pillage_to = edges GX ADDS to a live',
            '# Type, entry = the batch whose generator writes the merge entry (GX, or GS for the solar Types).',
            '# home (version 2): NE / NW back corners, CN back middle (= version 1 "C"), CW / CE west / east of the centre',
            '# (decision 24 item 1), BAND front ground pieces, - = primary.'] + head
    text.append('\t'.join(COLS))
    for r in out_rows:
        text.append('\t'.join(r[c] for c in COLS))
    io.open(V2, 'w', encoding='utf-8', newline='\n').write('\n'.join(text) + '\n')
    nf = [r['type'] for r in out_rows if r['file'] == 'NOT FOUND']
    print('wrote %s: %d rows (%d complementary), NOT FOUND: %s' % (V2, len(out_rows),
          sum(1 for r in out_rows if r['layer'] == 'C'), ', '.join(nf) or 'none'))


if __name__ == '__main__':
    main()
