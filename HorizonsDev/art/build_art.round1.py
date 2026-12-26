"""Production art build for the Horizons pack.

    python build_art.py status                      what is needed, which scenes exist, which are missing
    python build_art.py render [--all] [ids...]     render the scenes needed in the CURRENT mode (PAINT_MODE = icon | splash | event)
                                                    into prod/<mode>/<id>.png; by default only scenes whose png is missing or older
                                                    than its scene module
    python build_art.py pack <out_assets_dir>       convert prod pngs to .dds and write art-define xml under <out_assets_dir>
    python build_art.py sheets                      review montages of everything in prod/

The manifest is assembled from the content tables written by the authors (see load_manifest).
Scene functions are looked up in every icons_*.py module of this folder (ICONS dict: scene id -> function).
"""
import csv, glob, importlib, json, math, os, sys, time, traceback
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
PROD = os.path.join(HERE, 'prod')
sys.path.insert(0, HERE)


def _tsv(path, fields=None):
    if not os.path.exists(path):
        return []
    with open(path, encoding='utf-8-sig', newline='') as f:
        if fields:
            rows = []
            for line in f:
                line = line.rstrip('\r\n')
                if not line.strip() or line.lower().startswith('id\t'):
                    continue
                parts = line.split('\t')
                rows.append(dict(zip(fields, parts + [''] * (len(fields) - len(parts)))))
            return rows
        return list(csv.DictReader(f, delimiter='\t'))


def load_manifest():
    """-> list of dicts: id, kind (building|bonus|unit|event|splash_only), type, name, cls, icon, splash, event."""
    items = []

    def add(id_, kind, type_, name, cls='', icon=False, splash=False, event=False, src=''):
        items.append(dict(id=id_.strip().lower(), kind=kind, type=type_.strip(), name=name.strip(), cls=cls, icon=icon, splash=splash, event=event, src=src))

    # Earth wonders and buildings (history batches + legacy sets): columns batch, class, type, name, ...
    for fn in ('assignments_costed.tsv', 'legacy_costed.tsv'):
        for r in _tsv(os.path.join(S, 'content', fn)):
            t = r['type']
            add(t.lower().replace('building_', '', 1), 'building', t, r['name'], r['class'], icon=True, splash=r['class'] in ('WW', 'NW'), src=fn)
    # earlier FutureBuildings wonders that get a splash only
    for r in _tsv(os.path.join(S, 'content', 'fb_wonders_no_splash.tsv')):
        t = r['type']
        add(t.lower().replace('building_', '', 1), 'splash_only', t, r['name'], r['class'], splash=True, src='fb_wonders_no_splash.tsv')
    # resource web / ice giants: id, kind, name, place, brief [, class]
    for batch in ('RS', 'IG'):
        for r in _tsv(os.path.join(S, 'staging', batch, 'art_%s.tsv' % batch), ['id', 'kind', 'name', 'place', 'brief', 'cls']):
            kind = r['kind'].strip().lower()
            pref = 'BONUS_' if kind == 'bonus' else 'BUILDING_'
            cls = r['cls'].strip().upper()
            add(r['id'], kind, pref + r['id'].strip().upper(), r['name'], cls, icon=True, splash=cls in ('WW', 'NW'), src='art_%s.tsv' % batch)
    # units: id, name, brief
    for r in _tsv(os.path.join(S, 'staging', 'UN', 'art_UN.tsv'), ['id', 'name', 'brief']):
        add(r['id'], 'unit', 'UNIT_' + r['id'].strip().upper(), r['name'], icon=True, src='art_UN.tsv')
    # events: id, trigger type, brief
    for r in _tsv(os.path.join(S, 'staging', 'EV', 'event_art.tsv'), ['id', 'type', 'brief']):
        add(r['id'], 'event', r['type'], r['id'], event=True, src='event_art.tsv')
    seen = {}
    for it in items:
        if it['id'] in seen:
            raise SystemExit('duplicate scene id in manifest: %s (%s and %s)' % (it['id'], seen[it['id']], it['src']))
        seen[it['id']] = it['src']
    return items


