# -*- coding: utf-8 -*-
import io, os, re, collections, math
from rv_lib import *
out = io.open(os.path.join(HERE, 'o4.txt'), 'w', encoding='utf-8')
def P(*a): out.write(u' '.join(str(x) for x in a) + u'\n')
P('=== buildings with VictoryThresholds / VictoryPrereq ===')
for t, e in buildings.items():
    if e.el('VictoryThresholds') is not None or (e.get('VictoryPrereq') not in (None, '', 'NONE')):
        P('  ', t, 'live=%s' % bld_live(e), 'prereq=%s' % e.get('VictoryPrereq'), 'thr=%s' % (flat(e.el('VictoryThresholds')) if e.el('VictoryThresholds') is not None else None), 'tech=%s' % e.get('PrereqTech'))
P('\n=== techs of interest ===')
for t in ['TECH_AUGMENTED_CONSUMABLES','TECH_ENVIRONMENTAL_ECONOMICS','TECH_PLANETARY_ECONOMICS','TECH_BOTANICAL_ALCHEMY','TECH_ARTIFICIAL_EVOLUTION','TECH_PARATERRAFORMING','TECH_LUNAR_MANUFACTURING','TECH_ORGANIC_CITIES','TECH_GAIA_ECOLOGY','TECH_SUBTERRANEAN_EXPLORATION','TECH_LUNAR_TRADE','TECH_SUPERSONIC_RAILS','TECH_PLANETARY_MANUFACTURING']:
    P('  ', t, tech_info(t))
P('\n=== iFreeTechs / free tech ===')
for t, e in buildings.items():
    if e.get('iFreeTechs') not in (None, '', '0') and bld_live(e):
        P('  ', t, e.get('iFreeTechs'), e.get('PrereqTech'))
# geometry of the CURRENT MOD script, scale 4
P('\n=== current C2C_Sol.py geometry (plots = grid*4) ===')
sizes = [('DUEL',36),('TINY',42),('SMALL',48),('STANDARD',56),('LARGE',64),('HUGE',72),('GIANT',80),('GIGANTIC',88)]
R_CIS_W=0.18; R_TNO=1.25; OCEAN_RIM=0.92
def bodies(rE):
    return [("MOON",50.0,rE+R_CIS_W*0.55,0.048),("SUN",180.0,0.86,0.075),("MERCURY",168.0,0.72,0.028),("VENUS",215.0,0.78,0.042),("MARS",15.0,0.88,0.052),("JUPITER",135.0,1.12,0.055),("SATURN",305.0,1.17,0.050),("URANUS",250.0,1.24,0.034),("NEPTUNE",65.0,1.26,0.034)]
for opt, rE in ((0,0.42),(1,0.48),(2,0.36)):
    for nm, g in sizes:
        W = H = g*4
        cx=(W-1)/2.0; cy=(H-1)/2.0; rx=W/2.0; ry=H/2.0
        cnt = collections.Counter(); rim = collections.Counter(); zone = collections.Counter(); pos = {}
        bl = bodies(rE)
        for (name, ang, dist, rad) in bl:
            a = ang*math.pi/180.0
            pos[name] = (cx+math.cos(a)*dist*rx, cy+math.sin(a)*dist*ry)
        for x in range(W):
            for y in range(H):
                dx=(x-cx)/rx; dy=(y-cy)/ry; d=math.sqrt(dx*dx+dy*dy)
                if d <= rE*OCEAN_RIM: z='EARTH'
                elif d <= rE: z='RIM'
                elif d <= rE+R_CIS_W: z='CIS'
                elif d <= 1.02: z='INNER'
                elif d <= R_TNO: z='OUTER'
                else: z='TNO'
                zone[z]+=1
                if z in ('EARTH','RIM'): continue
                for (name, ang, dist, rad) in bl:
                    bx, by = pos[name]
                    ddx=(x-bx)/rx; ddy=(y-by)/ry; dd=math.sqrt(ddx*ddx+ddy*ddy)
                    if dd <= rad:
                        cnt[name]+=1
                        if dd/rad > 0.62: rim[name]+=1
                        break
        tot = W*H
        pT = (1-0.3*0.5)**rim['SATURN']; pJ = (1-0.3*0.25)**rim['JUPITER']
        P('opt%d %-8s %dx%d earth+rim=%.1f%% bodies=%s | rim S=%d J=%d | P(no Titan)=%.4f%% P(a given Jovian moon missing)=%.3f%% | pos(x,y of W) JUP=(%.0f,%.0f) SAT=(%.0f,%.0f) URA=(%.0f,%.0f) NEP=(%.0f,%.0f) SUN=(%.0f,%.0f) MOON=(%.0f,%.0f)' % (opt, nm, W, H, 100.0*(zone['EARTH']+zone['RIM'])/tot, dict(cnt), rim['SATURN'], rim['JUPITER'], 100*pT, 100*pJ, pos['JUPITER'][0], pos['JUPITER'][1], pos['SATURN'][0], pos['SATURN'][1], pos['URANUS'][0], pos['URANUS'][1], pos['NEPTUNE'][0], pos['NEPTUNE'][1], pos['SUN'][0], pos['SUN'][1], pos['MOON'][0], pos['MOON'][1]))
# food consumption
P('\n=== food consumption (4 + 20%/pop rule) ===')
def cons(p):
    pop100 = 100*p
    ip = pop100-100
    per = 400 if ip<=0 else 400 + (ip-100)*20//100
    return pop100*per//10000, per/100.0
for a,b in ((10,20),(25,50),(50,100),(100,200),(125,250),(150,300)):
    ca,pa = cons(a); cb,pb = cons(b)
    P('  pop %d: %d food (%.1f each) ; pop %d: %d food (%.1f each) ; ratio %.2f' % (a, ca, pa, b, cb, pb, cb/float(ca)))
for p in (100, 200, 250, 272, 280):
    P('  pop %d total %d' % (p, cons(p)[0]))
out.close(); print('ok')
