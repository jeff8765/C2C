# -*- coding: utf-8 -*-
"""Round 14, Stage B proper: every round-14 item in the ASSEMBLED HZ/final has its button, every World Wonder and
capstone its splash (r14-tools, 2026-12-06). Read-only; report _stageb/final_art_r14.txt, exit 1 on a finding.

    python -B content/r14/tools/final_art_r14.py

Items: the buildings and civics of the 41 round-14 module files in final/Assets/Modules/Horizons and the 112 round-14
technologies of final's Horizons_TX_CIV4TechInfos.xml.
  A1 building: ArtDefineTag -> a BuildingArtInfo of final's art defines (or the game's) whose <Button> file exists
  A2 civic / technology: <Button> file exists
  A3 World Wonder (iMaxGlobalInstances 1) and capstone (Type with _CAPSTONE_ or plan chain "capstone"): MovieDefineTag
     -> a MovieArtInfo whose <Path> file exists
  A4 the file is a round-14 picture (painted, under art/Interface/Buttons/Horizons or art/Movies/Horizons) and not a
     stand-in (its sha1 is in art/prod) - reported as counts
A button path may carry an atlas suffix (",x,y") - only the file part is checked. A file "exists" when it is in
final/Assets/<path> or the game's Assets/<path> (case-insensitive).
"""
import hashlib, io, os, re, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
R14 = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(R14))
MOD = os.path.dirname(HZ)
FINAL = os.environ.get('HZ_FINAL_ROOT') or os.path.join(HZ, 'final')
sys.path.insert(0, os.path.join(HZ, 'tools'))
import hz_r14  # noqa: E402


def read(p):
    return re.sub(r'<!--.*?-->', '', io.open(p, encoding='utf-8', errors='replace').read(), flags=re.S)


def tag(blk, t):
    m = re.search(r'<%s>\s*([^<]*?)\s*</%s>' % (t, t), blk)
    return m.group(1) if m else None


def index(root):
    out = {}
    if os.path.isdir(root):
        for dp, dns, fns in os.walk(root):
            for f in fns:
                p = os.path.join(dp, f)
                out[os.path.relpath(p, root).replace(os.sep, '/').lower()] = p
    return out


def main():
    fin_art = index(os.path.join(FINAL, 'Assets', 'art'))
    game_art = index(os.path.join(MOD, 'Assets', 'art'))

    def find(path):
        if not path:
            return None
        rel = path.split(',')[0].strip().replace('\\', '/').lower()
        rel = rel[len('art/'):] if rel.startswith('art/') else rel
        return fin_art.get(rel) or game_art.get(rel)

    defs_b, defs_m = {}, {}
    for p in (os.path.join(FINAL, 'Assets', 'Modules', 'Horizons', 'Horizons_CIV4ArtDefines_Building.xml'),):
        for blk in re.findall(r'<BuildingArtInfo>.*?</BuildingArtInfo>', read(p), flags=re.S):
            defs_b[tag(blk, 'Type')] = blk
    for p in (os.path.join(FINAL, 'Assets', 'Modules', 'Horizons', 'Horizons_CIV4ArtDefines_Movie.xml'),):
        for blk in re.findall(r'<MovieArtInfo>.*?</MovieArtInfo>', read(p), flags=re.S):
            defs_m[tag(blk, 'Type')] = blk
    chain = {}
    for r in hz_r14._tsv(os.path.join(R14, 'plan', 'thread_buildings_r14.tsv')):
        chain[(r.get('type') or '').strip()] = (r.get('chain') or '')
    prod = set()
    for dp, dns, fns in os.walk(os.path.join(HZ, 'art', 'prod')):
        dns[:] = [d for d in dns if not d.startswith('.')]
        for f in fns:
            prod.add(os.path.splitext(f.lower())[0])
    out, n = [], dict(buildings=0, wonders=0, capstones=0, civics=0, techs=0, painted=0, other=0, splashes=0)

    def picture(kind, ty, path):
        p = find(path)
        if not p:
            out.append('%s %s: picture %s not found in final/ or the game' % (kind, ty, path))
            return
        if os.path.splitext(os.path.basename(p).lower())[0] in prod and '/horizons/' in p.replace(os.sep, '/').lower():
            n['painted'] += 1
        else:
            n['other'] += 1

    for b in hz_r14.UNIT:
        d = os.path.join(HZ, 'staging', b, 'Modules', 'Horizons')
        if not os.path.isdir(d):
            continue
        for f in os.listdir(d):
            q = os.path.join(FINAL, 'Assets', 'Modules', 'Horizons', f)
            if not f.lower().endswith('.xml') or not os.path.isfile(q):
                continue
            t = read(q)
            for blk in re.findall(r'<BuildingInfo>.*?</BuildingInfo>', t, flags=re.S):
                ty = tag(blk, 'Type')
                n['buildings'] += 1
                ad = tag(blk, 'ArtDefineTag')
                if ad not in defs_b:
                    out.append('A1 %s: ArtDefineTag %s not in final\'s building art defines' % (ty, ad))
                else:
                    picture('A1', ty, tag(defs_b[ad], 'Button'))
                ww = tag(blk, 'iMaxGlobalInstances') == '1'
                cap = '_CAPSTONE_' in ty or chain.get(ty, '').startswith('capstone')
                n['wonders'] += ww
                n['capstones'] += cap
                if ww or cap:
                    mv = tag(blk, 'MovieDefineTag')
                    if not mv or mv == 'NONE' or mv not in defs_m:
                        out.append('A3 %s (%s): MovieDefineTag %s has no movie art define' % (ty, 'WW' if ww else 'capstone', mv))
                    elif not find(tag(defs_m[mv], 'Path')):
                        out.append('A3 %s: splash %s not found' % (ty, tag(defs_m[mv], 'Path')))
                    else:
                        n['splashes'] += 1
            for blk in re.findall(r'<CivicInfo>.*?</CivicInfo>', t, flags=re.S):
                n['civics'] += 1
                picture('A2', tag(blk, 'Type'), tag(blk, 'Button'))
    tx = read(os.path.join(FINAL, 'Assets', 'Modules', 'Horizons', 'Horizons_TX_CIV4TechInfos.xml'))
    plan14 = set(r[0] for r in hz_r14.cost_rows())
    for blk in re.findall(r'<TechInfo>.*?</TechInfo>', tx, flags=re.S):
        ty = tag(blk, 'Type')
        if ty in plan14:
            n['techs'] += 1
            picture('A2', ty, tag(blk, 'Button'))
    head = ('final_art_r14: %(buildings)d buildings (%(wonders)d World Wonders, %(capstones)d capstones), %(civics)d civics, '
            '%(techs)d technologies; splashes found %(splashes)d; pictures painted (art/prod, Horizons folders) '
            '%(painted)d, other %(other)d' % n)
    rep = [head, 'findings: %d' % len(out)] + ['  ' + l for l in out]
    io.open(os.path.join(HERE, '_stageb', 'final_art_r14.txt'), 'w', encoding='utf-8').write('\n'.join(rep) + '\n')
    print('\n'.join(rep[:60]))
    return 1 if out else 0


if __name__ == '__main__':
    sys.exit(main())
