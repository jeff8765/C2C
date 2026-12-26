# -*- coding: utf-8 -*-
"""Write the in-game spike batch for the three sample landmarks into HorizonsDev/staging/_spike3d/.

    python art3d/make_spike.py

Layout (the staging tools' convention + the new art tree):
    staging/_spike3d/Modules/Horizons/Horizons_ZZ_CIV4FeatureInfos.xml
    staging/_spike3d/Modules/Horizons/Horizons_ZZ_CIV4ArtDefines_Feature.xml
    staging/_spike3d/XML/GameText/Modules/Horizons/Horizons_ZZ_CIV4GameText.xml
    staging/_spike3d/Assets/art/Terrain/Horizons/<name>/<name>.nif, its .dds textures, <name>_button.dds
The art comes from art3d/out/<name>/ (run the scene scripts first); every copied model is verified again in place.
"""
import io
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nifkit  # noqa: E402
import texkit  # noqa: E402

DEV = os.path.dirname(HERE)
SPIKE = os.path.join(DEV, 'staging', '_spike3d')

FEATURES = [
    # Type suffix, art folder / model name, English name, pedia text, terrains, requires flatlands
    ('HZ_TEST_CANYON', 'hz_grand_canyon', 'Test Canyon (3D spike)',
     'A test feature for the new landmark models of the Horizons pack: a canyon cut into a striped plateau, '
     'modelled on the Grand Canyon. It will be removed again after the test.',
     ['TERRAIN_DESERT', 'TERRAIN_PLAINS', 'TERRAIN_SCRUB'], True),
    ('HZ_TEST_PILLARS', 'hz_zhangjiajie', 'Test Pillars (3D spike)',
     'A test feature for the new landmark models of the Horizons pack: a field of sandstone pillars with green '
     'crowns and drifting mist, modelled on Zhangjiajie. It will be removed again after the test.',
     ['TERRAIN_GRASSLAND', 'TERRAIN_LUSH', 'TERRAIN_PLAINS'], True),
    ('HZ_TEST_REDSPOT', 'hz_great_red_spot', 'Test Storm Spot (3D spike)',
     "A test feature for the new landmark models of the Horizons pack: a flat, semi-transparent storm oval on a "
     "gas-giant plot, modelled on Jupiter's Great Red Spot. It is also allowed on desert so that it can be seen in "
     "an Earth game. It will be removed again after the test.",
     ['TERRAIN_JUPITER', 'TERRAIN_DESERT'], False),
]

FEATURE_HEAD = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<!-- Horizons round 6 (Atlas): TEMPORARY 3D spike - three test natural wonders for the new landmark '
                'models (HorizonsDev/art3d). Shape copied from the live FEATURE_PLATY_ULURU entry. Remove after the test. -->\n'
                '<Civ4FeatureInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">\n\t<FeatureInfos>\n')
ART_HEAD = ('<?xml version="1.0" encoding="iso-8859-1"?>\n'
            '<!-- Horizons round 6 (Atlas): TEMPORARY 3D spike - art defines for the three test natural wonders. Header and '
            'element order as in Assets/XML/Art/CIV4ArtDefines_Feature.xml (ART_DEF_FEATURE_ULURU). Models are built in '
            'world units (plot = 180), so fScale is 1. -->\n'
            '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">\n'
            '\t<FeatureArtInfos>\n')
TEXT_HEAD = ("<?xml version='1.0' encoding='UTF-8'?>\n"
             '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
             'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">\n')


def feature_entry(suffix, name, terrains, flat):
    t = ''.join('\t\t\t\t<TerrainBoolean>\n\t\t\t\t\t<TerrainType>%s</TerrainType>\n\t\t\t\t\t<bTerrain>1</bTerrain>\n'
                '\t\t\t\t</TerrainBoolean>\n' % x for x in terrains)
    return ('\t\t<FeatureInfo>\n'
            '\t\t\t<Type>FEATURE_PLATY_%(s)s</Type>\n'
            '\t\t\t<Description>TXT_KEY_FEATURE_%(s)s</Description>\n'
            '\t\t\t<Civilopedia>TXT_KEY_FEATURE_%(s)s_PEDIA</Civilopedia>\n'
            '\t\t\t<ArtDefineTag>ART_DEF_FEATURE_%(s)s</ArtDefineTag>\n'
            '\t\t\t<iMovement>1</iMovement>\n'
            '\t\t\t<iSeeThrough>1</iSeeThrough>\n'
            '%(flat)s'
            '\t\t\t<bNoCity>1</bNoCity>\n'
            '\t\t\t<bNoImprovement>1</bNoImprovement>\n'
            '\t\t\t<bNoBonus>1</bNoBonus>\n'
            '\t\t\t<bNukeImmune>1</bNukeImmune>\n'
            '\t\t\t<bIgnoreTerrainCulture>1</bIgnoreTerrainCulture>\n'
            '\t\t\t<TerrainBooleans>\n%(t)s\t\t\t</TerrainBooleans>\n'
            '\t\t\t<WorldSoundscapeAudioScript>ASSS_OASIS_SELECT_AMB</WorldSoundscapeAudioScript>\n'
            '\t\t</FeatureInfo>\n') % dict(s=suffix, t=t, flat='\t\t\t<bRequiresFlatlands>1</bRequiresFlatlands>\n' if flat else '')