def scene_registry():
    """scene id -> module name, from every icons_*.py here."""
    reg, mtime = {}, {}
    for p in sorted(glob.glob(os.path.join(HERE, 'icons_*.py'))):
        modname = os.path.splitext(os.path.basename(p))[0]
        try:
            mod = importlib.import_module(modname)
        except Exception:
            print('!! cannot import %s:\n%s' % (modname, traceback.format_exc()))
            continue
        for k in getattr(mod, 'ICONS', {}):
            if k in reg:
                print('!! scene id %s defined in both %s and %s (using %s)' % (k, reg[k], modname, reg[k]))
                continue
            reg[k] = modname
            mtime[k] = os.path.getmtime(p)
    return reg, mtime


def _render(args):
    modname, key, out = args
    try:
        sys.path.insert(0, HERE)
        mod = importlib.import_module(modname)
        cv = mod.ICONS[key]()
        im = cv.render()
        import paint
        if paint.MODE != 'icon':
            im = im.convert('RGB')
        im.save(out)
        return key, None
    except Exception:
        return key, traceback.format_exc()


def needed(items, mode):
    flag = {'icon': 'icon', 'splash': 'splash', 'event': 'event'}[mode]
    return [it for it in items if it[flag]]


def cmd_status():
    items = load_manifest()
    reg, _ = scene_registry()
    print('manifest: %d items' % len(items))
    for mode in ('icon', 'splash', 'event'):
        need = needed(items, mode)
        miss = [it['id'] for it in need if it['id'] not in reg]
        have_png = sum(1 for it in need if os.path.exists(os.path.join(PROD, mode, it['id'] + '.png')))
        print('%-6s needed %3d | scene function missing %3d | rendered %3d' % (mode, len(need), len(miss), have_png))
        if miss:
            print('        missing scenes: ' + ', '.join(miss[:60]) + (' ...' if len(miss) > 60 else ''))
    unused = sorted(set(reg) - set(it['id'] for it in items))
    if unused:
        print('scene functions not in the manifest (%d): %s' % (len(unused), ', '.join(unused[:40])))


def cmd_render(argv):
    import paint
    mode = paint.MODE
    items = load_manifest()
    reg, mtime = scene_registry()
    force = '--all' in argv
    ids = [a for a in argv if not a.startswith('--')]
    os.makedirs(os.path.join(PROD, mode), exist_ok=True)
    jobs = []
    for it in needed(items, mode):
        k = it['id']
        if ids and k not in ids:
            continue
        if k not in reg:
            continue
        out = os.path.join(PROD, mode, k + '.png')
        if not force and not ids and os.path.exists(out) and os.path.getmtime(out) >= mtime[k]:
            continue
        jobs.append((reg[k], k, out))
    print('mode %s: %d scenes to render' % (mode, len(jobs)))
    t0 = time.time()
    errs = []
    if jobs:
        with Pool(min(12, len(jobs))) as p:
            for key, e in p.imap_unordered(_render, jobs, chunksize=1):
                if e:
                    errs.append(key)
                    print('ERROR in %s\n%s' % (key, e))
    print('done in %.0f s, %d errors%s' % (time.time() - t0, len(errs), (': ' + ', '.join(errs)) if errs else ''))


ART_HEAD = '<?xml version="1.0"?>\n<!-- Horizons module: %s (generated by build_art.py - do not edit by hand) -->\n<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">\n'


