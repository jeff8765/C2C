# -*- coding: ascii -*-
"""Round 10 probe (ENGINE_MAP_GFX D.3): writes the TEST copy of the plot LSystem for the rebuilt8-gfxprobe run.

Reads   <mod>\\Assets\\XML\\Buildings\\CIV4PlotLSystem.xml            (read only)
Writes  HZ\\content\\r10\\engine\\probe\\stage\\Assets\\XML\\Buildings\\CIV4PlotLSystem.xml

Changes against the live file (and nothing else):
  1. bEnableLogging:0 -> 1, so Logs\\LSystem.log records every expansion (header lines 25-27 of the live file).
  2. !IMPROVEMENT_STONE_WATCHTOWER,!IMPROVEMENT_MODERN_WINDMILL appended to the generic PLOT_ROOT -> Node_12x12
     production (the first PLOT_ROOT production of the file), so a proxy that draws one of them does not expand
     the whole 12x12 grid.
  3. Two leaves + two productions before </LSystemInfos>:
       IMPROVEMENT_STONE_WATCHTOWER -> Leaf_HzLayer_NW_4x4 at Translate -4,4   (signal family home, back left)
       IMPROVEMENT_MODERN_WINDMILL  -> Leaf_HzLayer_NE_4x4 at Translate  4,4   (power family home, back right)
     Each leaf holds one goal ArtRef with bIsPartOfImprovement:1 (stops the fixed centre placement) and the NIF / KFM
     of the improvement's art define (CIV4ArtDefines_Improvement.xml), written out explicitly; no <Scale>, like the
     live Leaf_LandImprovement_4x4 ArtRefs (whether the art define's fScale applies there is one of the questions
     the pictures answer).
Run:  python -I make_probe_lsystem.py
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
LIVE = os.path.join(MOD, 'Assets', 'XML', 'Buildings', 'CIV4PlotLSystem.xml')
OUT = os.path.join(HERE, 'stage', 'Assets', 'XML', 'Buildings', 'CIV4PlotLSystem.xml')

GENERIC = ('<Attribute Class="Improvement">NO_IMPROVEMENT,IMPROVEMENT_ALL,!IMPROVEMENT_WATER_WORKED,!IMPROVEMENT_MINE,'
           '!IMPROVEMENT_SHAFT_MINE,!IMPROVEMENT_MODERN_MINE,!IMPROVEMENT_PASTURE,!IMPROVEMENT_QUARRY,'
           '!IMPROVEMENT_WHALING_BOATS,!IMPROVEMENT_WINDMILL,!IMPROVEMENT_WATERMILL,!IMPROVEMENT_FORT,'
           '!IMPROVEMENT_GEOTHERMAL_FACTORY,!IMPROVEMENT_COMMAND_BUNKER,!IMPROVEMENT_COMMAND_CENTER,'
           '!IMPROVEMENT_DESERT_WINDMILL</Attribute>')
GENERIC_NEW = GENERIC.replace('</Attribute>', ',!IMPROVEMENT_STONE_WATCHTOWER,!IMPROVEMENT_MODERN_WINDMILL</Attribute>')

LAYERS = [
    # leaf, improvement, NIF, KFM (None = the art define has none), translate
    ('Leaf_HzLayer_NW_4x4', 'IMPROVEMENT_STONE_WATCHTOWER',
     'Art/Structures/Improvements/stone_tower/watchtower_eu.blend.nif', None, '-4,4'),
    ('Leaf_HzLayer_NE_4x4', 'IMPROVEMENT_MODERN_WINDMILL',
     'Art/Structures/Improvements/WindMill/windmill_mod.nif', 'Art/Structures/Improvements/WindMill/windmill_mod.kfm', '4,4'),
]


def block(nl):
    out = ['\t<!-- Horizons round 10 probe (rebuilt8-gfxprobe), TEST COPY ONLY: visual layers in their family homes -->']
    for leaf, imp, nif, kfm, tr in LAYERS:
        out += ['\t<LNode Name="%s">' % leaf,
                '\t\t<Width>4</Width>',
                '\t\t<Height>4</Height>',
                '\t\t<Attribute Class="Scalar">bNotBFS:1</Attribute>',
                '\t\t<Attribute Class="RegionTest">0NW</Attribute>',
                '\t\t<ArtRef Name="goal:%s">' % imp,
                '\t\t\t<Attribute Class="Improvement">%s</Attribute>' % imp,
                '\t\t\t<Attribute Class="Scalar">bIsPartOfImprovement:1</Attribute>',
                '\t\t\t<Attribute Class="Scalar">bApplyRotation:1</Attribute>',
                '\t\t\t<Attribute Class="Scalar">NIF:%s</Attribute>' % nif]
        if kfm:
            out.append('\t\t\t<Attribute Class="Scalar">KFM:%s</Attribute>' % kfm)
        out += ['\t\t</ArtRef>', '\t</LNode>']
    for leaf, imp, nif, kfm, tr in LAYERS:
        out += ['\t<LProduction From="PLOT_ROOT" Name="HzLayerProd_%s">' % imp[len('IMPROVEMENT_'):],
                '\t\t<Attribute Class="Improvement">%s</Attribute>' % imp,
                '\t\t<Attribute Class="Scalar">bNotBFS:1</Attribute>',
                '\t\t<To Name="%s">' % leaf,
                '\t\t\t<Translate>%s</Translate>' % tr,
                '\t\t</To>',
                '\t</LProduction>']
    return nl.join(out) + nl


def main():
    raw = io.open(LIVE, encoding='latin-1', newline='').read()
    nl = '\r\n' if '\r\n' in raw else '\n'
    fixes = [('<Attribute Class="Scalar">bEnableLogging:0</Attribute>', '<Attribute Class="Scalar">bEnableLogging:1</Attribute>'),
             (GENERIC, GENERIC_NEW),
             ('</LSystemInfos>', block(nl) + '</LSystemInfos>')]
    for a, b in fixes:
        n = raw.count(a)
        if n != 1:
            raise SystemExit('anchor found %d times: %s' % (n, a[:80]))
        raw = raw.replace(a, b)
    if not os.path.isdir(os.path.dirname(OUT)):
        os.makedirs(os.path.dirname(OUT))
    io.open(OUT, 'w', encoding='latin-1', newline='').write(raw)
    print('wrote %s (%d bytes) from %s' % (OUT, len(raw), LIVE))


if __name__ == '__main__':
    main()
