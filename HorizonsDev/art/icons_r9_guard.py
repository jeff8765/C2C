"""Horizons round 9 "Firmament", painter module 'guard': batches BM ("Wardens") and BI ("Foundries").

70 icons (33 BM, 37 BI incl. 4 trade goods) and 10 splashes (the 10 National Wonders; each NW is ONE scene
function: an emblem in icon mode, the scene of its splash brief in splash mode).
Finishes: ordinary orbital buildings fin(cv, 'steel'); National Wonders fin(cv, 'silver', 'silver');
trade goods K.interior + K.token + the good, fin(cv, 'steel', vig=0.15) as round 3's goods.

PLAN (one shape; two main colours; backdrop) - written before rendering, look-alikes changed:
 BM keyed_armoury        steel rack of 3 stowed grips    | steel grey, green locks  | dark armoury wall
 BM thermal_decoy_field  small dark wheel + ring of glows| orange, deep blue        | deep-blue space
 BM arrivals_quarantine  horizontal glass lock + tube    | white/red bands, cyan    | Earth limb
 BM hull_constabulary    standing suited warden + baton  | white, blue arc          | ribbed corridor
 BM customs_scanning     box through a standing ring     | amber x-ray, steel       | dark hall
 BM acoustic_fire        figure + horn, sound arcs       | white/red, blue arcs     | warm dark room
 BM screened_command     glowing oval table in mesh room | copper, blue             | copper box room
 BM automatic_hatch      round frame + swung door, lamp  | steel, red lamp          | corridor
 BM puncture_repair      plate with star hole, spiral    | silver, blue specks      | black
 BM militia_drill_hall   rank of 3 figures + robot       | olive, white helmets     | hall, star window
 BM weapons_autonomy     oval table, hanging model, hand | wood brown, gold         | warm room
 BM rescue_coord (NW)    lifebuoy ring round an orbit    | orange/white, navy       | navy field
 BM passive_sensor       tilted disc with a big lens     | black, violet            | violet nebula
 BM outbreak_isolation   big white wheel, green segment  | white, pale green        | Earth limb
 BM cipher_bureau (NW)   key with a lattice bit in ring  | gold, teal               | teal-black field
 BM cryogenic_quench     glowing solenoid under frost    | icy white, orange glow   | blue-steel room
 BM civil_defence        thick open door, green sign     | green, steel             | corridor wall
 BM synthetic_warden     slender robot in orange vest    | orange, white            | airlock, Earth window
 BM laser_point_defence  hub ball + turret ring, red ray | red, steel               | black, Moon
 BM ablative_armour      slab with glowing crater        | charcoal, orange         | Sun glare
 BM debris_catalogue     dark globe in dotted orbits     | black/white, red circle  | black
 BM boarding_drill       two divers through round hatch  | steel, cyan-white lamps  | blue-black hall
 BM earthguard (NW)      Earth inside a shield orbit     | blue, silver/gold        | navy field
 BM ordnance_disposal    rusty casing in arms -> dust    | rust, yellow stripes     | bay
 BM sentinel_mote        wheel arc in glitter haze       | silver, violet           | black
 BM stray_machine        drone + amber cone in a duct    | amber, rust/steel        | square duct
 BM bonded_seal          big lead disc on a latch        | lead grey/gold, blue     | blue container
 BM morphing_rescue      grey flowing stream into wreck  | grey, yellow tip         | dark wreckage
 BM continuity (NW)      vault door with seedling+scroll | steel, green/gold        | green field
 BM picket_academy (NW)  ship across orbit, laurels      | navy, gold               | navy field
 BM tractor_rescue       capsule in blue field rings     | blue, white              | ringed giant
 BM annihilation_safety  magnetic bottle in hazard ring  | magenta, yellow/black    | dark lab
 BM torch_exclusion      cutter + buoy, far torch plume  | orange plume, blue       | black
 BI fusion_torch         flared nozzle with copper coils | copper, violet           | black, cradle
 BI nanotruss_loft       glowing lattice from a drum     | white, pale gold         | black
 BI vacuum_arc           two electrodes, blue arc, pour  | electric blue, orange    | black
 BI carbonyl_refinery    three retorts, one open         | steel, dull red rock     | dark plant
 BI mass_driver_coils    receding copper ring track      | copper, white streak     | Moon below
 BI nanogenerator_weave  loom with green-grey cloth      | grey-green, blue sparks  | black
 BI freefall_bearing     tray + grid of balls + big ball | silver, blue             | blue
 BI space_manuf (NW)     crescent Moon, beam to a cog    | silver/gold, deep blue   | deep-blue field
 BI clonal_biologics     droplet with crystal needles    | pale blue, soft green    | green-black
 BI light_foil           roller and glowing film sheet   | white glow, steel blue   | curved hull ceiling
 BI solar_cell_laminate  rollers + drum, array behind    | deep blue, gold          | sunlit
 BI wake_shield          steel disc, violet bow, wake    | steel, violet            | Earth limb
 BI freefall_catalyst    cream cubes by a teal column    | cream, teal              | teal-black
 BI flywheel_ring        dark blurred ring on an axis    | graphite, electric blue  | black
 BI utility_robot        line of white cube robots       | white, safety orange     | orange-lit hall
 BI intuition_core       floating wafer stack over floor | amber, violet            | dark floor
 BI catom_works          dot swirl -> a wrench           | silver, pale blue        | pale-blue glow
 BI platinum_refinery    3 ingots on a dark lump         | platinum, gold dust      | belt rocks
 BI heavy_frame          unarmed walking frame in a bay  | gunmetal, orange sparks  | long bay
 BI comet_tanker         white tanker + grey nucleus     | white, grey/pale blue    | frost, black
 BI machine_steward (NW) robot hand in human hand, scale | silver/skin, green/gold  | green field
 BI asteroid_retr (NW)   rock in a bracket, dotted arc   | bronze, dark blue        | dark-blue field
 BI gossamer_membrane    huge creased silver sphere      | silver, night blue       | night blue
 BI fabber_kit_yard      open orange crate builds crate  | orange, white            | hangar of crates
 BI core_iron_mill       diagonal rollers, red-hot strip | orange, steel            | Mercury + Sun
 BI volatile_cracking    tall glowing column, ice blocks | ice blue, rust           | Saturn
 BI beam_fed_smelting    gold beam onto a cutaway hall   | gold, orange             | black
 BI atom_laid_alloy      bar end with a grid of atoms    | silver, cyan             | dark cyan
 BI isotope_sorting      stream splitting into a flask   | violet, gold             | black
 BI replicator_deck      bright row of white cabinets    | white, cyan              | bright deck
 BI planetary_disasm(NW) split planet + gavel            | rust, gold               | deep-blue field
 BI solar_fuel (NW)      sun above three spheres         | gold, deep blue          | deep-blue field
 BI megastrong_mill      great drum + cable to infinity  | graphite, silver         | belt, blue-black
 BI carbonyl_iron  (good) powder heap + bright sheet     | grey, silver             | token
 BI freefall_bearings (good) three mirror balls          | silver, deep blue        | token
 BI epitaxy_wafers (good) rainbow wafer                  | violet/gold sheen        | token
 BI fabber_kits    (good) open crate, copy behind        | orange, white            | token
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
import kit_people as KP

HERE = os.path.dirname(os.path.abspath(__file__))
ICONS = {}
SPLASH = []


def reg(fn):
    ICONS[fn.__name__] = fn
    return fn


def regs(fn):
    ICONS[fn.__name__] = fn
    SPLASH.append(fn.__name__)
    return fn


# ============================================================== generic helpers
def T(cx, cy, ang):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return lambda u, v: (cx + u * ca + v * sa, cy - u * sa + v * ca)


def lpoly(f, pts, soft=0.6):
    return poly([f(u, v) for (u, v) in pts], soft)


def rpt(piv, p, deg):
    """Rotate point p about piv, positive = counter-clockwise on screen (as rot())."""
    a = math.radians(deg)
    dx, dy = p[0] - piv[0], p[1] - piv[1]
    return (piv[0] + dx * math.cos(a) + dy * math.sin(a), piv[1] - dx * math.sin(a) + dy * math.cos(a))


def dots(ds, soft=0.8):
    im, d = _P._new()
    for (x, y, r) in ds:
        d.ellipse([_P._px(x - r), (y - r) * U, _P._px(x + r), (y + r) * U], fill=255)
    return _P._arr(im, soft)


def lines(ls, w, soft=0.6):
    im, d = _P._new()
    ww = max(1, int(round(w * U)))
    for seg in ls:
        d.line(_P._p(list(seg)), fill=255, width=ww)
    return _P._arr(im, soft)


def polys(pl, soft=0.6):
    im, d = _P._new()
    for pts in pl:
        d.polygon(_P._p(pts), fill=255)
    return _P._arr(im, soft)


def bez(p0, p1, p2, p3, n=24):
    out = []
    for i in range(n + 1):
        t = i / float(n)
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def smooth(t, a, b):
    x = np.clip((t - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def thin(cv, m, col, sh=0.2, ol=0.45, ow=0.007, gloss=0.3):
    cv.shape(m, col, bevel=0.004, shadow=sh, outline=ol, ow=ow, gloss=gloss)


def glint(cv, x, y, r=0.02, col='#ffffff', a=0.9):
    m = union(line([(x - r, y), (x + r, y)], r * 0.14, soft=1.0), line([(x, y - r), (x, y + r)], r * 0.14, soft=1.0))
    cv.glow(ell(x, y, r * 0.3), col, r * 0.6, 0.8)
    cv.add(col, m * a)


def sunball(cv, x, y, r, core='#fffbea', halo='#ffb040', size=0.12, k=1.0):
    cv.glow(ell(x, y, r), halo, size, 0.9 * k)
    cv.add(halo, blur(ell(x, y, r * 1.5), r * 0.7) * 0.6 * k)
    cv.over(rgrad(x, y, r, core, mix(core, halo, 0.45), 2.0), ell(x, y, r, soft=1.2))


def sph(col, cx, cy, r, light=(-0.6, -0.65), amb=0.10, spec=0.55, sp=24):
    dx = (XN - cx) / r
    dy = (YN - cy) / r
    dz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    lx, ly = light
    lz = 0.5
    n = math.sqrt(lx * lx + ly * ly + lz * lz)
    lam = np.clip((dx * lx + dy * ly + dz * lz) / n, 0, 1)
    out = C(col) * (amb + (1 - amb) * lam)[..., None] + spec * (lam ** sp)[..., None]
    return np.clip(out, 0, 1)


def ball(cv, x, y, r, col, light=(-0.6, -0.65), amb=0.12, ol=0.5, sh=0.0, spec=0.55, sp=24):
    cv.shape(ell(x, y, r), sph(col, x, y, r, light, amb, spec, sp), bevel=0, shadow=sh, outline=ol, grad=0, ow=0.006)


def mirror_ball(cv, x, y, r, sky='#2a4a8a', ground='#0a0e18', ol=0.5, sh=0.25, win=None):
    """Chrome sphere: reflects a bright upper sky and a dark floor, hard highlight, optional window reflection."""
    dx = (XN - x) / r
    dy = (YN - y) / r
    t = np.clip(dy * 0.5 + 0.5, 0, 1)
    col = vgrad(lighten(sky, 0.55), sky, y - r, y + r * 0.1)
    col = np.where((dy > 0.08)[..., None], vgrad(darken(sky, 0.5), ground, y, y + r), col)
    rim = np.clip(np.sqrt(dx * dx + dy * dy), 0, 1)
    col = col * (1 - 0.35 * rim[..., None] ** 3)
    m = ell(x, y, r)
    cv.shape(m, np.clip(col, 0, 1), bevel=0, shadow=sh, outline=ol, grad=0, ow=0.006)
    cv.add('#ffffff', ell(x - r * 0.38, y - r * 0.42, r * 0.16, r * 0.11, soft=2.0) * 0.95)
    cv.add('#ffffff', arc(x, y, r * 0.86, r * 0.86, 120, 160, r * 0.06, soft=1.5) * 0.35)
    if win:
        wm = rrect(x + r * 0.12, y - r * 0.30, x + r * 0.44, y - r * 0.12, r * 0.04, soft=1.0) * m
        cv.glow(wm, win, r * 0.15, 0.6)
        cv.add(win, wm)
    return m


def lumpy(cx, cy, r, seed, k=0.16, n=28, sx=1.0):
    rg = np.random.default_rng(seed)
    ph = rg.random(3) * 6.283
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = r * (1 + k * (0.6 * math.sin(2 * a + ph[0]) + 0.4 * math.sin(3 * a + ph[1]) + 0.3 * math.sin(5 * a + ph[2])))
        pts.append((cx + rr * sx * math.cos(a), cy + rr * math.sin(a)))
    return poly(pts, soft=1.0)


def rock(cv, x, y, r, seed, col='#7a6e62', k=0.18, light=(-0.6, -0.65), craters=4, ol=0.5, sh=0.0, sx=1.0, amb=0.1):
    m = lumpy(x, y, r, seed, k, sx=sx)
    cv.shape(m, sph(col, x, y, r * 1.15, light, amb, 0.12, 6), bevel=0, shadow=sh, outline=ol, grad=0, ow=0.006)
    rg = np.random.default_rng(seed + 7)
    for _ in range(craters):
        a = rg.random() * 6.283
        d = rg.random() ** 0.7 * r * 0.65
        cx_, cy_ = x + d * math.cos(a), y + d * math.sin(a)
        rr = r * (0.09 + 0.12 * rg.random())
        cm = ell(cx_, cy_, rr, soft=1.0) * m
        cv.mul(cm, 0.35)
        cv.add('#ffffff', np.clip(shift(cm, rr * 0.25, rr * 0.35) - cm, 0, 1) * 0.18)
    return m


def shrink(m, d=0.006):
    e = ndi.distance_transform_edt(m > 0.5) > d * U
    return blur(e.astype(np.float32), 0.0015)


def stripes(c1, c2, ang=45, period=0.07, duty=0.5):
    a = math.radians(ang)
    t = (XN * math.cos(a) + YN * math.sin(a)) / period
    f = t - np.floor(t)
    m = smooth(f, duty - 0.03, duty + 0.03) * (1 - smooth(f, 0.97, 1.0))
    return C(c1) * (1 - m[..., None]) + C(c2) * m[..., None]


def angle_of(cx, cy):
    return (np.degrees(np.arctan2(YN - cy, XN - cx)) + 360.0) % 360.0


def flare(cv, x, y, ang, L, w, col, core='#ffffff', strength=0.9):
    """Plume from (x, y) towards screen angle ang (deg, 0 = +x, 90 = down)."""
    a = math.radians(ang)
    dx, dy = math.cos(a), math.sin(a)
    px, py = -dy, dx
    m = poly([(x + px * w, y + py * w), (x + dx * L, y + dy * L), (x - px * w, y - py * w)], soft=2.0)
    cv.glow(m, col, w * 1.5, strength)
    cv.add(col, blur(m, w * 0.4) * strength)
    cm = poly([(x + px * w * 0.45, y + py * w * 0.45), (x + dx * L * 0.5, y + dy * L * 0.5), (x - px * w * 0.45, y - py * w * 0.45)], soft=2.0)
    cv.add(core, blur(cm, w * 0.3))


def wheel(cv, cx, cy, R, k=0.38, tilt=0.0, tube=0.04, col='#eef0f2', spokes=6, hub=0.045, win='#ffd890',
          backdark=0.35, light=(-0.6, -0.65), nwin=9, spoke_col=None, ol=0.55):
    """Torus habitat at a three-quarter angle: back half, spokes, hub, front half. Returns (ring, front)."""
    t = math.radians(tilt)

    def P(a, rr=R):
        x, y = rr * math.cos(math.radians(a)), rr * k * math.sin(math.radians(a))
        return (cx + x * math.cos(t) + y * math.sin(t), cy - x * math.sin(t) + y * math.cos(t))
    ringm = rot(sub(ell(cx, cy, R + tube, R * k + tube), ell(cx, cy, R - tube, max(0.004, R * k - tube * 0.75))), tilt, cx, cy)
    frontsel = rot(rect(XMIN - 1, cy, XMAX + 1, 3, soft=1.0), tilt, cx, cy)
    back = ringm * (1 - frontsel)
    front = ringm * frontsel
    cv.shape(back, darken(col, backdark), bevel=tube * 0.8, depth=1.4, gloss=0.3, shadow=0.2, outline=ol)
    if spokes:
        sm = lines([(P(0, 0.0), P(a)) for a in np.linspace(0, 360, spokes, endpoint=False) + 90], max(0.006, tube * 0.28))
        thin(cv, sm, spoke_col or darken(col, 0.15))
    if hub:
        ball(cv, cx, cy, hub, lighten(col, 0.1), light)
    cv.shape(front, col, bevel=tube * 0.8, depth=1.5, gloss=0.6, shadow=0.3, outline=ol)
    if nwin:
        ds = [P(a) + (max(0.005, tube * 0.18),) for a in np.linspace(15, 165, nwin)]
        wm = dots(ds, 0.8) * front
        cv.glow(wm, win, 0.012, 0.6)
        cv.add(win, wm)
    return ringm, front, P


def person(cv, cx, base, s, col, helm=None, visor='#24406e', skin='#d8a47a', larm=(100, 0.34), rarm=(80, 0.34),
           ang=0.0, legs=(-0.03, 0.03), sh=0.3, ol=0.55, gloss=0.35, vest=None, belt=None, bevel=None, hair=None):
    """Figure in work clothes or a light pressure suit (helm). Arms are (screen angle deg clockwise from +x, length / s).  With a visor, or bare-headed without a colour
    for the hair, it faces the viewer, else it is seen from behind; a dark skin colour = against the light.
    Returns the screen positions of the left and right hands (after rotation by ang about the hips)."""
    spot = lambda g, a, L: None if abs(a - 90) < 13 else (g * 0.15 + math.cos(math.radians(a)) * L, 0.71 - math.sin(math.radians(a)) * L)
    la, ra = spot(-1, *larm), spot(1, *rarm)
    dark = not helm and KP.lum(skin) < 0.30
    front = bool(helm and visor) or not (helm or hair or dark)
    before = '' if front else ('l' if la and la[0] > -0.02 else '') + ('r' if ra and ra[0] < 0.02 else '')
    hc = hair or KP.who(cx, 2)[1]
    if dark:
        skin, hc = mix('#9a7050', col, 0.74), mix('#1a1410', col, 0.55)
    r = KP.stand(cv, cx, base, s, col, skin=skin, hairc=hc, kind=KP.who(cx, 2)[2], front=front, la=la, ra=ra, ang=ang, helm=helm, visor=visor if helm else None,
                 feet=(-0.07 + legs[0], 0.07 + legs[1]), sh=sh, ol=ol, gloss=0.4 * gloss, belt=belt, trim=vest, before=before)
    return [r[2], r[3]]


def hand(cx, cy, s, ang=0.0, spread=1.0):
    """Mask of an open hand, fingers up; s = hand height."""
    palm = rrect(cx - s * 0.30, cy - s * 0.12, cx + s * 0.30, cy + s * 0.42, s * 0.12)
    m = palm
    for i in range(4):
        x0 = cx - s * 0.22 + i * s * 0.148
        ln = s * (0.42, 0.50, 0.47, 0.38)[i]
        m = union(m, line([(x0, cy - s * 0.05), (x0 + (i - 1.5) * s * 0.05 * spread, cy - s * 0.05 - ln)], s * 0.13))
    m = union(m, line([(cx + s * 0.26, cy + s * 0.22), (cx + s * 0.50, cy - s * 0.06)], s * 0.14))
    return rot(m, ang, cx, cy) if ang else m


def tunnel(cv, vx, vy, R, wall='#56626e', dark='#06080c', n=8, q=0.68, rib='#8a96a2', lamp='#dff0ff', kx=1.0,
           deck='#3a424c', ribw=0.07, lampk=0.7):
    """Round corridor seen down its length: ribs shrinking to the vanishing point (vx, vy), a deck and a lamp strip."""
    cv.fill(rgrad(vx, vy, R * 1.7, dark, wall, 0.8))
    r = R * 1.6
    for k in range(n):
        if r < 0.012:
            break
        t = k / float(n)
        m = ring(vx, vy, r * kx, r, max(0.004, r * ribw))
        cv.shape(m, mix(rib, dark, min(0.95, t * 1.1)), bevel=max(0.003, r * 0.03), gloss=0.3 * (1 - t), shadow=0,
                 outline=0.35 * (1 - t), ow=0.005)
        r *= q
    dm = poly([(XMIN - 0.1, 1.05), (XMAX + 0.1, 1.05), (vx + 0.035, vy + 0.03), (vx - 0.035, vy + 0.03)])
    cv.over(vgrad(dark, deck, vy, 1.0), dm)
    gm = Z()
    for k in range(-3, 4):
        gm = union(gm, line([(vx + k * 0.008, vy + 0.03), (vx + k * 0.33, 1.05)], 0.004))
    cv.mul(gm * dm, 0.35)
    if lamp:
        lm = poly([(vx - 0.004, vy - 0.02), (vx + 0.004, vy - 0.02), (vx + 0.05, -0.05), (vx - 0.05, -0.05)], soft=1.0)
        cv.glow(lm, lamp, 0.03, 0.5 * lampk)
        cv.add(lamp, lm * lampk)


def boxroom(vx, vy, hw, hh, soft=0.0015):
    """Per-pixel regions of a box room in one-point perspective. s = 1 on the back wall, growing towards the viewer."""
    dx = (XN - vx) / hw
    dy = (YN - vy) / hh
    s = np.maximum(np.abs(dx), np.abs(dy))
    side = (np.abs(dx) > np.abs(dy)) & (s > 1)
    f = lambda b: blur(b.astype(np.float32), soft)
    return dict(back=f(s <= 1), left=f(side & (dx < 0)), right=f(side & (dx > 0)),
                floor=f((~side) & (s > 1) & (dy > 0)), ceil=f((~side) & (s > 1) & (dy < 0)), s=s, dx=dx, dy=dy)


def paint_room(cv, R, back, left, right, floor, ceil, near=0.55):
    """Fill box room regions with colours, darker towards the back."""
    sh = np.clip(1.0 - near / np.maximum(R['s'], 1.0), 0, 1) * 0.55 + 0.45
    for key, col in (('back', back), ('left', left), ('right', right), ('floor', floor), ('ceil', ceil)):
        if col is None:
            continue
        c = col if isinstance(col, np.ndarray) else full3(col)
        if key != 'back':
            c = c * sh[..., None]
        cv.over(np.clip(c, 0, 1), R[key])


def wallpt(vx, vy, hw, hh, s, side, t):
    """Point on a side wall at depth scale s; t = -1 floor line .. +1 ceiling line."""
    return (vx + side * hw * s, vy - t * hh * s)


def wallquad(vx, vy, hw, hh, s0, s1, side, t0, t1):
    a, b = wallpt(vx, vy, hw, hh, s0, side, t0), wallpt(vx, vy, hw, hh, s1, side, t0)
    c, d = wallpt(vx, vy, hw, hh, s1, side, t1), wallpt(vx, vy, hw, hh, s0, side, t1)
    return [a, b, c, d]


def seated(cv, x, base, s, col, skin='#c89470', headset=None, back=True):
    """Head and shoulders of a seated person, seen from behind (back) or from the front."""
    sk, hc, wear = KP.who(2.3 * x + base, 4)
    c = KP.vary(col, int(abs(x) * 997) + 1, 0.05)
    KP.sit(cv, x, base, 1.14 * s, c, darken(sk, 0.25) if back else sk, hc, wear, front=not back, sh=0.25, ol=0.5, headset=headset, wide=1.05)


def screen(cv, pts, col, k=0.8, glow=0.02):
    m = poly(pts)
    cv.glow(m, col, glow, 0.5 * k)
    cv.over(col, m * k)
    return m


def laurel(cv, cx, cy, w, col='#e8c25a', n=6):
    """Two laurel branches rising from the bottom centre (cx, cy) to both sides; w = branch radius."""
    oc = (cx, cy - w * 0.75)
    r = w * 0.75
    lm = Z()
    st = Z()
    for sg in (-1, 1):
        angs = np.linspace(80, -25, n) if sg > 0 else np.linspace(100, 205, n)
        pts = [(oc[0] + r * math.cos(math.radians(a)), oc[1] + r * math.sin(math.radians(a))) for a in angs]
        st = union(st, line(pts, w * 0.045))
        for i in range(n - 1):
            (x, y), (nx, ny) = pts[i], pts[i + 1]
            tang = math.degrees(math.atan2(-(ny - y), nx - x))
            for side in (-1, 1):
                la = tang + side * 40
                L = w * 0.36
                lx, ly = x + math.cos(math.radians(la)) * L * 0.42, y - math.sin(math.radians(la)) * L * 0.42
                lm = union(lm, slim_leaf(lx, ly, L * 1.25, la))
    cv.shape(st, darken(col, 0.3), bevel=0.003, shadow=0.15, outline=0.35, ow=0.005)
    cv.shape(lm, col, bevel=0.008, gloss=0.6, shadow=0.25, outline=0.5, ow=0.005)


def slim_leaf(cx, cy, s, ang):
    """Narrow pointed leaf of length ~0.6 s pointing along ang (deg, counter-clockwise from +x)."""
    m = inter(ell(cx - s * 0.30, cy, s * 0.42), ell(cx + s * 0.30, cy, s * 0.42))
    return rot(m, ang + 90, cx, cy)


def clip_draw(cv, mask, fn):
    """Run a drawing call and keep its result only inside mask (a window onto another scene)."""
    saved = cv.img.copy()
    fn()
    cv.img = saved * (1 - mask[..., None]) + cv.img * mask[..., None]


def emblem_field(cv, col, hot, seed_noise=True):
    K.interior(cv, col, hot, 0.55, 0.52)


# ============================================================== BM - WARDENS
@reg
def hz_keyed_armoury():
    cv = Canvas(9101)
    K.interior(cv, '#101418', '#3a444e', 0.5, 0.4)
    cv.over(stripes('#262c32', '#1c2126', 90, 0.06), band(0.0, 1.0) * 0.5)
    cab = rrect(0.12, 0.10, 0.88, 0.90, 0.03)
    cv.shape(cab, vgrad('#7c8894', '#4a545e', 0.1, 0.9), bevel=0.02, gloss=0.4, shadow=0.45)
    cv.shape(rrect(0.16, 0.14, 0.84, 0.86, 0.02), '#1a1f24', bevel=0.012, depth=-1.0, shadow=0, outline=0.4, gloss=0.1)
    for i, x in enumerate((0.29, 0.50, 0.71)):
        hol = rrect(x - 0.065, 0.46, x + 0.065, 0.80, 0.03)
        cv.shape(hol, '#2e3338', bevel=0.012, gloss=0.25, shadow=0.35)
        grip = poly([(x - 0.055, 0.47), (x + 0.045, 0.47), (x + 0.075, 0.22), (x - 0.025, 0.22)])
        cv.shape(grip, '#565e66', bevel=0.016, gloss=0.4, shadow=0.35)
        slide = rrect(x - 0.075, 0.43, x + 0.075, 0.50, 0.015)
        cv.shape(slide, '#8a949e', bevel=0.01, gloss=0.6, shadow=0.2)
        pad = rrect(x - 0.03, 0.26, x + 0.05, 0.41, 0.02)
        cv.glow(pad, '#3cff6a', 0.03, 0.9)
        cv.shape(pad, '#3ce86a', bevel=0.008, gloss=0.7, shadow=0, outline=0.4, ow=0.005)
        hm = hand(x + 0.01, 0.345, 0.09, ang=-8)
        cv.over('#0e4a1e', hm * pad * 0.85)
    cv.shape(rect(0.16, 0.81, 0.84, 0.86), '#9aa4ae', bevel=0.008, gloss=0.5, shadow=0.2)
    lamp = ell(0.5, 0.155, 0.035, 0.016)
    cv.glow(lamp, '#3cff6a', 0.03, 0.6)
    cv.add('#c8ffd0', lamp)
    return fin(cv, 'steel')


@reg
def hz_thermal_decoy_field():
    cv = Canvas(9102)
    K.space(cv, '#05123a', neb='#0f2e7a', nstars=45)
    cx, cy = 0.5, 0.52
    for i in range(12):
        a = 2 * math.pi * i / 12 + 0.2
        rr = 0.33 + 0.05 * math.sin(i * 2.3)
        x, y = cx + rr * math.cos(a), cy + rr * 0.86 * math.sin(a)
        r = 0.032 + 0.008 * ((i * 7) % 3) / 2.0
        m = ell(x, y, r) if i % 2 == 0 else rot(rect(x - r * 1.1, y - r * 0.7, x + r * 1.1, y + r * 0.7), 30 * i, x, y)
        cv.glow(m, '#ff7a1a', 0.05, 1.0)
        cv.shape(m, rgrad(x - r * 0.3, y - r * 0.3, r * 1.6, '#fff0b0', '#ff8a24'), bevel=r * 0.5, gloss=0.5, shadow=0, outline=0.3, ow=0.005)
    cv.glow(ell(cx, cy, 0.17, 0.08), '#ff6a10', 0.06, 0.35)
    wheel(cv, cx, cy, 0.17, k=0.46, tilt=-12, tube=0.034, col='#3a4048', spokes=4, hub=0.036, win='#ff9a40', nwin=6,
          backdark=0.5)
    return fin(cv, 'steel')


@reg
def hz_arrivals_quarantine_dock():
    cv = Canvas(9103)
    K.space(cv, '#03061a', nstars=55)
    K.limb(cv, 'earth', 0.86, 0.95)
    hull = ell(-0.42, 0.50, 0.58, 0.95)
    cv.shape(hull, sph('#d8dde4', -0.30, 0.38, 0.7, (-0.3, -0.7), 0.25, 0.3, 10), bevel=0, shadow=0, outline=0.6, grad=0)
    seams = Z()
    for y in (0.22, 0.40, 0.58, 0.76):
        seams = union(seams, line([(0.0, y), (0.16, y + 0.004)], 0.005))
    cv.mul(seams * hull, 0.35)
    tube = rect(0.12, 0.41, 0.70, 0.59)
    cv.shape(tube, vgrad('#f4f6f8', '#8a929c', 0.41, 0.59), bevel=0.02, gloss=0.5, shadow=0.35)
    glass = rrect(0.20, 0.31, 0.50, 0.69, 0.03)
    cv.shape(glass, vgrad('#bfe8f4', '#3a8aa8', 0.31, 0.69), bevel=0.02, gloss=0.9, shadow=0.35, outline=0.6)
    cv.over('#0e2a3a', rrect(0.235, 0.35, 0.465, 0.65, 0.02) * 0.45)
    person(cv, 0.35, 0.645, 0.27, '#f2f2ee', helm=None, skin='#c8946a', larm=(100, 0.3), rarm=(80, 0.3), sh=0.2, ol=0.45)
    cv.add('#ffffff', poly([(0.22, 0.33), (0.30, 0.33), (0.24, 0.67), (0.21, 0.67)], soft=2.0) * 0.35)
    fr = union(rect(0.20, 0.31, 0.215, 0.69), rect(0.485, 0.31, 0.50, 0.69), rect(0.20, 0.31, 0.50, 0.325), rect(0.20, 0.675, 0.50, 0.69))
    cv.shape(fr, '#e8ecf0', bevel=0.004, shadow=0, outline=0.4, gloss=0.6)
    col = rect(0.52, 0.36, 0.70, 0.64)
    cv.shape(col, stripes('#f4f4f2', '#d8261e', 0, 0.045), bevel=0.02, gloss=0.5, shadow=0.3)
    face = ell(0.71, 0.50, 0.06, 0.17)
    cv.shape(face, '#c8ced6', bevel=0.02, gloss=0.6, shadow=0.2)
    cv.shape(ell(0.715, 0.50, 0.035, 0.11), '#3a4250', bevel=0.012, depth=-1, shadow=0, outline=0.4)
    cv.shape(ring(0.71, 0.50, 0.06, 0.17, 0.018), '#d8261e', bevel=0.006, gloss=0.6, shadow=0, outline=0.4)
    ship = union(ell(0.86, 0.50, 0.07, 0.065), rect(0.78, 0.47, 0.86, 0.53))
    cv.shape(ship, '#e6eaee', bevel=0.02, gloss=0.6, shadow=0.3)
    cv.add('#ffe6a0', ell(0.84, 0.48, 0.012, soft=1.0))
    return fin(cv, 'steel')


@reg
def hz_hull_constabulary():
    cv = Canvas(9104)
    tunnel(cv, 0.56, 0.40, 0.55, wall='#3a4c66', dark='#060a14', rib='#7c8ea8', lamp='#cfe0ff', deck='#2a3444')
    hands = person(cv, 0.45, 0.93, 0.70, '#e6ecf2', helm='#eef2f6', visor='#1e4e9a', larm=(108, 0.33), rarm=(-35, 0.33),
                   vest=None, belt='#2a5ad0')
    cv.shape(rect(0.345, 0.41, 0.555, 0.445), '#2a62d8', bevel=0.006, gloss=0.5, shadow=0, outline=0.3)
    hx, hy = hands[1]
    tip = (hx + 0.13, hy - 0.16)
    bat = line([(hx - 0.02, hy + 0.025), tip], 0.026)
    cv.shape(bat, '#2a2e36', bevel=0.008, gloss=0.6, shadow=0.3)
    pts = [tip]
    rg = np.random.default_rng(4)
    for i in range(6):
        pts.append((tip[0] + 0.02 + i * 0.016 + rg.normal(0, 0.012), tip[1] - 0.02 - i * 0.012 + rg.normal(0, 0.014)))
    am = union(line(pts, 0.008, soft=1.0), line([tip, (tip[0] - 0.03, tip[1] - 0.06), (tip[0] - 0.01, tip[1] - 0.1)], 0.006, soft=1.0))
    cv.glow(ell(tip[0], tip[1], 0.03), '#4aa8ff', 0.05, 1.0)
    cv.glow(am, '#4aa8ff', 0.02, 1.0)
    cv.add('#e8f6ff', am)
    cv.shape(ell(hx, hy, 0.03), '#d8dee6', bevel=0.01, gloss=0.4, shadow=0, outline=0.45)
    return fin(cv, 'steel')


@reg
def hz_customs_scanning_hall():
    cv = Canvas(9105)
    K.interior(cv, '#0c0a08', '#2c2820', 0.55, 0.5)
    cv.shape(band(0.80, 1.1), vgrad('#3a3630', '#1a1814', 0.8, 1.0), bevel=0, shadow=0, outline=0.5, grad=0)
    rails = union(rect(XMIN, 0.785, XMAX, 0.80), rect(XMIN, 0.84, XMAX, 0.855))
    cv.shape(rails, '#6a7078', bevel=0.004, gloss=0.5, shadow=0.2)
    cx, cy, rx, ry, w = 0.56, 0.52, 0.15, 0.36, 0.075
    rm = ring(cx, cy, rx, ry, w)
    back = rm * (XN > cx)
    front = rm * (XN <= cx)
    cv.shape(back, '#4a525c', bevel=0.02, gloss=0.3, shadow=0.2)
    cbox = [(0.07, 0.40), (0.56, 0.40), (0.56, 0.78), (0.07, 0.78)]
    cm = poly(cbox)
    corr = stripes('#7a8692', '#5a646e', 0, 0.032)
    cv.shape(cm, corr, bevel=0.012, gloss=0.4, shadow=0.4)
    cv.over('#a8b2bc', rect(0.07, 0.40, 0.56, 0.425) * 0.8)
    xbox = [(0.56, 0.40), (0.93, 0.40), (0.93, 0.78), (0.56, 0.78)]
    xm = poly(xbox)
    cv.over('#2a1a04', xm * 0.55)
    edge = sub(xm, rect(0.575, 0.415, 0.915, 0.765))
    cv.glow(edge, '#ffae2a', 0.025, 0.9)
    cv.add('#ffd27a', edge)
    inner = Z()
    for (x0, y0, x1, y1) in ((0.60, 0.58, 0.72, 0.75), (0.74, 0.50, 0.89, 0.75), (0.62, 0.45, 0.70, 0.57)):
        inner = union(inner, sub(rect(x0, y0, x1, y1), rect(x0 + 0.012, y0 + 0.012, x1 - 0.012, y1 - 0.012)))
    inner = union(inner, ell(0.81, 0.62, 0.035) - ell(0.81, 0.62, 0.022))
    cv.glow(inner, '#ff9a1a', 0.02, 0.8)
    cv.add('#ffc860', np.clip(inner, 0, 1) * 0.9)
    cv.shape(front, '#8a94a0', bevel=0.022, gloss=0.6, shadow=0.35)
    lip = arc(cx, cy, rx - w * 0.38, ry - w * 0.38, 95, 265, 0.012)
    cv.glow(lip, '#ffb030', 0.02, 0.9)
    cv.add('#ffe0a0', lip)
    return fin(cv, 'steel')


@reg
def hz_acoustic_fire_brigade():
    cv = Canvas(9106)
    K.interior(cv, '#1a1012', '#4e3236', 0.6, 0.5)
    cv.shape(band(0.86, 1.1), '#2a1e20', bevel=0, shadow=0, outline=0.4, grad=0)
    hands = person(cv, 0.24, 0.92, 0.66, '#f0f0ee', helm='#f4f4f2', visor='#c83a2a', larm=(-5, 0.30), rarm=(5, 0.34),
                   belt='#d0281e', legs=(-0.06, 0.05))
    cv.shape(rect(0.14, 0.50, 0.34, 0.53), '#d0281e', bevel=0.004, shadow=0, outline=0.3)
    hx, hy = hands[1]
    horn = poly([(hx - 0.02, hy - 0.03), (hx + 0.10, hy - 0.045), (hx + 0.20, hy - 0.13), (hx + 0.20, hy + 0.11), (hx + 0.10, hy + 0.035), (hx - 0.02, hy + 0.03)])
    cv.shape(horn, hgrad('#f4f4f2', '#b8bec6', hx, hx + 0.2), bevel=0.016, gloss=0.6, shadow=0.35)
    cv.shape(ell(hx + 0.20, hy - 0.01, 0.022, 0.12), '#d0281e', bevel=0.008, gloss=0.5, shadow=0)
    mx, my = hx + 0.20, hy - 0.01
    for i, r in enumerate((0.09, 0.15, 0.21, 0.27)):
        am = arc(mx, my, r, r * 1.05, -42, 42, 0.012 - i * 0.0015)
        cv.glow(am, '#4aa8ff', 0.012, 0.7)
        cv.add('#bfe2ff', am * (0.95 - i * 0.15))
    fx, fy = 0.82, 0.62
    cv.glow(ell(fx, fy, 0.07), '#ff7a1a', 0.06, 0.9)
    fl = union(ell(fx, fy + 0.02, 0.05), poly([(fx - 0.045, fy + 0.01), (fx + 0.04, fy - 0.10), (fx + 0.07, fy - 0.03), (fx + 0.045, fy + 0.02)], soft=2.0))
    cv.shape(fl, '#ff6a1c', bevel=0.02, gloss=0.3, shadow=0, outline=0.3)
    cv.shape(ell(fx, fy + 0.02, 0.026), '#ffd23a', bevel=0.01, shadow=0, outline=0)
    cv.add('#fff8d0', ell(fx, fy + 0.025, 0.012, soft=1.5))
    return fin(cv, 'steel')


@reg
def hz_screened_command_post():
    cv = Canvas(9107)
    vx, vy, hw, hh = 0.5, 0.40, 0.20, 0.14
    R = boxroom(vx, vy, hw, hh)
    cu = '#7a4a26'
    paint_room(cv, R, back=vgrad('#4a2c16', '#2a180c', 0.26, 0.54), left=cu, right=cu, floor='#1a1410', ceil='#3a2412')
    mesh = np.maximum(smooth(np.cos(XN * 2 * math.pi * 26), 0.80, 0.95), smooth(np.cos(YN * 2 * math.pi * 26), 0.80, 0.95))
    walls = R['back'] + R['left'] + R['right'] + R['ceil']
    cv.add('#e8a060', mesh * walls * 0.35)
    cv.mul(mesh * walls, 0.25)
    for side in (-1, 1):
        for k in range(4):
            y0 = 0.18 + k * 0.12
            pts = [(0.5 + side * 0.62, y0 + 0.02), (0.5 + side * 0.50, y0 - 0.02), (0.5 + side * 0.42, y0 + 0.01)]
            fm = line(pts, 0.004, soft=1.0) * (np.abs(XN - 0.5) > 0.40)
            cv.add('#4a8aff', fm * 0.5)
    tx, ty = 0.5, 0.70
    cv.shape(poly([(tx - 0.06, ty + 0.04), (tx + 0.06, ty + 0.04), (tx + 0.09, 0.93), (tx - 0.09, 0.93)]), '#2a2e36', bevel=0.01, shadow=0.3)
    top = ell(tx, ty, 0.33, 0.11)
    cv.shape(top, '#1c2434', bevel=0.016, gloss=0.4, shadow=0.4, outline=0.6)
    surf = ell(tx, ty - 0.005, 0.29, 0.09)
    cv.glow(surf, '#3a9aff', 0.07, 0.8)
    cv.over(rgrad(tx, ty, 0.3, '#9ad8ff', '#1a5ad0'), surf)
    om = Z()
    for (rx, ry) in ((0.08, 0.025), (0.16, 0.05), (0.24, 0.075)):
        om = union(om, ring(tx, ty - 0.005, rx, ry, 0.006))
    cv.add('#e8f6ff', om * surf * 0.8)
    for (x, y) in ((tx + 0.12, ty - 0.035), (tx - 0.20, ty + 0.03), (tx + 0.05, ty + 0.06)):
        cv.add('#ffffff', ell(x, y, 0.012, soft=1.0))
    cv.add('#ffcf5a', ell(tx, ty - 0.005, 0.02, soft=1.0))
    cone = poly([(tx - 0.28, ty - 0.01), (tx + 0.28, ty - 0.01), (tx + 0.10, 0.30), (tx - 0.10, 0.30)], soft=3.0)
    cv.add('#3a8aff', blur(cone, 0.03) * 0.18)
    return fin(cv, 'steel')


@reg
def hz_automatic_hatch_network():
    cv = Canvas(9108)
    cv.fill(vgrad('#3a444e', '#22282e'))
    pan = Z()
    for x in (0.12, 0.88):
        pan = union(pan, rect(x - 0.004, 0.0, x + 0.004, 1.0))
    cv.mul(pan, 0.4)
    cx, cy, R = 0.56, 0.54, 0.30
    op = ell(cx, cy, R)
    cv.over('#06080c', op)
    g =rgrad(cx + 0.03, cy - 0.02, R, '#020305', '#2a3440', 1.0)
    cv.over(g, op)
    for k, r in enumerate((0.22, 0.15, 0.10, 0.065)):
        cv.add('#6a7a8a', ring(cx + 0.03 * (k + 1) / 4, cy - 0.02 * (k + 1) / 4, r, r, 0.008) * op * (0.5 - k * 0.1))
    fr = ring(cx, cy, R + 0.02, R + 0.02, 0.06)
    cv.shape(fr, '#8a96a2', bevel=0.022, gloss=0.6, shadow=0.4)
    dx, dw = cx - R + 0.02, 0.15
    door = ell(dx, cy, dw, R * 0.98)
    edge = ell(dx + 0.035, cy, dw, R * 0.98)
    cv.shape(union(door, edge), '#4a545e', bevel=0.01, gloss=0.3, shadow=0.45)
    cv.shape(door, hgrad('#c0cad4', '#7a8692', dx - dw, dx + dw), bevel=0.02, gloss=0.6, shadow=0)
    cv.shape(ring(dx, cy, dw * 0.55, R * 0.55, 0.018), '#e8a020', bevel=0.006, gloss=0.6, shadow=0.2)
    sp = union(line([(dx, cy - R * 0.55), (dx, cy + R * 0.55)], 0.012), line([(dx - dw * 0.55, cy), (dx + dw * 0.55, cy)], 0.012))
    cv.shape(sp, '#e8a020', bevel=0.004, shadow=0.1, outline=0.4)
    arcm = arc(cx - 0.02, cy + 0.06, R * 0.8, R * 0.45, 200, 250, 0.006)
    cv.add('#ffffff', arcm * 0.35)
    lx, ly = cx + 0.10, 0.12
    cv.shape(rrect(lx - 0.10, ly - 0.035, lx + 0.10, ly + 0.035, 0.02), '#1a1e24', bevel=0.008, shadow=0.3)
    cv.glow(ell(lx + 0.05, ly, 0.022), '#ff2a1a', 0.05, 1.0)
    cv.shape(ell(lx + 0.05, ly, 0.022), '#ff3a2a', bevel=0.008, gloss=0.8, shadow=0, outline=0.4)
    cv.shape(ell(lx - 0.05, ly, 0.022), '#1e5a2a', bevel=0.008, gloss=0.5, shadow=0, outline=0.4)
    cv.add('#3cff6a', ell(lx - 0.05, ly, 0.01, soft=1.0) * 0.4)
    return fin(cv, 'steel')


@reg
def hz_puncture_repair_swarm():
    cv = Canvas(9109)
    K.space(cv, '#030614', nstars=35)
    plate = poly([(0.10, 0.20), (0.86, 0.10), (0.92, 0.84), (0.14, 0.92)])
    cv.shape(plate, agrad('#d8dde4', '#7a8490', 40), bevel=0.02, gloss=0.5, shadow=0.4)
    seams = union(line([(0.48, 0.15), (0.53, 0.88)], 0.006), line([(0.12, 0.56), (0.89, 0.47)], 0.006))
    cv.mul(seams * plate, 0.35)
    riv = []
    for (x, y) in ((0.16, 0.25), (0.82, 0.16), (0.87, 0.79), (0.19, 0.87), (0.46, 0.18), (0.50, 0.86)):
        riv.append((x, y, 0.012))
    cv.shape(dots(riv) * plate, '#c8ced6', bevel=0.006, gloss=0.7, shadow=0.2, outline=0.4)
    hx, hy = 0.58, 0.52
    hole = star(hx, hy, 0.075, 6, 0.38, rot=0.3)
    cv.over('#3a2a20', blur(star(hx, hy, 0.10, 6, 0.5, rot=0.3), 0.01) * 0.7)
    cv.over('#000000', hole)
    cv.add('#ff9a4a', np.clip(star(hx, hy, 0.085, 6, 0.42, rot=0.3) - hole, 0, 1) * 0.5)
    rg = np.random.default_rng(91)
    for arm in range(3):
        a0 = arm * 2.094 + 0.3
        for i in range(16):
            t = i / 15.0
            r = 0.40 * (1 - t) + 0.05
            a = a0 + t * 2.4
            x, y = hx + r * math.cos(a) + rg.normal(0, 0.01), hy + r * math.sin(a) * 0.9 + rg.normal(0, 0.01)
            if not (0.08 < x < 0.92 and 0.08 < y < 0.92):
                continue
            sz = 0.013 + 0.008 * (1 - t)
            cv.glow(ell(x, y, sz), '#2a8aff', 0.022, 1.0)
            cv.over('#1a4a9a', ell(x, y, sz * 1.15) * 0.8)
            cv.add('#f4faff', ell(x, y, sz * 0.75, soft=1.0))
            if i % 4 == 2:
                glint(cv, x, y, 0.035, '#d8f0ff', 0.8)
    return fin(cv, 'steel')


@reg
def hz_militia_drill_hall():
    cv = Canvas(9110)
    cv.fill(vgrad('#3a3a30', '#5a5848'))
    win = rect(XMIN, 0.06, XMAX, 0.16)
    cv.over(vgrad('#04081a', '#0c1838', 0.06, 0.16), win)
    for i in range(14):
        x, y = randx(cv.rng), 0.07 + 0.08 * cv.rng.random()
        cv.add('#ffffff', ell(x, y, 0.004, soft=1.0) * 0.8)
    cv.shape(union(rect(XMIN, 0.05, XMAX, 0.065), rect(XMIN, 0.155, XMAX, 0.17)), '#8a8a78', bevel=0.004, shadow=0.2, outline=0.4)
    ex, ey = 0.5, 0.29
    cv.shape(ell(ex, ey, 0.085), '#e8d8a0', bevel=0.012, gloss=0.5, shadow=0.3)
    cv.shape(ring(ex, ey, 0.055, 0.055, 0.014), '#6a7a3a', bevel=0.004, shadow=0, outline=0.3)
    sp = lines([((ex - 0.055, ey), (ex + 0.055, ey)), ((ex, ey - 0.055), (ex, ey + 0.055))], 0.008)
    cv.over('#6a7a3a', sp * ell(ex, ey, 0.06))
    floor = band(0.70, 1.1)
    cv.shape(floor, vgrad('#8a7a5a', '#5a4a34', 0.7, 1.0), bevel=0, shadow=0, outline=0.4, grad=0)
    fl = Z()
    for k in range(-6, 7):
        fl = union(fl, line([(0.5 + k * 0.05, 0.70), (0.5 + k * 0.16, 1.02)], 0.003))
    cv.mul(fl * floor, 0.3)
    olive = '#66763a'
    for x in (0.20, 0.36, 0.52):
        person(cv, x + 0.03, 0.68, 0.30, darken(olive, 0.25), helm='#c8ccbc', visor=None, larm=(98, 0.33), rarm=(82, 0.33), sh=0.2, ol=0.45)
    for x in (0.12, 0.30, 0.48):
        person(cv, x, 0.93, 0.44, olive, helm='#f2f2ea', visor=None, larm=(98, 0.33), rarm=(82, 0.33), belt='#3a3a2a')
    rx, rb = 0.76, 0.93
    leg = union(line([(rx - 0.05, rb - 0.24), (rx - 0.06, rb - 0.02)], 0.045), line([(rx + 0.05, rb - 0.24), (rx + 0.06, rb - 0.02)], 0.045))
    cv.shape(leg, '#7a8692', bevel=0.012, gloss=0.5, shadow=0.3)
    body = rrect(rx - 0.10, rb - 0.48, rx + 0.10, rb - 0.22, 0.03)
    cv.shape(body, '#a8b4c0', bevel=0.02, gloss=0.6, shadow=0.35)
    arms = union(line([(rx - 0.10, rb - 0.44), (rx - 0.13, rb - 0.26)], 0.04), line([(rx + 0.10, rb - 0.44), (rx + 0.13, rb - 0.26)], 0.04))
    cv.shape(arms, '#8a96a2', bevel=0.012, gloss=0.5, shadow=0.3)
    head = rrect(rx - 0.055, rb - 0.58, rx + 0.055, rb - 0.48, 0.02)
    cv.shape(head, '#c8d2dc', bevel=0.012, gloss=0.6, shadow=0.3)
    vz = rect(rx - 0.04, rb - 0.545, rx + 0.04, rb - 0.52)
    cv.glow(vz, '#5ad0ff', 0.015, 0.8)
    cv.add('#bff0ff', vz)
    return fin(cv, 'steel')


@reg
def hz_weapons_autonomy_board():
    cv = Canvas(9111)
    K.interior(cv, '#1c120a', '#5a3e24', 0.5, 0.35)
    cone = poly([(0.47, 0.02), (0.53, 0.02), (0.78, 0.66), (0.22, 0.66)], soft=3.0)
    cv.add('#ffd890', blur(cone, 0.03) * 0.18)
    for x in (0.18, 0.34, 0.66, 0.82):
        seated(cv, x, 0.62, 0.17, '#3a2a20', skin='#b88a60', back=False)
    cx, cy = 0.5, 0.72
    cv.shape(ell(cx, cy + 0.035, 0.40, 0.14), '#4a2c16', bevel=0.01, shadow=0.4, outline=0.6)
    cv.shape(ell(cx, cy, 0.40, 0.13), rgrad(cx - 0.1, cy - 0.04, 0.45, '#b07a4a', '#6a4224'), bevel=0.016, gloss=0.4, shadow=0, outline=0.6)
    cv.shape(ring(cx, cy, 0.30, 0.095, 0.01), '#e8c25a', bevel=0.003, shadow=0, outline=0.2, gloss=0.6)
    wires = lines([((0.44, 0.0), (0.46, 0.27)), ((0.56, 0.0), (0.54, 0.27))], 0.004)
    cv.over('#c8b080', wires * 0.8)
    mx, my = 0.5, 0.36
    cv.shape(rect(mx - 0.13, my, mx + 0.13, my + 0.05), '#8a949e', bevel=0.01, gloss=0.6, shadow=0.35)
    cv.shape(ell(mx, my, 0.10, 0.08) * band(-1, my + 0.003), '#b8c2cc', bevel=0.02, gloss=0.7, shadow=0)
    cv.shape(rrect(mx + 0.04, my - 0.045, mx + 0.22, my - 0.02, 0.01), '#6a747e', bevel=0.008, gloss=0.6, shadow=0.3)
    cv.glow(ell(mx, my, 0.12), '#ffd27a', 0.04, 0.35)
    cv.shape(line([(0.26, 1.02), (0.25, 0.62)], 0.07), '#2c3a5a', bevel=0.02, gloss=0.3, shadow=0.35)
    hm = hand(0.25, 0.53, 0.14, ang=6)
    cv.shape(hm, '#e2b48a', bevel=0.02, gloss=0.4, shadow=0.35, outline=0.6)
    return fin(cv, 'steel')


@regs
def hz_rescue_coordination_centre():
    cv = Canvas(9112)
    if MODE == 'splash':
        cv.fill(vgrad('#030614', '#0c1838'))
        wt = lambda x: 0.10 + 0.10 * ((x - 0.5) / 0.75) ** 2
        wb = lambda x: 0.60 + 0.07 * ((x - 0.5) / 0.75) ** 2
        disp = ((YN > wt(XN)) & (YN < wb(XN))).astype(np.float32)
        disp = blur(disp, 0.002)
        cv.over(vgrad('#0a1a3e', '#06102a', 0.1, 0.65), disp)
        grid = np.maximum(smooth(np.cos(XN * 2 * math.pi * 14), 0.94, 1.0), smooth(np.cos(YN * 2 * math.pi * 14), 0.94, 1.0))
        cv.add('#2a5aa0', grid * disp * 0.35)
        rg = np.random.default_rng(12)
        om = Z()
        cm = Z()
        for i in range(14):
            x = XMIN + 0.1 + (XMAX - XMIN - 0.2) * rg.random()
            y = 0.22 + 0.32 * rg.random()
            if 0.26 < x < 0.74:
                continue
            rr = 0.04 + 0.08 * rg.random()
            om = union(om, rot(ring(x, y, rr, rr * 0.45, 0.004), rg.random() * 60 - 30, x, y))
            a = rg.random() * 6.28
            px_, py_ = x + rr * math.cos(a), y + rr * 0.45 * math.sin(a)
            cm = union(cm, regpoly(px_, py_, 0.012, 3, rg.random() * 6))
        cv.glow(om, '#ff9a3a', 0.008, 0.6)
        cv.add('#ffcf8a', om * disp * 0.9)
        cv.add('#ffffff', cm * disp)
        for (x, y) in ((-0.05, 0.38), (1.05, 0.40)):
            cv.shape(ell(x, y, 0.05) * disp, sph('#3a7ad0', x, y, 0.05), bevel=0, shadow=0, outline=0.3, grad=0)
        win = rrect(0.28, 0.14, 0.72, 0.55, 0.03)
        cv.over(vgrad('#000208', '#050a24', 0.14, 0.55), win)
        for i in range(25):
            x, y = 0.29 + 0.42 * cv.rng.random(), 0.15 + 0.3 * cv.rng.random()
            cv.add('#ffffff', ell(x, y, 0.0025 + 0.002 * cv.rng.random(), soft=1.0) * win * 0.8)
        clip_draw(cv, win, lambda: K.planet(cv, 0.5, 1.25, 0.78, 'earth', light=(-0.3, -0.9)))
        tx, ty = 0.58, 0.30
        flare(cv, tx - 0.02, ty + 0.025, 150, 0.16, 0.014, '#ffb060')
        tug = rot(union(rrect(tx - 0.035, ty - 0.012, tx + 0.035, ty + 0.012, 0.008), ell(tx + 0.035, ty, 0.014)), 25, tx, ty)
        cv.shape(tug, '#f2f2ee', bevel=0.008, gloss=0.6, shadow=0)
        cv.add('#ff9a3a', rot(rect(tx - 0.01, ty - 0.012, tx + 0.005, ty + 0.012), 25, tx, ty) * 0.8)
        cv.shape(sub(rrect(0.27, 0.13, 0.73, 0.56, 0.035), rrect(0.285, 0.145, 0.715, 0.545, 0.03)), '#3a4458', bevel=0.006, gloss=0.4, shadow=0.3)
        cv.mul(band(0.62, 1.2), 0.2)
        dr = sub(ell(0.5, 1.12, 1.0, 0.42), ell(0.5, 1.18, 0.78, 0.32))
        cv.shape(dr, vgrad('#1a2440', '#0a1020', 0.7, 1.0), bevel=0.01, gloss=0.3, shadow=0.4)
        cv.glow(arc(0.5, 1.12, 1.0, 0.42, 200, 340, 0.006), '#ff8a2a', 0.01, 0.6)
        cv.add('#ffb060', arc(0.5, 1.12, 1.0, 0.42, 200, 340, 0.004))
        for i, x in enumerate(np.linspace(-0.15, 1.15, 9)):
            yb = 1.12 - 0.42 * math.sqrt(max(0.0, 1 - ((x - 0.5) / 1.0) ** 2))
            sc = screen(cv, [(x - 0.05, yb - 0.075), (x + 0.05, yb - 0.075), (x + 0.045, yb - 0.01), (x - 0.045, yb - 0.01)], '#5ab0ff', 0.55)
            seated(cv, x + 0.01, yb + 0.07, 0.13, '#22304a', skin='#c08860', headset='#e8ecf0')
        return fin(cv, 'silver', 'silver')
    K.interior(cv, '#081028', '#1c3672', 0.55, 0.52)
    cx, cy, r, w = 0.54, 0.55, 0.255, 0.10
    rm = ring(cx, cy, r, r, w)
    seg = ((angle_of(cx, cy) // 45) % 2).astype(np.float32)
    col = full3('#f4f4f0') * (1 - seg[..., None]) + C('#ff6a1a') * seg[..., None]
    cv.shape(rm, col, bevel=0.04, depth=1.3, gloss=0.6, shadow=0.45)
    cv.shape(ring(cx, cy, r, r, w * 0.12), '#c8ccd2', bevel=0.003, shadow=0, outline=0.3)
    om = rot(ring(cx, cy, 0.13, 0.055, 0.012), 25, cx, cy)
    cv.shape(om, '#e8eef6', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.4)
    cv.shape(ell(cx, cy, 0.045), sph('#3a8ad8', cx, cy, 0.045), bevel=0, shadow=0, outline=0.5, grad=0)
    sx, sy = rpt((cx, cy), (cx + 0.13, cy), 25)
    sm = star(sx, sy, 0.05, 5, 0.45)
    cv.glow(sm, '#fff0a0', 0.03, 0.8)
    cv.shape(sm, '#fff4c0', bevel=0.01, gloss=0.8, shadow=0.2, outline=0.4)
    return fin(cv, 'silver', 'silver')


@reg
def hz_passive_sensor_picket():
    cv = Canvas(9113)
    K.space(cv, '#0a0618', neb='#3a1468', nstars=80)
    sx, sy = 0.80, 0.22
    sm = poly([(sx - 0.07, sy + 0.02), (sx + 0.07, sy - 0.01), (sx + 0.05, sy + 0.02), (sx - 0.06, sy + 0.035)])
    cv.over('#000000', sm)
    cv.add('#8a5ad8', np.clip(blur(sm, 0.006) - sm, 0, 1) * 1.5)
    cx, cy = 0.46, 0.58
    disc = rot(ell(cx, cy, 0.36, 0.20), 12, cx, cy)
    under = rot(ell(cx + 0.01, cy + 0.03, 0.36, 0.20), 12, cx, cy)
    cv.shape(under, '#100c18', bevel=0.01, shadow=0.3, outline=0.6)
    cv.shape(disc, rgrad(cx - 0.1, cy - 0.06, 0.4, '#3a3448', '#0c0a12'), bevel=0.02, gloss=0.4, shadow=0, outline=0.6)
    cv.shape(rot(ring(cx, cy, 0.34, 0.185, 0.016), 12, cx, cy), '#c8ccd8', bevel=0.005, gloss=0.8, shadow=0, outline=0.3)
    for a in range(0, 360, 30):
        x, y = rpt((cx, cy), (cx + 0.29 * math.cos(math.radians(a)), cy + 0.155 * math.sin(math.radians(a))), 12)
        cv.add('#8a6ad8', ell(x, y, 0.006, soft=1.0) * 0.8)
    lx, ly = cx + 0.01, cy - 0.05
    lens = rot(ell(lx, ly, 0.17, 0.12), 12, lx, ly)
    cv.shape(lens, '#1a1030', bevel=0.02, shadow=0.3, outline=0.6)
    cv.shape(rot(ell(lx, ly - 0.012, 0.14, 0.095), 12, lx, ly), rgrad(lx - 0.05, ly - 0.06, 0.18, '#c8a8ff', '#2a0e5a'), bevel=0.04, depth=1.4, gloss=1.0, shadow=0, outline=0.4)
    cv.add('#ffffff', ell(lx - 0.06, ly - 0.06, 0.035, 0.018, soft=2.0) * 0.8)
    cv.add('#e0d0ff', ell(lx + 0.05, ly - 0.01, 0.006, soft=1.0))
    return fin(cv, 'steel')


@reg
def hz_outbreak_isolation_ring():
    cv = Canvas(9114)
    K.space(cv, '#030a14', nstars=50)
    K.planet(cv, 0.06, 1.05, 0.30, 'earth', light=(-0.2, -0.9))
    cx, cy, R, k, tilt = 0.52, 0.47, 0.34, 0.42, -8
    ringm, front, P = wheel(cv, cx, cy, R, k=k, tilt=tilt, tube=0.05, col='#eef2f4', spokes=6, hub=0.05, nwin=0)
    a0, a1 = 25, 115
    pts = [(cx, cy)] + [P(a, R * 1.6) for a in np.linspace(a0, a1, 16)]
    secm = poly(pts)
    seg = front * secm
    cv.glow(seg, '#5aff7a', 0.05, 0.7)
    cv.shape(seg, '#8ee8a0', bevel=0.04, depth=1.5, gloss=0.6, shadow=0, outline=0.55)
    for a in (a0, a1):
        p0, p1 = P(a, R - 0.07), P(a, R + 0.07)
        gm = line([p0, p1], 0.012)
        cv.over('#05080c', gm * front)
        x, y = P(a)
        cm = rot(ell(x, y, 0.032, 0.062), -a * 0.6 + tilt, x, y)
        cv.shape(cm, '#8a96a2', bevel=0.012, gloss=0.7, shadow=0.3, outline=0.55)
        cv.shape(rot(ell(x, y, 0.016, 0.034), -a * 0.6 + tilt, x, y), '#3ad06a', bevel=0.006, gloss=0.8, shadow=0, outline=0.3)
    return fin(cv, 'steel')


@regs
def hz_habitat_cipher_bureau():
    cv = Canvas(9115)
    if MODE == 'splash':
        vx, vy, hw, hh = 0.5, 0.44, 0.15, 0.12
        R = boxroom(vx, vy, hw, hh)
        paint_room(cv, R, back='#0c1416', left='#0e1c1e', right='#0e1c1e', floor=vgrad('#0a1214', '#16242a', 0.5, 1.0), ceil='#081012', near=0.7)
        strip = R['ceil'] * (np.abs(XN - vx) < 0.35 * hw * np.abs(R['dy']) * hh / hh)
        cv.over(vgrad('#0a1640', '#02040e', 0.0, vy), strip)
        for i in range(60):
            x, y = randx(cv.rng), cv.rng.random() * vy
            cv.add('#ffffff', ell(x, y, 0.003, soft=1.0) * strip * 0.8)
        dc, dr = (vx, vy), hh * 0.92
        cv.shape(ell(vx, vy, dr * 1.0), '#3a3420', bevel=0.01, shadow=0, outline=0.5)
        cv.shape(ell(vx, vy, dr * 0.9), rgrad(vx - 0.03, vy - 0.03, dr, '#e8c25a', '#7a5a1a'), bevel=0.02, gloss=0.7, shadow=0, outline=0.5)
        cv.shape(ell(vx, vy, dr * 0.7), '#2a2a26', bevel=0.012, depth=-1, shadow=0, outline=0.4)
        bolts = [(vx + dr * 0.8 * math.cos(a), vy + dr * 0.8 * math.sin(a), dr * 0.06) for a in np.linspace(0, 6.28, 12, endpoint=False)]
        cv.shape(dots(bolts), '#fff0b0', bevel=0.004, gloss=0.8, shadow=0, outline=0.3)
        sp = lines([((vx - dr * 0.5, vy), (vx + dr * 0.5, vy)), ((vx, vy - dr * 0.5), (vx, vy + dr * 0.5))], dr * 0.08)
        cv.shape(sp * ell(vx, vy, dr * 0.6), '#c8a040', bevel=0.003, shadow=0, outline=0.3)
        cv.glow(ell(vx, vy, dr), '#ffd27a', 0.05, 0.25)
        scales_ = [1.4, 1.9, 2.6, 3.6, 5.2, 7.6]
        for side in (-1, 1):
            for j in range(len(scales_) - 1):
                s0, s1 = scales_[j], scales_[j + 1] * 0.86
                q = wallquad(vx, vy, hw, hh, s0, s1, side, -0.30, 0.25)
                sm = screen(cv, q, '#2ac8b8', 0.7, 0.02)
                lat = Z()
                for a in range(5):
                    for b in range(3):
                        u, v = (a + 0.5) / 5.0, (b + 0.5) / 3.0
                        s = s0 + (s1 - s0) * u
                        x, y = wallpt(vx, vy, hw, hh, s, side, -0.30 + 0.55 * v)
                        lat = union(lat, ell(x, y, 0.0035 * s))
                cv.add('#e8fff8', lat * sm)
                sm_ = 0.5 * (s0 + s1)
                px_, py_ = wallpt(vx, vy, hw, hh, sm_, side, -0.95)
                px_ = px_ - side * hw * sm_ * 0.18
                seated(cv, px_, py_ - hh * sm_ * 0.02, hh * sm_ * 0.62, '#1a2a2c', skin='#b08060')
        refl = R['floor'] * np.exp(-((XN - vx) ** 2) / 0.02)
        cv.add('#ffd27a', refl * 0.08)
        return fin(cv, 'silver', 'silver')
    K.interior(cv, '#040c0c', '#0e3836', 0.55, 0.52)
    cx, cy = 0.55, 0.55
    cv.shape(ring(cx, cy, 0.30, 0.30, 0.04), agrad('#ffe8a0', '#a07418', 50), bevel=0.016, gloss=0.7, shadow=0.4)
    bow = ring(0.36, cy, 0.075, 0.075, 0.042)
    shaft = rect(0.42, cy - 0.022, 0.72, cy + 0.022)
    cv.shape(union(bow, shaft), agrad('#ffe08a', '#b8861e', 40), bevel=0.018, gloss=0.8, shadow=0.4)
    pts = [(0.56 + 0.055 * i, cy + 0.06 + 0.055 * j) for i in range(3) for j in range(3)]
    links = []
    for i in range(3):
        for j in range(3):
            if i < 2:
                links.append((pts[i * 3 + j], pts[(i + 1) * 3 + j]))
            if j < 2:
                links.append((pts[i * 3 + j], pts[i * 3 + j + 1]))
    lm = lines(links, 0.008)
    cv.glow(lm, '#2ae0c8', 0.015, 0.8)
    cv.add('#9afff0', lm * 0.9)
    for (x, y) in pts:
        cv.shape(ell(x, y, 0.017), '#ffe08a', bevel=0.008, gloss=0.8, shadow=0.25, outline=0.45)
    return fin(cv, 'silver', 'silver')


@reg
def hz_cryogenic_quench_brigade():
    cv = Canvas(9116)
    K.interior(cv, '#081420', '#1e3a52', 0.6, 0.5)
    cx, cy = 0.62, 0.58
    cv.glow(ell(cx, cy, 0.22, 0.16), '#ff6a2a', 0.08, 0.7)
    body = rrect(cx - 0.25, cy - 0.13, cx + 0.25, cy + 0.13, 0.12)
    cv.shape(body, '#3a2a2a', bevel=0.02, gloss=0.3, shadow=0.4)
    for i in range(7):
        x = cx - 0.21 + i * 0.07
        rm = ell(x, cy, 0.03, 0.15)
        cv.shape(rm, rgrad(x, cy, 0.16, '#ffd08a', '#c8501a'), bevel=0.012, gloss=0.6, shadow=0.15, outline=0.5)
    cv.glow(body, '#ff8a3a', 0.02, 0.4)
    rg = np.random.default_rng(16)
    cl = Z()
    for i in range(14):
        t = i / 13.0
        x = 0.28 + t * 0.55 + rg.normal(0, 0.03)
        y = 0.42 - 0.10 * math.sin(t * 3.0) + rg.normal(0, 0.03)
        cl = union(cl, ell(x, y, 0.05 + 0.05 * t, 0.04 + 0.04 * t, soft=4.0))
    cv.glow(cl, '#bfe8ff', 0.04, 0.5)
    cv.over(vgrad('#ffffff', '#cfe8f8', 0.2, 0.6), np.clip(cl * 1.2, 0, 1) * 0.88)
    cv.add('#ffffff', ell(0.55, 0.36, 0.08, 0.04, soft=6.0) * 0.4)
    person(cv, 0.15, 0.95, 0.40, '#b8bec8', helm='#dfe4ea', visor='#1a3a5a', larm=(10, 0.3), rarm=(-8, 0.32), sh=0.25)
    hands = person(cv, 0.27, 0.97, 0.58, '#d0d6de', helm='#eef2f6', visor='#1e4a7a', larm=(0, 0.30), rarm=(-20, 0.34), legs=(-0.05, 0.05))
    hx, hy = hands[1]
    noz = line([(hx - 0.02, hy + 0.01), (hx + 0.08, hy - 0.04)], 0.03)
    cv.shape(noz, '#5a646e', bevel=0.008, gloss=0.6, shadow=0.3)
    jet = poly([(hx + 0.08, hy - 0.05), (hx + 0.08, hy - 0.03), (hx + 0.30, hy - 0.04), (hx + 0.26, hy - 0.16)], soft=4.0)
    cv.add('#e8f6ff', blur(jet, 0.012) * 0.8)
    return fin(cv, 'steel')


@reg
def hz_civil_defence_shelters():
    cv = Canvas(9117)
    cv.fill(vgrad('#5a6670', '#3a444c'))
    pan = Z()
    for x in (0.10, 0.90):
        pan = union(pan, rect(x - 0.004, 0.0, x + 0.004, 1.0))
    pan = union(pan, rect(XMIN, 0.92, XMAX, 0.926))
    cv.mul(pan, 0.35)
    op = rrect(0.24, 0.30, 0.62, 0.92, 0.06)
    cv.over(vgrad('#cfe8c8', '#6a9a6a', 0.3, 0.92), op)
    for k, y in enumerate((0.44, 0.60, 0.76)):
        bunk = rect(0.26, y, 0.60, y + 0.035)
        cv.shape(bunk * op, '#f4f6f0', bevel=0.008, gloss=0.4, shadow=0.35, outline=0.4)
        cv.shape(rect(0.26, y + 0.035, 0.60, y + 0.05) * op, '#4a6a4a', bevel=0.003, shadow=0, outline=0.3)
        cv.shape(ell(0.30, y - 0.01, 0.025, 0.014) * op, '#ffffff', bevel=0.006, shadow=0.2, outline=0.3)
    posts = union(rect(0.27, 0.36, 0.29, 0.90), rect(0.57, 0.36, 0.59, 0.90))
    cv.shape(posts * op, '#8a9a8a', bevel=0.004, shadow=0.2, outline=0.4)
    cv.mul(np.clip(op - shrink(op, 0.04), 0, 1), 0.4)
    cv.shape(sub(rrect(0.21, 0.27, 0.65, 0.95, 0.08), op), '#9aa6b0', bevel=0.02, gloss=0.6, shadow=0.4)
    door = poly([(0.66, 0.27), (0.88, 0.20), (0.88, 1.02), (0.66, 0.95)])
    edge = poly([(0.64, 0.27), (0.70, 0.27), (0.70, 0.95), (0.64, 0.95)])
    cv.shape(edge, '#5a646e', bevel=0.01, gloss=0.4, shadow=0.45)
    cv.shape(door, hgrad('#c8d0d8', '#8a96a2', 0.66, 0.88), bevel=0.02, gloss=0.5, shadow=0.3)
    wx, wy = 0.79, 0.58
    cv.shape(rot(ring(wx, wy, 0.045, 0.075, 0.012), 0, wx, wy), '#e8a020', bevel=0.004, gloss=0.6, shadow=0.2)
    sx0, sx1, sy0, sy1 = 0.30, 0.56, 0.12, 0.23
    sg = rrect(sx0, sy0, sx1, sy1, 0.015)
    cv.glow(sg, '#2aff6a', 0.04, 0.7)
    cv.shape(sg, '#1ab84a', bevel=0.008, gloss=0.6, shadow=0.3, outline=0.5)
    roof = poly([(0.36, 0.185), (0.43, 0.14), (0.50, 0.185), (0.48, 0.19), (0.43, 0.155), (0.38, 0.19)])
    fig = union(ell(0.43, 0.175, 0.009), rect(0.425, 0.185, 0.435, 0.215))
    cv.add('#ffffff', union(roof, fig) * 0.95)
    return fin(cv, 'steel')


@reg
def hz_synthetic_warden_corps():
    cv = Canvas(9118)
    cv.fill(vgrad('#2a3038', '#14181c'))
    wcx, wcy = 0.5, 0.40
    win = ell(wcx, wcy, 0.30, 0.30)
    cv.over(vgrad('#02040e', '#06102a', 0.1, 0.7), win)
    for i in range(30):
        x, y = 0.2 + 0.6 * cv.rng.random(), 0.1 + 0.6 * cv.rng.random()
        cv.add('#ffffff', ell(x, y, 0.003, soft=1.0) * win * 0.8)
    em =ell(0.5, 1.30, 0.80) * win
    cv.over(vgrad('#8acaff', '#1a4a9a', 0.5, 0.75), em)
    cv.shape(ring(wcx, wcy, 0.31, 0.31, 0.05), '#8a96a2', bevel=0.02, gloss=0.6, shadow=0.4)
    fl = band(0.84, 1.1)
    cv.shape(fl, stripes('#e8b020', '#1a1a1a', 45, 0.06), bevel=0.0, shadow=0, outline=0.5, grad=0)
    x, b, s = 0.5, 0.94, 0.80
    limbs = union(line([(x - 0.045, b - s * 0.42), (x - 0.06, b - 0.01)], 0.03), line([(x + 0.045, b - s * 0.42), (x + 0.06, b - 0.01)], 0.03),
                  line([(x - 0.10, b - s * 0.72), (x - 0.14, b - s * 0.42)], 0.026), line([(x + 0.10, b - s * 0.72), (x + 0.15, b - s * 0.44)], 0.026))
    cv.shape(limbs, '#aab4be', bevel=0.008, gloss=0.6, shadow=0.35)
    for (jx, jy) in ((x - 0.052, b - s * 0.21), (x + 0.052, b - s * 0.21), (x - 0.12, b - s * 0.57), (x + 0.125, b - s * 0.58)):
        cv.shape(ell(jx, jy, 0.02), '#5a646e', bevel=0.006, gloss=0.6, shadow=0, outline=0.4)
    torso = poly([(x - 0.10, b - s * 0.76), (x + 0.10, b - s * 0.76), (x + 0.07, b - s * 0.45), (x - 0.07, b - s * 0.45)])
    cv.shape(torso, '#f0f2f4', bevel=0.02, gloss=0.6, shadow=0.35)
    vest = torso * band(b - s * 0.75, b - s * 0.48)
    cv.shape(vest, '#ff6a12', bevel=0.012, gloss=0.5, shadow=0, outline=0.3)
    cv.over('#f4f8ff', union(rect(x - 0.09, b - s * 0.60, x + 0.09, b - s * 0.585), rect(x - 0.09, b - s * 0.53, x + 0.09, b - s * 0.515)) * vest)
    cv.shape(rect(x - 0.06, b - s * 0.47, x + 0.06, b - s * 0.42), '#8a96a2', bevel=0.006, shadow=0, outline=0.4)
    cv.shape(rect(x - 0.012, b - s * 0.82, x + 0.012, b - s * 0.75), '#5a646e', bevel=0.004, shadow=0, outline=0.4)
    head = ell(x, b - s * 0.89, 0.05, 0.065)
    cv.shape(head, '#f4f6f8', bevel=0.02, gloss=0.8, shadow=0.3)
    eye = rect(x - 0.032, b - s * 0.905, x + 0.032, b - s * 0.885)
    cv.glow(eye, '#5ad0ff', 0.012, 0.8)
    cv.add('#bfefff', eye * head)
    return fin(cv, 'steel')


@reg
def hz_laser_point_defence_ring():
    cv = Canvas(9119)
    K.space(cv, '#020308', nstars=55)
    K.planet(cv, 0.14, 0.18, 0.07, 'moon')
    cx, cy = 0.40, 0.60
    rx, ry = 0.30, 0.13
    rm = rot(ring(cx, cy, rx, ry, 0.022), 10, cx, cy)
    backsel = rot(rect(-1, -1, 3, cy, soft=1.0), 10, cx, cy)
    cv.shape(rm * backsel, '#4a525c', bevel=0.008, gloss=0.3, shadow=0)
    ball(cv, cx, cy, 0.15, '#b8c0c8', amb=0.12)
    cv.add('#ffe0a0', band(cy - 0.012, cy + 0.012) * ell(cx, cy, 0.145) * 0.8)
    cv.shape(rm * (1 - backsel), '#9aa4ae', bevel=0.008, gloss=0.6, shadow=0.2)
    tur = []
    for a in range(0, 360, 45):
        x, y = rpt((cx, cy), (cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))), 10)
        tur.append((a, x, y))
    for (a, x, y) in sorted(tur, key=lambda t: t[2]):
        cv.shape(ell(x, y - 0.012, 0.024, 0.02), '#c8d0d8', bevel=0.008, gloss=0.6, shadow=0.2, outline=0.5)
        cv.shape(ell(x + 0.004, y - 0.022, 0.014, 0.01), '#e8f0ff', bevel=0.004, gloss=1.0, shadow=0, outline=0.3)
    fa, fx, fy = sorted(tur, key=lambda t: (t[1] - 0.6) ** 2 + (t[2] - 0.45) ** 2)[0]
    mx, my = 0.84, 0.16
    bm = line([(fx + 0.004, fy - 0.025), (mx - 0.01, my + 0.01)], 0.008, soft=1.0)
    cv.glow(bm, '#ff2010', 0.015, 1.0)
    cv.add('#ffd0c0', bm)
    cv.glow(ell(fx, fy - 0.022, 0.02), '#ff3a20', 0.02, 0.9)
    mis = rot(union(rrect(mx - 0.03, my - 0.008, mx + 0.03, my + 0.008, 0.006), poly([(mx - 0.03, my - 0.008), (mx - 0.05, my), (mx - 0.03, my + 0.008)])), -25, mx, my)
    cv.shape(mis, '#5a5e66', bevel=0.004, gloss=0.4, shadow=0, outline=0.5)
    flare(cv, mx + 0.03, my - 0.012, -25, 0.06, 0.008, '#ffc070')
    cv.glow(ell(mx - 0.01, my + 0.01, 0.02), '#ff6a3a', 0.03, 1.0)
    cv.add('#ffffff', ell(mx - 0.01, my + 0.01, 0.01, soft=1.0))
    return fin(cv, 'steel')


@reg
def hz_ablative_hull_armour():
    cv = Canvas(9120)
    K.space(cv, '#0a0604', nstars=30)
    sunball(cv, 0.92, 0.06, 0.07, halo='#ffb040', size=0.14)
    top = [(0.06, 0.50), (0.46, 0.30), (0.96, 0.46), (0.56, 0.70)]
    front = [(0.06, 0.50), (0.56, 0.70), (0.56, 0.88), (0.06, 0.66)]
    side = [(0.56, 0.70), (0.96, 0.46), (0.96, 0.62), (0.56, 0.88)]
    lay = stripes('#3a3a3c', '#1e1e20', 90, 0.04)
    cv.shape(poly(front), lay * 0.9, bevel=0.006, gloss=0.2, shadow=0.4)
    cv.shape(poly(side), stripes('#2a2a2c', '#141416', 90, 0.04), bevel=0.006, gloss=0.2, shadow=0)
    cv.shape(poly(top), agrad('#5a5a5e', '#2a2a2e', 30), bevel=0.008, gloss=0.3, shadow=0)
    tm = poly(top)
    sm = Z()
    for t in (0.33, 0.66):
        sm = union(sm, line([(0.06 + 0.5 * t, 0.50 + 0.2 * t), (0.46 + 0.5 * t, 0.30 + 0.16 * t)], 0.005))
        sm = union(sm, line([(0.06 + 0.4 * t, 0.50 - 0.2 * t), (0.56 + 0.4 * t, 0.70 - 0.24 * t)], 0.005))
    cv.mul(sm * tm, 0.4)
    px_, py_ = 0.52, 0.50
    cv.mul(ell(px_, py_, 0.20, 0.10, soft=8.0) * tm, 0.6)
    cr = ell(px_, py_, 0.10, 0.05)
    cv.glow(cr, '#ff6a10', 0.05, 1.0)
    cv.over(rgrad(px_, py_, 0.1, '#fff4c0', '#d84a0a', 1.2), cr * tm)
    cv.add('#ffffff', ell(px_, py_, 0.03, 0.015, soft=2.0))
    for i, dx in enumerate((-0.05, 0.0, 0.05)):
        pts = [(px_ + dx + 0.03 * math.sin(k * 0.9 + i), py_ - 0.03 - k * 0.05) for k in range(7)]
        wm = blur(line(pts, 0.022 - i * 0.003, soft=2.0), 0.008)
        cv.add('#f0e8e0', wm * (0.55 - 0.1 * i))
    return fin(cv, 'steel')


@reg
def hz_debris_catalogue_office():
    cv = Canvas(9121)
    K.space(cv, '#010205', nstars=20)
    cx, cy, r = 0.50, 0.52, 0.20
    rg = np.random.default_rng(21)
    orbs = [(0.36, 0.12, -15), (0.30, 0.20, 35), (0.40, 0.17, 70), (0.27, 0.10, -50), (0.34, 0.28, 10)]
    for (rx, ry, tl) in orbs:
        om = rot(ring(cx, cy, rx, ry, 0.003), tl, cx, cy)
        cv.add('#8a9ab0', om * 0.45)
    pts = []
    for (rx, ry, tl) in orbs:
        for i in range(22):
            a = rg.random() * 6.283
            pts.append(rpt((cx, cy), (cx + rx * math.cos(a), cy + ry * math.sin(a)), tl) + (math.sin(a),))
    back = [p for p in pts if p[2] < 0]
    frontp = [p for p in pts if p[2] >= 0]
    cv.add('#e8eef6', dots([(x, y, 0.005) for (x, y, _) in back]) * 0.8)
    cv.shape(ell(cx, cy, r), sph('#1a2a44', cx, cy, r, (-0.5, -0.6), 0.25, 0.2, 12), bevel=0, shadow=0, outline=0.6, grad=0)
    cv.add('#4a8ad8', np.clip(ell(cx, cy, r) - ell(cx + 0.012, cy + 0.012, r * 0.95, soft=3.0), 0, 1) * 0.8)
    city = Z()
    for i in range(30):
        a, d = rg.random() * 6.283, rg.random() ** 0.6 * r * 0.85
        city = union(city, ell(cx + d * math.cos(a), cy + d * math.sin(a), 0.003, soft=1.0))
    cv.add('#ffd890', city * 0.6)
    cv.add('#ffffff', dots([(x, y, 0.0055) for (x, y, _) in frontp]))
    tx, ty = 0.78, 0.30
    cv.add('#ffffff', dots([(tx - 0.015, ty + 0.006, 0.008), (tx + 0.015, ty - 0.004, 0.008)]))
    rc = ring(tx, ty, 0.055, 0.055, 0.012)
    cv.glow(rc, '#ff2a1a', 0.015, 0.9)
    cv.shape(rc, '#ff3a2a', bevel=0.004, gloss=0.5, shadow=0, outline=0.4)
    return fin(cv, 'steel')


@reg
def hz_boarding_drill_hall():
    cv = Canvas(9122)
    cv.fill(vgrad('#3e4650', '#262c34'))
    pan = Z()
    for y in (0.20, 0.80):
        pan = union(pan, rect(XMIN, y - 0.004, XMAX, y + 0.004))
    cv.mul(pan, 0.4)
    cx, cy, R = 0.36, 0.48, 0.26
    op = ell(cx, cy, R)
    cv.over(rgrad(cx - 0.02, cy, R, '#000000', '#0a1220', 1.0), op)
    for k, r in enumerate((0.18, 0.12, 0.08)):
        cv.add('#2a3a50', ring(cx - 0.02 * (k + 1), cy, r, r, 0.006) * op * 0.6)
    cv.shape(ring(cx, cy, R + 0.02, R + 0.02, 0.05), '#9aa4ae', bevel=0.02, gloss=0.6, shadow=0.4)
    cv.over(stripes('#e8b020', '#1a1a1a', 45, 0.045), ring(cx, cy, R + 0.055, R + 0.055, 0.02) * 0.9)
    for (x, y, s, a, lamp_dir) in ((0.42, 0.50, 0.42, 72, 175), (0.72, 0.70, 0.48, 60, 185)):
        piv = (x, y)
        hands = person(cv, x, y + s * 0.5, s, '#8a96a4', helm='#b8c4d0', visor='#0a1420', larm=(-110, 0.34), rarm=(-80, 0.34),
                       ang=a, legs=(-0.06, 0.08), sh=0.3, vest=None, belt='#e8a020', bevel=s * 0.06)
        hx, hy = rpt(piv, (x + s * 0.02, y + s * 0.5 - s * 0.885), a)
        cv.shape(rot(rect(x - s * 0.15, y + s * 0.5 - s * 0.62, x + s * 0.15, y + s * 0.5 - s * 0.56), a, *piv), '#e8a020', bevel=0.004, shadow=0, outline=0.3)
        L = 0.30
        ang = math.radians(lamp_dir)
        tip = (hx + math.cos(ang) * L, hy + math.sin(ang) * L)
        cone = poly([(hx, hy), (tip[0] + math.sin(ang) * 0.07, tip[1] - math.cos(ang) * 0.07), (tip[0] - math.sin(ang) * 0.07, tip[1] + math.cos(ang) * 0.07)], soft=3.0)
        cv.add('#cfeaff', blur(cone, 0.015) * 0.35)
        cv.glow(ell(hx, hy, 0.012), '#e8f6ff', 0.02, 1.0)
        cv.add('#ffffff', ell(hx, hy, 0.008, soft=1.0))
    return fin(cv, 'steel')


@regs
def hz_earthguard_directorate():
    cv = Canvas(9123)
    if MODE == 'splash':
        K.space(cv, '#01030c', nstars=60)
        K.planet(cv, 0.62, 1.30, 0.95, 'earth', light=(-0.4, -0.8))
        for i, (x, y) in enumerate(((0.86, 0.20), (0.80, 0.26), (0.92, 0.27), (0.74, 0.32), (0.98, 0.34))):
            flare(cv, x - 0.02, y + 0.015, 150, 0.12, 0.01, '#9ad0ff')
            m = rot(poly([(x - 0.025, y - 0.008), (x + 0.03, y), (x - 0.025, y + 0.008)]), 28, x, y)
            cv.shape(m, '#e8eef6', bevel=0.005, gloss=0.7, shadow=0, outline=0.4)
        mull = union(lines([((XMIN, 0.05), (XMAX, 0.05)), ((XMIN, 0.70), (XMAX, 0.70))], 0.03),
                     lines([((x, 0.05), (x + (x - 0.5) * 0.12, 0.70)) for x in (-0.12, 0.25, 0.75, 1.12)], 0.022))
        cv.shape(mull, '#2a3240', bevel=0.008, gloss=0.4, shadow=0.4)
        cv.shape(band(0.70, 1.1), vgrad('#1a2230', '#0a0e14', 0.7, 1.0), bevel=0, shadow=0, outline=0.5, grad=0)
        cv.shape(band(0.70, 0.76), '#3a4658', bevel=0.008, gloss=0.5, shadow=0, outline=0.5)
        for x in np.linspace(-0.15, 1.15, 10):
            screen(cv, [(x - 0.05, 0.71), (x + 0.05, 0.71), (x + 0.045, 0.745), (x - 0.045, 0.745)], '#4ab0ff', 0.6, 0.01)
        gp = [(-0.10, 0.12), (0.42, 0.14), (0.40, 0.66), (-0.12, 0.62)]
        gm = poly(gp)
        cv.add('#5ab0ff', gm * 0.08)
        cv.add('#bfe6ff', np.clip(gm - shrink(gm, 0.006), 0, 1) * 0.7)
        grid = np.maximum(smooth(np.cos(XN * 2 * math.pi * 18), 0.95, 1.0), smooth(np.cos(YN * 2 * math.pi * 18), 0.95, 1.0))
        cv.add('#6ab8ff', grid * gm * 0.15)
        tr = bez((-0.06, 0.20), (0.10, 0.25), (0.25, 0.40), (0.30, 0.56), 30)
        dm = Z()
        for i in range(0, len(tr) - 1, 2):
            dm = union(dm, line([tr[i], tr[i + 1]], 0.008))
        cv.glow(dm, '#ff3020', 0.01, 0.8)
        cv.add('#ff8a7a', dm * gm)
        cv.glow(ell(-0.04, 0.205, 0.016), '#ff3020', 0.02, 1.0)
        cv.add('#ffd0c8', ell(-0.04, 0.205, 0.012, soft=1.0))
        cv.add('#ff3020', ring(0.30, 0.56, 0.03, 0.03, 0.006) * 0.9)
        for (x, s) in ((0.70, 0.36), (0.84, 0.40)):
            person(cv, x, 1.02, s, '#141a24', helm=None, skin='#2a2a30', larm=(110, 0.3), rarm=(70, 0.3), sh=0, ol=0.5, gloss=0.1)
        return fin(cv, 'silver', 'silver')
    K.interior(cv, '#030a22', '#103478', 0.55, 0.55)
    cx, cy = 0.54, 0.56
    K.planet(cv, cx, cy + 0.01, 0.19, 'earth')

    def shield(r):
        top = cy - r * 0.9
        pts = [(cx - r + 2 * r * i / 20.0, top - 0.08 * r * math.sin(math.pi * i / 20.0)) for i in range(21)]
        pts += bez((cx + r, top), (cx + r, top + r * 1.1), (cx + r * 0.5, top + r * 1.6), (cx, top + r * 1.95), 20)[1:]
        pts += bez((cx, top + r * 1.95), (cx - r * 0.5, top + r * 1.6), (cx - r, top + r * 1.1), (cx - r, top), 20)[1:]
        return poly(pts)
    sm = sub(shield(0.33), shield(0.30))
    cv.shape(sm, agrad('#f4f8fc', '#8a96a8', 50), bevel=0.008, gloss=0.8, shadow=0.4, outline=0.55)
    ix, iy = cx + 0.27, cy - 0.20
    cv.glow(ell(ix, iy, 0.04), '#ffe08a', 0.04, 0.9)
    im = rot(poly([(ix - 0.06, iy - 0.025), (ix + 0.06, iy), (ix - 0.06, iy + 0.025), (ix - 0.035, iy)]), 35, ix, iy)
    cv.shape(im, '#ffd45a', bevel=0.01, gloss=0.8, shadow=0.3, outline=0.5)
    return fin(cv, 'silver', 'silver')


@reg
def hz_ordnance_disposal_bay():
    cv = Canvas(9124)
    cv.fill(vgrad('#2a2a2c', '#141416'))
    cv.over(stripes('#e8b820', '#1a1a1a', 45, 0.06), union(band(0.86, 1.1), band(-0.1, 0.10)) * 0.9)
    cv.mul(union(band(0.855, 0.865), band(0.095, 0.105)), 0.6)
    cx, cy = 0.44, 0.50
    body = union(rrect(0.14, cy - 0.10, 0.62, cy + 0.10, 0.03), poly([(0.14, cy - 0.10), (0.06, cy - 0.04), (0.06, cy + 0.04), (0.14, cy + 0.10)]))
    n = noise(cv.rng, 18, 3)
    rust = np.clip(vgrad('#b0683a', '#5a2e14', cy - 0.1, cy + 0.1) * (0.75 + 0.5 * n[..., None]), 0, 1)
    cv.shape(body, rust, bevel=0.03, gloss=0.25, shadow=0.45)
    cv.mul(rect(0.30, cy - 0.10, 0.31, cy + 0.10) * body, 0.4)
    rg = np.random.default_rng(24)
    for i in range(50):
        t = rg.random()
        x = 0.62 + t * 0.30 + rg.normal(0, 0.01)
        y = cy + rg.normal(0, 0.03 + 0.10 * t)
        r = 0.006 * (1 - t) + 0.003
        cv.glow(ell(x, y, r), '#ffd23a', 0.01, 0.6)
        cv.add('#fff4b0', ell(x, y, r, soft=1.0))
    for (x, y) in ((0.70, 0.46), (0.80, 0.56), (0.66, 0.54)):
        glint(cv, x, y, 0.025, '#fff0a0', 0.8)
    cv.shape(poly([(0.62, cy - 0.10), (0.68, cy - 0.06), (0.65, cy), (0.69, cy + 0.05), (0.62, cy + 0.10)]), rust, bevel=0.01, gloss=0.2, shadow=0.2)
    for (bx, by, ex, ey, jx, jy) in ((0.30, 0.10, 0.34, cy - 0.10, 0.22, 0.25), (0.52, 0.10, 0.50, cy - 0.10, 0.60, 0.26),
                                      (0.40, 0.86, 0.42, cy + 0.10, 0.30, 0.74), (0.64, 0.86, 0.60, cy + 0.08, 0.74, 0.74)):
        arm = line([(bx, by), (jx, jy), (ex, ey)], 0.016)
        cv.shape(arm, '#c8d0d8', bevel=0.005, gloss=0.7, shadow=0.35, outline=0.5)
        cv.shape(ell(jx, jy, 0.016), '#5a646e', bevel=0.005, gloss=0.6, shadow=0, outline=0.4)
        cv.shape(ell(ex, ey, 0.012), '#e8b820', bevel=0.004, gloss=0.6, shadow=0, outline=0.4)
    return fin(cv, 'steel')


@reg
def hz_sentinel_mote_swarm():
    cv = Canvas(9125)
    K.space(cv, '#030208', nstars=30)
    wcx, wcy = 0.38, 0.64
    rg = np.random.default_rng(25)
    hz = blur(ring(wcx, wcy, 0.30, 0.13, 0.16), 0.04)
    cv.add('#7a5ad8', hz * 0.35)
    back = []
    frontd = []
    for i in range(240):
        a = rg.random() * 6.283
        rr = 0.30 + rg.normal(0, 0.06)
        x, y = wcx + rr * math.cos(a), wcy + rr * 0.45 * math.sin(a) + rg.normal(0, 0.03)
        (frontd if math.sin(a) > 0 else back).append((x, y, 0.003 + 0.003 * rg.random()))
    cv.add('#e8e8ff', dots(back, 1.0) * 0.8)
    wheel(cv, wcx, wcy, 0.24, k=0.42, tilt=8, tube=0.045, col='#c8ccd4', spokes=6, hub=0.045, nwin=8)
    fm = dots(frontd, 1.0)
    cv.glow(fm, '#a07aff', 0.008, 0.5)
    cv.add('#ffffff', fm * 0.95)
    ix, iy = 0.72, 0.24
    craft = rot(poly([(ix - 0.09, iy + 0.02), (ix + 0.08, iy - 0.03), (ix + 0.10, iy + 0.01), (ix - 0.02, iy + 0.05)]), 10, ix, iy)
    cv.shape(craft, '#16121e', bevel=0.008, gloss=0.3, shadow=0, outline=0.6)
    cl = []
    for i in range(60):
        a = rg.random() * 6.283
        d = 0.06 + 0.06 * rg.random() ** 2
        cl.append((ix + d * math.cos(a) * 1.4, iy + d * math.sin(a), 0.004 + 0.002 * rg.random()))
    cm = dots(cl, 1.0)
    cv.glow(cm, '#a07aff', 0.015, 0.8)
    cv.add('#ffffff', cm)
    cv.add('#a07aff', np.clip(blur(craft, 0.01) * 2 - craft, 0, 1) * 0.8)
    return fin(cv, 'steel')


@reg
def hz_stray_machine_patrol():
    cv = Canvas(9126)
    vx, vy, hw, hh = 0.56, 0.50, 0.08, 0.07
    R = boxroom(vx, vy, hw, hh)
    paint_room(cv, R, back='#020202', left='#4a3e34', right='#3a3028', floor='#2a241e', ceil='#5a4a3c', near=0.8)
    pm = Z()
    for t in (0.55, 0.15):
        pm = union(pm, line([wallpt(vx, vy, hw, hh, 1.0, -1, t), wallpt(vx, vy, hw, hh, 9.0, -1, t)], 0.014))
        pm = union(pm, line([wallpt(vx, vy, hw, hh, 1.0, 1, t + 0.1), wallpt(vx, vy, hw, hh, 9.0, 1, t + 0.1)], 0.010))
    cv.shape(pm * union(R['left'], R['right']), '#8a7a66', bevel=0.004, gloss=0.4, shadow=0.2, outline=0.4)
    for s in (1.6, 2.6, 4.2, 7.0):
        rib = sub(rect(vx - hw * s, vy - hh * s, vx + hw * s, vy + hh * s, soft=0.8), rect(vx - hw * s + 0.008, vy - hh * s + 0.008, vx + hw * s - 0.008, vy + hh * s - 0.008, soft=0.8))
        cv.mul(rib, 0.45)
    sx, sy = 0.72, 0.76
    beam = poly([(0.30, 0.36), (sx + 0.13, sy - 0.02), (sx - 0.04, sy + 0.12)], soft=3.0)
    cv.add('#ffb030', blur(beam, 0.02) * 0.45)
    cv.add('#ffd890', blur(ell(sx, sy + 0.03, 0.10, 0.05), 0.02) * 0.5)
    legs = Z()
    for i in range(4):
        for sg in (-1, 1):
            a = math.radians(200 + i * 35 if sg < 0 else -20 - i * 35)
            kx_, ky_ = sx + sg * (0.035 + 0.01 * i), sy - 0.03
            legs = union(legs, line([(sx, sy), (kx_, ky_), (kx_ + sg * 0.025, sy + 0.035)], 0.006))
    cv.shape(legs, '#3a3430', bevel=0.002, shadow=0.2, outline=0.5, ow=0.005)
    cv.shape(ell(sx, sy, 0.03, 0.022), '#4a3a30', bevel=0.008, gloss=0.6, shadow=0, outline=0.5)
    cv.add('#ff3a1a', ell(sx + 0.015, sy - 0.005, 0.005, soft=1.0))
    dx, dy = 0.26, 0.32
    for fx in (dx - 0.10, dx + 0.10):
        cv.shape(ring(fx, dy - 0.07, 0.06, 0.02, 0.012), '#5a646e', bevel=0.004, gloss=0.5, shadow=0.2)
    body = rrect(dx - 0.11, dy - 0.07, dx + 0.11, dy + 0.07, 0.035)
    cv.shape(body, vgrad('#b8c2cc', '#5a646e', dy - 0.07, dy + 0.07), bevel=0.02, gloss=0.6, shadow=0.45)
    cv.shape(rect(dx - 0.11, dy - 0.01, dx + 0.11, dy + 0.01), '#e8a020', bevel=0.004, shadow=0, outline=0.3)
    lx, ly = dx + 0.09, dy + 0.03
    cv.shape(ell(lx, ly, 0.035), '#2a2e34', bevel=0.008, gloss=0.4, shadow=0)
    cv.glow(ell(lx, ly, 0.025), '#ffc040', 0.04, 1.0)
    cv.add('#fff4d0', ell(lx, ly, 0.022, soft=1.0))
    return fin(cv, 'steel')


@reg
def hz_bonded_seal_office():
    cv = Canvas(9127)
    cv.fill(stripes('#2a4c8e', '#1c3a72', 0, 0.05))
    cv.img = cv.img * vgrad('#ffffff', '#8a8a8a', 0.0, 1.0)
    cv.mul(rect(0.495, 0.0, 0.505, 1.0), 0.6)
    for x in (0.30, 0.70):
        cv.shape(rect(x - 0.022, -0.05, x + 0.022, 1.05), '#9aa4ae', bevel=0.01, gloss=0.6, shadow=0.4)
        for y in (0.12, 0.88):
            cv.shape(rrect(x - 0.04, y - 0.025, x + 0.04, y + 0.025, 0.008), '#6a747e', bevel=0.008, gloss=0.5, shadow=0.3)
    hx, hy = 0.42, 0.30
    handle = union(rrect(0.30, hy - 0.035, 0.52, hy + 0.035, 0.03), rect(0.48, hy - 0.06, 0.52, hy + 0.06))
    cv.shape(handle, '#b8c2cc', bevel=0.012, gloss=0.7, shadow=0.45)
    cv.shape(rrect(0.46, hy - 0.08, 0.56, hy + 0.08, 0.02), '#7a848e', bevel=0.01, gloss=0.5, shadow=0.3)
    sx, sy, sr = 0.50, 0.64, 0.16
    wire = union(arc(0.50, 0.35, 0.05, 0.08, 180, 360, 0.008), line([(0.45, 0.35), (0.47, sy - sr + 0.02)], 0.008), line([(0.55, 0.35), (0.53, sy - sr + 0.02)], 0.008))
    cv.shape(wire, '#c8ccd2', bevel=0.003, gloss=0.8, shadow=0.3, outline=0.5)
    sm = ell(sx, sy, sr)
    n = noise(cv.rng, 20, 2)
    cv.shape(sm, np.clip(rgrad(sx - 0.05, sy - 0.05, sr * 1.3, '#b8bcc4', '#5a5e66') * (0.9 + 0.2 * n[..., None]), 0, 1), bevel=0.04, gloss=0.5, shadow=0.5)
    st = star(sx, sy, sr * 0.62, 8, 0.55)
    cv.shape(st, agrad('#fff0a0', '#b8861e', 50), bevel=0.012, gloss=0.9, shadow=0.2, depth=-0.6, outline=0.4)
    cv.shape(ring(sx, sy, sr * 0.80, sr * 0.80, 0.012), '#e8c25a', bevel=0.004, gloss=0.8, shadow=0, outline=0.3)
    glint(cv, sx - 0.06, sy - 0.07, 0.04)
    return fin(cv, 'steel')


@reg
def hz_morphing_rescue_swarm():
    cv = Canvas(9128)
    cv.fill(vgrad('#14161a', '#060708'))
    cv.add('#ff8a3a', blur(ell(0.50, 1.02, 0.20, 0.16), 0.06) * 0.35)
    left = poly([(XMIN - 0.1, 0.50), (0.12, 0.47), (0.20, 0.52), (0.30, 0.50), (0.27, 0.62), (0.34, 0.72), (0.24, 0.80), (0.30, 1.1), (XMIN - 0.1, 1.1)])
    right = poly([(0.70, 0.44), (0.80, 0.47), (0.90, 0.42), (XMAX + 0.1, 0.45), (XMAX + 0.1, 1.1), (0.74, 1.1), (0.68, 0.84), (0.76, 0.70), (0.66, 0.60)])
    for i, m in enumerate((left, right)):
        cv.shape(m, agrad('#7a7e86', '#2a2c30', 40 + 50 * i), bevel=0.02, gloss=0.6, shadow=0.45, outline=0.6)
    beams = lines([((0.04, 0.60), (0.22, 0.86)), ((0.78, 0.52), (0.94, 0.76)), ((0.86, 0.50), (0.74, 0.92))], 0.022)
    cv.shape(beams * union(left, right), '#4a4e56', bevel=0.006, gloss=0.5, shadow=0.3)
    cv.shape(lines([((0.12, 0.47), (0.04, 0.40)), ((0.80, 0.47), (0.88, 0.36)), ((0.90, 0.42), (0.95, 0.30))], 0.018), '#5a5e66', bevel=0.005, gloss=0.5, shadow=0.35)
    hx, hy = 0.82, 0.38
    cv.glow(ell(hx, hy + 0.03, 0.03), '#ffd23a', 0.05, 0.6)
    arch = bez((0.28, 0.52), (0.40, 0.32), (0.56, 0.30), (0.68, 0.40), 60)
    rg = np.random.default_rng(128)
    beads = []
    for i, (x, y) in enumerate(arch[:52]):
        if i % 2:
            continue
        for row in (-1, 0, 1):
            beads.append((x + rg.normal(0, 0.004), y + row * 0.030 + rg.normal(0, 0.004), 0.0125))
    for i in range(26):
        t = rg.random()
        x, y = 0.14 + 0.26 * t + rg.normal(0, 0.03), 0.30 - 0.10 * t + rg.normal(0, 0.03)
        beads.append((x, y, 0.009))
    bm = dots(beads, 0.8)
    cv.shape(bm, '#c8ccd2', bevel=0.009, gloss=0.8, shadow=0.35, outline=0.5, ow=0.005)
    tx, ty = arch[52]
    cv.glow(ell(tx, ty, 0.035), '#ffd23a', 0.07, 1.0)
    cv.add('#fffbe0', ell(tx, ty, 0.02, soft=1.5))
    return fin(cv, 'steel')


@regs
def hz_continuity_directorate():
    cv = Canvas(9129)
    if MODE == 'splash':
        vx, vy, hw, hh = 0.62, 0.44, 0.09, 0.08
        R = boxroom(vx, vy, hw, hh)
        paint_room(cv, R, back='#d8eaf4', left='#5a7088', right='#4a6078', floor='#3a4a5a', ceil='#6a8098', near=0.7)
        lm = R['ceil'] * (np.abs(XN - vx) < 0.25 * hw * np.abs(R['dy']))
        cv.add('#e8f6ff', lm * 0.8)
        cv.glow(lm, '#cfeaff', 0.02, 0.4)
        scales_ = [1.15 * 1.25 ** i for i in range(16)]
        for side in (-1, 1):
            for t0 in (-0.85, -0.25, 0.35):
                shelf = poly(wallquad(vx, vy, hw, hh, 1.0, 14.0, side, t0, t0 - 0.05))
                cv.shape(shelf, '#8a9aaa', bevel=0.002, gloss=0.4, shadow=0, outline=0.3)
                for j, s in enumerate(scales_):
                    if s > 12:
                        break
                    x, yb = wallpt(vx, vy, hw, hh, s, side, t0)
                    w = 0.0075 * s
                    hgt = hh * s * 0.45
                    cm = rrect(x - w * 0.5 - side * w * 0.2, yb - hgt, x + w * 0.5 - side * w * 0.2, yb, w * 0.3)
                    green = (j + (t0 > 0)) % 3 == 0
                    cv.shape(cm, '#c8d4e0' if not green else '#6ab87a', bevel=w * 0.25, gloss=0.6, shadow=0.15, outline=0.4, ow=0.004)
                    cv.over('#e8c25a' if not green else '#2a6a3a', rect(x - w * 0.5 - side * w * 0.2, yb - hgt, x + w * 0.5 - side * w * 0.2, yb - hgt * 0.85) * 0.9)
        dx, dy, dr = 0.12, 0.52, 0.40
        door = ell(dx, dy, dr * 0.32, dr)
        cv.shape(ell(dx + 0.05, dy, dr * 0.32, dr), '#5a646e', bevel=0.01, gloss=0.3, shadow=0.45)
        cv.shape(door, hgrad('#dce4ec', '#7a8896', dx - dr * 0.3, dx + dr * 0.3), bevel=0.03, gloss=0.6, shadow=0)
        bolts = [(dx + dr * 0.27 * math.cos(a), dy + dr * 0.85 * math.sin(a), 0.012) for a in np.linspace(0, 6.28, 14, endpoint=False)]
        cv.shape(dots(bolts), '#e8c25a', bevel=0.004, gloss=0.8, shadow=0, outline=0.3)
        cv.shape(ring(dx, dy, dr * 0.14, dr * 0.42, 0.016), '#e8c25a', bevel=0.005, gloss=0.7, shadow=0.2)
        person(cv, 0.30, 0.98, 0.46, '#2a3a4a', helm=None, skin='#c8946a', larm=(185, 0.34), rarm=(175, 0.30), legs=(-0.09, 0.06), hair='#3a2a1a')
        return fin(cv, 'silver', 'silver')
    K.interior(cv, '#081a10', '#245a36', 0.55, 0.52)
    cx, cy, r = 0.55, 0.56, 0.30
    cv.shape(ell(cx, cy, r + 0.03), '#3a4450', bevel=0.02, gloss=0.4, shadow=0.45)
    cv.shape(ell(cx, cy, r), rgrad(cx - 0.08, cy - 0.08, r * 1.3, '#e4eaf0', '#7a8692'), bevel=0.03, gloss=0.7, shadow=0)
    bolts = [(cx + r * 0.86 * math.cos(a), cy + r * 0.86 * math.sin(a), 0.016) for a in np.linspace(0, 6.28, 12, endpoint=False)]
    cv.shape(dots(bolts), '#e8c25a', bevel=0.006, gloss=0.8, shadow=0.2, outline=0.4)
    cv.shape(ell(cx, cy, r * 0.62), '#5a6672', bevel=0.02, depth=-1, shadow=0, outline=0.4)
    sx = rrect(cx - 0.12, cy + 0.03, cx + 0.12, cy + 0.10, 0.03)
    cv.shape(sx, '#f0dca0', bevel=0.014, gloss=0.5, shadow=0.35)
    cv.shape(union(ell(cx - 0.12, cy + 0.065, 0.02, 0.04), ell(cx + 0.12, cy + 0.065, 0.02, 0.04)), '#c8a04a', bevel=0.008, gloss=0.6, shadow=0)
    cv.shape(line([(cx, cy + 0.04), (cx, cy - 0.06)], 0.014), '#3a8a3a', bevel=0.004, shadow=0.2, outline=0.4)
    lv = union(X.leaf(cx - 0.05, cy - 0.08, 0.10, 20), X.leaf(cx + 0.05, cy - 0.10, 0.10, -20))
    cv.shape(lv, '#5ad06a', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.5)
    return fin(cv, 'silver', 'silver')


@regs
def hz_picket_fleet_academy():
    cv = Canvas(9130)
    if MODE == 'splash':
        cv.fill(vgrad('#04081a', '#0a1430'))
        dm = rect(XMIN, 0.04, XMAX, 0.40)
        cv.over(vgrad('#020410', '#081028', 0.04, 0.40), dm)
        sx, sy = 0.40, 0.22
        sunball(cv, sx, sy, 0.025, halo='#ffc040', size=0.05, k=0.8)
        for i, (rx, ph) in enumerate(((0.07, 0.3), (0.12, 2.0), (0.18, 4.1), (0.26, 1.2), (0.42, 3.3), (0.58, 5.4), (0.74, 0.8))):
            ry = rx * 0.32
            cv.add('#e8c25a', ring(sx, sy, rx, ry, 0.003) * dm * 0.7)
            px_, py_ = sx + rx * math.cos(ph), sy + ry * math.sin(ph)
            cv.shape(ell(px_, py_, 0.006 + 0.004 * (i > 3)), ['#c8b8a0', '#f0d8a0', '#5a9ad8', '#d86a3a', '#e8c890', '#f0e0b0', '#8ad8e8'][i], bevel=0.004, gloss=0.5, shadow=0, outline=0.4)
        cv.shape(sub(rect(XMIN - 0.1, 0.03, XMAX + 0.1, 0.415), rect(XMIN - 0.2, 0.05, XMAX + 0.2, 0.40)), '#c8a04a', bevel=0.004, gloss=0.6, shadow=0.3)
        win = rrect(0.82, 0.45, 1.19, 0.74, 0.02)
        cv.over(vgrad('#000208', '#050a20', 0.46, 0.74), win)
        for i in range(20):
            x, y = 0.83 + 0.36 * cv.rng.random(), 0.47 + 0.26 * cv.rng.random()
            cv.add('#ffffff', ell(x, y, 0.0025, soft=1.0) * win * 0.8)
        wx, wy = 1.00, 0.60
        hull = rot(union(poly([(wx - 0.14, wy - 0.02), (wx + 0.12, wy - 0.01), (wx + 0.16, wy), (wx + 0.12, wy + 0.012), (wx - 0.14, wy + 0.025)]),
                         rect(wx - 0.10, wy - 0.045, wx - 0.04, wy + 0.045)), 6, wx, wy)
        cv.shape(hull * win, '#c8d0da', bevel=0.008, gloss=0.7, shadow=0, outline=0.5)
        flare(cv, wx - 0.15, wy + 0.02, 174, 0.06, 0.012, '#9ad0ff')
        cv.shape(sub(rrect(0.81, 0.44, 1.20, 0.75, 0.025), win), '#2a3448', bevel=0.006, gloss=0.4, shadow=0.3)
        for row, (base, curve, s) in enumerate(((0.62, 0.30, 0.13), (0.78, 0.36, 0.17), (0.98, 0.44, 0.22))):
            n = 7 - row
            xs = np.linspace(-0.10, 0.80 if row < 2 else 1.10, n + 2)
            dk = poly([(XMIN - 0.1, base + 0.01 - curve * (XMIN - 0.1 - 0.5) ** 2), (XMAX + 0.1, base + 0.01 - curve * (XMAX + 0.1 - 0.5) ** 2), (XMAX + 0.1, base + 0.05), (XMIN - 0.1, base + 0.05)])
            for x in xs:
                yb = base - curve * (x - 0.5) ** 2
                screen(cv, [(x - s * 0.33, yb - s * 0.62), (x + s * 0.33, yb - s * 0.62), (x + s * 0.30, yb - s * 0.30), (x - s * 0.30, yb - s * 0.30)], '#ffc860' if row % 2 == 0 else '#6ab0ff', 0.55)
                cv.shape(rect(x - s * 0.42, yb - s * 0.30, x + s * 0.42, yb - s * 0.18), '#1a2238', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.4)
                seated(cv, x, yb + s * 0.38, s * 0.62, '#141c34', skin='#b88a60')
                cv.over('#e8c25a', KP.tube([(x - s * 0.13, yb + s * 0.10), (x, yb + s * 0.115), (x + s * 0.13, yb + s * 0.10)], [s * 0.022] * 3) * 0.9)
        return fin(cv, 'silver', 'silver')
    K.interior(cv, '#040a20', '#16306a', 0.55, 0.5)
    cx, cy = 0.55, 0.46
    om = rot(ring(cx, cy, 0.33, 0.12, 0.018), 18, cx, cy)
    cv.shape(om * rot(rect(-1, -1, 3, cy, soft=1.0), 18, cx, cy), '#b8902a', bevel=0.005, gloss=0.6, shadow=0.2)
    sx, sy = cx, cy
    ship = rot(union(poly([(sx - 0.24, sy - 0.03), (sx + 0.20, sy - 0.012), (sx + 0.28, sy), (sx + 0.20, sy + 0.012), (sx - 0.24, sy + 0.03)]),
                     poly([(sx - 0.20, sy - 0.03), (sx - 0.12, sy - 0.10), (sx - 0.06, sy - 0.10), (sx - 0.04, sy - 0.02)]),
                     poly([(sx - 0.20, sy + 0.03), (sx - 0.12, sy + 0.10), (sx - 0.06, sy + 0.10), (sx - 0.04, sy + 0.02)])), 28, sx, sy)
    flare(cv, *rpt((sx, sy), (sx - 0.25, sy), 28), 180 - 28 + 360, 0.10, 0.02, '#9ad0ff')
    cv.shape(ship, agrad('#ffffff', '#9aa6b8', 40), bevel=0.016, gloss=0.8, shadow=0.45)
    cv.shape(om * rot(rect(-1, cy, 3, 3, soft=1.0), 18, cx, cy) * (1 - ship), '#e8c25a', bevel=0.005, gloss=0.7, shadow=0.2)
    laurel(cv, 0.52, 0.80, 0.24)
    return fin(cv, 'silver', 'silver')


@reg
def hz_tractor_rescue_station():
    cv = Canvas(9131)
    K.space(cv, '#04081c', nstars=50)
    K.planet(cv, 0.86, 0.86, 0.20, 'saturn', tilt=-10)
    hull = ell(-0.30, 0.52, 0.48, 0.70)
    cv.shape(hull, sph('#c8d0d8', -0.2, 0.4, 0.6, (-0.3, -0.7), 0.22, 0.3, 10), bevel=0, shadow=0, outline=0.6, grad=0)
    bay = ell(0.15, 0.52, 0.035, 0.12)
    cv.glow(bay, '#9ad8ff', 0.05, 0.8)
    cv.over('#e8f6ff', bay)
    cx, cy = 0.62, 0.44
    for i, r in enumerate((0.21, 0.16, 0.115, 0.075)):
        rm = ring(cx, cy, r, r * 0.82, 0.010)
        cv.glow(rm, '#3a8aff', 0.02, 0.7)
        cv.add('#9ad0ff', rm * (0.55 + 0.1 * i))
    for k in range(5):
        x = 0.42 - k * 0.055
        rr = 0.07 - k * 0.006
        cv.add('#5aa8ff', ring(x, cy + 0.08 * (k + 1) / 5 * 0.0 + (0.52 - cy) * (k + 1) / 6, rr * 0.35, rr, 0.006) * 0.55)
    cv.add('#3a8aff', blur(ell(cx, cy, 0.20, 0.16), 0.04) * 0.25)
    cap = rot(union(ell(cx + 0.02, cy, 0.055, 0.05), poly([(cx + 0.03, cy - 0.05), (cx - 0.06, cy - 0.03), (cx - 0.06, cy + 0.03), (cx + 0.03, cy + 0.05)])), -20, cx, cy)
    cv.shape(cap, '#f4f6f8', bevel=0.02, gloss=0.7, shadow=0.3)
    cv.add('#ffd27a', ell(cx + 0.03, cy - 0.005, 0.012, soft=1.0))
    return fin(cv, 'steel')


@reg
def hz_annihilation_safety_office():
    cv = Canvas(9132)
    K.interior(cv, '#100810', '#3a1a38', 0.5, 0.45)
    cx, cy = 0.50, 0.44
    rm = ring(cx, cy, 0.32, 0.32, 0.07)
    seg = ((angle_of(cx, cy) // 15) % 2).astype(np.float32)
    col = C('#ffd21a') * (1 - seg[..., None]) + C('#141414') * seg[..., None]
    cv.shape(rm, col, bevel=0.016, gloss=0.4, shadow=0.45)
    bot = rrect(cx - 0.10, cy - 0.20, cx + 0.10, cy + 0.20, 0.09)
    cv.glow(ell(cx, cy, 0.05), '#ff2ad8', 0.10, 1.0)
    cv.shape(bot, vgrad('#4a3a5a', '#1a1024', cy - 0.2, cy + 0.2), bevel=0.03, gloss=0.9, shadow=0.4)
    for y in (cy - 0.12, cy, cy + 0.12):
        cv.shape(rrect(cx - 0.115, y - 0.02, cx + 0.115, y + 0.02, 0.01), '#c8783a', bevel=0.01, gloss=0.6, shadow=0.2)
    core = ell(cx, cy - 0.06, 0.035)
    cv.glow(core, '#ff3ae0', 0.04, 1.0)
    cv.add('#ffe0fa', core)
    core2 = ell(cx, cy + 0.06, 0.03)
    cv.glow(core2, '#ff3ae0', 0.03, 0.8)
    cv.add('#ffc0f0', core2 * 0.9)
    cv.add('#ffffff', rrect(cx - 0.07, cy - 0.18, cx - 0.045, cy + 0.15, 0.01, soft=2.0) * 0.3)
    bx0, by0 = 0.62, 0.84
    cv.shape(rrect(bx0, by0, 0.93, 0.93, 0.015), '#2a2a30', bevel=0.01, gloss=0.4, shadow=0.4)
    cv.over(stripes('#ffd21a', '#141414', 45, 0.04), rect(bx0 + 0.01, by0 + 0.06, 0.92, by0 + 0.08) * 0.9)
    kx, ky = 0.70, 0.70
    cv.shape(line([(0.80, by0 + 0.01), (kx, ky)], 0.026), '#9aa4ae', bevel=0.008, gloss=0.7, shadow=0.3)
    cv.shape(ell(kx, ky, 0.035), '#d8261e', bevel=0.012, gloss=0.8, shadow=0.3)
    cv.shape(line([(1.0, 0.86), (0.84, 0.74)], 0.075), '#3a3e46', bevel=0.02, gloss=0.3, shadow=0.35)
    fist = rrect(0.68, 0.66, 0.86, 0.78, 0.04)
    cv.shape(fist, '#f2f2f4', bevel=0.018, gloss=0.5, shadow=0.35)
    kn = lines([((0.71, 0.69), (0.71, 0.76)), ((0.75, 0.68), (0.75, 0.76)), ((0.79, 0.68), (0.79, 0.76))], 0.006)
    cv.mul(kn * fist, 0.25)
    cv.shape(line([(0.70, 0.73), (0.66, 0.68)], 0.035), '#f2f2f4', bevel=0.01, gloss=0.5, shadow=0.2)
    return fin(cv, 'steel')


@reg
def hz_torch_exclusion_patrol():
    cv = Canvas(9133)
    K.space(cv, '#010208', nstars=60)
    sx, sy = 0.16, 0.20
    plume = poly([(sx, sy - 0.006), (0.98, sy - 0.03), (1.1, sy), (0.98, sy + 0.03), (sx, sy + 0.006)], soft=3.0)
    cv.glow(plume, '#ff7a1a', 0.04, 0.8)
    cv.add('#ffc070', blur(plume, 0.006) * 0.9)
    cv.add('#ffffff', blur(poly([(sx, sy - 0.003), (0.7, sy - 0.006), (0.7, sy + 0.006), (sx, sy + 0.003)]), 0.003) * 0.9)
    cv.shape(rrect(sx - 0.06, sy - 0.012, sx, sy + 0.012, 0.006), '#8a8e96', bevel=0.004, gloss=0.4, shadow=0, outline=0.5)
    zm = Z()
    for x in np.linspace(0.10, 0.92, 9):
        zm = union(zm, line([(x, 0.36), (x + 0.04, 0.36)], 0.005))
    cv.glow(zm, '#3a8aff', 0.01, 0.6)
    cv.add('#9ad0ff', zm * 0.8)
    bx, by = 0.24, 0.62
    cv.glow(ell(bx, by - 0.10, 0.05), '#3a8aff', 0.08, 1.0)
    cv.shape(rrect(bx - 0.035, by - 0.10, bx + 0.035, by + 0.10, 0.015), '#d8dee6', bevel=0.012, gloss=0.6, shadow=0.3)
    cv.shape(rect(bx - 0.035, by - 0.02, bx + 0.035, by + 0.02), '#2a6ae8', bevel=0.004, gloss=0.5, shadow=0, outline=0.3)
    cv.add('#e8f6ff', ell(bx, by - 0.11, 0.025, soft=1.5))
    px_, py_ = 0.64, 0.66
    hull = rot(union(poly([(px_ - 0.20, py_ - 0.05), (px_ + 0.14, py_ - 0.04), (px_ + 0.24, py_), (px_ + 0.14, py_ + 0.05), (px_ - 0.20, py_ + 0.06)]),
                     rrect(px_ - 0.12, py_ - 0.10, px_ + 0.04, py_ - 0.03, 0.02)), 8, px_, py_)
    flare(cv, *rpt((px_, py_), (px_ - 0.20, py_ + 0.005), 8), 172, 0.10, 0.02, '#9ad0ff')
    cv.shape(hull, agrad('#ffffff', '#8a96a8', 40), bevel=0.02, gloss=0.7, shadow=0.4)
    stripe_ = rot(rect(px_ - 0.20, py_ + 0.0, px_ + 0.18, py_ + 0.025), 8, px_, py_) * hull
    cv.over('#2a6ae8', stripe_ * 0.9)
    cv.over('#ff7a1a', rot(rect(px_ - 0.20, py_ + 0.025, px_ + 0.12, py_ + 0.038), 8, px_, py_) * hull * 0.9)
    for (lx, ly, c) in ((px_ - 0.08, py_ - 0.115, '#3a8aff'), (px_ + 0.0, py_ - 0.105, '#ff7a1a')):
        cv.glow(ell(lx, ly, 0.015), c, 0.04, 1.0)
        cv.add('#ffffff', ell(lx, ly, 0.009, soft=1.0))
    return fin(cv, 'steel')


# ============================================================== BI - FOUNDRIES
def box(cv, x, y, w, d, h, col, open_=False, frame=False, inner='#1a1410', ol=0.5, sh=0.3, gloss=0.4, lw=0.008):
    """Isometric box: (x, y) = front-bottom corner; w along the right edge, d along the left edge, h up."""
    R = (w * 0.87, -w * 0.5)
    L = (-d * 0.87, -d * 0.5)
    P = lambda a, b, c: (x + a * R[0] + b * L[0], y + a * R[1] + b * L[1] - c * h)
    lf = [P(0, 0, 0), P(0, 1, 0), P(0, 1, 1), P(0, 0, 1)]
    rf = [P(0, 0, 0), P(1, 0, 0), P(1, 0, 1), P(0, 0, 1)]
    tf = [P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1)]
    if frame:
        E = [(P(0, 0, 0), P(1, 0, 0)), (P(0, 0, 0), P(0, 1, 0)), (P(0, 0, 0), P(0, 0, 1)), (P(1, 0, 0), P(1, 0, 1)),
             (P(0, 1, 0), P(0, 1, 1)), (P(0, 0, 1), P(1, 0, 1)), (P(0, 0, 1), P(0, 1, 1)), (P(1, 0, 1), P(1, 1, 1)),
             (P(0, 1, 1), P(1, 1, 1)), (P(1, 0, 0), P(1, 1, 0)), (P(0, 1, 0), P(1, 1, 0)), (P(1, 1, 0), P(1, 1, 1))]
        thin(cv, lines(E, lw), col, sh=0.2, ol=0.45)
        return P
    cv.shape(poly(lf), lighten(col, 0.0), bevel=0.006, gloss=gloss, shadow=sh, outline=ol, grad=0.1)
    cv.shape(poly(rf), darken(col, 0.28), bevel=0.006, gloss=gloss * 0.5, shadow=0, outline=ol, grad=0.1)
    if open_:
        cv.shape(poly(tf), inner, bevel=0.004, shadow=0, outline=ol, grad=0)
        k = 0.12
        ib = [P(k, 1 - k, 1), P(1 - k, 1 - k, 1), P(1 - k, 1 - k, 0.45), P(k, 1 - k, 0.45)]
        cv.over(darken(col, 0.45), poly(ib) * poly(tf) * 0.9)
    else:
        cv.shape(poly(tf), lighten(col, 0.25), bevel=0.006, gloss=gloss, shadow=0, outline=ol, grad=0)
    return P


def cube(cv, x, y, s, col, **kw):
    return box(cv, x, y, s, s, s, col, **kw)


@reg
def hz_fusion_torch_works():
    cv = Canvas(9201)
    K.space(cv, '#030208', nstars=50)
    fr = lines([((0.10, 0.14), (0.10, 0.88)), ((0.10, 0.88), (0.70, 0.88)), ((0.10, 0.14), (0.46, 0.14)),
                ((0.10, 0.50), (0.26, 0.50)), ((0.10, 0.14), (0.26, 0.34)), ((0.34, 0.88), (0.30, 0.66)), ((0.10, 0.88), (0.30, 0.66))], 0.018)
    cv.shape(fr, '#5a646e', bevel=0.005, gloss=0.5, shadow=0.35)
    f = T(0.36, 0.44, -42)
    mx, my = f(0.33, 0)
    flare(cv, mx, my, 42, 0.30, 0.10, '#b48aff', core='#f0e0ff', strength=0.95)
    body = lpoly(f, [(-0.22, -0.11), (0.04, -0.11), (0.04, 0.11), (-0.22, 0.11)])
    cv.shape(body, '#9aa4b0', bevel=0.03, gloss=0.6, shadow=0.45)
    cv.shape(lell(f, -0.22, 0, 0.03, 0.11), '#c8d0d8', bevel=0.012, gloss=0.6, shadow=0)
    bell = []
    for i in range(13):
        u = 0.02 + 0.31 * i / 12.0
        bell.append((u, -(0.065 + 0.12 * (i / 12.0) ** 1.6)))
    bell += [(u, -v) for (u, v) in reversed(bell)]
    cv.shape(lpoly(f, bell), '#4a4e58', bevel=0.02, gloss=0.5, shadow=0.3)
    for i, u in enumerate((0.06, 0.13, 0.20, 0.27)):
        rv = 0.075 + 0.12 * ((u - 0.02) / 0.31) ** 1.6 + 0.02
        cv.shape(lell(f, u, 0, 0.022, rv), agrad('#ffc08a', '#9a4a1a', 40), bevel=0.01, gloss=0.8, shadow=0.25, outline=0.5)
    mouth = lell(f, 0.33, 0, 0.035, 0.18)
    cv.shape(mouth, '#ffffff', bevel=0.006, shadow=0, outline=0.5)
    cv.over(rgrad(mx, my, 0.18, '#ffffff', '#8a5aff'), mouth * 0.95)
    for (u, v) in ((-0.10, -0.11), (-0.10, 0.11)):
        x, y = f(u, v)
        cv.shape(ell(x, y, 0.02), '#e8a020', bevel=0.006, gloss=0.6, shadow=0.2)
    return fin(cv, 'steel')


def lell(f, u, v, ru, rv, n=32, soft=0.6):
    return poly([f(u + ru * math.cos(2 * math.pi * i / n), v + rv * math.sin(2 * math.pi * i / n)) for i in range(n)], soft)


@reg
def hz_nanotruss_spinning_loft():
    cv = Canvas(9202)
    K.space(cv, '#040306', nstars=40)
    cv.add('#ffe0a0', blur(ell(0.30, 0.70, 0.22), 0.08) * 0.2)
    fm = sub(rect(0.09, 0.09, 0.91, 0.91), rect(0.115, 0.115, 0.885, 0.885))
    cv.shape(fm, '#6a7480', bevel=0.004, gloss=0.5, shadow=0.3)
    for (x, y) in ((0.10, 0.10), (0.90, 0.10), (0.10, 0.90), (0.90, 0.90)):
        cv.shape(ell(x, y, 0.022), '#9aa4ae', bevel=0.008, gloss=0.6, shadow=0)
    f = T(0.34, 0.66, 40)
    L = 0.78
    W = 0.045
    segs = [((0, -W), (L, -W * 0.7)), ((0, W), (L, W * 0.7))]
    n = 14
    for i in range(n):
        u0, u1 = L * i / n, L * (i + 1) / n
        w0, w1 = W * (1 - 0.3 * i / n), W * (1 - 0.3 * (i + 1) / n)
        segs.append(((u0, -w0 if i % 2 == 0 else w0), (u1, w1 if i % 2 == 0 else -w1)))
        segs.append(((u0, -w0), (u0, w0)))
    lm = lines([[f(*a), f(*b)] for (a, b) in segs], 0.007)
    cv.glow(lm, '#ffe8b0', 0.025, 0.9)
    cv.add('#fffaf0', lm)
    cx, cy = 0.30, 0.70
    cv.shape(ell(cx + 0.03, cy + 0.02, 0.16, 0.16), '#8a6a2a', bevel=0.02, gloss=0.3, shadow=0.4)
    cv.shape(ell(cx, cy, 0.16), rgrad(cx - 0.05, cy - 0.05, 0.2, '#ffe8a8', '#b8862a'), bevel=0.03, gloss=0.7, shadow=0)
    for r in (0.12, 0.085):
        cv.mul(ring(cx, cy, r, r, 0.006), 0.35)
    for a0 in (200, 20):
        cv.add('#fff4d0', arc(cx, cy, 0.135, 0.135, a0, a0 + 70, 0.008) * 0.5)
    cv.shape(ell(cx, cy, 0.035), '#5a4a2a', bevel=0.01, gloss=0.5, shadow=0)
    cv.glow(ell(*f(0, 0), 0.02), '#ffffff', 0.03, 0.9)
    return fin(cv, 'steel')


@reg
def hz_vacuum_arc_furnace():
    cv = Canvas(9203)
    K.space(cv, '#020306', nstars=45)
    cx = 0.5
    cv.glow(ell(cx, 0.70, 0.22, 0.06), '#ff7a1a', 0.06, 0.8)
    bowl = poly([(0.26, 0.70), (0.74, 0.70), (0.66, 0.92), (0.34, 0.92)])
    cv.shape(bowl, hgrad('#8a929c', '#3a3e46', 0.26, 0.74), bevel=0.02, gloss=0.5, shadow=0.4)
    pool = ell(cx, 0.70, 0.24, 0.055)
    cv.shape(pool, '#5a3020', bevel=0.006, shadow=0, outline=0.5)
    cv.over(rgrad(cx, 0.70, 0.22, '#fff4b0', '#ff6a10', 1.3), ell(cx, 0.70, 0.21, 0.045))
    for (x0, y0, x1, y1) in ((0.10, 0.08, 0.43, 0.44), (0.90, 0.08, 0.57, 0.44)):
        cv.shape(line([(x0, y0), (x1, y1)], 0.075), hgrad('#5a5e66', '#2a2c30', min(x0, x1), max(x0, x1)), bevel=0.025, gloss=0.5, shadow=0.45)
        mxx, myy = x0 + (x1 - x0) * 0.35, y0 + (y1 - y0) * 0.35
        cv.shape(rot(rect(mxx - 0.06, myy - 0.03, mxx + 0.06, myy + 0.03), math.degrees(math.atan2(-(y1 - y0), x1 - x0)) + 90, mxx, myy), '#b8902a', bevel=0.01, gloss=0.6, shadow=0.3)
        cv.add('#ffe0c0', ell(x1, y1, 0.025, soft=2.0) * 0.8)
    rg = np.random.default_rng(3)
    am = Z()
    for k in range(3):
        pts = [(0.44, 0.45)]
        for i in range(1, 7):
            t = i / 6.0
            pts.append((0.44 + 0.12 * t + rg.normal(0, 0.012), 0.45 + 0.03 * math.sin(t * 3.14) * (k - 1) + rg.normal(0, 0.012)))
        am = union(am, line(pts, 0.010 - k * 0.002, soft=1.0))
    am = union(am, line([(0.50, 0.46), (0.49, 0.55), (0.51, 0.62), (0.50, 0.68)], 0.008, soft=1.0))
    cv.glow(ell(0.50, 0.46, 0.10), '#3a9aff', 0.16, 1.0)
    cv.glow(ell(0.50, 0.46, 0.05), '#bfe6ff', 0.06, 1.0)
    cv.glow(am, '#8ad0ff', 0.03, 1.0)
    cv.add('#ffffff', am)
    cv.add('#ffffff', ell(0.50, 0.455, 0.045, soft=2.0))
    K.rays(cv, 0.50, 0.46, '#cfeaff', n=8, strength=0.18, length=0.35)
    return fin(cv, 'steel')


@reg
def hz_carbonyl_refinery():
    cv = Canvas(9204)
    K.interior(cv, '#0e1012', '#30363c', 0.5, 0.35)
    cv.shape(band(0.84, 1.1), '#1e2226', bevel=0, shadow=0, outline=0.4, grad=0)
    pipe = union(line([(0.22, 0.24), (0.22, 0.12), (0.78, 0.12), (0.78, 0.24)], 0.03), line([(0.50, 0.12), (0.50, 0.24)], 0.03),
                 line([(0.10, 0.42), (0.90, 0.42)], 0.024))
    cv.shape(pipe, '#7a848e', bevel=0.01, gloss=0.6, shadow=0.35)
    for i, x in enumerate((0.22, 0.50, 0.78)):
        rm = rrect(x - 0.10, 0.20, x + 0.10, 0.76, 0.08)
        cv.shape(rm, hgrad('#c8d0d8', '#4a525c', x - 0.1, x + 0.1), bevel=0.03, gloss=0.6, shadow=0.45)
        for y in (0.32, 0.64):
            cv.shape(rect(x - 0.10, y - 0.012, x + 0.10, y + 0.012) * rm, '#8a949e', bevel=0.004, gloss=0.6, shadow=0, outline=0.3)
        if i == 1:
            inn = rrect(x - 0.075, 0.25, x + 0.075, 0.71, 0.06)
            cv.shape(inn, vgrad('#1a1612', '#3a2a20', 0.25, 0.71), bevel=0.01, depth=-1, shadow=0, outline=0.5)
            cv.glow(inn, '#ff8a3a', 0.02, 0.25)
            sh_ = poly([(x - 0.045, 0.30), (x + 0.02, 0.28), (x + 0.05, 0.66), (x - 0.02, 0.68)])
            cv.shape(sh_, hgrad('#ffffff', '#9aa4b0', x - 0.045, x + 0.05), bevel=0.01, gloss=1.0, shadow=0.3, outline=0.45)
            cv.add('#e8f4ff', blur(line([(x - 0.06, 0.70), (x - 0.02, 0.50), (x - 0.05, 0.30)], 0.02), 0.01) * 0.3)
            door = poly([(x + 0.10, 0.22), (x + 0.16, 0.26), (x + 0.16, 0.70), (x + 0.10, 0.74)])
            cv.shape(door, '#8a949e', bevel=0.008, gloss=0.5, shadow=0.35)
    belt = rect(0.02, 0.85, 0.62, 0.89)
    cv.shape(belt, '#2a2c30', bevel=0.006, gloss=0.3, shadow=0.3)
    cv.shape(dots([(x, 0.87, 0.016) for x in np.linspace(0.06, 0.58, 7)]), '#6a747e', bevel=0.006, gloss=0.6, shadow=0)
    rock(cv, 0.24, 0.77, 0.085, 2041, col='#6a4a3c', k=0.22, craters=2, sh=0.3)
    for (x, y) in ((0.21, 0.74), (0.28, 0.79)):
        glint(cv, x, y, 0.02, '#ffe0d0', 0.7)
    return fin(cv, 'steel')


@reg
def hz_mass_driver_coil_works():
    cv = Canvas(9205)
    K.space(cv, '#020308', nstars=50)
    K.limb(cv, 'moon', 0.90, 1.0)
    vx, vy = 0.98, 0.16
    nx, ny = 0.14, 0.74
    r0 = 0.15
    ta = math.degrees(math.atan2(-(vy - ny), vx - nx))
    rails = Z()
    for off in (r0 * 0.9,):
        rails = union(rails, line([(nx - 0.04, ny + off), (vx, vy + 0.004)], 0.012))
    cv.shape(rails, '#4a4e56', bevel=0.004, gloss=0.4, shadow=0.2)
    zs = [1.0, 1.28, 1.65, 2.1, 2.7, 3.5, 4.6, 6.0, 8.0, 11.0]
    pos = [(vx + (nx - vx) / z, vy + (ny - vy) / z, r0 / z) for z in zs]
    bz = 2.4
    bx, by = vx + (nx - vx) / bz, vy + (ny - vy) / bz
    for (x, y, r) in reversed(pos):
        rm = rot(ring(x, y, r * 0.32, r, max(0.004, r * 0.2)), ta, x, y)
        back = rm * rot(rect(x, -1, 3, 3, soft=1.0), ta, x, y)
        cv.shape(back, '#7a4a22', bevel=max(0.003, r * 0.08), gloss=0.4, shadow=0, outline=0.4)
    tr = line([(bx, by), (vx + (nx - vx) / 1.1, vy + (ny - vy) / 1.1)], 0.02, soft=2.0)
    cv.glow(tr, '#ffffff', 0.02, 0.6)
    cv.add('#fff8e8', blur(tr, 0.006) * 0.8)
    bm = rot(rrect(bx - 0.04, by - 0.03, bx + 0.04, by + 0.03, 0.012), ta, bx, by)
    cv.shape(bm, '#f4f6f8', bevel=0.012, gloss=0.8, shadow=0)
    cv.glow(bm, '#ffffff', 0.02, 0.5)
    for (x, y, r) in reversed(pos):
        rm = rot(ring(x, y, r * 0.32, r, max(0.004, r * 0.2)), ta, x, y)
        front = rm * (1 - rot(rect(x, -1, 3, 3, soft=1.0), ta, x, y))
        cv.shape(front, agrad('#ffc890', '#9a5222', 30), bevel=max(0.003, r * 0.08), gloss=0.8, shadow=0.2, outline=0.5)
    for (x, y) in ((0.10, 0.90), (0.20, 0.90), (0.15, 0.83)):
        cv.shape(rrect(x - 0.045, y - 0.03, x + 0.045, y + 0.03, 0.012), '#d8dee4', bevel=0.012, gloss=0.6, shadow=0.35)
        cv.shape(ell(x + 0.045, y, 0.012, 0.03), '#8a949e', bevel=0.004, shadow=0, outline=0.4)
    return fin(cv, 'steel')


@reg
def hz_nanogenerator_weave_mill():
    cv = Canvas(9206)
    K.space(cv, '#030405', nstars=30)
    x0, x1 = 0.14, 0.86
    cv.shape(union(rect(0.10, 0.10, 0.14, 0.92), rect(0.86, 0.10, 0.90, 0.92)), '#5a646e', bevel=0.008, gloss=0.5, shadow=0.35)
    cv.shape(rrect(0.08, 0.10, 0.92, 0.17, 0.02), '#8a949e', bevel=0.014, gloss=0.6, shadow=0.35)
    wm = Z()
    for x in np.arange(x0 + 0.01, x1, 0.022):
        wm = union(wm, line([(x, 0.17), (x + (x - 0.5) * 0.05, 0.50)], 0.003, soft=0.8))
    cv.add('#b8d0c0', wm * 0.6)
    cloth = poly([(x0 - 0.0, 0.50), (x1, 0.50), (x1, 0.80), (x0, 0.80)])
    weave = 0.5 + 0.5 * np.sin(XN * 2 * math.pi * 40) * np.sin(YN * 2 * math.pi * 40)
    base = vgrad('#7a9a84', '#3a5244', 0.5, 0.8) * (0.85 + 0.25 * weave[..., None])
    cv.shape(cloth, np.clip(base, 0, 1), bevel=0.008, gloss=0.3, shadow=0.35)
    shim = np.exp(-((XN - YN * 0.8 - 0.05) ** 2) / 0.004)
    cv.add('#e0fff0', shim * cloth * 0.4)
    cv.shape(rrect(0.10, 0.46, 0.90, 0.51, 0.015), '#c8d0d8', bevel=0.01, gloss=0.7, shadow=0.3)
    cv.shape(rrect(0.08, 0.79, 0.92, 0.88, 0.04), hgrad('#9aa4ae', '#4a525c', 0.08, 0.92), bevel=0.03, gloss=0.6, shadow=0.4)
    cv.over('#4a6a54', rect(0.14, 0.80, 0.86, 0.83) * 0.8)
    rg = np.random.default_rng(6)
    for i in range(9):
        x = x0 + 0.04 + rg.random() * (x1 - x0 - 0.08)
        y = 0.20 + rg.random() * 0.55
        glint(cv, x, y, 0.025 + 0.015 * rg.random(), '#7ad0ff', 0.9)
    return fin(cv, 'steel')


@reg
def hz_freefall_bearing_works():
    cv = Canvas(9207)
    K.interior(cv, '#03081a', '#1a3474', 0.5, 0.38)
    tray = poly([(0.10, 0.74), (0.90, 0.74), (0.98, 0.90), (0.02, 0.90)])
    cv.shape(tray, vgrad('#5a6878', '#2a3240', 0.74, 0.9), bevel=0.012, gloss=0.5, shadow=0.4)
    cv.shape(poly([(0.13, 0.755), (0.87, 0.755), (0.92, 0.86), (0.08, 0.86)]), '#141c2a', bevel=0.008, depth=-1, shadow=0, outline=0.4)
    for j in range(5, -1, -1):
        s = 1.0 - j * 0.12
        y = 0.70 - j * 0.075
        n = 9
        for i in range(n):
            x = 0.5 + (i - (n - 1) / 2.0) * 0.085 * s
            r = 0.022 * s
            ball(cv, x, y, r, '#c8d4e4', amb=0.25, ol=0.35, spec=0.9, sp=30)
    mirror_ball(cv, 0.60, 0.56, 0.20, sky='#3a5aa0', ground='#0a1020', win='#ffe6a0')
    cv.mul(ell(0.60, 0.80, 0.16, 0.03, soft=4.0), 0.4)
    return fin(cv, 'steel')


@regs
def hz_space_manufacturing_facility():
    cv = Canvas(9208)
    if MODE == 'splash':
        K.space(cv, '#010208', nstars=60)
        K.planet(cv, -0.02, 1.08, 0.58, 'moon', light=(0.2, -0.9))
        K.planet(cv, 0.30, 0.16, 0.05, 'earth')
        sx, sy = 0.20, 0.55
        nx_, ny_ = 0.56, 0.38
        for i in range(16):
            t = (i + 0.3) / 16.0
            x, y = sx + (nx_ - sx) * t, sy + (ny_ - sy) * t
            cv.glow(ell(x, y, 0.008), '#ffc040', 0.012, 0.9)
            cv.add('#fff4c0', ell(x, y, 0.006, soft=1.0))
        cv.add('#ffc040', line([(sx, sy), (nx_, ny_)], 0.004, soft=1.0) * 0.25)
        net = poly([(0.555, 0.30), (0.555, 0.46), (0.70, 0.40), (0.70, 0.36)])
        mesh = np.maximum(smooth(np.cos((XN + YN * 0.5) * 2 * math.pi * 90), 0.85, 1.0), smooth(np.cos((XN - YN * 0.5) * 2 * math.pi * 90), 0.85, 1.0))
        cv.add('#c8ccd2', net * mesh * 0.7)
        cv.shape(ell(0.555, 0.38, 0.012, 0.08) * 0 + ring(0.555, 0.38, 0.012, 0.08, 0.006), '#c8ccd2', bevel=0.003, gloss=0.6, shadow=0)
        top, bot = 0.30, 0.46
        segs = [((0.66, top), (1.32, top - 0.06)), ((0.66, bot), (1.32, bot - 0.02))]
        xs = np.linspace(0.70, 1.30, 11)
        for k, x in enumerate(xs):
            yt, yb = top - (x - 0.66) / 0.66 * 0.06, bot - (x - 0.66) / 0.66 * 0.02
            segs.append(((x, yt), (x, yb)))
            if k < len(xs) - 1:
                x2 = xs[k + 1]
                segs.append(((x, yt if k % 2 else yb), (x2, (top - (x2 - 0.66) / 0.66 * 0.06) if not k % 2 else (bot - (x2 - 0.66) / 0.66 * 0.02))))
        for fx in (0.78, 0.92, 1.06):
            cv.glow(ell(fx, 0.38, 0.03, 0.04), '#ff8a1a', 0.05, 0.9)
            cv.shape(rrect(fx - 0.025, 0.34, fx + 0.025, 0.42, 0.01), '#5a3a2a', bevel=0.006, shadow=0, outline=0.4)
            cv.add('#ffd27a', rrect(fx - 0.015, 0.36, fx + 0.015, 0.40, 0.006, soft=1.0))
        thin(cv, lines(segs, 0.006), '#9aa4ae')
        for k in range(6):
            y = 0.44 - k * 0.012
            cv.shape(rect(1.14, y - 0.005, 1.26, y + 0.004), '#e8eef4', bevel=0.003, gloss=0.8, shadow=0.2, outline=0.4)
        for k in range(3):
            cv.shape(rect(1.12, 0.33 + k * 0.016, 1.28, 0.338 + k * 0.016), '#c8d0d8', bevel=0.003, gloss=0.7, shadow=0.2, outline=0.4)
        return fin(cv, 'silver', 'silver')
    K.interior(cv, '#030828', '#14307a', 0.55, 0.5)
    cx, cy, r = 0.34, 0.66, 0.21
    om = arc(0.34, 0.66, 0.46, 0.34, 275, 345, 0.008)
    cv.add('#c8d8ff', om * 0.45)
    cres = sub(ell(cx, cy, r), ell(cx + 0.09, cy - 0.06, r * 0.92))
    cv.shape(cres, agrad('#f4f6f8', '#8a96a4', 40), bevel=0.03, gloss=0.6, shadow=0.45)
    bm = line([(cx + 0.06, cy - 0.10), (0.68, 0.31)], 0.014, soft=1.0)
    cv.glow(bm, '#ffd060', 0.03, 1.0)
    cv.add('#fff4c8', bm)
    g = K.gear(0.71, 0.29, 0.12, 10, 0.34)
    cv.shape(g, agrad('#ffe8a0', '#b07a18', 50), bevel=0.02, gloss=0.8, shadow=0.45)
    return fin(cv, 'silver', 'silver')


@reg
def hz_clonal_biologics_works():
    cv = Canvas(9209)
    K.interior(cv, '#06100c', '#1e4a34', 0.45, 0.5)
    v = rrect(0.58, 0.10, 0.88, 0.90, 0.13)
    cv.shape(v, hgrad('#d8dee4', '#4a525c', 0.58, 0.88), bevel=0.04, gloss=0.6, shadow=0.45)
    sw = rrect(0.66, 0.30, 0.80, 0.62, 0.05)
    cv.shape(sw, vgrad('#7ad89a', '#2a6a44', 0.3, 0.62), bevel=0.012, depth=-1, gloss=0.8, shadow=0, outline=0.5)
    for y in (0.20, 0.72, 0.80):
        cv.shape(ell(0.73, y, 0.028, 0.02), '#8a949e', bevel=0.008, gloss=0.6, shadow=0.2)
    cx, cy, r = 0.38, 0.54, 0.24
    cv.glow(ell(cx, cy, r), '#9ae8ff', 0.04, 0.35)
    cv.over(rgrad(cx - 0.06, cy - 0.06, r * 1.2, '#cfeeff', '#2a6a8a'), ell(cx, cy, r) * 0.55)
    for a in range(-150, 40, 26):
        L = 0.15 + 0.05 * math.sin(a)
        ang = math.radians(a)
        bx, by = cx + 0.02, cy + 0.07
        tx, ty = bx + math.cos(ang) * L, by + math.sin(ang) * L
        px_, py_ = -math.sin(ang) * 0.018, math.cos(ang) * 0.018
        nd = poly([(bx + px_ * 0.4, by + py_ * 0.4), (bx + math.cos(ang) * L * 0.7 + px_, by + math.sin(ang) * L * 0.7 + py_), (tx, ty),
                   (bx + math.cos(ang) * L * 0.7 - px_, by + math.sin(ang) * L * 0.7 - py_), (bx - px_ * 0.4, by - py_ * 0.4)])
        cv.shape(nd, '#f0faff', bevel=0.008, gloss=0.9, shadow=0.15, outline=0.45, ow=0.006)
    cv.add('#ffffff', ell(cx - 0.09, cy - 0.12, 0.06, 0.035, soft=2.0) * 0.9)
    cv.add('#ffffff', arc(cx, cy, r * 0.93, r * 0.93, 120, 200, 0.008) * 0.5)
    cv.shape(ring(cx, cy, r, r, 0.008), '#bfefff', bevel=0.003, gloss=0.8, shadow=0, outline=0.3)
    return fin(cv, 'steel')


@reg
def hz_light_foil_printworks():
    cv = Canvas(9210)
    cv.fill(vgrad('#0c1420', '#1c2a3a'))
    ceil = (YN < 0.18 + 0.55 * (XN - 0.5) ** 2).astype(np.float32)
    ceil = blur(ceil, 0.002)
    cv.shape(ceil, vgrad('#3a4a60', '#1e2836', 0.0, 0.3), bevel=0, shadow=0.4, outline=0.5, grad=0)
    rib = Z()
    for x in np.linspace(0.0, 1.0, 9):
        rib = union(rib, line([(x, -0.05), (0.5 + (x - 0.5) * 0.8, 0.18 + 0.55 * (0.5 + (x - 0.5) * 0.8 - 0.5) ** 2)], 0.008))
    cv.mul(rib * ceil, 0.4)
    film = poly(bez((0.20, 0.36), (0.18, 0.60), (0.10, 0.78), (0.06, 0.90), 16) + [(0.94, 0.90)] + bez((0.94, 0.90), (0.90, 0.78), (0.82, 0.60), (0.80, 0.36), 16)[1:])
    cv.glow(film, '#fff8e0', 0.08, 0.8)
    cv.shape(film, vgrad('#ffffff', '#f4ecd0', 0.36, 0.9), bevel=0.01, gloss=0.4, shadow=0, outline=0.4)
    cv.over('#e8c25a', union(line(bez((0.20, 0.36), (0.18, 0.60), (0.10, 0.78), (0.06, 0.90), 16), 0.008),
                              line(bez((0.80, 0.36), (0.82, 0.60), (0.90, 0.78), (0.94, 0.90), 16), 0.008)) * 0.9)
    cv.add('#ffffff', film * np.exp(-((YN - 0.55) ** 2) / 0.01) * 0.3)
    cv.shape(rrect(0.14, 0.27, 0.86, 0.37, 0.05), vgrad('#e8eef4', '#5a6a7e', 0.27, 0.37), bevel=0.03, gloss=0.7, shadow=0.4)
    for x in (0.14, 0.86):
        cv.shape(ell(x, 0.32, 0.025, 0.05), '#e8c25a', bevel=0.01, gloss=0.7, shadow=0.2)
    cv.shape(union(line([(0.14, 0.32), (0.10, 0.12)], 0.016), line([(0.86, 0.32), (0.90, 0.12)], 0.016)), '#4a5a6e', bevel=0.005, gloss=0.4, shadow=0.3)
    return fin(cv, 'steel')


@reg
def hz_solar_cell_laminating_hall():
    cv = Canvas(9211)
    K.space(cv, '#020308', nstars=30)
    sunball(cv, 0.10, 0.08, 0.06, halo='#ffcf60', size=0.12)
    wing = poly([(0.02, 0.30), (1.0, 0.10), (1.0, 0.20), (0.02, 0.48)])
    grid = np.maximum(smooth(np.cos(XN * 2 * math.pi * 22), 0.9, 1.0), smooth(np.cos((YN + XN * 0.2) * 2 * math.pi * 30), 0.9, 1.0))
    cv.shape(wing, np.clip(hgrad('#2a4ab8', '#0e1a50', 0.0, 1.0) + grid[..., None] * 0.15, 0, 1), bevel=0.006, gloss=0.8, shadow=0.3)
    cv.add('#fff0c0', wing * np.exp(-((XN - 0.25) ** 2) / 0.02) * 0.35)
    cv.shape(line([(0.02, 0.39), (1.0, 0.15)], 0.01), '#b8902a', bevel=0.003, gloss=0.6, shadow=0)
    sheet = poly([(XMIN, 0.62), (0.40, 0.62), (0.40, 0.645), (XMIN, 0.65)])
    cv.shape(sheet, '#1e3aa8', bevel=0.004, gloss=0.8, shadow=0.3)
    dx, dy, dr = 0.70, 0.64, 0.21
    s2 = poly([(0.40, 0.62), (dx, dy - dr), (dx, dy - dr + 0.025), (0.40, 0.645)])
    cv.shape(s2, '#2a4ac8', bevel=0.004, gloss=0.8, shadow=0.2)
    cv.shape(ell(dx, dy, dr + 0.02), agrad('#ffe8a0', '#9a6a18', 40), bevel=0.02, gloss=0.7, shadow=0.45)
    cv.shape(ell(dx, dy, dr), rgrad(dx - 0.05, dy - 0.05, dr * 1.2, '#4a6ae8', '#0e1a60'), bevel=0.02, gloss=0.6, shadow=0)
    for r in np.linspace(0.06, dr - 0.02, 7):
        cv.mul(ring(dx, dy, r, r, 0.004), 0.35)
    cv.shape(ell(dx, dy, 0.05), '#c8d0d8', bevel=0.012, gloss=0.7, shadow=0)
    for (rx_, ry_) in ((0.36, 0.555), (0.36, 0.71)):
        cv.shape(ell(rx_, ry_, 0.07), sph('#e0e6ee', rx_, ry_, 0.07, amb=0.25), bevel=0, shadow=0.35, outline=0.5, grad=0)
        cv.shape(ell(rx_, ry_, 0.018), '#5a646e', bevel=0.006, shadow=0, outline=0.3)
    return fin(cv, 'steel')


@reg
def hz_wake_shield_epitaxy_works():
    cv = Canvas(9212)
    K.space(cv, '#020208', nstars=40)
    K.limb(cv, 'earth', 0.86, 0.95)
    rg = np.random.default_rng(12)
    st = Z()
    for i in range(16):
        y = 0.10 + rg.random() * 0.70
        x = rg.random() * 0.8
        st = union(st, line([(x, y), (x + 0.12 + rg.random() * 0.15, y)], 0.004, soft=1.0))
    cv.add('#a080ff', st * 0.45)
    dx, dy = 0.36, 0.46
    wake = poly([(dx + 0.02, dy - 0.28), (0.98, dy - 0.02), (0.98, dy + 0.02), (dx + 0.02, dy + 0.28)], soft=3.0)
    cv.over('#020208', blur(wake, 0.01) * 0.85)
    for (x, y) in ((0.55, 0.43), (0.66, 0.50), (0.78, 0.45)):
        wm = rot(rect(x - 0.02, y - 0.012, x + 0.02, y + 0.012), 20, x, y)
        cv.shape(wm, '#c8b8ff', bevel=0.004, gloss=0.9, shadow=0, outline=0.4)
        glint(cv, x - 0.01, y - 0.008, 0.022, '#e8e0ff', 0.8)
    bow = arc(dx - 0.02, dy, 0.08, 0.32, 100, 260, 0.03)
    cv.glow(bow, '#9a6aff', 0.04, 0.9)
    cv.add('#d8c8ff', blur(bow, 0.006) * 0.7)
    rim = rot(ell(dx + 0.015, dy, 0.07, 0.29), 8, dx, dy)
    cv.shape(rim, '#3a3e48', bevel=0.01, gloss=0.4, shadow=0.3)
    face = rot(ell(dx, dy, 0.06, 0.29), 8, dx, dy)
    cv.shape(face, hgrad('#ffffff', '#8a96a8', dx - 0.06, dx + 0.06), bevel=0.02, gloss=1.0, shadow=0)
    cv.add('#ffffff', rot(ell(dx - 0.02, dy - 0.12, 0.015, 0.08, soft=2.0), 8, dx, dy) * 0.8)
    return fin(cv, 'steel')


@reg
def hz_freefall_catalyst_works():
    cv = Canvas(9213)
    K.interior(cv, '#020e0c', '#0e3a34', 0.4, 0.5)
    col = rrect(0.76, 0.06, 0.86, 0.94, 0.04)
    cv.glow(col, '#2ae0c8', 0.04, 0.4)
    cv.shape(col, hgrad('#6ae8d8', '#0e5a50', 0.76, 0.86), bevel=0.02, gloss=0.9, shadow=0.4)
    for y in (0.18, 0.40, 0.62, 0.84):
        cv.shape(rect(0.75, y - 0.012, 0.87, y + 0.012), '#c8d0d8', bevel=0.004, gloss=0.6, shadow=0.2)

    def pcube(x, y, s):
        P = cube(cv, x, y, s, '#efe4c4', gloss=0.5)
        pts = []
        for a in np.linspace(0.12, 0.88, 6):
            for c in np.linspace(0.12, 0.88, 6):
                px_, py_ = P(a, 0, c)
                pts.append((px_ + (0.0 if int(c * 6) % 2 else s * 0.035), py_, s * 0.035))
        face = poly([P(0, 0, 0), P(1, 0, 0), P(1, 0, 1), P(0, 0, 1)])
        cv.over('#5a4a30', dots(pts, 0.8) * face * 0.8)
    pcube(0.22, 0.38, 0.11)
    pcube(0.40, 0.86, 0.26)
    pcube(0.62, 0.30, 0.08)
    return fin(cv, 'steel')


@reg
def hz_flywheel_storage_ring():
    cv = Canvas(9214)
    K.space(cv, '#020306', nstars=50)
    K.planet(cv, 0.84, 0.16, 0.06, 'moon')
    cx, cy, rx, ry, w = 0.5, 0.52, 0.40, 0.15, 0.09
    rm = ring(cx, cy, rx, ry, w)
    back = rm * (YN < cy)
    front = rm * (YN >= cy)
    cv.shape(back, '#22252a', bevel=0.03, gloss=0.3, shadow=0)
    axis = rect(0.43, -0.05, 0.57, 1.05)
    cv.shape(axis, hgrad('#e8ecf0', '#5a626c', 0.43, 0.57), bevel=0.01, gloss=0.6, shadow=0.35, grad=0)
    for y in (0.20, 0.80):
        cv.shape(rect(0.42, y - 0.02, 0.58, y + 0.02), '#9aa4ae', bevel=0.006, gloss=0.6, shadow=0.2)
    pl = Z()
    for a in (200, 240, 300, 340, 20, 60, 120, 160):
        x, y = cx + (rx - 0.02) * math.cos(math.radians(a)), cy + (ry - 0.01) * math.sin(math.radians(a))
        pl = union(pl, line([(cx + (0.07 if x > cx else -0.07), cy), (x, y)], 0.006, soft=1.0))
    cv.glow(pl, '#2a9aff', 0.02, 0.9)
    cv.add('#bfe6ff', pl * 0.9)
    cv.shape(front, vgrad('#4a4e56', '#16181c', cy, cy + ry + w), bevel=0.035, gloss=0.5, shadow=0.4)
    for k, (a0, a1) in enumerate(((10, 70), (100, 165), (35, 125), (60, 150), (5, 40))):
        cv.add('#c8d4e8', blur(arc(cx, cy, rx - 0.03 + 0.016 * k, ry - 0.01 + 0.006 * k, a0, a1, 0.007), 0.003) * front * 0.55)
    for k, (a0, a1) in enumerate(((200, 260), (290, 340))):
        cv.add('#8a96a8', blur(arc(cx, cy, rx - 0.01 + 0.02 * k, ry, a0, a1, 0.006), 0.003) * back * (1 - axis) * 0.4)
    for a in (30, 90, 150):
        x, y = cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))
        cv.glow(ell(x, y, 0.012), '#2a9aff', 0.02, 0.9)
    return fin(cv, 'steel')


@reg
def hz_utility_robot_works():
    cv = Canvas(9215)
    K.interior(cv, '#120a04', '#4e3016', 0.5, 0.3)
    belt = poly([(XMIN, 0.84), (XMAX, 0.42), (XMAX, 0.50), (XMIN, 0.96)])
    cv.shape(belt, '#2a2a2e', bevel=0.008, gloss=0.3, shadow=0.4)
    cv.over(stripes('#ff7a10', '#1a1a1a', 60, 0.05), union(line([(XMIN, 0.84), (XMAX, 0.42)], 0.012), line([(XMIN, 0.96), (XMAX, 0.50)], 0.012)) * 0.9)

    def bot(x, y, s, arms=False):
        P = cube(cv, x, y, s, '#f2f2ee', gloss=0.6, ol=0.55)
        top = poly([P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1)])
        cv.over('#ff6a10', poly([P(0, 0, 1), P(1, 0, 1), P(1, 0.3, 1), P(0, 0.3, 1)]) * 0.95)
        fx, fy = P(0.5, 0, 0.5)
        cv.shape(ell(fx, fy, s * 0.26, s * 0.30), '#3a3e44', bevel=0.004, shadow=0, outline=0.4)
        cv.over('#8a949e', ring(fx, fy, s * 0.16, s * 0.18, s * 0.04) * 0.9)
        lx, ly = P(0, 0.5, 0.55)
        cv.shape(ell(lx, ly, s * 0.08), '#5ad0ff', bevel=0.003, gloss=0.8, shadow=0, outline=0.3)
        if arms:
            a0 =P(0.1, 0.0, 0.7)
            a1 = P(1.0, 0.0, 0.7)
            for (bx, by), dxy in ((a0, (-0.10, -0.10)), (a1, (0.10, -0.12))):
                ex, ey = bx + dxy[0], by + dxy[1]
                arm = line([(bx, by), (bx + dxy[0] * 0.5, by + dxy[1] * 1.0), (ex, ey)], 0.018)
                cv.shape(arm, '#c8d0d8', bevel=0.005, gloss=0.6, shadow=0.3, outline=0.5)
                claw = union(line([(ex, ey), (ex - 0.025, ey - 0.03)], 0.012), line([(ex, ey), (ex + 0.025, ey - 0.03)], 0.012))
                cv.shape(claw, '#ff6a10', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.5)
    for (t, s) in ((0.92, 0.07), (0.74, 0.09), (0.52, 0.12)):
        x = XMIN + (XMAX - XMIN) * 0.0 + t
        y = 0.84 + (0.42 - 0.84) * (t - XMIN) / (XMAX - XMIN) + 0.03
        bot(x - s * 0.1, y, s)
    bot(0.22, 0.86, 0.20, arms=True)
    return fin(cv, 'steel')


@reg
def hz_foundry_intuition_core():
    cv = Canvas(9216)
    cv.fill(vgrad('#06050c', '#16121e'))
    hz_ = 0.64
    fl = band(hz_, 1.1)
    cv.over(vgrad('#14121a', '#2a2630', hz_, 1.0), fl)
    gm = Z()
    for k in range(-8, 9):
        gm = union(gm, line([(0.5 + k * 0.03, hz_), (0.5 + k * 0.22, 1.05)], 0.003))
    for y in (0.68, 0.73, 0.80, 0.90):
        gm = union(gm, line([(XMIN, y), (XMAX, y)], 0.003))
    cv.add('#3a3446', gm * fl * 0.9)
    furn = [(0.10, hz_), (0.28, hz_), (0.74, hz_), (0.92, hz_)]
    for (x, y) in furn:
        cv.shape(rect(x - 0.035, y - 0.07, x + 0.035, y), '#2a2228', bevel=0.004, shadow=0, outline=0.4)
        cv.glow(ell(x, y - 0.02, 0.03), '#ff8a1a', 0.04, 0.9)
        cv.add('#ffd080', rect(x - 0.02, y - 0.035, x + 0.02, y - 0.01, soft=1.0))
    cx = 0.5
    lm = Z()
    for (x, y) in furn:
        pts = [(cx + (x - cx) * t, 0.52 + (y - 0.035 - 0.52) * t) for t in np.linspace(0, 1, 12)]
        for i in range(0, 11, 2):
            lm = union(lm, line([pts[i], pts[i + 1]], 0.005))
    cv.glow(lm, '#ffb040', 0.01, 0.7)
    cv.add('#ffe0a0', lm * 0.8)
    cv.glow(ell(cx, 0.36, 0.18, 0.20), '#a060ff', 0.08, 0.6)
    for i in range(7):
        y = 0.22 + i * 0.045
        wm = ell(cx, y, 0.17 - abs(i - 3) * 0.012, 0.045)
        colr = mix('#ffc060', '#a46aff', i / 6.0)
        cv.shape(wm, colr, bevel=0.012, gloss=0.8, shadow=0.15, outline=0.4)
        cv.add('#ffffff', ell(cx - 0.05, y - 0.012, 0.05, 0.01, soft=2.0) * 0.4)
    cv.add('#fff0d0', blur(rect(cx - 0.01, 0.18, cx + 0.01, 0.52), 0.01) * 0.6)
    return fin(cv, 'steel')


@reg
def hz_freefall_catom_works():
    cv = Canvas(9217)
    K.interior(cv, '#071420', '#2a5a7e', 0.62, 0.45)
    rg = np.random.default_rng(17)
    ds = []
    cx, cy = 0.30, 0.38
    for i in range(110):
        t = rg.random()
        a = t * 9.0 + rg.normal(0, 0.15)
        r = 0.02 + t * 0.20
        ds.append((cx + r * math.cos(a), cy + r * math.sin(a) * 0.8, 0.006 + 0.006 * rg.random()))
    for i in range(18):
        t = i / 17.0
        ds.append((0.42 + t * 0.20 + rg.normal(0, 0.01), 0.50 + t * 0.02 + rg.normal(0, 0.015), 0.009))
    dm = dots(ds, 0.8)
    cv.glow(dm, '#9ad8ff', 0.015, 0.5)
    cv.shape(dm, '#dfe8f2', bevel=0.004, gloss=0.8, shadow=0.15, outline=0.35, ow=0.004)
    hx0, hy0, hx1, hy1 = 0.52, 0.86, 0.72, 0.50
    handle = line([(hx0, hy0), (hx1, hy1)], 0.085)
    head = ell(0.76, 0.40, 0.115)
    jaw = rot(rect(0.735, 0.22, 0.79, 0.40), -28, 0.76, 0.40)
    wr = union(handle, sub(head, jaw))
    pts = []
    step = 0.024
    for gy in np.arange(0.24, 0.92, step):
        for gx in np.arange(0.40, 0.92, step):
            xo = gx + (step * 0.5 if int(round(gy / step)) % 2 else 0)
            if wr[int(gy * (H - 1)), int(_P.X0 + xo * (U - 1))] > 0.5:
                pts.append((xo, gy, step * 0.5))
    bm = dots(pts, 0.8)
    cv.mul(blur(shift(wr, 0.01, 0.015), 0.01), 0.4)
    cv.shape(bm, '#e8eef6', bevel=0.008, gloss=0.9, shadow=0, outline=0.4, ow=0.004)
    return fin(cv, 'steel')


@reg
def hz_platinum_group_refinery():
    cv = Canvas(9218)
    K.space(cv, '#040405', nstars=40)
    rock(cv, 0.14, 0.18, 0.05, 2181, col='#5a5650', craters=1)
    rock(cv, 0.86, 0.30, 0.035, 2182, col='#5a5650', craters=1)
    rock(cv, 0.50, 0.80, 0.34, 2183, col='#3c3a38', k=0.12, craters=5, sh=0.3, sx=1.25)
    for (x, y) in ((0.30, 0.74), (0.70, 0.82), (0.55, 0.70)):
        glint(cv, x, y, 0.025, '#e8ecf0', 0.6)

    def ingot(x, y, w, d, h):
        P = box(cv, x, y, w, d, h, '#d8dee6', gloss=0.9, ol=0.55)
        tf = poly([P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1)])
        cv.add('#ffffff', tf * 0.25)
    ingot(0.30, 0.62, 0.16, 0.10, 0.07)
    ingot(0.52, 0.66, 0.16, 0.10, 0.07)
    ingot(0.42, 0.53, 0.16, 0.10, 0.07)
    rg = np.random.default_rng(18)
    gd = []
    for i in range(70):
        a = rg.random() * 6.283
        r = 0.16 + 0.18 * rg.random()
        gd.append((0.48 + r * math.cos(a) * 1.1, 0.48 + r * math.sin(a) * 0.7, 0.003 + 0.003 * rg.random()))
    gm = dots(gd, 1.0)
    cv.glow(gm, '#ffc030', 0.01, 0.8)
    cv.add('#ffe890', gm)
    for (x, y) in ((0.24, 0.40), (0.74, 0.44), (0.60, 0.26)):
        glint(cv, x, y, 0.03, '#ffe070', 0.9)
    return fin(cv, 'steel')


@reg
def hz_heavy_frame_works():
    cv = Canvas(9219)
    vx, vy, hw, hh = 0.5, 0.38, 0.20, 0.14
    R = boxroom(vx, vy, hw, hh)
    paint_room(cv, R, back='#1a1c20', left='#2e3238', right='#262a30', floor='#1e2024', ceil='#34383e', near=0.7)
    for s in (1.5, 2.4):
        cv.add('#ffe8c0', R['ceil'] * (np.abs(np.abs(R['dy']) - s) < 0.08) * (np.abs(XN - vx) < hw * s * 0.6) * 0.3)
    gm = '#5a616a'
    tor = sub(rrect(0.30, 0.08, 0.70, 0.42, 0.03), rrect(0.345, 0.125, 0.655, 0.375, 0.02))
    cv.shape(tor, gm, bevel=0.016, gloss=0.5, shadow=0.45)
    cv.shape(lines([((0.31, 0.09), (0.69, 0.41)), ((0.69, 0.09), (0.31, 0.41))], 0.018) * rrect(0.30, 0.08, 0.70, 0.42, 0.03), darken(gm, 0.2), bevel=0.005, gloss=0.4, shadow=0.2)
    legs = [((0.40, 0.48), (0.26, 0.68), (0.22, 0.90)), ((0.60, 0.48), (0.70, 0.68), (0.74, 0.90))]
    for (a, k_, f_) in legs:
        cv.shape(line([a, k_], 0.085), gm, bevel=0.022, gloss=0.5, shadow=0.45)
        cv.shape(line([k_, f_], 0.072), gm, bevel=0.02, gloss=0.5, shadow=0.45)
        cv.shape(rrect(f_[0] - 0.10, f_[1] - 0.02, f_[0] + 0.10, f_[1] + 0.05, 0.02), darken(gm, 0.15), bevel=0.012, gloss=0.4, shadow=0.45)
    cv.shape(rrect(0.30, 0.40, 0.70, 0.54, 0.035), '#727a84', bevel=0.02, gloss=0.6, shadow=0.4)
    cv.shape(ell(0.26, 0.68, 0.065), '#727a84', bevel=0.018, gloss=0.6, shadow=0.35)
    kx, ky = 0.70, 0.68
    jr = ring(kx, ky, 0.10, 0.10, 0.04)
    cv.glow(jr, '#ff8a2a', 0.025, 0.6)
    cv.shape(jr, agrad('#d8e0e8', '#5a626c', 40), bevel=0.016, gloss=0.8, shadow=0.4)
    rg = np.random.default_rng(19)
    for i in range(6):
        a = math.radians(-40 + rg.random() * 90)
        glint(cv, kx + 0.10 * math.cos(a), ky + 0.10 * math.sin(a), 0.025 + 0.015 * rg.random(), '#ffb040', 0.95)
    person(cv, 0.89, 0.93, 0.30, '#eef2f6', helm='#f6f8fa', visor='#2a4a7a', larm=(205, 0.36), rarm=(190, 0.40), sh=0.3, belt='#ff7a10', legs=(-0.05, 0.04))
    return fin(cv, 'steel')


@reg
def hz_comet_tanker_yard():
    cv = Canvas(9220)
    K.space(cv, '#020308', nstars=50)
    cv.add('#9ad0ff', blur(ell(0.30, 0.50, 0.30, 0.30), 0.06) * 0.25)
    n = noise(cv.rng, 10, 3)
    m = rock(cv, 0.28, 0.52, 0.24, 2201, col='#6a6660', k=0.24, craters=4)
    cv.over('#2a2826', np.clip((n - 0.55) * 4, 0, 1) * m * 0.7)
    X.geyser(cv, 0.20, 0.34, 0.20, col='#e8f4ff', w=0.03)
    X.geyser(cv, 0.40, 0.33, 0.14, col='#e8f4ff', w=0.025)
    rg = np.random.default_rng(20)
    fr = Z()
    for i in range(20):
        fr = union(fr, ell(0.28 + rg.normal(0, 0.20), 0.50 + rg.normal(0, 0.18), 0.04 + 0.04 * rg.random(), soft=5.0))
    cv.add('#cfe8ff', fr * 0.18)
    hose = union(line(bez((0.48, 0.48), (0.54, 0.40), (0.56, 0.44), (0.60, 0.44), 16), 0.014), line(bez((0.48, 0.60), (0.54, 0.66), (0.56, 0.58), (0.60, 0.58), 16), 0.014))
    cv.shape(hose, '#7a8a9a', bevel=0.004, gloss=0.6, shadow=0.3)
    tk = rrect(0.58, 0.36, 0.90, 0.66, 0.13)
    cv.shape(tk, vgrad('#ffffff', '#9aa6b4', 0.36, 0.66), bevel=0.05, gloss=0.6, shadow=0.45)
    q = Z()
    for x in np.arange(0.62, 0.88, 0.035):
        q = union(q, line([(x, 0.37), (x, 0.65)], 0.004))
    cv.mul(q * tk, 0.15)
    cv.shape(rect(0.58, 0.49, 0.90, 0.53) * tk, '#5aa8e8', bevel=0.004, gloss=0.5, shadow=0, outline=0.3)
    cv.shape(rrect(0.86, 0.44, 0.94, 0.58, 0.03), '#c8d0d8', bevel=0.012, gloss=0.6, shadow=0.3)
    cv.add('#ffe0a0', ell(0.915, 0.48, 0.008, soft=1.0))
    return fin(cv, 'steel')


@regs
def hz_machine_stewardship_directorate():
    cv = Canvas(9221)
    if MODE == 'splash':
        cv.fill(vgrad('#0a140e', '#1c2c22'))
        top = (YN < 0.10 + 0.20 * (XN - 0.5) ** 2).astype(np.float32)
        cv.over(vgrad('#2a3a30', '#121a16', 0.0, 0.2), blur(top, 0.002))
        for x in np.linspace(XMIN, XMAX, 30):
            cv.add('#e8ffe0', ell(x, 0.05 + 0.20 * (x - 0.5) ** 2, 0.004, soft=1.0) * 0.6)
        base = 0.34
        fl = (YN > base - 0.42 * (XN - 0.5) ** 2).astype(np.float32)
        cv.over(vgrad('#3e4844', '#68726c', 0.1, 0.75), blur(fl, 0.002))
        for k in range(7):
            yk = base + 0.03 + k * 0.05
            ck = 0.42 * (1 - k * 0.08)
            sc = 0.010 + k * 0.006
            belt = line([(x, yk - ck * (x - 0.5) ** 2) for x in np.linspace(XMIN - 0.1, XMAX + 0.1, 40)], sc * 1.2)
            cv.shape(belt, '#23292a', bevel=0.002, gloss=0.3, shadow=0.15, outline=0.3, ow=0.003)
            bx_, bases, arms, j1, j2 = [], [], [], [], []
            for x in np.arange(XMIN + (k % 2) * sc * 2, XMAX, sc * 5.0):
                y = yk - ck * (x - 0.5) ** 2
                bx_.append((x + sc * 2.5, y - sc * 0.2, sc * 0.45))
                bases.append([(x - sc * 0.5, y - sc * 0.9), (x + sc * 0.5, y - sc * 0.9), (x + sc * 0.5, y - sc * 0.3), (x - sc * 0.5, y - sc * 0.3)])
                arms.append([(x, y - sc * 0.8), (x - sc * 0.6, y - sc * 2.2), (x + sc * 0.9, y - sc * 2.6), (x + sc * 1.2, y - sc * 1.6)])
                j1.append((x - sc * 0.6, y - sc * 2.2, sc * 0.25))
                j2.append((x + sc * 1.2, y - sc * 1.5, sc * 0.3))
            cv.shape(polys(bases), '#5a646e', bevel=0.002, gloss=0.4, shadow=0, outline=0.4, ow=0.003)
            cv.shape(lines(arms, sc * 0.32), '#c8d0d6', bevel=sc * 0.1, gloss=0.7, shadow=0.15, outline=0.45, ow=0.003)
            cv.add('#ffb040', dots(j1, 1.0))
            cv.add('#ffe8a0', dots(j2, 1.0) * 0.9)
            cv.shape(polys([[(x - s, y - s), (x + s, y - s), (x + s, y + s * 0.4), (x - s, y + s * 0.4)] for (x, y, s) in bx_]), '#c8a04a', bevel=0.002, gloss=0.5, shadow=0.1, outline=0.4, ow=0.003)
        cv.add('#7aff9a', band(0.0, 0.7) * 0.04)
        mull = lines([((x, -0.05), (x, 0.70)) for x in (-0.12, 0.25, 0.75, 1.12)], 0.012)
        cv.shape(mull, '#8a8458', bevel=0.004, gloss=0.6, shadow=0.3, outline=0.45)
        cv.add('#e0fff0', band(0.0, 0.70) * np.exp(-((XN + YN * 0.5 - 0.62) ** 2) / 0.002) * 0.12)
        cv.add('#e0fff0', band(0.0, 0.70) * np.exp(-((XN + YN * 0.5 - 0.70) ** 2) / 0.0006) * 0.10)
        cv.shape(band(0.68, 0.705), '#c8a04a', bevel=0.006, gloss=0.7, shadow=0.3)
        cv.shape(band(0.705, 1.1), vgrad('#2a3a30', '#121a16', 0.7, 1.0), bevel=0, shadow=0, outline=0.4, grad=0)
        rg = np.random.default_rng(221)
        for x in (-0.10, 0.20, 0.50, 0.80, 1.10):
            sq = [(x - 0.11, 0.72), (x + 0.11, 0.72), (x + 0.10, 0.84), (x - 0.10, 0.84)]
            sm = screen(cv, sq, '#0c2416', 0.97, 0.012)
            cv.add('#5aff8a', np.clip(poly(sq) - shrink(poly(sq), 0.004), 0, 1) * 0.6)
            pts = [(x - 0.08 + 0.16 * rg.random(), 0.735 + 0.09 * rg.random()) for _ in range(7)]
            lk = [(pts[i], pts[j]) for i in range(7) for j in range(i + 1, 7) if rg.random() < 0.3]
            lm = lines(lk, 0.003)
            cv.glow(lm, '#5aff8a', 0.006, 0.6)
            cv.add('#bfffd0', lm * sm * 0.8)
            cv.add('#ffe8a0', dots([(px_, py_, 0.006) for (px_, py_) in pts]) * sm)
        for (x, s, c, arm) in ((0.05, 0.36, '#6a6a78', None), (0.35, 0.40, '#8a6a4a', (-60, 0.40)), (0.65, 0.38, '#4a5a6e', None), (0.95, 0.35, '#7a5a6a', None)):
            person(cv, x, 1.04, s, c, helm=None, skin='#b88a64', larm=(100, 0.3), rarm=arm or (80, 0.3), sh=0.2, ol=0.5, gloss=0.2, hair='#2a2018')
        return fin(cv, 'silver', 'silver')
    K.interior(cv, '#061a10', '#1e5a3a', 0.55, 0.60)
    X.scales(cv, 0.58, 0.26, 0.30, col='#f1cc5a')
    lx, ly, s = 0.30, 0.66, 0.30
    lb = rpt((lx, ly), (lx, ly + 0.42 * s), -78)
    cv.shape(line([(-0.05, 0.86), lb], 0.11), '#2a6a44', bevel=0.03, gloss=0.3, shadow=0.45)
    hm = hand(lx, ly, s, ang=-78, spread=0.6)
    cv.shape(hm, '#eab88c', bevel=0.03, gloss=0.4, shadow=0.45, outline=0.6)
    rx_, ry_ = 0.74, 0.66
    rb = rpt((rx_, ry_), (rx_, ry_ + 0.42 * s), 78)
    cv.shape(line([(1.05, 0.86), rb], 0.10), '#5a646e', bevel=0.03, gloss=0.6, shadow=0.45)
    rm = hand(rx_, ry_, s, ang=78, spread=0.6)
    cv.shape(rm, agrad('#f4f8fc', '#7a8694', 50), bevel=0.02, gloss=0.9, shadow=0.45, outline=0.6)
    seg = Z()
    for yy in (-0.22, -0.40):
        seg = union(seg, rect(rx_ - s * 0.35, ry_ + yy * s - 0.006, rx_ + s * 0.35, ry_ + yy * s + 0.006))
    cv.mul(rot(seg, 78, rx_, ry_) * rm, 0.55)
    cv.shape(rot(rect(rx_ - s * 0.30, ry_ + s * 0.08, rx_ + s * 0.30, ry_ + s * 0.13), 78, rx_, ry_) * rm, '#3ad06a', bevel=0.004, gloss=0.6, shadow=0, outline=0.3)
    cv.glow(ell(0.525, 0.65, 0.03), '#bfffd0', 0.04, 0.7)
    return fin(cv, 'silver', 'silver')


@regs
def hz_asteroid_retrieval_directorate():
    cv = Canvas(9222)
    if MODE == 'splash':
        K.space(cv, '#02040c', nstars=70)
        K.planet(cv, 0.88, 0.12, 0.045, 'moon')
        for (x, y, r, tl) in ((0.98, 0.20, 0.06, 8), (1.20, 0.34, 0.05, -6), (1.18, 0.86, 0.07, 14)):
            wheel(cv, x, y, r, k=0.45, tilt=tl, tube=max(0.008, r * 0.2), col='#e8ecf0', spokes=4, hub=r * 0.22, nwin=0)
        cyl = T(1.12, 0.10, -20)
        cv.shape(lpoly(cyl, [(-0.10, -0.03), (0.10, -0.03), (0.10, 0.03), (-0.10, 0.03)]), '#d8dee6', bevel=0.012, gloss=0.6, shadow=0.2)
        wheel(cv, 1.04, 0.60, 0.17, k=0.42, tilt=12, tube=0.035, col='#eef0f2', spokes=6, hub=0.035, nwin=9)
        ax, ay = 0.60, 0.48
        rock(cv, ax, ay, 0.19, 2221, col='#8a8478', k=0.2, craters=6)
        bag = ell(ax, ay, 0.235, 0.22)
        cv.add('#e8f0ff', np.clip(bag - shrink(bag, 0.012), 0, 1) * 0.6)
        cv.add('#e8f0ff', bag * 0.07)
        sm = union(arc(ax, ay, 0.235, 0.08, 0, 360, 0.005), arc(ax, ay, 0.08, 0.22, 0, 360, 0.005), arc(ax, ay, 0.18, 0.16, 200, 340, 0.004))
        cv.add('#ffffff', sm * bag * 0.45)
        tx, ty = 0.26, 0.48
        flare(cv, tx - 0.06, ty, 180, 0.22, 0.022, '#7ab0ff', strength=0.6)
        for sg in (-1, 1):
            ya, yb = sorted((ty + sg * 0.04, ty + sg * 0.34))
            wm = rect(tx - 0.035, ya, tx + 0.035, yb)
            cv.shape(wm, '#2a4ab8', bevel=0.006, gloss=0.8, shadow=0.2, outline=0.5)
            g = Z()
            for k in range(1, 9):
                yk = ty + sg * (0.04 + k * 0.034)
                g = union(g, rect(tx - 0.035, yk - 0.002, tx + 0.035, yk + 0.002))
            cv.over('#8aa8ff', g * wm * 0.6)
        cv.shape(rrect(tx - 0.06, ty - 0.045, tx + 0.13, ty + 0.045, 0.018), '#c89060', bevel=0.014, gloss=0.6, shadow=0.3)
        cv.shape(union(line([(tx + 0.13, ty - 0.03), (ax - 0.22, ay - 0.06)], 0.012), line([(tx + 0.13, ty + 0.03), (ax - 0.22, ay + 0.06)], 0.012)), '#9aa4ae', bevel=0.003, gloss=0.6, shadow=0)
        wall = union(rect(XMIN - 0.1, -0.1, 0.0, 1.1), band(0.88, 1.1))
        cv.shape(wall, vgrad('#1a1612', '#0c0a08', 0, 1), bevel=0.01, gloss=0.3, shadow=0.4)
        cv.shape(rect(-0.01, -0.1, 0.03, 0.89), '#3a3228', bevel=0.008, gloss=0.5, shadow=0.3)
        mp = rrect(-0.23, 0.14, -0.04, 0.62, 0.01)
        cv.shape(mp, '#0a0e1a', bevel=0.006, gloss=0.3, shadow=0.3)
        tm = Z()
        for k in range(4):
            tm = union(tm, line(bez((-0.21, 0.57 - k * 0.03), (-0.17, 0.30), (-0.11, 0.25 + k * 0.04), (-0.06, 0.20 + k * 0.05), 20), 0.004))
        cv.glow(tm, '#d8903a', 0.006, 0.6)
        cv.add('#ffc890', tm * mp)
        cv.add('#ffffff', ell(-0.14, 0.40, 0.012, soft=1.0) * mp)
        return fin(cv, 'silver', 'silver')
    K.interior(cv, '#04081c', '#16285e', 0.5, 0.55)
    ax, ay = 0.46, 0.58
    br = union(arc(ax, ay, 0.23, 0.23, 95, 265, 0.045), line([(ax - 0.02, ay - 0.23), (ax + 0.06, ay - 0.22)], 0.04), line([(ax - 0.02, ay + 0.23), (ax + 0.06, ay + 0.22)], 0.04))
    rock(cv, ax, ay, 0.17, 2222, col='#9a7a50', k=0.2, craters=4, sh=0.3)
    cv.shape(br, agrad('#f0c080', '#7a4a1a', 40), bevel=0.016, gloss=0.8, shadow=0.4)
    tr = bez((ax + 0.16, ay - 0.06), (ax + 0.28, ay - 0.16), (0.70, 0.26), (0.76, 0.24), 14)
    cv.add('#ffffff', dots([(x, y, 0.009) for (x, y) in tr[1::2]]) * 0.9)
    mx, my = 0.80, 0.21
    cv.shape(sub(ell(mx, my, 0.075), ell(mx + 0.035, my - 0.02, 0.07)), agrad('#ffffff', '#9aa4b0', 40), bevel=0.012, gloss=0.6, shadow=0.3)
    return fin(cv, 'silver', 'silver')


@reg
def hz_gossamer_membrane_works():
    cv = Canvas(9223)
    K.space(cv, '#040a22', neb='#0e1c4e', nstars=50)
    cx, cy, r = 0.56, 0.44, 0.31
    sm = ell(cx, cy, r)
    cv.shape(sm, sph('#dfe4ec', cx, cy, r, (-0.6, -0.6), 0.22, 0.8, 18), bevel=0, shadow=0, outline=0.55, grad=0)
    rg = np.random.default_rng(23)
    cr = Z()
    for i in range(9):
        a = rg.random() * 6.283
        x0, y0 = cx + r * 0.95 * math.cos(a), cy + r * 0.95 * math.sin(a)
        b = a + math.pi + rg.normal(0, 0.6)
        x1, y1 = cx + r * 0.6 * math.cos(b), cy + r * 0.6 * math.sin(b)
        cr = union(cr, line(bez((x0, y0), ((x0 + cx) / 2 + rg.normal(0, 0.03), (y0 + cy) / 2 + rg.normal(0, 0.03)), ((x1 + cx) / 2, (y1 + cy) / 2), (x1, y1), 12), 0.005))
    cv.mul(cr * sm, 0.35)
    cv.add('#ffffff', shift(cr, -0.004, -0.004) * sm * 0.35)
    fold = lumpy(cx - 0.17, cy + 0.22, 0.10, 2231, k=0.3)
    cv.shape(fold, agrad('#c8ccd4', '#5a606a', 30), bevel=0.01, gloss=0.8, shadow=0.3)
    cv.mul(lines([((cx - 0.24, cy + 0.17), (cx - 0.12, cy + 0.30)), ((cx - 0.20, cy + 0.27), (cx - 0.10, cy + 0.17))], 0.005) * fold, 0.5)
    cv.add('#ffffff', ell(cx - 0.12, cy - 0.13, 0.06, 0.04, soft=3.0) * 0.8)
    sx, sy = 0.17, 0.80
    cv.shape(line([(sx + 0.03, sy - 0.03), (cx - 0.20, cy + 0.26)], 0.01), '#9aa4ae', bevel=0.003, gloss=0.6, shadow=0)
    cv.shape(rrect(sx - 0.05, sy - 0.04, sx + 0.05, sy + 0.04, 0.01), '#e8c25a', bevel=0.012, gloss=0.7, shadow=0.3)
    cv.shape(union(rect(sx - 0.13, sy - 0.012, sx - 0.05, sy + 0.012), rect(sx + 0.05, sy - 0.012, sx + 0.13, sy + 0.012)), '#2a4ab8', bevel=0.004, gloss=0.8, shadow=0.2)
    return fin(cv, 'steel')


@reg
def hz_fabber_kit_yard():
    cv = Canvas(9224)
    vx, vy, hw, hh = 0.5, 0.36, 0.26, 0.14
    R = boxroom(vx, vy, hw, hh)
    paint_room(cv, R, back='#1a1612', left='#2a2420', right='#241e1a', floor='#3a342e', ceil='#141210', near=0.6)
    for (x, y, s) in ((0.30, 0.48, 0.07), (0.40, 0.48, 0.07), (0.62, 0.48, 0.07), (0.72, 0.48, 0.07), (0.35, 0.42, 0.07), (0.67, 0.42, 0.07)):
        cube(cv, x, y, s, '#a8501a', gloss=0.2, ol=0.5, sh=0.1)
    cv.mul(rect(0.2, 0.2, 0.8, 0.5) * R['back'], 0.0)
    P = box(cv, 0.30, 0.88, 0.24, 0.20, 0.20, '#ff7a1a', open_=True, inner='#2a1a10', gloss=0.5)
    lid = poly([P(0, 1, 1), P(1, 1, 1), P(1, 1.15, 1.9), P(0, 1.15, 1.9)])
    cv.shape(lid, '#e86a12', bevel=0.008, gloss=0.4, shadow=0.3)
    bx, by = P(0.5, 0.5, 0.9)
    arm = line([(bx, by), (bx + 0.06, by - 0.20), (0.66, 0.40)], 0.026)
    cv.shape(arm, '#f2f2ee', bevel=0.008, gloss=0.7, shadow=0.35)
    cv.shape(ell(bx + 0.06, by - 0.20, 0.022), '#5a646e', bevel=0.006, gloss=0.6, shadow=0)
    cv.glow(ell(0.67, 0.42, 0.02), '#ffd27a', 0.03, 0.9)
    cv.add('#ffffff', ell(0.67, 0.42, 0.01, soft=1.0))
    Q = box(cv, 0.66, 0.88, 0.20, 0.16, 0.17, '#ffb070', frame=True, lw=0.012)
    pan = poly([Q(0, 0, 0), Q(1, 0, 0), Q(1, 0, 0.55), Q(0, 0, 0.55)])
    cv.shape(pan, darken('#ff7a1a', 0.2), bevel=0.006, gloss=0.4, shadow=0.2)
    pan2 = poly([Q(0, 0, 0), Q(0, 1, 0), Q(0, 1, 0.9), Q(0, 0, 0.9)])
    cv.shape(pan2, '#ff7a1a', bevel=0.006, gloss=0.4, shadow=0.2)
    return fin(cv, 'steel')


@reg
def hz_core_iron_strip_mill():
    cv = Canvas(9225)
    K.space(cv, '#060302', nstars=30)
    sunball(cv, 1.0, -0.02, 0.14, halo='#ffb040', size=0.20)
    K.planet(cv, 0.76, 0.24, 0.12, 'mercury', light=(0.6, -0.6))
    f = T(0.10, 0.80, 28)
    L = 0.92
    for v in (-0.15, 0.15):
        cv.shape(lpoly(f, [(-0.05, v - 0.008), (L, v - 0.008), (L, v + 0.008), (-0.05, v + 0.008)]), '#5a646e', bevel=0.003, gloss=0.4, shadow=0.2)
    br = []
    for u in np.linspace(0.0, L, 8):
        br.append([f(u, -0.15), f(u + 0.06, 0.15)])
    thin(cv, lines(br, 0.006), '#4a525c')
    rib = lpoly(f, [(-0.1, -0.03), (L + 0.05, -0.03), (L + 0.05, 0.03), (-0.1, 0.03)])
    cv.glow(rib, '#ff5a10', 0.05, 1.0)
    cv.shape(rib, np.clip(rgrad(0.5, 0.55, 0.6, '#fff0a0', '#ff4a0a'), 0, 1), bevel=0.006, gloss=0.6, shadow=0, outline=0.35)
    for u in np.linspace(0.06, L - 0.02, 6):
        for sg in (-1, 1):
            x, y = f(u, sg * 0.075)
            rm = rot(rrect(x - 0.03, y - 0.065, x + 0.03, y + 0.065, 0.03), 28, x, y)
            cv.shape(rm, '#9aa4ae', bevel=0.016, gloss=0.7, shadow=0.35)
            cv.add('#ff8a3a', rm * np.exp(-((XN - x) ** 2 + (YN - y) ** 2) / 0.003) * 0.25)
    return fin(cv, 'steel')


@reg
def hz_volatile_cracking_plant():
    cv = Canvas(9226)
    K.space(cv, '#020408', nstars=45)
    K.planet(cv, 0.18, 0.20, 0.08, 'saturn', tilt=-14)
    cx = 0.58
    for k, x in enumerate((cx - 0.07, cx, cx + 0.07)):
        cv.shape(rect(x - 0.03, 0.10, x + 0.03, 0.88), hgrad('#c8a080' if k != 1 else '#9aa4ae', '#4a3a30', x - 0.03, x + 0.03), bevel=0.012, gloss=0.5, shadow=0.35)
    for y in (0.30, 0.50, 0.70):
        bed = rrect(cx - 0.14, y - 0.045, cx + 0.14, y + 0.045, 0.02)
        cv.glow(bed, '#ff6a1a', 0.04, 0.7)
        cv.shape(bed, vgrad('#d8682a', '#7a2a10', y - 0.045, y + 0.045), bevel=0.012, gloss=0.6, shadow=0.3)
        cv.add('#ffd080', rrect(cx - 0.11, y - 0.012, cx + 0.11, y + 0.012, 0.008, soft=1.0) * 0.8)
    gl = union(line([(cx - 0.05, 0.12), (cx - 0.05, 0.04), (0.10, 0.04)], 0.016), line([(cx + 0.05, 0.12), (cx + 0.05, 0.06), (0.92, 0.06)], 0.016),
               line([(cx, 0.10), (cx + 0.12, 0.14), (0.92, 0.16)], 0.012))
    cv.glow(gl, '#3ab8ff', 0.02, 0.9)
    cv.shape(gl, '#8ae0ff', bevel=0.005, gloss=0.8, shadow=0, outline=0.4)
    cv.shape(rect(0.0, 0.86, 0.46, 0.89), '#3a3e44', bevel=0.004, gloss=0.4, shadow=0.3)
    for (x, s) in ((0.10, 0.09), (0.24, 0.10), (0.38, 0.08)):
        P = cube(cv, x, 0.86, s, '#b8c8d4', gloss=0.6)
        cv.over('#6a6460', poly([P(0, 0, 0), P(1, 0, 0), P(1, 0, 0.4), P(0, 0, 0.3)]) * 0.5)
    return fin(cv, 'steel')


@reg
def hz_beam_fed_smelting_hall():
    cv = Canvas(9227)
    K.space(cv, '#030204', nstars=45)
    f = lambda a, b, c: (0.10 + a * 0.80 - b * 0.10, 0.80 - a * 0.22 - b * 0.12 - c * 0.20)
    front = poly([f(0, 0, 0), f(1, 0, 0), f(1, 0, 1), f(0, 0, 1)])
    roof = poly([f(0, 0, 1), f(1, 0, 1), f(1, 1, 1), f(0, 1, 1)])
    end = poly([f(0, 0, 0), f(0, 1, 0), f(0, 1, 1), f(0, 0, 1)])
    cv.shape(end, '#3a3e46', bevel=0.006, gloss=0.3, shadow=0.4)
    cv.shape(front, '#120c0a', bevel=0.006, gloss=0.2, shadow=0, outline=0.6)
    for a in (0.15, 0.40, 0.65, 0.88):
        x, y = f(a, 0, 0.30)
        cv.glow(ell(x, y, 0.05, 0.02), '#ff6a10', 0.04, 0.9)
        cv.over(rgrad(x, y, 0.05, '#fff0a0', '#ff5a10'), ell(x, y, 0.045, 0.016) * front)
        for k in range(3):
            xx, yy = f(a, 0, 0.42 + k * 0.17)
            cv.add('#ffb060', ring(xx, yy, 0.05, 0.022, 0.006) * front * 0.9)
    cv.shape(sub(front, shrink(front, 0.012)), '#5a626c', bevel=0.004, gloss=0.5, shadow=0)
    cv.shape(roof, '#4a4e56', bevel=0.006, gloss=0.4, shadow=0)
    pc = f(0.55, 0.5, 1)
    pan = poly([(pc[0] - 0.13, pc[1] + 0.02), (pc[0] + 0.07, pc[1] - 0.04), (pc[0] + 0.10, pc[1] - 0.14), (pc[0] - 0.10, pc[1] - 0.08)])
    cv.shape(pan, '#1e2a6a', bevel=0.008, gloss=0.8, shadow=0.35)
    cv.over('#e8c25a', np.clip(pan - shrink(pan, 0.008), 0, 1))
    hx, hy = pc[0] - 0.01, pc[1] - 0.06
    bm = poly([(XMIN, -0.10), (XMIN + 0.10, -0.12), (hx + 0.02, hy), (hx - 0.02, hy + 0.01)], soft=2.0)
    cv.glow(bm, '#ffc030', 0.04, 0.9)
    cv.add('#fff0b0', blur(bm, 0.004) * 0.9)
    cv.glow(ell(hx, hy, 0.04), '#ffe080', 0.06, 1.0)
    cv.add('#ffffff', ell(hx, hy, 0.02, soft=2.0))
    return fin(cv, 'steel')


@reg
def hz_atom_laid_alloy_works():
    cv = Canvas(9228)
    K.interior(cv, '#03101a', '#0e3a50', 0.5, 0.35)
    x0, y0, s = 0.16, 0.40, 0.46
    dpx, dpy = 0.22, -0.16
    top = poly([(x0, y0), (x0 + s, y0), (x0 + s + dpx, y0 + dpy), (x0 + dpx, y0 + dpy)])
    side = poly([(x0 + s, y0), (x0 + s + dpx, y0 + dpy), (x0 + s + dpx, y0 + s + dpy), (x0 + s, y0 + s)])
    face = rect(x0, y0, x0 + s, y0 + s)
    cv.shape(side, hgrad('#6a7a88', '#2a343e', x0 + s, x0 + s + dpx), bevel=0.008, gloss=0.4, shadow=0.45)
    cv.shape(top, '#c8d4de', bevel=0.008, gloss=0.6, shadow=0)
    cv.shape(face, '#4a5662', bevel=0.012, gloss=0.3, shadow=0)
    n = 7
    for j in range(n):
        for i in range(n):
            x = x0 + (i + 0.5) * s / n
            y = y0 + (j + 0.5) * s / n
            ball(cv, x, y, s / n * 0.42, '#e8f0f8', amb=0.2, ol=0.3, spec=0.8, sp=20)
    px_, py_ = 0.58, 0.30
    cone = poly([(px_ - 0.05, -0.02), (px_ + 0.05, -0.02), (px_ + 0.005, py_), (px_ - 0.005, py_)])
    cv.shape(cone, hgrad('#e8eef4', '#5a6672', px_ - 0.05, px_ + 0.05), bevel=0.01, gloss=0.7, shadow=0.35)
    cv.glow(ell(px_, py_ + 0.01, 0.015), '#3ae8ff', 0.04, 1.0)
    cv.add('#e0ffff', ell(px_, py_ + 0.01, 0.01, soft=1.0))
    cv.add('#3ae8ff', blur(line([(px_, py_ + 0.01), (px_ - 0.04, y0 + 0.02)], 0.004), 0.004) * 0.6)
    return fin(cv, 'steel')


@reg
def hz_isotope_sorting_works():
    cv = Canvas(9229)
    K.space(cv, '#030206', nstars=25)
    for (y0, y1) in ((0.06, 0.24), (0.66, 0.70)):
        pass
    cv.shape(rrect(0.24, 0.12, 0.70, 0.26, 0.03), '#2a2438', bevel=0.016, gloss=0.4, shadow=0.35)
    cv.shape(rrect(0.24, 0.12, 0.70, 0.16, 0.02), '#b8402a', bevel=0.006, gloss=0.5, shadow=0, outline=0.3)
    cv.add('#7a5ad8', blur(rect(0.26, 0.26, 0.68, 0.50), 0.05) * 0.12)
    main = [(XMIN, 0.42), (0.20, 0.42)] + bez((0.20, 0.42), (0.40, 0.42), (0.62, 0.48), (0.98, 0.62), 20)[1:]
    thin_ = bez((0.20, 0.42), (0.36, 0.42), (0.50, 0.56), (0.60, 0.74), 20)
    mm = line(main, 0.035, soft=2.0)
    cv.glow(mm, '#9a5aff', 0.03, 0.9)
    cv.add('#d8c0ff', blur(mm, 0.006) * 0.9)
    rg = np.random.default_rng(29)
    cv.add('#ffffff', dots([(x + rg.normal(0, 0.004), y + rg.normal(0, 0.008), 0.004) for (x, y) in main[::1]], 1.0) * 0.8)
    tm = line(thin_, 0.012, soft=1.5)
    cv.glow(tm, '#ffc030', 0.02, 0.9)
    cv.add('#fff0b0', tm)
    X.flask(cv, 0.62, 0.95, 0.26, liquid='#ffd040', glass='#e8f4ff')
    cv.glow(ell(0.62, 0.86, 0.06), '#ffd040', 0.05, 0.8)
    return fin(cv, 'steel')


@reg
def hz_replicator_fabrication_deck():
    cv = Canvas(9230)
    vx, vy, hw, hh = 0.5, 0.40, 0.18, 0.12
    R = boxroom(vx, vy, hw, hh)
    paint_room(cv, R, back='#dfe6ec', left='#c8d2da', right='#bcc6ce', floor='#aeb8c2', ceil='#e8eef2', near=0.4)
    cv.add('#ffffff', R['ceil'] * (np.abs(XN - vx) < 0.3 * hw * np.abs(R['dy'])) * 0.6)
    for side in (-1, 1):
        for (s0, s1) in ((1.1, 1.5), (1.65, 2.3), (2.5, 3.6), (3.9, 5.8)):
            q = wallquad(vx, vy, hw, hh, s0, s1, side, -1.0, 0.25)
            cv.shape(poly(q), '#f4f6f8', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.45)
            sm = 0.5 * (s0 + s1)
            w = wallquad(vx, vy, hw, hh, s0 + (s1 - s0) * 0.2, s1 - (s1 - s0) * 0.2, side, -0.55, 0.05)
            screen(cv, w, '#3ad8ff', 0.85, 0.015)
    bx0, bx1, by0, by1 = 0.30, 0.66, 0.50, 0.94
    cv.shape(rrect(bx0, by0, bx1, by1, 0.02), vgrad('#ffffff', '#c8d0d8', by0, by1), bevel=0.016, gloss=0.6, shadow=0.45)
    inn = rrect(bx0 + 0.03, by0 + 0.05, bx1 - 0.03, by1 - 0.12, 0.015)
    cv.glow(inn, '#3ad8ff', 0.04, 0.6)
    cv.shape(inn, vgrad('#bff4ff', '#2a9ac8', by0, by1), bevel=0.01, depth=-1, gloss=0.4, shadow=0, outline=0.45)
    gx, gy = 0.48, 0.66
    g = K.gear(gx, gy, 0.085, 9, 0.3)
    cv.shape(g * (YN > gy - 0.01), '#f4f6f8', bevel=0.01, gloss=0.8, shadow=0.25)
    pts = []
    for yy in np.arange(gy - 0.09, gy - 0.01, 0.014):
        for xx in np.arange(gx - 0.09, gx + 0.09, 0.014):
            if g[int(yy * (H - 1)), int(_P.X0 + xx * (U - 1))] > 0.5:
                pts.append((xx, yy, 0.004))
    cv.add('#ffffff', dots(pts, 1.0) * 0.9)
    cv.add('#e0ffff', rect(gx - 0.12, gy - 0.012, gx + 0.12, gy - 0.006, soft=1.0) * 0.8)
    door = poly([(bx1, by0), (0.84, by0 - 0.04), (0.84, by1 + 0.02), (bx1, by1)])
    cv.shape(door, hgrad('#e8eef2', '#aab4be', bx1, 0.84), bevel=0.012, gloss=0.6, shadow=0.35)
    return fin(cv, 'steel')


@regs
def hz_planetary_disassembly_board():
    cv = Canvas(9231)
    if MODE == 'splash':
        cv.fill(vgrad('#120806', '#24120a'))
        win = rrect(XMIN + 0.08, 0.04, XMAX - 0.08, 0.58, 0.04)

        def outside():
            K.space(cv, '#02030c', nstars=60)
            K.planet(cv, 0.5, 0.36, 0.25, 'jupiter')
            for i, a in enumerate(np.linspace(0, 360, 26, endpoint=False)):
                x, y = 0.5 + 0.48 * math.cos(math.radians(a)), 0.36 + 0.10 * math.sin(math.radians(a))
                if math.sin(math.radians(a)) < 0 and abs(x - 0.5) < 0.25:
                    continue
                cv.shape(rect(x - 0.012, y - 0.006, x + 0.012, y + 0.006), '#c8b8a0', bevel=0.003, gloss=0.5, shadow=0, outline=0.4)
                if i % 3 == 0:
                    cv.glow(ell(x, y, 0.008), '#ffb040', 0.015, 0.9)
            cv.add('#ffb060', ring(0.5, 0.36, 0.48, 0.10, 0.003) * 0.35)
        clip_draw(cv, win, outside)
        mull = union(sub(rrect(XMIN + 0.06, 0.02, XMAX - 0.06, 0.60, 0.05), win), rect(0.02, 0.04, 0.035, 0.58), rect(0.965, 0.04, 0.98, 0.58))
        cv.shape(mull, '#3a2418', bevel=0.01, gloss=0.4, shadow=0.4)
        mx, my, mr = 0.5, 0.70, 0.10
        cv.shape(poly([(mx - 0.05, 0.86), (mx + 0.05, 0.86), (mx + 0.08, 0.96), (mx - 0.08, 0.96)]), '#3a2a20', bevel=0.01, gloss=0.4, shadow=0.4)
        cv.glow(ell(mx, my, mr), '#ffa030', 0.06, 0.6)
        sph_ = ell(mx, my, mr)
        cv.over(sph('#d8783a', mx, my, mr, amb=0.4), sph_ * 0.85)
        wedge = pie(mx, my, mr * 1.05, -80, 10)
        cv.over('#140a06', wedge * sph_)
        for k, (rr, c) in enumerate(((1.0, '#c85a2a'), (0.78, '#ff9a3a'), (0.52, '#ffd060'), (0.28, '#fff4c0'))):
            cv.over(c, pie(mx, my, mr * rr, -80, 10) * 0.95)
        cv.add('#ffe0a0', np.clip(sph_ - shrink(sph_, 0.004), 0, 1) * 0.6)
        desk = (YN > 0.80 - 0.30 * (XN - 0.5) ** 2) * (YN < 0.88 - 0.30 * (XN - 0.5) ** 2)
        desk = blur(desk.astype(np.float32), 0.002)
        for x in (-0.12, 0.05, 0.22, 0.78, 0.95, 1.12):
            yb = 0.80 - 0.30 * (x - 0.5) ** 2
            seated(cv, x, yb + 0.02, 0.16, '#2a1e1a', skin='#b8845a', back=False)
        cv.shape(desk, vgrad('#7a3a20', '#3a1a0e', 0.7, 0.9), bevel=0.01, gloss=0.5, shadow=0.4)
        cv.add('#ffb060', desk * (np.abs(YN - (0.80 - 0.30 * (XN - 0.5) ** 2)) < 0.004) * 0.6)
        return fin(cv, 'silver', 'silver')
    K.interior(cv, '#04081e', '#16286a', 0.55, 0.5)
    cy = 0.56
    lx, rx_, r = 0.34, 0.74, 0.22
    right = ell(rx_, cy, r) * (XN > rx_ - r * 0.30)
    cv.shape(right, sph('#b8582a', rx_, cy, r, (-0.6, -0.6), 0.15, 0.3, 12), bevel=0, shadow=0.35, outline=0.6, grad=0)
    cv.shape(ell(rx_ - r * 0.30, cy, r * 0.25, r * 0.95), '#2a1408', bevel=0.004, shadow=0, outline=0.6)
    left = ell(lx, cy, r) * (XN < lx + r * 0.30)
    cv.shape(left, sph('#c8683a', lx, cy, r, (-0.6, -0.6), 0.15, 0.3, 12), bevel=0, shadow=0.35, outline=0.6, grad=0)
    fx = lx + r * 0.30
    for k, (rr, c) in enumerate(((1.0, '#a84a22'), (0.80, '#ff8a2a'), (0.55, '#ffc040'), (0.30, '#fff0b0'))):
        cv.shape(ell(fx, cy, r * 0.30 * rr, r * 0.95 * rr), c, bevel=0.004, gloss=0.4, shadow=0, outline=0.4 if k == 0 else 0.2)
    gx, gy = 0.56, 0.58
    hd = rot(rrect(gx - 0.07, gy - 0.10, gx + 0.03, gy - 0.04, 0.012), -30, gx, gy)
    hdl = rot(line([(gx - 0.02, gy - 0.06), (gx + 0.0, gy + 0.14)], 0.022), -30, gx, gy)
    cv.shape(hdl, '#8a5a2a', bevel=0.006, gloss=0.5, shadow=0.3)
    cv.shape(hd, agrad('#ffe8a0', '#a07418', 40), bevel=0.012, gloss=0.8, shadow=0.35)
    return fin(cv, 'silver', 'silver')


@regs
def hz_solar_fuel_reserve():
    cv = Canvas(9232)
    if MODE == 'splash':
        K.space(cv, '#020204', nstars=50)
        cv.glow(ell(-0.55, 0.42, 0.45), '#ff9a10', 0.30, 1.0)
        cv.glow(ell(-0.55, 0.42, 0.44), '#ffd040', 0.10, 1.0)
        K.rays(cv, -0.55, 0.42, '#ffe08a', n=14, strength=0.18, length=1.2)
        cv.over(rgrad(-0.55, 0.42, 0.44, '#ffffff', '#ffe070', 3.0), ell(-0.55, 0.42, 0.42, soft=1.5))
        n = noise(cv.rng, 30, 2)
        cv.mul(ell(-0.55, 0.42, 0.42) * np.clip((n - 0.5) * 2, 0, 1), 0.12)
        prom = arc(-0.55, 0.42, 0.46, 0.46, -30, 10, 0.02)
        cv.glow(prom, '#ff7a10', 0.02, 0.9)
        st = bez((-0.16, 0.40), (0.05, 0.30), (0.25, 0.42), (0.42, 0.50), 30)
        sm = line(st, 0.012, soft=1.5)
        cv.glow(sm, '#ffc040', 0.03, 0.9)
        cv.add('#fff4c8', sm)
        vx, vy = 1.40, 0.36
        for row, (bx, by, r0) in enumerate(((0.40, 0.86, 0.16), (0.30, 0.55, 0.10))):
            for z in (6.0, 4.0, 2.8, 2.0, 1.5, 1.15, 0.92):
                x, y, r = vx + (bx - vx) / z, vy + (by - vy) / z, r0 / z
                if x - r > XMAX or r < 0.008:
                    continue
                cv.glow(ell(x, y, r), '#ffb030', r * 0.6, 0.35)
                cv.shape(ell(x, y, r), sph('#f2dca0', x, y, r, (-0.85, -0.3), 0.18, 0.6, 18), bevel=0, shadow=0, outline=0.5, grad=0)
                cv.over('#c8902a', band(y - r * 0.08, y + r * 0.08) * ell(x, y, r * 0.99) * 0.8)
        rg = np.random.default_rng(32)
        for i in range(8):
            x, y = 0.2 + rg.random() * 0.9, 0.2 + rg.random() * 0.6
            cv.shape(rrect(x - 0.008, y - 0.004, x + 0.008, y + 0.004, 0.002), '#e8eef4', bevel=0.002, shadow=0, outline=0.4)
            glint(cv, x - 0.012, y, 0.012, '#ffffff', 0.6)
        return fin(cv, 'silver', 'silver')
    K.interior(cv, '#040a24', '#16306e', 0.55, 0.45)
    sx, sy = 0.60, 0.30
    K.rays(cv, sx, sy, '#fff0b0', n=10, strength=0.25, length=0.3)
    sunball(cv, sx, sy, 0.09, halo='#ffc040', size=0.10)
    cv.shape(rect(0.14, 0.76, 0.94, 0.80), '#8a96a4', bevel=0.006, gloss=0.6, shadow=0.35)
    for x in (0.30, 0.54, 0.78):
        ball(cv, x, 0.66, 0.115, '#f4e2b0', amb=0.2, ol=0.55, sh=0.4, spec=0.7)
        cv.over('#c8902a', band(0.655, 0.675) * ell(x, 0.66, 0.113) * 0.85)
    return fin(cv, 'silver', 'silver')


@reg
def hz_megastrong_drawing_mill():
    cv = Canvas(9233)
    K.space(cv, '#03050c', nstars=50)
    rock(cv, 0.14, 0.12, 0.03, 2331, col='#5a5650', craters=1)
    rock(cv, 0.34, 0.08, 0.02, 2332, col='#5a5650', craters=0)
    vx, vy = 0.95, 0.24
    P = lambda x, y, z: (vx + (x - vx) / z, vy + (y - vy) / z)
    x0, x1, y0, y1, zf = 0.06, 0.42, 0.42, 0.80, 2.6
    fc = P((x0 + x1) / 2, (y0 + y1) / 2, zf)
    cab = poly([(fc[0], fc[1] - 0.010), (vx, vy - 0.0008), (vx, vy + 0.0008), (fc[0], fc[1] + 0.010)], soft=1.0)
    cv.shape(cab, '#2a2e36', bevel=0.003, gloss=0.8, shadow=0, outline=0.45)
    cv.add('#e8eef6', line([(fc[0], fc[1] - 0.005), (vx, vy)], 0.003, soft=1.0) * 0.85)
    cv.glow(ell(fc[0] + 0.02, fc[1], 0.02), '#9ad0ff', 0.03, 0.8)
    top = poly([(x0, y0), (x1, y0), P(x1, y0, zf), P(x0, y0, zf)])
    side = poly([(x1, y0), P(x1, y0, zf), P(x1, y1, zf), (x1, y1)])
    end = rect(x0, y0, x1, y1)
    cv.shape(side, hgrad('#6a7480', '#2e343c', x1, P(x1, y0, zf)[0]), bevel=0.01, gloss=0.4, shadow=0.45)
    cv.shape(top, '#a8b2bc', bevel=0.008, gloss=0.5, shadow=0)
    win = Z()
    for z in (1.15, 1.4, 1.7, 2.05, 2.4):
        a, b = P(x1, y0 + 0.10, z), P(x1, y0 + 0.16, z)
        win = union(win, line([a, b], 0.018 / z))
    cv.glow(win * side, '#ffd890', 0.01, 0.6)
    cv.add('#ffe6a8', win * side)
    rib = Z()
    for z in (1.3, 1.85, 2.3):
        rib = union(rib, line([P(x0, y0, z), P(x1, y0, z), P(x1, y1, z)], 0.008))
    cv.mul(rib * union(top, side), 0.35)
    cv.shape(end, vgrad('#8a949e', '#4a525c', y0, y1), bevel=0.016, gloss=0.5, shadow=0)
    cv.shape(rrect(x0 + 0.08, y0 + 0.10, x1 - 0.08, y1 - 0.06, 0.02), '#3a424c', bevel=0.01, depth=-1, shadow=0, outline=0.4)
    cv.shape(rect(x0, y0 + 0.04, x1, y0 + 0.06), '#e8a020', bevel=0.004, gloss=0.5, shadow=0, outline=0.3)
    dx, dy = 0.76, 0.80
    L, Rr = 0.20, 0.11
    body = rect(dx - L / 2, dy - Rr, dx + L / 2, dy + Rr)
    cv.shape(body, vgrad('#4a505a', '#14161a', dy - Rr, dy + Rr), bevel=0.02, gloss=0.6, shadow=0.45)
    wl = Z()
    for x in np.arange(dx - L / 2 + 0.01, dx + L / 2, 0.014):
        wl = union(wl, line([(x, dy - Rr), (x + 0.007, dy + Rr)], 0.004))
    cv.add('#c8d0dc', wl * body * 0.4)
    for x in (dx - L / 2, dx + L / 2):
        cv.shape(ell(x, dy, 0.032, Rr + 0.04), agrad('#f4f6f8', '#7a8492', 40), bevel=0.012, gloss=0.8, shadow=0.35)
    tail = line(bez((dx - 0.06, dy - Rr), (dx - 0.06, 0.58), (0.56, 0.62), (x1, 0.66), 16), 0.010)
    cv.shape(tail, '#2a2e36', bevel=0.003, gloss=0.8, shadow=0.2, outline=0.45)
    return fin(cv, 'steel')


def good_bg(cv, bg, hot, disc, rim):
    K.interior(cv, bg, hot)
    return K.token(cv, disc, rim)


@reg
def hz_carbonyl_iron():
    cv = Canvas(9234)
    good_bg(cv, '#08090c', '#2e3846', '#2a3646', 'steel')
    top = bez((0.50, 0.20), (0.62, 0.14), (0.78, 0.16), (0.90, 0.26), 16)
    bot = bez((0.90, 0.66), (0.78, 0.58), (0.62, 0.58), (0.50, 0.64), 16)
    sh_ = poly(top + bot)
    curv = 0.5 + 0.5 * np.cos((XN - 0.50) / 0.40 * 2 * math.pi)
    sheetcol = C('#f4f8fc') * curv[..., None] + C('#6a7888') * (1 - curv[..., None])
    cv.shape(sh_, np.clip(sheetcol, 0, 1), bevel=0.01, gloss=1.0, shadow=0.45, outline=0.6)
    cv.add('#ffffff', line(bez((0.52, 0.24), (0.53, 0.40), (0.53, 0.50), (0.52, 0.60), 8), 0.010, soft=2.0) * 0.6)
    hx, hy = 0.36, 0.78
    heap = poly([(hx - 0.26, hy)] + [(hx + 0.26 * math.cos(math.radians(a)), hy - 0.22 * math.sin(math.radians(a)) ** 0.8) for a in range(180, -1, -10)] + [(hx + 0.26, hy)], soft=1.0)
    n = noise(cv.rng, 70, 2)
    cv.shape(heap, np.clip(vgrad('#8a8c92', '#34363c', hy - 0.22, hy) * (0.65 + 0.7 * n[..., None]), 0, 1), bevel=0.03, gloss=0.25, shadow=0.5, outline=0.6)
    wisp = blur(line(bez((0.46, 0.62), (0.40, 0.48), (0.52, 0.40), (0.44, 0.22), 16), 0.03, soft=2.0), 0.015)
    cv.add('#bfe0ff', wisp * 0.5)
    return fin(cv, 'steel', vig=0.15)


@reg
def hz_freefall_bearings():
    cv = Canvas(9235)
    good_bg(cv, '#03061a', '#14286a', '#0c1a44', 'silver')
    mirror_ball(cv, 0.32, 0.36, 0.16, sky='#a8b4c8', ground='#141a2a')
    mirror_ball(cv, 0.42, 0.72, 0.13, sky='#a8b4c8', ground='#141a2a')
    mirror_ball(cv, 0.65, 0.50, 0.22, sky='#a8b4c8', ground='#141a2a', win='#ffe2a0')
    return fin(cv, 'steel', vig=0.15)


@reg
def hz_epitaxy_wafers():
    cv = Canvas(9236)
    good_bg(cv, '#0a0614', '#2a1a4a', '#180e2a', 'violet')
    cx, cy = 0.5, 0.52
    under = rot(ell(cx + 0.01, cy + 0.025, 0.36, 0.25), 18, cx, cy)
    cv.shape(under, '#4a4a58', bevel=0.006, gloss=0.4, shadow=0.45)
    wm = rot(sub(ell(cx, cy, 0.36, 0.25), rect(cx - 0.4, cy + 0.235, cx + 0.4, cy + 0.4)), 18, cx, cy)
    t = (XN * 1.3 + YN * 0.9) * 1.6
    hue = np.stack([0.5 + 0.5 * np.cos(2 * math.pi * (t + o)) for o in (0.0, 0.33, 0.67)], -1)
    base = np.clip(0.55 * hue + 0.45 * C('#b8b0d8'), 0, 1)
    cv.shape(wm, base, bevel=0.012, gloss=0.9, shadow=0, outline=0.55)
    grid = np.maximum(smooth(np.cos(((XN - cx) * math.cos(0.31) - (YN - cy) * math.sin(0.31)) * 2 * math.pi * 16), 0.85, 1.0),
                      smooth(np.cos(((XN - cx) * math.sin(0.31) + (YN - cy) * math.cos(0.31)) * 2 * math.pi * 22), 0.85, 1.0))
    cv.mul(grid * shrink(wm, 0.03), 0.3)
    cv.add('#ffffff', rot(ell(cx - 0.12, cy - 0.10, 0.12, 0.03, soft=3.0), 18, cx, cy) * 0.6)
    cv.add('#ffe8a0', np.clip(wm - shrink(wm, 0.008), 0, 1) * 0.5)
    return fin(cv, 'steel', vig=0.15)


@reg
def hz_fabber_kits():
    cv = Canvas(9237)
    good_bg(cv, '#0a0806', '#2a2018', '#141210', 'copper')
    Q = box(cv, 0.60, 0.50, 0.17, 0.14, 0.15, '#ffb070', frame=True, lw=0.010)
    cv.shape(poly([Q(0, 0, 0), Q(1, 0, 0), Q(1, 0, 0.5), Q(0, 0, 0.5)]), '#d86a1a', bevel=0.005, gloss=0.4, shadow=0.2)
    P = box(cv, 0.40, 0.86, 0.30, 0.24, 0.24, '#ff7a1a', open_=True, inner='#24160c', gloss=0.5)
    x, y = P(0.25, 0.6, 1)
    for k in range(4):
        cv.shape(rect(x - 0.05 + k * 0.006, y - 0.06 - k * 0.012, x + 0.03 + k * 0.006, y - 0.05 - k * 0.012), '#2a9a4a', bevel=0.003, gloss=0.5, shadow=0.2, outline=0.4)
    px_, py_ = P(0.72, 0.55, 1)
    cv.shape(rrect(px_ - 0.04, py_ - 0.09, px_ + 0.04, py_ - 0.02, 0.01), '#8a949e', bevel=0.008, gloss=0.6, shadow=0.3)
    cv.add('#5ad0ff', ell(px_, py_ - 0.03, 0.01, soft=1.0))
    ax, ay = P(0.5, 0.3, 1)
    arm = line([(ax, ay - 0.02), (ax - 0.02, ay - 0.20), (ax + 0.10, ay - 0.30)], 0.026)
    cv.shape(arm, '#f2f2ee', bevel=0.008, gloss=0.7, shadow=0.35)
    cv.shape(ell(ax - 0.02, ay - 0.20, 0.022), '#5a646e', bevel=0.006, gloss=0.6, shadow=0)
    cv.shape(union(line([(ax + 0.10, ay - 0.30), (ax + 0.13, ay - 0.27)], 0.014), line([(ax + 0.10, ay - 0.30), (ax + 0.13, ay - 0.34)], 0.014)), '#ff7a1a', bevel=0.004, gloss=0.6, shadow=0.2)
    return fin(cv, 'steel', vig=0.15)



# ============================================================== render + contact sheets
def make_sheets(mode, keys, tag=''):
    from PIL import Image, ImageDraw
    out = os.path.join(HERE, 'out')
    paths = []
    if mode == 'splash':
        per, cols, tw, th = 6, 2, 480, 320
        for si in range(0, len(keys), per):
            chunk = keys[si:si + per]
            rows = int(math.ceil(len(chunk) / float(cols)))
            sh = Image.new('RGB', (cols * (tw + 8) + 8, rows * (th + 22) + 8), (40, 40, 44))
            d = ImageDraw.Draw(sh)
            for i, k in enumerate(chunk):
                p = os.path.join(out, 'splash', k + '.png')
                if not os.path.exists(p):
                    continue
                im = Image.open(p).convert('RGB').resize((tw, th), Image.LANCZOS)
                x, y = 8 + (i % cols) * (tw + 8), 8 + (i // cols) * (th + 22)
                sh.paste(im, (x, y))
                d.text((x, y + th + 4), k[:70], fill=(220, 220, 220))
            pth = os.path.join(out, 'r9_guard_splash%s_%d.png' % (tag, si // per + 1))
            sh.save(pth)
            paths.append(pth)
        return paths
    per, cols = 15, 5
    cw, ch = 200, 290
    for si in range(0, len(keys), per):
        chunk = keys[si:si + per]
        rows = int(math.ceil(len(chunk) / float(cols)))
        sh = Image.new('RGB', (cols * cw + 8, rows * ch + 8), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, k in enumerate(chunk):
            pb = os.path.join(out, 'big', k + '.png')
            ps = os.path.join(out, 'png', k + '.png')
            if not os.path.exists(pb):
                continue
            x, y = 8 + (i % cols) * cw, 8 + (i // cols) * ch
            sh.paste(Image.open(pb).convert('RGB'), (x, y))
            small = Image.open(ps).convert('RGB')
            sh.paste(small, (x, y + 196))
            sh.paste(small.resize((48, 48), Image.LANCZOS), (x + 72, y + 196))
            d.text((x, y + 264), k[3:33], fill=(220, 220, 220))
        pth = os.path.join(out, 'r9_guard_icon%s_%d.png' % (tag, si // per + 1))
        sh.save(pth)
        paths.append(pth)
    return paths


if __name__ == '__main__':
    import time
    from multiprocessing import Pool
    import sheet as _sheet
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    tag = ''
    for a in sys.argv[1:]:
        if a.startswith('--tag='):
            tag = '_' + a.split('=', 1)[1]
    pool_keys = list(SPLASH) if MODE == 'splash' else list(ICONS)
    keys = [k for k in args if k in pool_keys] if args else pool_keys
    t0 = time.time()
    errs = []
    if '--sheets' not in sys.argv and keys:
        procs = int(os.environ.get('GUARD_PROCS', '2'))
        with Pool(min(procs, len(keys))) as p:
            res = p.map(_sheet._work, [('icons_r9_guard', k, os.path.join(HERE, 'out')) for k in keys], chunksize=1)
        errs = [(k, e) for k, e in res if e]
        for k, e in errs:
            print('ERROR in', k, '\n', e)
    for pth in make_sheets(MODE, keys, tag):
        print(pth)
    print('mode %s: ok %d, errors %d, %.0f s' % (MODE, len(keys) - len(errs), len(errs), time.time() - t0))
    print('GUARD_DONE')