def art_entry(suffix, name):
    p = 'Art/Terrain/Horizons/%s/' % name
    return ('\t\t<FeatureArtInfo>\n'
            '\t\t\t<Type>ART_DEF_FEATURE_%(s)s</Type>\n'
            '\t\t\t<bAnimated>0</bAnimated>\n'
            '\t\t\t<bRiverArt>0</bRiverArt>\n'
            '\t\t\t<TileArtType>TILE_ART_TYPE_NONE</TileArtType>\n'
            '\t\t\t<LightType>LIGHT_TYPE_SUN</LightType>\n'
            '\t\t\t<fScale>1.0</fScale>\n'
            '\t\t\t<fInterfaceScale>1.0</fInterfaceScale>\n'
            '\t\t\t<Button>%(p)s%(n)s_button.dds</Button>\n'
            '\t\t\t<FeatureVariety>\n'
            '\t\t\t\t<FeatureArtPieces>\n'
            '\t\t\t\t\t<FeatureArtPiece>\n'
            '\t\t\t\t\t\t<ModelFile>%(p)s%(n)s.nif</ModelFile>\n'
            '\t\t\t\t\t\t<Connections />\n'
            '\t\t\t\t\t</FeatureArtPiece>\n'
            '\t\t\t\t</FeatureArtPieces>\n'
            '\t\t\t\t<FeatureDummyNodes />\n'
            '\t\t\t\t<bGenerateRotations>0</bGenerateRotations>\n'
            '\t\t\t\t<VarietyButton>%(p)s%(n)s_button.dds</VarietyButton>\n'
            '\t\t\t</FeatureVariety>\n'
            '\t\t</FeatureArtInfo>\n') % dict(s=suffix, p=p, n=name)


def text_entry(tag, english):
    return '\t<TEXT>\n\t\t<Tag>%s</Tag>\n\t\t<English>%s</English>\n\t</TEXT>\n' % (tag, english)


def main():
    if os.path.isdir(SPIKE):
        shutil.rmtree(SPIKE)
    mdir = os.path.join(SPIKE, 'Modules', 'Horizons')
    tdir = os.path.join(SPIKE, 'XML', 'GameText', 'Modules', 'Horizons')
    os.makedirs(mdir)
    os.makedirs(tdir)
    fx, ax, tx = [FEATURE_HEAD], [ART_HEAD], [TEXT_HEAD]
    for suffix, name, eng, pedia, terrains, flat in FEATURES:
        src = os.path.join(HERE, 'out', name)
        dst = os.path.join(SPIKE, 'Assets', 'art', 'Terrain', 'Horizons', name)
        os.makedirs(dst)
        nif = os.path.join(src, name + '.nif')
        m = nifkit.load(nif)
        texs = sorted({s['props']['textures']['base'][0] for s in m['shapes']})
        for f in [name + '.nif', name + '_button.dds'] + texs:
            shutil.copy2(os.path.join(src, f), os.path.join(dst, f))
        rep = nifkit.verify(os.path.join(dst, name + '.nif'))              # textures present beside the copy
        for t in texs:
            texkit.verify_dds(os.path.join(dst, t), master=os.path.join(src, os.path.splitext(t)[0] + '.png'))
        b = texkit.dds_header(open(os.path.join(dst, name + '_button.dds'), 'rb').read(128))
        assert (b['w'], b['h']) == (64, 64), b
        print('%-20s %s: %d triangles, textures %s, button 64x64 %s -> %s' % (
            'FEATURE_PLATY_' + suffix, name, rep['tris'], texs, b['fmt'], os.path.relpath(dst, DEV)))
        fx.append(feature_entry(suffix, name, terrains, flat))
        ax.append(art_entry(suffix, name))
        tx.append(text_entry('TXT_KEY_FEATURE_' + suffix, eng))
        tx.append(text_entry('TXT_KEY_FEATURE_' + suffix + '_PEDIA', pedia))
    fx.append('\t</FeatureInfos>\n</Civ4FeatureInfos>\n')
    ax.append('\t</FeatureArtInfos>\n</Civ4ArtDefines>\n')
    tx.append('</Civ4GameText>\n')
    io.open(os.path.join(mdir, 'Horizons_ZZ_CIV4FeatureInfos.xml'), 'w', encoding='utf-8', newline='\n').write(''.join(fx))
    io.open(os.path.join(mdir, 'Horizons_ZZ_CIV4ArtDefines_Feature.xml'), 'w', encoding='iso-8859-1', newline='\n').write(''.join(ax))
    io.open(os.path.join(tdir, 'Horizons_ZZ_CIV4GameText.xml'), 'w', encoding='utf-8', newline='\n').write(''.join(tx))
    print('spike written to %s' % SPIKE)


if __name__ == '__main__':
    main()
