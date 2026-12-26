"""Round 11 "Grandeur" - the r11kit sample: 48 icons (12 technologies, 12 buildings, 8 World Wonders with their
splashes, 8 units, 4 civics, 4 promotions) for real round-11 subjects from content/r11/TECH_DRAFT_R11.tsv.

    python icons_r11_sample.py [ids]                     -> art/out/r11_sample/icon, big, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_sample.py  -> the 8 wonder splashes

The ids are the ids round 11's painters will paint for real: so that build_art.py never takes these sample scenes
for production ones, ICONS stays EMPTY unless HZ_R11_SAMPLE=1 (set by this file's own main) - painters copy a scene
they want to keep into their own module.
"""
import os
import sys
if __name__ == '__main__':
    os.environ['HZ_R11_SAMPLE'] = '1'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

_ALL = {}
tech, building, wonder, unit, civic, promo, event = kinds(_ALL)


# ===================================================================================== technologies (12)
@tech('classical', thread='RW')
def hz_tech_military_treatises(cv):
    emblem(cv, (slips, {'cy': 0.52, 's': 0.56}), (sword, {'ang': -38, 's': 0.62, 'cx': 0.58, 'cy': 0.44}))


@tech('medieval', thread='RP')
def hz_tech_fire_lances(cv):
    fire_lance(cv, 0.42, 0.56, 0.86, ang=-38)


@tech('renaissance', thread='RP')
def hz_tech_cannon_founding(cv):
    S(cv, union(ell(0.26, 0.76, 0.14, 0.05), rect(0.12, 0.66, 0.40, 0.76), ell(0.26, 0.66, 0.14, 0.05)), '#4a4448', bv=0.02, gl=0.4, sh=0.4)   # crucible
    cv.over('#ffb040', ell(0.26, 0.66, 0.11, 0.035))
    cv.glow(ell(0.26, 0.66, 0.10, 0.03), '#ffb040', 0.05, 0.9)
    cannon(cv, 0.56, 0.46, 0.62, d=1, kind='barrel', metal='#c89a4a', ang=32)


@tech('classical', thread='RH')
def hz_tech_camel_saddles(cv):
    saddle_frame(cv, 0.5, 0.52, 0.82, kind='camel')


@tech('medieval', thread='RK')
def hz_tech_porcelain_making(cv):
    vase(cv, 0.46, 0.50, 0.74)
    vase(cv, 0.74, 0.74, 0.22, kind='bowl')


@tech('classical', thread='RZ')
def hz_tech_star_catalogues(cv):
    S(cv, ell(0.5, 0.5, 0.34), rgrad(0.45, 0.42, 0.5, '#2a3a7a', '#0a102a'), bv=0.03, gl=0.3, sh=0.45)
    S(cv, ring(0.5, 0.5, 0.34, 0.34, 0.03), BRASS, bv=0.01, gl=0.7, sh=0)
    pts = [(0.34, 0.40), (0.44, 0.33), (0.55, 0.38), (0.63, 0.30), (0.60, 0.52), (0.46, 0.60), (0.36, 0.62), (0.66, 0.64)]
    cv.over('#c8d8ff', lines([pts[0:4], [pts[3], pts[4], pts[5], pts[6]], [pts[4], pts[7]]], mw(0.008, 0.003)) * 0.6)
    for i, (x, y) in enumerate(pts):
        glowdot(cv, x, y, 0.016 if i % 3 else 0.022, '#fff6d0', 0.9)
    quill(cv, 0.74, 0.70, 0.34, ang=-50, ink=False)


@tech('industrial', thread='LF')
def hz_tech_ice_trade(cv):
    ice_block(cv, 0.5, 0.56, 0.62)


@tech('renaissance', thread='LQ')
def hz_tech_air_pressure(cv):
    hemispheres(cv, 0.5, 0.50, 0.80)


@tech('industrial', thread='LA')
def hz_tech_submarine_cables(cv):
    cable_section(cv, 0.46, 0.46, 0.66)
    S(cv, line(bez((0.66, 0.62), (0.80, 0.82), (0.92, 0.70), 20), 0.07), '#2a2a2a', bv=0.02, gl=0.4, sh=0.3)


@tech('atomic', thread='LQ')
def hz_tech_solid_state_physics(cv):
    transistor(cv, 0.5, 0.50, 0.76, kind='point')


@tech('information', thread='RX')
def hz_tech_genome_editing(cv):
    helix(cv, 0.42, 0.50, 0.76)
    scissors(cv, 0.64, 0.50, 0.42, ang=-90)


@tech('nanotech', field='space', thread='RU')
def hz_tech_orbital_refueling(cv):
    K.limb(cv, 'earth', y=0.92, r=0.8)
    spacecraft(cv, 0.30, 0.42, 0.34, kind='depot')
    spacecraft(cv, 0.66, 0.56, 0.48, kind='tanker', ang=20)
    thin(cv, line(bez((0.42, 0.42), (0.52, 0.40), (0.55, 0.52), 12), mw(0.016, 0.006)), '#c8ccd2')