def cmd_pack(out_assets):
    from PIL import Image
    import ddsio, dxt
    items = load_manifest()
    mod_dir = os.path.join(out_assets, 'Modules', 'Horizons')
    btn_dir = os.path.join(out_assets, 'art', 'Interface', 'Buttons', 'Horizons')
    mov_dir = os.path.join(out_assets, 'art', 'Movies', 'Horizons')
    evt_dir = os.path.join(out_assets, 'art', 'Event_Images', 'Horizons')
    for d in (mod_dir, btn_dir, mov_dir, evt_dir):
        os.makedirs(d, exist_ok=True)
    missing = []
    n = dict(icon=0, splash=0, event=0)
    for it in items:
        k = it['id']
        if it['icon']:
            p = os.path.join(PROD, 'icon', k + '.png')
            if os.path.exists(p):
                im = Image.open(p).convert('RGBA')
                assert im.size == (64, 64), (k, im.size)
                ddsio.save_a8r8g8b8(im, os.path.join(btn_dir, k + '.dds'))
                n['icon'] += 1
            else:
                missing.append('icon:' + k)
        if it['splash']:
            p = os.path.join(PROD, 'splash', k + '.png')
            if os.path.exists(p):
                im = Image.open(p).convert('RGB')
                assert im.size == (720, 480), (k, im.size)
                dxt.save_dxt1(im, os.path.join(mov_dir, k + '.dds'), splash_header=True)
                n['splash'] += 1
            else:
                missing.append('splash:' + k)
        if it['event']:
            p = os.path.join(PROD, 'event', k + '.png')
            if os.path.exists(p):
                im = Image.open(p).convert('RGB')
                assert im.size == (256, 256), (k, im.size)
                dxt.save_dxt1(im, os.path.join(evt_dir, k + '.dds'))
                n['event'] += 1
            else:
                missing.append('event:' + k)
    # ---- art define xml
    b = [ART_HEAD % 'building buttons', '\t<BuildingArtInfos>\n']
    for it in items:
        if it['kind'] == 'building':
            b.append('\t\t<BuildingArtInfo>\n\t\t\t<Type>ART_DEF_%s</Type>\n\t\t\t<LSystem/>\n\t\t\t<bAnimated>0</bAnimated>\n\t\t\t<fScale>0</fScale>\n'
                     '\t\t\t<fInterfaceScale>0</fInterfaceScale>\n\t\t\t<NIF/>\n\t\t\t<KFM/>\n\t\t\t<Button>Art/Interface/Buttons/Horizons/%s.dds</Button>\n\t\t</BuildingArtInfo>\n'
                     % (it['type'], it['id']))
    b.append('\t</BuildingArtInfos>\n</Civ4ArtDefines>\n')
    open(os.path.join(mod_dir, 'Horizons_CIV4ArtDefines_Building.xml'), 'w', encoding='ascii', newline='\n').write(''.join(b))
    m = [ART_HEAD % 'wonder splash screens', '\t<MovieArtInfos>\n']
    for it in items:
        if it['splash']:
            m.append('\t\t<MovieArtInfo>\n\t\t\t<Type>ART_DEF_MOVIE_HZ_%s</Type>\n\t\t\t<Path>Art/Movies/Horizons/%s.dds</Path>\n\t\t</MovieArtInfo>\n'
                     % (movie_suffix(it), it['id']))
    m.append('\t</MovieArtInfos>\n</Civ4ArtDefines>\n')
    open(os.path.join(mod_dir, 'Horizons_CIV4ArtDefines_Movie.xml'), 'w', encoding='ascii', newline='\n').write(''.join(m))
    bo = [ART_HEAD % 'resource buttons', '\t<BonusArtInfos>\n']
    nb = 0
    for it in items:
        if it['kind'] == 'bonus':
            nb += 1
            bo.append('\t\t<BonusArtInfo>\n\t\t\t<Type>ART_DEF_%s</Type>\n\t\t\t<fScale>1.0</fScale>\n\t\t\t<fInterfaceScale>1.0</fInterfaceScale>\n'
                      '\t\t\t<NIF>Art/Empty.nif</NIF>\n\t\t\t<KFM/>\n\t\t\t<Button>Art/Interface/Buttons/Horizons/%s.dds</Button>\n\t\t\t<FontButtonIndex>104</FontButtonIndex>\n\t\t</BonusArtInfo>\n'
                      % (it['type'], it['id']))
    bo.append('\t</BonusArtInfos>\n</Civ4ArtDefines>\n')
    if nb:
        open(os.path.join(mod_dir, 'Horizons_CIV4ArtDefines_Bonus.xml'), 'w', encoding='ascii', newline='\n').write(''.join(bo))
    json.dump(items, open(os.path.join(PROD, 'manifest.json'), 'w', encoding='utf-8'), indent=1)
    print('packed: %(icon)d icons, %(splash)d splashes, %(event)d event pictures' % n)
    if missing:
        print('MISSING renders (%d): %s' % (len(missing), ', '.join(missing[:80])))


