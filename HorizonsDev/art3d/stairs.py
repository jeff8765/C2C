# -*- coding: utf-8 -*-
"""stairs - a measuring staircase for heights in the real game: how high does the engine draw roads, ground, improvements?

    python stairs.py put          the three thaw fields of Mars become eight coloured steps each (LIVE folder only)
    ... picture run with FEATURE_HZ_THAW_FIELDS (varieties 3) and whatever is to be measured on the same plots ...
    python install_v2.py install hz_ft_mars          puts the real covers back (and removes the texture of the steps)

Always chain the two with ';' so that the real covers come back whatever happens:
    python stairs.py put && bash ../bench/art_look.sh RUN stairs; python install_v2.py install hz_ft_mars

Steps: columns of 25 units from west to east, y -60 .. 60, opaque, writing depth. Height above the ground in the middle of the plot (the
engine lifts features by 6 units, k_ground.LIFT) = colour:
    0.2 red   0.5 orange   0.8 yellow   1.1 green   1.4 cyan   1.7 blue   2.0 violet   2.3 white
What lies higher than a step is seen on it, what lies lower is hidden. Flat plots rise up to 2 units at their edge: trust the middle.
RESULT (run v2cal1, 2026-12-23): every step hides roads and rails (they lie on the ground) and also the maglev, whose lanes and stations stand 19
to 28 units above it: roads leave no depth behind, so no height puts a picture under them and no raised road shows on one.

    python stairs.py order        the second question: do roads show over a picture that is drawn UNSORTED and writes no depth? Changes the
                                  flags of some ground pictures (LIVE folder only), see ORDER_TEST; way back = install_v2.py install <names>
RESULT (run v2ord1, 2026-12-23): no. Roads and rivers are drawn in a pass of their own BEFORE improvements and features; whatever comes
later covers them, whatever its flags are and whichever thing was placed first. (What was done about it on Venus: scenes_v2/hz_ft_venus_roads.py, installed by roads_install.py.)

    python stairs.py layout       the third question: can the plot layout file (CIV4PlotLSystem.xml) lay a ground picture UNDER the roads, as
                                  it does for the crops of the original farm? Several kinds side by side, see LAYOUT_TEST
                                  (LIVE models and LIVE layout file only)
    python stairs.py layout_back  puts the real layout file back (from final/strata); then install_v2.py install <names>
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
LIVE = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'Assets', 'art', 'Terrain', 'Horizons', 'hz_ft_mars')
COL = {0.2: (225, 30, 30), 0.5: (240, 140, 20), 0.8: (240, 225, 30), 1.1: (40, 190, 50), 1.4: (30, 210, 220), 1.7: (40, 70, 230),
       2.0: (150, 50, 200), 2.3: (245, 245, 245)}
ORDER = [(0.2, 0.5, 0.8, 1.1, 1.4, 1.7, 2.0, 2.3), (1.4, 1.7, 2.0, 2.3, 0.2, 0.5, 0.8, 1.1), (2.3, 2.0, 1.7, 0.5, 0.8, 1.4, 1.1, 0.2)]


# folder, model, kind of its part 'ground'. Two kinds and an unchanged one side by side where a cover has three varieties
ORDER_TEST = [('hz_impr_steppe_farmstead', 'hz_impr_steppe_farmstead', 'under'), ('hz_impr_open_sky_fields', 'hz_impr_open_sky_fields', 'under_cut'),
              ('hz_impr_open_air_township', 'hz_impr_open_air_township', 'under'), ('hz_impr_boreal_woodland', 'hz_impr_boreal_woodland', 'under'),
              ('hz_ft_mars', 'hz_ft_thaw_fields', 'under'), ('hz_ft_mars', 'hz_ft_thaw_fields_v1', 'under_cut'),
              ('hz_ft_moon', 'hz_ft_lunar_heath', 'under'), ('hz_ft_moon', 'hz_ft_lunar_heath_v1', 'under'), ('hz_ft_moon', 'hz_ft_lunar_heath_v2', 'under'),
              ('hz_ft_venus', 'hz_ft_carbon_snowfields', 'under_cut'), ('hz_ft_venus', 'hz_ft_carbon_snowfields_v1', 'under')]


def order():
    import install_v2
    import nifkit
    if install_v2.running():
        sys.exit('Civ4BeyondSword.exe is running: nothing was changed')
    for d, m, kind in ORDER_TEST:
        p = os.path.join(os.path.dirname(LIVE), d, m + '.nif')
        nifkit.rekind(p, 'ground', kind)
        nifkit.verify(p)
        print('%-32s %s' % (m, kind))
    print('back: python install_v2.py install ' + ' '.join(sorted(set(d for d, _, _ in ORDER_TEST))))


# RESULTS of three rounds in the real game (2026-12-23), entries of the plot layout file side by side:
# v2lay2: szForceContourGeometry:ground + bZMode_Ground:1 (as the shadows of the original forts and farm houses), or without bZMode_Ground, model
#   whole: roads and rivers stay hidden. The ground picture as a SECOND PIECE (szExtra) with bForceGround:1 + bZMode_Ground:1, as the crops
#   of the original farm: drawn BEFORE rivers and roads, they lie on it with their soft rims. That is the way.
# v2lay3, v2lay4: the piece needs a depth property of its own (kinds 'under', 'under_nt'); the engine then draws it level and without depth test, and it is
#   complete on flat plots and on hills at any height (0 to 3 tried), under borders, resources, units, houses. With an inherited depth property
#   grass shows through in patches. With szBatchGroup (kind 'crop') it is bent over the relief: rows follow the hill, but the painted
#   shadows leave bales, hedges and tractors, and small flecks of ground show. A mountain in front never reaches the field behind it, not even at the
#   lowest camera, so the missing depth test does no harm.
# Taken: 'under' at 1.5, no batch group -> fields.py, content/r10/engine/gfx/ground_fields.tsv. The table below is the last round's
# improvement, folder, height of the piece, kind of material, batch group, cells along a side
F = 'hz_impr_open_sky_fields'
LAYOUT_TEST = [('HZ_BOREAL_WOODLAND', F, 3.0, 'under', '', 12),
               ('HZ_TUNDRA_MEADOW', F, 1.5, 'under', '', 24),
               ('HZ_FROST_HARDY_ORCHARD', F, 0.0, 'crop', 'hz_field_a', 12),
               ('HZ_PIONEER_CRUST', F, 0.0, 'under_nt', '', 12),
               ('HZ_OPEN_SKY_FIELDS', F, 2.2, 'under', '', 12),
               ('HZ_POLDER', F, 0.0, 'under_nt', '', 12),
               ('HZ_STEPPE_FARMSTEAD', F, 0.0, 'crop', 'hz_field_a', 12),
               ('HZ_REGOLITH_GARDENS', 'hz_impr_regolith_gardens', 2.2, 'under', '', 12)]
MOD = os.path.dirname(os.path.dirname(HERE))
LAYOUT = os.path.join('Assets', 'XML', 'Buildings', 'CIV4PlotLSystem.xml')
REAL = os.path.join(MOD, 'HorizonsDev', 'final', 'strata', LAYOUT)


def split(path, field, z, kind, cells):
    """<name>_top.nif = the model without its part 'ground', <field>.nif = that part alone at height z, a grid of cells x cells"""
    import fields
    import nifkit
    top, part = fields.pieces(path, z, kind, cells)
    with open(path[:-4] + '_top.nif', 'wb') as f:
        f.write(top)
    nifkit.write(field, [part])
    for f in (path[:-4] + '_top.nif', field):
        nifkit.verify(f)


def layout():
    import xml.etree.ElementTree as ET
    import install_v2
    sys.path.insert(0, os.path.join(MOD, 'HorizonsDev', 'content', 'r10', 'engine', 'gfx'))
    from make_layer_lsystem import artref, leaf
    if install_v2.running():
        sys.exit('Civ4BeyondSword.exe is running: nothing was changed')
    live = os.path.join(MOD, LAYOUT)
    raw = open(REAL, 'rb').read()
    if open(live, 'rb').read() != raw:
        sys.exit('the live layout file is not the recorded one: nothing was changed')
    lines, prods = [], []
    for t, d, z, kind, batch, cells in LAYOUT_TEST:
        p = os.path.join(os.path.dirname(LIVE), d, d + '.nif')
        nif = 'Art/Terrain/Horizons/%s/' % d
        split(p, os.path.join(os.path.dirname(p), t.lower() + '_field.nif'), z, kind, cells)
        name = 'Leaf_HzField_%s_4x4' % t
        lines += leaf(name, artref('IMPROVEMENT_' + t, nif + d + '_top.nif', '', 0.9, scalars=['szExtra:art:%s_FIELD' % t], apply_rotation=False))
        lines += leaf('Leaf_HzField_%s_GROUND_4x4' % t, ['\t\t<ArtRef Name="art:%s_FIELD">' % t] +
                      ['\t\t\t<Attribute Class="Scalar">%s</Attribute>' % q for q in
                       ['NIF:%s%s_field.nif' % (nif, t.lower()), 'bExtraGoalOnly:1', 'bZMode_Ground:1', 'bForceGround:1'] +
                       ['szBatchGroup:' + batch] * bool(batch)] +
                      ['\t\t\t<Scale>0.9</Scale>', '\t\t</ArtRef>'], extra=True)
        lines += ['\t<LNode Name="HzField_%s_4x4">' % t, '\t\t<Width>4</Width>', '\t\t<Height>4</Height>', '\t</LNode>']
        prods += ['\t<LProduction From="PLOT_ROOT" Name="HzFieldProd_%s">' % t, '\t\t<Attribute Class="Improvement">IMPROVEMENT_%s</Attribute>' % t,
                  '\t\t<Attribute Class="Scalar">bNotBFS:1</Attribute>', '\t\t<To Name="HzField_%s_4x4">' % t, '\t\t\t<Translate>0,0</Translate>',
                  '\t\t</To>', '\t</LProduction>',
                  '\t<LProduction From="HzField_%s_4x4">' % t, '\t\t<Attribute Class="Scalar">bNotBFS:1</Attribute>', '\t\t<To Name="%s"/>' % name,
                  '\t\t<To Name="Leaf_HzField_%s_GROUND_4x4"/>' % t, '\t</LProduction>']
        print('%-24s z %.1f  %-9s %-12s %d cells' % (t, z, kind, batch, cells))
    text = raw.decode('latin-1')
    nl = '\r\n' if '\r\n' in text else '\n'
    assert text.count('</LSystemInfos>') == 1
    text = text.replace('</LSystemInfos>', nl.join(['\t<!-- TEST of art3d/stairs.py -->'] + lines + prods) + nl + '</LSystemInfos>')
    ET.fromstring(text.encode('latin-1'))
    with open(live + '.tmp', 'wb') as f:
        f.write(text.encode('latin-1'))
    os.replace(live + '.tmp', live)
    print('back: python stairs.py layout_back; python install_v2.py install ' + ' '.join(sorted(set(r[1] for r in LAYOUT_TEST))))


def layout_back():
    import shutil
    live = os.path.join(MOD, LAYOUT)
    shutil.copy2(REAL, live + '.tmp')
    os.replace(live + '.tmp', live)
    assert open(live, 'rb').read() == open(REAL, 'rb').read()
    print('the real layout file is back')


def put():
    import numpy as np
    import install_v2
    import k_ground as kg
    import meshkit as mk
    import nifkit
    import texkit as tk
    if install_v2.running():
        sys.exit('Civ4BeyondSword.exe is running: nothing was changed')
    hs = sorted(COL)
    img = np.ones((64, 256, 4), np.float32)
    for i, h in enumerate(hs):
        img[:, i * 32:(i + 1) * 32, :3] = np.array(COL[h], np.float32) / 255
    tk.save(img, os.path.join(LIVE, 'zz_stairs.dds'), 'dxt1', png=False)
    for v, order in enumerate(ORDER):
        V, F, U = [], [], []
        for i, h in enumerate(order):
            x0, x1, z, u = -100 + 25 * i, -75 + 25 * i, h - kg.LIFT, (hs.index(h) + 0.5) / 8
            n = len(V)
            V += [(x0, -60, z), (x1, -60, z), (x1, 60, z), (x0, 60, z)]
            U += [(u, 0.5)] * 4
            F += [(n, n + 1, n + 2), (n, n + 2, n + 3)]
        m = mk.Mesh(V, F, U, [(0, 0, 1)] * len(V))
        name = 'hz_ft_thaw_fields' + ('_v%d' % v if v else '')
        nifkit.write(os.path.join(LIVE, name + '.nif'), [nifkit.Part('ground', m, 'zz_stairs.dds', kind='opaque')])
        nifkit.verify(os.path.join(LIVE, name + '.nif'))
        print(name, 'steps', order)


if __name__ == '__main__':
    if sys.argv[1:] == ['put']:
        put()
    elif sys.argv[1:] in (['order'], ['layout'], ['layout_back']):
        globals()[sys.argv[1]]()
    else:
        print(__doc__)