# ===================================================================================== buildings (12)
@building('ancient', 'steppe')
def hz_ger_camp(cv):
    yurt(cv, 0.28, 0.80, 0.30, 0.26, felt='#e4dccb')
    yurt(cv, 0.60, 0.86, 0.48, 0.40)
    thin(cv, line([(0.86, 0.86), (0.86, 0.52)], mw(0.014, 0.005)), '#6a4a2a')        # tethering pole
    S(cv, ell(0.86, 0.50, 0.025), '#c8a24a', bv=0.006, sh=0.2)


@building('classical', 'coast')
def hz_salting_house(cv):
    house(cv, 0.40, 0.70, 0.62, 0.26, wall='#e8dcc0', roof='gable', roofc=TILE, rh=0.08, courses='stone', windows='slits')
    for x in (0.16, 0.40, 0.64):                      # cut-stone salting vats in front
        S(cv, rect(x - 0.10, 0.74, x + 0.10, 0.86), '#c8b48a', bv=0.01, sh=0.3)
        D(cv, rect(x - 0.08, 0.76, x + 0.08, 0.80), '#6a8a8a', depth=-1)
    fish(cv, 0.80, 0.80, 0.22, d=-1)


@building('medieval', 'country', tod='dusk')
def hz_dragon_kiln(cv):
    kiln_long(cv, 0.10, 0.84, 0.88, 0.32, climb=0.26)
    vase(cv, 0.14, 0.82, 0.12, kind='jar', deco=None, col='#d8c8a8')


@building('renaissance', 'town')
def hz_post_house(cv):
    house(cv, 0.44, 0.86, 0.60, 0.34, wall=PLASTER, roof='hip', roofc='#6a5a8a', courses='timber', windows='rows', storeys=2)
    sign(cv, 0.86, 0.42, 0.10, posthorn, d=-1)


@building('renaissance', 'town', tod='dusk')
def hz_gun_foundry(cv):
    b = house(cv, 0.40, 0.84, 0.66, 0.36, wall=BRICK, roof='gable', roofc='#5a4a42', courses='brick', windows='arched', door=False)
    chimney(cv, 0.62, b['roof_top'] + 0.08, 0.26)
    D(cv, union(rect(0.24, 0.62, 0.48, 0.84), ell(0.36, 0.62, 0.12, 0.08)), '#2a1208', depth=-1)
    cv.glow(rect(0.26, 0.66, 0.46, 0.84), '#ff9a3a', 0.04, 0.8)
    cannon(cv, 0.70, 0.80, 0.30, d=-1, metal='#c8964a')


@building('industrial', 'snow')
def hz_ice_warehouse(cv):
    house(cv, 0.42, 0.82, 0.74, 0.34, wall='#8a6a4a', roof='gable', roofc='#5a5a62', rh=0.12, windows='none', door=False, courses='timber')
    for x in (0.22, 0.42, 0.62):
        D(cv, rect(x - 0.05, 0.58, x + 0.05, 0.82), '#3a2a1a', depth=-1)
    S(cv, poly([(0.62, 0.82), (0.98, 0.94), (0.98, 0.98), (0.62, 0.86)]), '#7a5a3a', bv=0.006, sh=0.3)    # the ice ramp
    for i, x in enumerate((0.70, 0.82)):
        ice_block(cv, x, 0.80 + i * 0.04, 0.12, tongs=False)


@building('industrial', 'interior')
def hz_sorting_office(cv):
    S(cv, rect(0.10, 0.12, 0.90, 0.66), '#6a4424', bv=0.01, sh=0.4)       # the pigeonhole frame
    for r in range(5):
        for c in range(8):
            x0, y0 = 0.13 + c * 0.095, 0.15 + r * 0.098
            D(cv, rect(x0, y0, x0 + 0.08, y0 + 0.082), '#2a1a0e', depth=-1)
            if (r * 3 + c * 5) % 4:
                D(cv, rect(x0 + 0.01, y0 + 0.03, x0 + 0.07, y0 + 0.08), '#f2e8d0')
    for x, col in ((0.24, '#c8b48a'), (0.48, '#b8a07a'), (0.72, '#c8b48a')):
        S(cv, union(ell(x, 0.80, 0.11, 0.08), poly([(x - 0.08, 0.66), (x + 0.08, 0.66), (x + 0.11, 0.80), (x - 0.11, 0.80)])), col, bv=0.03, gl=0.2, sh=0.4)
        D(cv, rect(x - 0.05, 0.66, x + 0.05, 0.69), '#7a2a1a')
    letter(cv, 0.84, 0.82, 0.16, ang=12)