def movie_suffix(it):
    """ART_DEF_MOVIE_HZ_<suffix>: the building Type without BUILDING_ and without a leading HZ_."""
    t = it['type']
    if t.startswith('BUILDING_'):
        t = t[len('BUILDING_'):]
    if t.startswith('HZ_'):
        t = t[len('HZ_'):]
    return t


def cmd_sheets():
    from PIL import Image, ImageDraw
    items = load_manifest()
    # icons, grouped by source table
    groups = {}
    for it in items:
        if it['icon'] and os.path.exists(os.path.join(PROD, 'icon', it['id'] + '.png')):
            groups.setdefault(it['src'], []).append(it)
    allicons = [it for g in groups.values() for it in g]
    cols = 16
    per = cols * 8
    for si in range(0, len(allicons), per):
        chunk = allicons[si:si + per]
        rows = math.ceil(len(chunk) / cols)
        sh = Image.new('RGB', (cols * 100 + 8, rows * 112 + 8), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, it in enumerate(chunk):
            im = Image.open(os.path.join(PROD, 'icon', it['id'] + '.png')).convert('RGB').resize((96, 96), Image.NEAREST)
            x, y = 8 + (i % cols) * 100, 8 + (i // cols) * 112
            sh.paste(im, (x, y))
            d.text((x, y + 97), it['id'][3:19], fill=(210, 210, 210))
        out = os.path.join(PROD, 'review_icons_%d.png' % (si // per + 1))
        sh.save(out)
        print(out)
    sp = [it for it in items if it['splash'] and os.path.exists(os.path.join(PROD, 'splash', it['id'] + '.png'))]
    per = 12
    for si in range(0, len(sp), per):
        chunk = sp[si:si + per]
        sh = Image.new('RGB', (3 * 368 + 8, 4 * 260 + 8), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, it in enumerate(chunk):
            im = Image.open(os.path.join(PROD, 'splash', it['id'] + '.png')).convert('RGB').resize((360, 240), Image.LANCZOS)
            x, y = 8 + (i % 3) * 368, 8 + (i // 3) * 260
            sh.paste(im, (x, y))
            d.text((x, y + 242), it['id'][:50], fill=(210, 210, 210))
        out = os.path.join(PROD, 'review_splash_%d.png' % (si // per + 1))
        sh.save(out)
        print(out)
    ev = [it for it in items if it['event'] and os.path.exists(os.path.join(PROD, 'event', it['id'] + '.png'))]
    per = 24
    for si in range(0, len(ev), per):
        chunk = ev[si:si + per]
        sh = Image.new('RGB', (6 * 200 + 8, 4 * 214 + 8), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, it in enumerate(chunk):
            im = Image.open(os.path.join(PROD, 'event', it['id'] + '.png')).convert('RGB').resize((192, 192), Image.LANCZOS)
            x, y = 8 + (i % 6) * 200, 8 + (i // 6) * 214
            sh.paste(im, (x, y))
            d.text((x, y + 194), it['id'][:30], fill=(210, 210, 210))
        out = os.path.join(PROD, 'review_event_%d.png' % (si // per + 1))
        sh.save(out)
        print(out)


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] == 'status':
        cmd_status()
    elif a[0] == 'render':
        cmd_render(a[1:])
    elif a[0] == 'pack':
        cmd_pack(a[1])
    elif a[0] == 'sheets':
        cmd_sheets()
    else:
        print(__doc__)
