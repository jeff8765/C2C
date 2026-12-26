"""Exercise every kit_extra piece once."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paint import *
import kit as K
import kit_extra as X




def t_dish():
    cv = Canvas(1); K.sky(cv, 'night', ground='#2a3a2f', horizon=0.82, clouds=0.1); K.stars(cv, 50, region=lambda x, y: y < 0.7); X.dish(cv, 0.5, 0.84, 0.66)
    return fin(cv, 'steel')


def t_statue():
    cv = Canvas(2); K.sky(cv, 'dawn', horizon=0.74, sun=(0.5, 0.5, 0.08, '#fff0c0')); K.sea(cv, '#2f7fb0', 0.76)
    cv.shape(rect(0.34, 0.80, 0.66, 0.92), K.STONE, bevel=0.014)
    cv.shape(X.figure(0.48, 0.80, 0.66, arm='up'), '#c98a4a', bevel=0.03, gloss=0.6)
    K.flame(cv, 0.665, 0.18, 0.1)
    return fin(cv, 'gold', 'gold')


def t_book():
    cv = Canvas(3); K.interior(cv, '#2a2030', '#5a4a6a'); X.book(cv, 0.5, 0.52, 0.66)
    return fin(cv, 'bronze')


def t_scroll():
    cv = Canvas(4); K.parchment(cv, '#9a7a4a'); X.scroll(cv, 0.5, 0.5, 0.6)
    return fin(cv, 'bronze')


def t_coins():
    cv = Canvas(5); K.interior(cv, '#1c2a24', '#3f6a55'); X.coins(cv, 0.5, 0.78, 0.4)
    return fin(cv, 'bronze')


def t_flask():
    cv = Canvas(6); K.interior(cv, '#1a2434', '#3a5878'); X.flask(cv, 0.5, 0.84, 0.66)
    return fin(cv, 'steel')


def t_atom():
    cv = Canvas(7); K.interior(cv, '#10182c', '#2a3f6a'); X.atom(cv, 0.5, 0.5, 0.72)
    return fin(cv, 'cyan')


def t_helix():
    cv = Canvas(8); K.interior(cv, '#141c2a', '#2f4a5a'); X.helix(cv, 0.5, 0.5, 0.74)
    return fin(cv, 'violet')


def t_wheat():
    cv = Canvas(9); K.sky(cv, 'noon', ground='#c9a03c', horizon=0.7); X.wheat(cv, 0.5, 0.92, 0.6)
    return fin(cv, 'bronze')


def t_ship():
    cv = Canvas(10); K.sky(cv, 'day', horizon=0.68); K.sea(cv, '#2f7fb0', 0.70); X.sailship(cv, 0.5, 0.80, 0.62)
    return fin(cv, 'bronze')


def t_freighter():
    cv = Canvas(11); K.space(cv, '#0a0f2c', neb='#2a3a7a'); K.planet(cv, 0.8, 0.78, 0.2, 'neptune'); X.freighter(cv, 0.46, 0.42, 0.74)
    return fin(cv, 'steel')


def t_scales():
    cv = Canvas(12); K.interior(cv, '#2a1c1c', '#6a4444'); X.scales(cv, 0.5, 0.5, 0.7)
    return fin(cv, 'bronze')


def t_drop():
    cv = Canvas(13); K.interior(cv, '#10202c', '#2a5a7a'); K.token(cv, '#1f3f5a', 'silver')
    cv.shape(X.drop(0.5, 0.5, 0.5), '#5ac8ff', bevel=0.06, depth=1.5, gloss=0.9)
    return fin(cv, 'steel', vig=0.15)


def t_leaf():
    cv = Canvas(14); K.interior(cv, '#14241a', '#2f6a44'); K.token(cv, '#1f4a2f', 'jade')
    cv.shape(X.leaf(0.5, 0.5, 0.56), '#5fd06a', bevel=0.04, gloss=0.5)
    return fin(cv, 'jade', vig=0.15)


def t_chip():
    cv = Canvas(15); K.interior(cv, '#10182c', '#2a3f6a'); X.chip(cv, 0.5, 0.5, 0.62)
    return fin(cv, 'cyan')


def t_network():
    cv = Canvas(16); K.space(cv, '#0a0f2c', neb='#3a2a7a', nstars=30)
    pts = [(0.5, 0.2), (0.22, 0.4), (0.78, 0.38), (0.34, 0.74), (0.7, 0.76), (0.5, 0.5)]
    X.network(cv, pts, [(0, 5), (1, 5), (2, 5), (3, 5), (4, 5), (0, 1), (0, 2), (3, 4), (1, 3), (2, 4)])
    return fin(cv, 'violet')


def t_geyser():
    cv = Canvas(17); K.surface(cv, 'triton', 0.72, sky_body='neptune', sky_pos=(0.74, 0.26, 0.17)); X.geyser(cv, 0.3, 0.78, 0.56); X.geyser(cv, 0.52, 0.84, 0.3)
    return fin(cv, 'azure')


def t_beam():
    cv = Canvas(18); K.space(cv, '#080c24'); K.planet(cv, 0.24, 0.72, 0.2, 'sun'); K.ring_station(cv, 0.72, 0.3, 0.3); X.beam(cv, 0.3, 0.64, 0.66, 0.34, '#ffe08a', 0.02)
    return fin(cv, 'gold')


def t_cooling():
    cv = Canvas(19); K.sky(cv, 'day', ground='#6f8a5a', horizon=0.84); X.cooling_tower(cv, 0.34, 0.86, 0.5); X.cooling_tower(cv, 0.68, 0.86, 0.42)
    return fin(cv, 'steel')


def t_windmill():
    cv = Canvas(20); K.sky(cv, 'day', ground='#7a9a4f', horizon=0.82); X.windmill(cv, 0.5, 0.84, 0.74)
    return fin(cv, 'bronze')


def t_dam():
    cv = Canvas(21); K.sky(cv, 'day', horizon=0.5); K.mountains(cv, 0.5, '#6a7a6a', n=3, height=0.24, snow=False); K.land(cv, '#5a6a4a', 0.5); X.dam(cv)
    return fin(cv, 'gold', 'gold')


def t_amphi():
    cv = Canvas(22); K.sky(cv, 'day', ground='#b8a070', horizon=0.6); X.amphitheatre(cv, 0.5, 0.78, 0.84)
    return fin(cv, 'gold', 'gold')


def t_cathedral():
    cv = Canvas(23); K.sky(cv, 'dusk', ground='#5a5a4a', horizon=0.84); X.cathedral(cv)
    return fin(cv, 'gold', 'gold')


def t_palace():
    cv = Canvas(24); K.sky(cv, 'day', ground='#6a9a5a', horizon=0.84); X.palace(cv)
    return fin(cv, 'silver', 'silver')


def t_terraces():
    cv = Canvas(25); K.sky(cv, 'jungle', horizon=0.4); K.mountains(cv, 0.42, '#4a7a6a', n=3, height=0.2, snow=False); X.terraces(cv); K.hut(cv, 0.72, 0.62, 0.16)
    return fin(cv, 'gold', 'gold')


def t_cave():
    cv = Canvas(26); K.sky(cv, 'night', ground='#3a3228', horizon=0.84, clouds=0.1); K.stars(cv, 30, region=lambda x, y: y < 0.5); X.cave(cv, 0.5, 0.88, 0.66)
    return fin(cv, 'bronze')


def t_telescope():
    cv = Canvas(27); K.sky(cv, 'night', ground='#2a2f3a', horizon=0.86, clouds=0.1); K.stars(cv, 60, region=lambda x, y: y < 0.8); X.telescope(cv, 0.5, 0.9, 0.8)
    return fin(cv, 'bronze')


ICONS = {k[2:]: v for k, v in list(globals().items()) if k.startswith('t_') and callable(v)}

if __name__ == '__main__':
    from sheet import run
    run('extra_test', 'extra', cols=9)