@building('atomic', 'interior')
def hz_polling_institute(cv):
    S(cv, rect(0.12, 0.10, 0.88, 0.52), '#f2f0e8', bv=0.01, sh=0.4)          # wall board: a pie chart and bars
    S(cv, ell(0.32, 0.31, 0.15), '#3a6ab0', bv=0.02, gl=0.4, sh=0.2)
    S(cv, pie(0.32, 0.31, 0.15, -90, 30), '#d84a3a', bv=0.02, gl=0.4, sh=0)
    S(cv, pie(0.32, 0.31, 0.15, 30, 110), '#e8b83a', bv=0.02, gl=0.4, sh=0)
    for i, h in enumerate((0.18, 0.26, 0.12, 0.30)):
        S(cv, rect(0.56 + i * 0.07, 0.46 - h, 0.61 + i * 0.07, 0.46), ('#3a6ab0', '#d84a3a', '#e8b83a', '#4a9a5a')[i], bv=0.008, sh=0.2)
    S(cv, rect(0.06, 0.66, 0.94, 0.72), '#7a5a3a', bv=0.01, sh=0.4)             # desk with telephones
    for x in (0.26, 0.56):
        S(cv, union(rrect(x - 0.07, 0.60, x + 0.07, 0.66, 0.02), ell(x, 0.585, 0.08, 0.025)), '#1e1e22', bv=0.01, gl=0.6, sh=0.3)
    S(cv, rect(0.70, 0.56, 0.84, 0.66), '#f4f2ea', bv=0.006, sh=0.3)
    cv.over('#5a5a5a', lines([((0.72, 0.58 + i * 0.02), (0.82, 0.58 + i * 0.02)) for i in range(4)], mw(0.006, 0.0025)) * 0.6)


@building('information', 'industrial', tod='day')
def hz_fulfilment_centre(cv):
    house(cv, 0.46, 0.80, 0.90, 0.26, wall='#d8dce2', roof='flat', windows='band', winc='#5a7a9a', door=False)
    for x in (0.18, 0.34, 0.50):
        D(cv, rect(x - 0.06, 0.66, x + 0.06, 0.80), '#4a5462', depth=-1)
    S(cv, rect(0.06, 0.86, 0.96, 0.88), '#3a3e46', bv=0.004, sh=0.3)         # conveyor with parcels
    for i, x in enumerate((0.20, 0.40, 0.60)):
        parcel(cv, x, 0.82, 0.12 + 0.02 * (i % 2), label=True)
    S(cv, rrect(0.70, 0.64, 0.95, 0.85, 0.02), '#f2f2f0', bv=0.012, gl=0.4, sh=0.35)   # delivery van
    D(cv, rect(0.88, 0.67, 0.94, 0.73), '#2a3a4a')
    for x in (0.75, 0.90):
        wheel(cv, x, 0.855, 0.03, col='#1a1a1a', spokes=0)


@building('information', 'lab')
def hz_led_foundry(cv):
    cv.mul(band(-1, 2), 0.55)                                                    # a dimmed clean room, yellow-filtered light
    cv.add('#3a4a2a', band(-1, 2) * 0.35)
    S(cv, rect(0.04, 0.60, 0.70, 0.68), '#c8ccd4', bv=0.01, sh=0.4)           # the bench
    for x, col in ((0.16, '#9ad8ff'), (0.36, '#ffffff'), (0.56, '#ff8a6a')):    # three big LED dies, lit
        lamp_bulb(cv, x, 0.48, 0.24, kind='led')
        cv.glow(ell(x, 0.46, 0.05), col, 0.08, 1.0)
    person(cv, 0.80, 0.92, 0.56, d=-1, pose='hold', coat='#f4f6f8', legs='#e8ecf0', head='hood', headc='#f4f6f8', weapon_='tablet')


@building('nanotech', 'moon')
def hz_lunar_glassworks(cv):
    K.dome_hab(cv, 0.40, 0.86, 0.46)
    S(cv, union(rect(0.62, 0.56, 0.92, 0.86), ell(0.77, 0.56, 0.15, 0.06)), '#c8ccd2', bv=0.012, gl=0.5, sh=0.4)   # the solar furnace
    S(cv, ell(0.77, 0.70, 0.08), '#ffcc60', bv=0.02, gl=0.9, sh=0, ol=0.6)
    cv.glow(ell(0.77, 0.70, 0.07), '#ffb040', 0.06, 1.0)
    for i in range(3):                                                            # finished panes leaning on a rack
        S(cv, rect(0.08 + i * 0.075, 0.66 - i * 0.03, 0.15 + i * 0.075, 0.88), vgrad('#e8f8ff', '#7ab8d8', 0.6, 0.88), bv=0.006, gl=0.9, sh=0.3, ol=0.45)


@building('transhuman', 'habitat')
def hz_fish_deck(cv):
    for i, x in enumerate((0.26, 0.74)):
        S(cv, rrect(x - 0.22, 0.40, x + 0.22, 0.82, 0.03), '#c8ccd2', bv=0.012, sh=0.4)
        S(cv, rect(x - 0.19, 0.44, x + 0.19, 0.78), vgrad('#6ac0e0', '#1a5a8a', 0.44, 0.78), bv=0.006, gl=0.7, sh=0, ol=0.4)
        for j in range(3):
            fish(cv, x - 0.08 + 0.1 * j, 0.52 + 0.08 * ((j + i) % 3), 0.10, col='#e8a060' if j % 2 else '#b8c8d0', d=1 if j % 2 else -1, kind='trout')
    cv.add('#ffffff', lines([((0.10, 0.46), (0.20, 0.76)), ((0.58, 0.46), (0.68, 0.76))], mw(0.012, 0.005)) * 0.3)


