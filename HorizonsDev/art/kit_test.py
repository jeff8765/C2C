"""Exercise every kit piece once so the look can be reviewed."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paint import *
import kit as K




def t_pyramid():
    cv = Canvas(1); K.sky(cv, 'noon', ground='#d6a857', sun=(0.78, 0.24, 0.07, '#fff1b0'))
    K.pyramid(cv, 0.30, 0.76, 0.34, 0.26, '#c79a55'); K.pyramid(cv, 0.57, 0.80, 0.70, 0.56, K.SAND, cap='#fff3c4')
    return fin(cv, 'gold', 'gold')


def t_ziggurat():
    cv = Canvas(2); K.sky(cv, 'dusk', ground='#a8763a'); K.pyramid(cv, 0.5, 0.80, 0.78, 0.5, K.ADOBE, steps=5)
    K.flame(cv, 0.5, 0.31, 0.12)
    return fin(cv, 'gold', 'gold')


def t_temple():
    cv = Canvas(3); K.sky(cv, 'day', ground='#8a9a5b', horizon=0.80); K.temple(cv)
    return fin(cv, 'gold', 'gold')


def t_dome():
    cv = Canvas(4); K.sky(cv, 'dusk', ground='#6b5a48', horizon=0.80, sun=(0.2, 0.62, 0.08, '#ffd9a0'))
    K.tower(cv, 0.16, 0.80, 0.5, 0.055, '#e8dcc0', roof='spire', roofcol=K.JADE, windows=0)
    K.tower(cv, 0.84, 0.80, 0.5, 0.055, '#e8dcc0', roof='spire', roofcol=K.JADE, windows=0)
    cv.shape(rect(0.24, 0.55, 0.76, 0.80), '#e8dcc0', bevel=0.02)
    K.dome(cv, 0.5, 0.555, 0.23, 0.25, K.JADE, ribs=6)
    return fin(cv, 'gold', 'gold')


def t_castle():
    cv = Canvas(5); K.sky(cv, 'day', ground='#5f8a4a', horizon=0.82); K.mountains(cv, 0.82, '#7a8794', n=3, height=0.3)
    K.castle(cv)
    return fin(cv, 'silver', 'silver')


def t_pagoda():
    cv = Canvas(6); K.sky(cv, 'dawn', ground='#6f8f5a', horizon=0.84); K.hills(cv, 0.72, '#5a7a8a', 0.05)
    K.pagoda(cv, 0.5, 0.84, 0.5, 4); K.tree(cv, 0.16, 0.86, 0.26, 'pine'); K.tree(cv, 0.85, 0.86, 0.22, 'pine')
    return fin(cv, 'gold', 'gold')


def t_stupa():
    cv = Canvas(7); K.sky(cv, 'jungle', ground='#4f8a4a', horizon=0.82); K.stupa(cv, 0.5, 0.82, 0.56)
    K.tree(cv, 0.14, 0.84, 0.3, 'palm'); K.tree(cv, 0.88, 0.84, 0.26, 'palm')
    return fin(cv, 'gold', 'gold')


def t_henge():
    cv = Canvas(8); K.sky(cv, 'dawn', ground='#6f8a4f', horizon=0.74, sun=(0.5, 0.66, 0.07, '#fff0c0')); K.rays(cv, 0.5, 0.66, n=9, strength=0.25)
    K.trilithon(cv, 0.24, 0.80, 0.2); K.trilithon(cv, 0.76, 0.80, 0.2); K.trilithon(cv, 0.5, 0.86, 0.3)
    return fin(cv, 'gold', 'gold')


def t_bridge():
    cv = Canvas(9); K.sky(cv, 'day', horizon=0.7); K.hills(cv, 0.6, '#6f8f5a', 0.05); K.sea(cv, '#2f7fb0', 0.74)
    K.bridge(cv, 0.04, 0.96, 0.46, 0.80, 4)
    return fin(cv, 'bronze')


def t_susp():
    cv = Canvas(10); K.sky(cv, 'dusk', horizon=0.7); K.sea(cv, '#3f5f9a', 0.72); K.suspension_bridge(cv)
    return fin(cv, 'gold', 'gold')


def t_lighthouse():
    cv = Canvas(11); K.sky(cv, 'night', horizon=0.72, clouds=0.2); K.stars(cv, 40, region=lambda x, y: y < 0.6); K.sea(cv, '#12305a', 0.74, waves=0.3)
    cv.shape(poly([(0.42, 1.0), (0.5, 0.80), (0.86, 0.78), (1.0, 0.9), (1.0, 1.0)]), '#4a4038', bevel=0.02)
    K.lighthouse(cv, 0.66, 0.80, 0.6)
    return fin(cv, 'gold', 'gold')


def t_factory():
    cv = Canvas(12); K.sky(cv, 'smog', ground='#5a5048', horizon=0.84); K.factory(cv)
    return fin(cv, 'bronze')


def t_skyline():
    cv = Canvas(13); K.sky(cv, 'night', ground='#1a2030', horizon=0.84, clouds=0.15); K.stars(cv, 30, region=lambda x, y: y < 0.4)
    K.skyline(cv, night=True)
    return fin(cv, 'steel')


def t_village():
    cv = Canvas(14); K.sky(cv, 'day', ground='#8a9a4f', horizon=0.7); K.hills(cv, 0.62, '#5f8a5a', 0.05)
    K.hut(cv, 0.3, 0.80, 0.3); K.hut(cv, 0.68, 0.86, 0.36); K.tree(cv, 0.9, 0.8, 0.28); K.tent(cv, 0.12, 0.9, 0.2)
    return fin(cv, 'bronze')


def t_arch():
    cv = Canvas(15); K.sky(cv, 'day', ground='#b8a888', horizon=0.82); K.arch(cv, 0.5, 0.82, 0.6, 0.54); K.obelisk(cv, 0.12, 0.84, 0.5); K.obelisk(cv, 0.88, 0.84, 0.5)
    return fin(cv, 'gold', 'gold')


def t_colossus():
    cv = Canvas(16); K.sky(cv, 'dawn', horizon=0.74, sun=(0.5, 0.5, 0.08, '#fff0c0')); K.sea(cv, '#2f7fb0', 0.76)
    cv.shape(rect(0.34, 0.80, 0.66, 0.92), K.STONE, bevel=0.014)
    m = union(K.figure(0.5, 0.80, 0.62), line([(0.58, 0.36), (0.70, 0.20)], 0.035))
    cv.shape(m, '#c98a4a', bevel=0.03, gloss=0.6)
    K.flame(cv, 0.71, 0.20, 0.1)
    return fin(cv, 'gold', 'gold')


def t_ring_station():
    cv = Canvas(17); K.space(cv, '#081a33', neb='#1f5d7a'); K.planet(cv, 0.32, 0.64, 0.27, 'uranus'); K.ring_station(cv, 0.70, 0.30, 0.36, tilt=-12)
    return fin(cv, 'ice')


def t_neptune():
    cv = Canvas(18); K.space(cv, '#050b2a', neb='#22308a'); K.planet(cv, 0.54, 0.56, 0.34, 'neptune'); K.planet(cv, 0.19, 0.24, 0.085, 'triton')
    return fin(cv, 'azure', 'silver')


def t_saturn():
    cv = Canvas(19); K.space(cv, '#100a24', neb='#5a3a2a'); K.planet(cv, 0.5, 0.52, 0.24, 'saturn'); K.cylinder_hab(cv, 0.26, 0.24, 0.3)
    return fin(cv, 'steel')


def t_jupiter():
    cv = Canvas(20); K.space(cv, '#0a0a1c'); K.planet(cv, 0.42, 0.50, 0.36, 'jupiter'); K.planet(cv, 0.84, 0.22, 0.07, 'io'); K.planet(cv, 0.86, 0.78, 0.06, 'europa')
    return fin(cv, 'copper')


def t_satellite():
    cv = Canvas(21); K.space(cv, '#0a0f2c', neb='#5a2a7a'); K.limb(cv, 'earth', 0.72, 0.8); K.satellite(cv, 0.5, 0.42, 0.8)
    return fin(cv, 'steel')


def t_moonbase():
    cv = Canvas(22); K.surface(cv, 'moon', 0.68, sky_body='earth', sky_pos=(0.78, 0.22, 0.12)); K.dome_hab(cv, 0.42, 0.74, 0.52); K.mast(cv, 0.84, 0.76, 0.34)
    return fin(cv, 'steel')


def t_mars():
    cv = Canvas(23); K.surface(cv, 'mars', 0.70); K.mountains(cv, 0.70, '#9c4a2a', n=3, height=0.2, snow=False); K.rocket(cv, 0.34, 0.84, 0.56); K.dome_hab(cv, 0.72, 0.84, 0.36, inner='#4f9a4a')
    return fin(cv, 'copper')


def t_titan():
    cv = Canvas(24); K.surface(cv, 'titan', 0.70, sky_body='saturn', sky_pos=(0.72, 0.26, 0.13)); K.tank(cv, 0.3, 0.86, 0.3); K.tank(cv, 0.62, 0.84, 0.24); K.mast(cv, 0.86, 0.84, 0.4)
    return fin(cv, 'copper')


def t_aerostat():
    cv = Canvas(25); K.surface(cv, 'uranus', 0.66); K.aerostat(cv, 0.5, 0.36, 0.6); K.aerostat(cv, 0.2, 0.62, 0.22); K.aerostat(cv, 0.84, 0.56, 0.2)
    return fin(cv, 'ice')


def t_neptune_clouds():
    cv = Canvas(26); K.surface(cv, 'neptune', 0.62); K.planet(cv, 0.8, 0.2, 0.07, 'triton'); K.aerostat(cv, 0.44, 0.4, 0.56, col='#dfe8ff')
    return fin(cv, 'azure')


def t_europa():
    cv = Canvas(27); K.surface(cv, 'europa', 0.7, sky_body='jupiter', sky_pos=(0.3, 0.3, 0.22)); K.mast(cv, 0.72, 0.86, 0.5); K.crystal(cv, 0.3, 0.9, 0.24, '#bfeaff')
    return fin(cv, 'ice')


def t_dish():
    cv = Canvas(28); K.sky(cv, 'night', ground='#2a3a2f', horizon=0.82, clouds=0.1); K.stars(cv, 50, region=lambda x, y: y < 0.7); K.dish(cv, 0.5, 0.84, 0.62)
    return fin(cv, 'steel')


def t_token():
    cv = Canvas(29); K.interior(cv, '#141a2c', '#2f3c5c'); K.token(cv, '#27406a', 'gold'); K.crystal(cv, 0.5, 0.70, 0.42, '#7fe0ff')
    return fin(cv, 'steel', vig=0.15)


def t_gear():
    cv = Canvas(30); K.interior(cv, '#2a2420', '#6a5440'); cv.shape(K.gear(0.42, 0.46, 0.27, 10), '#c9a14a', bevel=0.03, gloss=0.6)
    cv.shape(K.gear(0.70, 0.68, 0.17, 8), K.STEEL, bevel=0.024, gloss=0.6)
    return fin(cv, 'bronze')


ICONS = {k[2:]: v for k, v in list(globals().items()) if k.startswith('t_') and callable(v)}

if __name__ == '__main__':
    from sheet import run
    run('kit_test', 'kit', cols=10)