# ===================================================================================== World Wonders (8, icon + splash)
@wonder('classical', 'desert', flank=['palms', 'columns'], light=None)
def hz_great_colonnade_of_palmyra(cv):
    lime = '#e8c890'
    for x in (0.10, 0.20, 0.80, 0.90) + ((-0.10, -0.20, 1.10, 1.20) if not ICON else ()):  # the colonnade, brackets half-way up
        S(cv, rect(x - 0.025, 0.40, x + 0.025, 0.86), vgrad(lighten(lime, 0.1), darken(lime, 0.2), 0.4, 0.86), bv=0.012, sh=0.3)
        S(cv, rect(x - 0.045, 0.36, x + 0.045, 0.40), lime, bv=0.008, sh=0.2)
        S(cv, rect(x - 0.04, 0.58, x + 0.045, 0.61), darken(lime, 0.08), bv=0.006, sh=0.2)
    S(cv, rect(XMIN - 0.1 if not ICON else 0.04, 0.33, XMAX + 0.1 if not ICON else 0.96, 0.36), darken(lime, 0.05), bv=0.008, sh=0.3)
    # the Monumental Arch: three openings, the middle one higher
    arch_m = sub(rect(0.27, 0.22, 0.73, 0.86), union(union(rect(0.43, 0.46, 0.57, 0.87), ell(0.5, 0.46, 0.07)),
                                                  union(rect(0.305, 0.58, 0.385, 0.87), ell(0.345, 0.58, 0.04)),
                                                  union(rect(0.615, 0.58, 0.695, 0.87), ell(0.655, 0.58, 0.04))))
    S(cv, arch_m, vgrad(lighten(lime, 0.12), darken(lime, 0.25), 0.22, 0.86), bv=0.012, gl=0.2, sh=0.4)
    D(cv, union(rect(0.26, 0.20, 0.74, 0.24), rect(0.27, 0.44, 0.73, 0.455)), lighten(lime, 0.1))
    cv.over(darken(lime, 0.35), lines([((0.30, 0.30), (0.40, 0.30)), ((0.60, 0.30), (0.70, 0.30)), ((0.46, 0.33), (0.54, 0.33))], mw(0.008, 0.003)) * 0.5)


@wonder('medieval', 'tundra', flank='rocks', tod='day')
def hz_thingvellir(cv):
    # the Almannagja rift wall of dark lava on the left, the plain and the river beyond
    S(cv, poly([(XMIN - 0.1 if not ICON else -0.02, 0.30), (0.30, 0.38), (0.40, 0.56), (0.34, 0.90), (XMIN - 0.1 if not ICON else -0.02, 0.92)]),
      vgrad('#6a6a72', '#2a2c32', 0.3, 0.9), bv=0.03, gl=0.15, sh=0.4)
    cv.over('#16181c', lines([((0.06, 0.36), (0.12, 0.88)), ((0.16, 0.36), (0.20, 0.86)), ((0.26, 0.40), (0.30, 0.86))], mw(0.012, 0.005)) * 0.7)
    cv.over('#5a8a3a', poly([(XMIN - 0.1 if not ICON else -0.02, 0.29), (0.30, 0.37), (0.31, 0.40), (XMIN - 0.1 if not ICON else -0.02, 0.33)]) * 0.9)
    cv.over(vgrad('#8ac8e8', '#3a7ab0', 0.74, 0.95), poly([(0.66, 0.74), (0.74, 0.74), (0.98 if ICON else XMAX, 0.95), (0.80, 0.95)]) * 0.9)
    # the Law Rock and the lawspeaker; the assembly around it
    S(cv, poly([(0.36, 0.84), (0.44, 0.66), (0.62, 0.64), (0.70, 0.84)]), '#5a5a60', bv=0.02, gl=0.15, sh=0.4)
    person(cv, 0.53, 0.66, 0.22, d=-1, pose='raise', coat='#8a2a24', head='hair', cape='#3a4a7a')
    for i, (x, c) in enumerate(((0.36, '#4a5a3a'), (0.46, '#7a5a3a'), (0.62, '#3a4a6a'), (0.74, '#6a3a3a'), (0.84, '#5a5a4a'))):
        person(cv, x, 0.94 + 0.01 * (i % 2), 0.20, d=-1 if x > 0.55 else 1, pose='stand', coat=c, head='hood' if i % 2 else 'hair')
    if not ICON:
        for x in np.arange(XMIN + 0.05, 0.3, 0.07):
            person(cv, x + 0.2, 0.96, 0.17, d=1, coat='#5a4a3a', head='hood')


@wonder('renaissance', 'desert', flank=['domes', 'palms'], tod='noon')
def hz_jantar_mantar(cv):
    ochre, trim = '#e0b060', '#f4ead6'
    # the Samrat Yantra: a giant gnomon (a right triangle pointing at the pole) between two quadrant arcs
    for k in (-1, 1):
        q = sub(pie(0.5 + k * 0.06, 0.86, 0.40, 180 if k < 0 else 270, 270 if k < 0 else 360), pie(0.5 + k * 0.06, 0.86, 0.32, 180 if k < 0 else 270, 270 if k < 0 else 360))
        S(cv, q, darken(ochre, 0.05), bv=0.01, gl=0.2, sh=0.35)
        cv.over(darken(ochre, 0.4), lines([((0.5 + k * 0.06 + 0.32 * math.cos(math.radians(a)), 0.86 + 0.32 * math.sin(math.radians(a))),
                                            (0.5 + k * 0.06 + 0.40 * math.cos(math.radians(a)), 0.86 + 0.40 * math.sin(math.radians(a))))
                                           for a in np.arange(184 if k < 0 else 274, 270 if k < 0 else 360, 8)], mw(0.006, 0.0025)) * q * 0.6)
    g = poly([(0.40, 0.86), (0.60, 0.86), (0.60, 0.10)])
    S(cv, g, vgrad(lighten(ochre, 0.12), darken(ochre, 0.2), 0.1, 0.86), bv=0.012, gl=0.2, sh=0.45)
    S(cv, line([(0.405, 0.855), (0.597, 0.11)], mw(0.018, 0.007)), trim, bv=0.006, gl=0.3, sh=0)
    cv.over(darken(ochre, 0.45), lines([((0.40 + 0.2 * t, 0.86 - 0.76 * t), (0.40 + 0.2 * t + 0.03, 0.86 - 0.76 * t)) for t in np.linspace(0.05, 0.95, 14)], mw(0.006, 0.0025)) * g * 0.7)
    S(cv, union(rect(0.585, 0.06, 0.615, 0.11), ell(0.6, 0.06, 0.025)), trim, bv=0.008, gl=0.4, sh=0.2)   # the chhatri at the top
    D(cv, rect(0.47, 0.70, 0.53, 0.86), '#7a4a2a', depth=-1)


@wonder('renaissance', 'town', flank='town', tod='day')
def hz_tsar_cannon(cv):
    if not ICON:
        # the Kremlin's red wall and a tented tower behind
        S(cv, rect(XMIN - 0.1, 0.50, XMAX + 0.1, 0.72), '#b0483a', bv=0.01, sh=0.3)
        for x in np.arange(XMIN, XMAX, 0.06):
            S(cv, poly([(x, 0.50), (x + 0.012, 0.46), (x + 0.03, 0.44), (x + 0.048, 0.46), (x + 0.06, 0.50)]), '#b0483a', bv=0.006, sh=0.2)
        house(cv, 1.10, 0.72, 0.12, 0.42, wall='#b0483a', roof='spire', roofc='#4a6a5a', rh=0.24, windows='slits', door=False)
    # the bronze barrel on its ornamental carriage (cast by Andrei Chokhov, 1586)
    bronze = '#9a7a3a'
    for x in (0.26, 0.74):
        wheel(cv, x, 0.73, 0.15, col='#6a5a3a', spokes=12)
    S(cv, poly([(0.10, 0.74), (0.20, 0.60), (0.80, 0.62), (0.86, 0.74), (0.80, 0.78), (0.16, 0.78)]), '#7a6438', bv=0.016, gl=0.4, sh=0.4)
    c = cannon(cv, 0.44, 0.50, 0.66, d=1, kind='bombard', metal=bronze, ang=4)
    S(cv, ell(0.10, 0.68, 0.05, 0.04), '#7a6438', bv=0.01, gl=0.5, sh=0.2)        # the lion's head on the carriage
    balls(cv, 0.80, 0.94, 0.20, col='#3a3a40', rows=2)


@wonder('industrial', 'sea', flank='rocks', tod='dusk')
def hz_cordouan_lighthouse(cv):
    stone = '#efe6d2'
    S(cv, ell(0.5, 0.86, 0.36, 0.06), '#7a7468', bv=0.02, sh=0.4)          # the rock platform awash at low tide
    S(cv, rect(0.24, 0.76, 0.76, 0.86), stone, bv=0.01, sh=0.35)
    S(cv, union(rect(0.34, 0.56, 0.66, 0.77), ell(0.5, 0.56, 0.16, 0.03)), stone, bv=0.012, sh=0.35)      # the King's floor
    D(cv, union(rect(0.38, 0.60, 0.42, 0.70), rect(0.58, 0.60, 0.62, 0.70)), '#6a5a4a', depth=-1)
    S(cv, union(rect(0.39, 0.34, 0.61, 0.57), rect(0.36, 0.33, 0.64, 0.36)), stone, bv=0.012, sh=0.35)    # the chapel storey
    D(cv, union(rect(0.47, 0.40, 0.53, 0.52), ell(0.5, 0.40, 0.03)), '#5a4a3a', depth=-1)
    S(cv, union(rect(0.43, 0.18, 0.57, 0.34), rect(0.41, 0.17, 0.59, 0.19)), stone, bv=0.01, sh=0.35)     # the raised 18th-c. tower
    S(cv, rect(0.45, 0.10, 0.55, 0.17), '#d8e8ec', bv=0.008, gl=0.9, sh=0.2)
    S(cv, poly([(0.44, 0.10), (0.5, 0.05), (0.56, 0.10)]), '#3a3a40', bv=0.008, sh=0.2)
    cv.glow(ell(0.5, 0.135, 0.03), '#fff2b0', 0.06, 1.0)
    if not ICON:
        for k in (-1, 1):
            cv.add('#fff6d0', blur(poly([(0.5, 0.135), (0.5 + k * 0.9, 0.06), (0.5 + k * 0.9, 0.22)]), 0.02) * 0.35)


@wonder('atomic', 'city', flank='trees', tod='day')
def hz_atomium(cv):
    # nine steel spheres: an iron crystal cell magnified, standing on one corner (Brussels, 1958)
    cx, cy, a = 0.5, 0.46, 0.26
    P = {'top': (cx, cy - a * 1.2), 'bot': (cx, cy + a * 1.2), 'c': (cx, cy)}
    ring_ = [(cx + a * math.cos(math.radians(t)) * 1.05, cy + a * math.sin(math.radians(t)) * 0.42 + (-0.4 if i % 2 else 0.4) * a)
             for i, t in enumerate(range(0, 360, 60))]
    nodes = [P['top'], P['bot'], P['c']] + ring_
    for (x0, y0) in ring_:
        for (x1, y1) in (P['c'], P['top'] if y0 < cy else P['bot']):
            S(cv, line([(x0, y0), (x1, y1)], mw(0.026, 0.011)), '#b8c0c8', bv=0.008, gl=0.7, sh=0.2)
    for i in range(6):
        S(cv, line([ring_[i], ring_[(i + 1) % 6]], mw(0.022, 0.009)), '#aab2ba', bv=0.008, gl=0.7, sh=0.15)
    S(cv, line([P['bot'], (cx, 0.92)], mw(0.04, 0.016)), '#a0a8b0', bv=0.01, gl=0.5, sh=0.3)
    for (x, y) in sorted(nodes, key=lambda p: p[1]):
        S(cv, ell(x, y, 0.075), rgrad(x - 0.03, y - 0.03, 0.12, '#ffffff', '#6a747e'), bv=0.035, gl=0.9, sh=0.3)


@wonder('atomic', 'country', flank=['skyline'], tod='day', ground='#b86a3a')
def hz_brasilia_pilot_plan(cv):
    white = '#f4f4f0'
    S(cv, rect(0.04 if ICON else XMIN, 0.70, 0.96 if ICON else XMAX, 0.76), white, bv=0.008, sh=0.35)      # the long low slab
    S(cv, union(rect(0.43, 0.16, 0.485, 0.72), rect(0.515, 0.16, 0.57, 0.72), rect(0.485, 0.30, 0.515, 0.33)), white, bv=0.01, gl=0.3, sh=0.4)
    cv.over('#7a8a9a', lines([((0.43, y), (0.57, y)) for y in np.arange(0.19, 0.70, 0.025)], mw(0.005, 0.002)) * union(rect(0.43, 0.16, 0.485, 0.72), rect(0.515, 0.16, 0.57, 0.72)) * 0.6)
    S(cv, ell(0.22, 0.70, 0.13, 0.08) * band(-9, 0.70), white, bv=0.03, gl=0.6, sh=0.3)                 # the Senate's dome
    S(cv, union(ell(0.78, 0.66, 0.17, 0.04), poly([(0.61, 0.66), (0.95, 0.66), (0.86, 0.70), (0.70, 0.70)])), white, bv=0.02, gl=0.5, sh=0.35)   # the Chamber's bowl
    D(cv, ell(0.78, 0.66, 0.15, 0.03), '#d8dce0')
    cv.over('#5a8ac8', band(0.80, 0.86) * (rect(0.0 if ICON else XMIN, 0, 1.0 if ICON else XMAX, 1)) * 0.6)   # the reflecting pool


@wonder('information', 'orbit', limb_y=0.90)
def hz_chandra_xray_observatory(cv):
    ang = 18
    module_cyl(cv, 0.50, 0.46, 0.66, 0.085, ang, col='#e8e0c8', band_='#c8a050', windows=False)
    sx, sy = 0.50 + 0.36 * math.cos(math.radians(ang)), 0.46 - 0.36 * math.sin(math.radians(ang))     # the sunshade door
    S(cv, rot(rect(sx - 0.02, sy - 0.11, sx + 0.02, sy + 0.11), ang, sx, sy), '#c8ccd2', bv=0.006, gl=0.6, sh=0.2)
    bx, by = 0.50 - 0.30 * math.cos(math.radians(ang)), 0.46 + 0.30 * math.sin(math.radians(ang))     # the spacecraft bus, gold foil
    S(cv, rot(rect(bx - 0.07, by - 0.10, bx + 0.07, by + 0.10), ang, bx, by), rgrad(bx - 0.02, by - 0.04, 0.14, '#ffe08a', '#a8741a'), bv=0.012, gl=0.9, sh=0.3)
    for k in (-1, 1):
        solar_wing(cv, bx + k * 0.06, by + k * 0.20, 0.30, 0.09, ang - 70 * 0)
    if not ICON:
        K.planet(cv, 1.12, 0.22, 0.08, 'moon')


# ===================================================================================== units (8)
@unit('country', 'medieval')
def hz_condottiero(cv):
    mounted(cv, 0.50, 0.90, 0.84, mount='horse', d=1, mcol='#3a2a20', coat='#8a1e2a', legs='#9aa0a8', head='plume', headc='#e8c040',
            weapon_='baton', armour='#c8ccd4', caparison='#2a5a3a', gait='walk')


@unit('desert', 'classical')
def hz_camel_corps(cv):
    mounted(cv, 0.52, 0.92, 0.84, mount='camel', d=-1, coat='#e8dcc0', legs='#8a6a4a', head='keffiyeh', weapon_='spear', saddlecloth='#2a4a8a')


@unit('country', 'medieval', tod='dusk')
def hz_fire_lancer(cv):
    person(cv, 0.40, 0.92, 0.70, d=1, pose='brace', coat='#8a2a24', legs='#3a2a24', head='helmet', headc='#6a6a72', weapon_='fire_lance',
           armour='#5a5a62', wang=20)


@unit('country', 'industrial')
def hz_needle_gun_rifleman(cv):
    person(cv, 0.42, 0.92, 0.74, d=1, pose='aim', coat='#1e2a4a', legs='#2a2a30', head='pickelhaube', weapon_='needle_gun', belt='#f0ece0')


@unit('sea', 'industrial', tod='day')
def hz_emigrant_ship(cv):
    ship(cv, 0.50, 0.70, 0.86, kind='steamer', d=1, hull='#1e1e24', trim='#c8342a', funnel='#d8a83a')


@unit('sea', 'information', tod='day', clouds=0.5)
def hz_airborne_early_warning(cv):
    aircraft(cv, 0.50, 0.40, 0.86, kind='awacs', d=1, col='#c8ccd2', trim='#3a4a6a', ang=6)


@unit('underwater', 'atomic')
def hz_research_submersible(cv):
    submersible(cv, 0.46, 0.50, 0.78, kind='research')


@unit('moon', 'nanotech')
def hz_robot_mule(cv):
    quadruped_robot(cv, 0.50, 0.90, 0.62, d=1, load='#e0a030')


# ===================================================================================== civics (4)
def sheep(cv, cx, cy, s, d=1, wool='#f2eee4'):
    """a painter's own small motif: a sheep in profile"""
    for k in (-0.22, 0.18):
        thin(cv, line([(cx + k * s, cy + s * 0.12), (cx + k * s, cy + s * 0.36)], mw(0.02, 0.008)), '#2a2420')
    S(cv, union(*[ell(cx + dx * s, cy + dy * s, s * 0.16) for dx, dy in ((-0.24, 0), (-0.08, -0.06), (0.1, -0.04), (0.2, 0.04), (-0.1, 0.08), (0.06, 0.1))]), wool, bv=0.02, gl=0.3, sh=0.4)
    S(cv, ell(cx + d * s * 0.38, cy - s * 0.02, s * 0.11, s * 0.08), '#2a2420', bv=0.01, gl=0.3, sh=0.2)


@civic('economy')
def hz_civic_pastoralism(cv):
    sheep(cv, 0.42, 0.62, 0.44)
    thin(cv, union(line([(0.70, 0.88), (0.70, 0.26)], mw(0.03, 0.012)), arc(0.62, 0.26, 0.08, 0.08, 180, 360, mw(0.03, 0.012))), '#8a5a2a', sh=0.4)


@civic('government')
def hz_civic_folk_moot(cv):
    S(cv, poly([(0.14, 0.84), (0.30, 0.60), (0.70, 0.58), (0.86, 0.84)]), '#6a6a70', bv=0.03, gl=0.2, sh=0.45)
    hand(cv, 0.50, 0.38, 0.46)


@civic('economy')
def hz_civic_just_in_time(cv):
    S(cv, ell(0.40, 0.46, 0.24), '#f2f0ea', bv=0.03, gl=0.5, sh=0.45)
    S(cv, ring(0.40, 0.46, 0.24, 0.24, 0.03), '#c8ccd2', bv=0.012, gl=0.8, sh=0)
    S(cv, union(rect(0.38, 0.17, 0.42, 0.22), ell(0.40, 0.16, 0.04, 0.02)), '#c8ccd2', bv=0.008, gl=0.7, sh=0.2)
    cv.over('#2a2a2a', lines([((0.40, 0.46), (0.40, 0.30)), ((0.40, 0.46), (0.52, 0.52))], mw(0.02, 0.008)))
    parcel(cv, 0.70, 0.70, 0.36)


@civic('society')
def hz_civic_asylum(cv):
    S(cv, union(rect(0.26, 0.30, 0.74, 0.86), ell(0.5, 0.30, 0.24, 0.16)), '#8a7a6a', bv=0.02, gl=0.2, sh=0.45)
    door_m = union(rect(0.34, 0.36, 0.66, 0.86), ell(0.5, 0.36, 0.16, 0.10))
    cv.over(vgrad('#fff2c0', '#f0a040', 0.26, 0.86), door_m)
    cv.glow(door_m, '#ffd890', 0.05, 0.6)
    person(cv, 0.46, 0.84, 0.34, d=1, pose='walk', coat='#3a4a6a', legs='#2a2a30')
    person(cv, 0.58, 0.84, 0.22, d=1, pose='walk', coat='#8a3a3a', legs='#2a2a30')


# ===================================================================================== promotions (4)
def knight_piece(cv, cx, cy, s, col='#f2ece0'):
    m = union(poly([(cx - s * 0.28, cy + s * 0.4), (cx - s * 0.2, cy + s * 0.05), (cx - s * 0.26, cy - s * 0.2), (cx - s * 0.06, cy - s * 0.44),
                    (cx + s * 0.06, cy - s * 0.42), (cx + s * 0.3, cy - s * 0.12), (cx + s * 0.26, cy - s * 0.02), (cx + s * 0.06, cy - s * 0.08),
                    (cx + s * 0.18, cy + s * 0.4)]), rect(cx - s * 0.34, cy + s * 0.38, cx + s * 0.28, cy + s * 0.48))
    S(cv, m, col, bv=0.02, gl=0.6, sh=0.5, ol=0.7)
    D(cv, ell(cx + s * 0.02, cy - s * 0.24, s * 0.03), '#2a2a2a')


@promo('red')
def hz_promo_stratagems(cv):
    knight_piece(cv, 0.5, 0.46, 0.56)


@promo('green', rank=2)
def hz_promo_hedgehog(cv):
    for a in (-60, -30, 0, 30, 60):
        spear(cv, 0.5 + 0.14 * math.sin(math.radians(a)), 0.46 - 0.14 * math.cos(math.radians(a)), 0.50, ang=-a, kind='pike', head='#e8ecf0')
    shield(cv, 0.5, 0.56, 0.36, col='#2a6a3a', rim='#c8ccd2')


@promo('brown')
def hz_promo_volley_fire(cv):
    for i, y in enumerate((0.34, 0.46, 0.58)):
        S(cv, taper([(0.18 + 0.04 * i, y + 0.04), (0.64, y - 0.02)], 0.05, 0.03), '#3a3a40', bv=0.006, gl=0.6, sh=0.4)
        S(cv, taper([(0.12 + 0.04 * i, y + 0.07), (0.30 + 0.04 * i, y + 0.03)], 0.07, 0.05), '#7a4a24', bv=0.008, gl=0.3, sh=0.3)
        cv.glow(ell(0.70, y - 0.02, 0.03), '#ffd060', 0.03, 1.0)
        S(cv, star(0.71, y - 0.022, 0.05, 6, 0.4), '#ffe080', bv=0.006, gl=0.6, sh=0)


@promo('indigo', ribbon=True)
def hz_promo_haute_ecole(cv):
    laurel(cv, 0.5, 0.50, 0.66)
    S(cv, sub(arc(0.5, 0.44, 0.16, 0.18, 160, 380, 0.07), rect(0, 0.62, 1, 1)), '#d8dce2', bv=0.016, gl=0.8, sh=0.45)
    S(cv, star(0.5, 0.42, 0.06, 5, 0.45), GOLD, bv=0.01, gl=0.8, sh=0.2)


# ===================================================================================== one story picture (event mode check)
@event('snow', 'industrial', tod='day')
def hz_ea_ice_harvest(cv):
    cv.over(vgrad('#cfe8f4', '#9ac8e0', 0.72, 1.0), band(0.74, 1.02) * 0.85)           # the frozen pond
    for i, (x, y) in enumerate(((0.16, 0.84), (0.30, 0.88), (0.84, 0.86))):
        ice_block(cv, x, y, 0.14, tongs=False)
    person(cv, 0.46, 0.94, 0.42, d=1, pose='brace', coat='#6a3a2a', legs='#3a3430', head='cap', weapon_='staff', wang=40)
    person(cv, 0.68, 0.92, 0.40, d=-1, pose='carry', coat='#2a4a6a', legs='#3a3430', head='hair')
    house(cv, 0.86, 0.72, 0.24, 0.16, wall='#8a6a4a', roof='gable', roofc='#5a5a62', windows='none', courses='timber')


ICONS = _ALL if os.environ.get('HZ_R11_SAMPLE') == '1' else {}

if __name__ == '__main__':
    run('icons_r11_sample', ICONS, 'r11_sample')
