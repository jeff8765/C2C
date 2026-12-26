# -*- coding: utf-8 -*-
"""One-off: teach build_art.py about the round-2 art requests (leader portraits, flags, projects, units, events)."""
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(HERE, 'build_art.py')
t = io.open(p, encoding='utf-8').read()
if 'art_requests_%s.tsv' in t:
    raise SystemExit('already patched')


def rep(a, b, n=1):
    global t
    assert t.count(a) == n, (a[:70], t.count(a))
    t = t.replace(a, b)


rep("""    seen = {}
    for it in items:
        if it['id'] in seen:""", """    # ---- round 2 (2026-11-11): one request table per batch, columns id, kind, title, subject, notes;
    #      kind = icon | splash | event | portrait | flag.  Rows with the same id are merged into one item.
    R2 = (('EE', 'event', 'EVENTTRIGGER_'), ('EL', 'event', 'EVENTTRIGGER_'), ('LD', 'leader', 'LEADER_'),
          ('FW', 'building', 'BUILDING_'), ('UA', 'unit', 'UNIT_'), ('PJ', 'project', 'PROJECT_'))
    for batch, kind, pref in R2:
        merged = {}
        order = []
        for r in _tsv(os.path.join(S, 'staging', batch, 'art_requests_%s.tsv' % batch), ['id', 'kind', 'title', 'subject', 'notes']):
            k = r['id'].strip().lower()
            if k not in merged:
                merged[k] = dict(title=r['title'], kinds=set())
                order.append(k)
            merged[k]['kinds'].add(r['kind'].strip().lower())
        for k in order:
            ks = merged[k]['kinds']
            it_kind = 'civ' if 'flag' in ks else kind
            add(k, it_kind, pref + k.upper(), merged[k]['title'], icon=('icon' in ks) or ('flag' in ks), splash='splash' in ks,
                event='event' in ks, src='art_requests_%s.tsv' % batch)
            items[-1]['portrait'] = 'portrait' in ks
            items[-1]['flag'] = 'flag' in ks
    for it in items:
        it.setdefault('portrait', False)
        it.setdefault('flag', False)
    seen = {}
    for it in items:
        if it['id'] in seen:""")
rep("""    flag = {'icon': 'icon', 'splash': 'splash', 'event': 'event'}[mode]""",
    """    flag = {'icon': 'icon', 'splash': 'splash', 'event': 'event', 'portrait': 'portrait', 'flag': 'flag'}[mode]""")
rep("""    for mode in ('icon', 'splash', 'event'):
        need = needed(items, mode)""", """    for mode in ('icon', 'splash', 'event', 'portrait', 'flag'):
        need = needed(items, mode)""")
rep("""        print('%-6s needed %3d | scene function missing %3d | rendered %3d' % (mode, len(need), len(miss), have_png))""",
    """        print('%-8s needed %3d | scene function missing %3d | rendered %3d' % (mode, len(need), len(miss), have_png))""")
rep("""    for d in (mod_dir, btn_dir, mov_dir, evt_dir):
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
                missing.append('icon:' + k)""", """    lh_dir = os.path.join(out_assets, 'art', 'LeaderHeads', 'Horizons')
    tc_dir = os.path.join(out_assets, 'art', 'Interface', 'TeamColor', 'Horizons')
    for d in (mod_dir, btn_dir, mov_dir, evt_dir, lh_dir, tc_dir):
        os.makedirs(d, exist_ok=True)
    missing = []
    n = dict(icon=0, splash=0, event=0, portrait=0, flag=0)
    for it in items:
        k = it['id']
        if it['portrait']:
            # leader picture 352 x 452 (opaque DXT1) and a 64 x 64 button cut from its head-and-shoulders area
            p = os.path.join(PROD, 'portrait', k + '.png')
            if os.path.exists(p):
                im = Image.open(p).convert('RGB')
                assert im.size == (352, 452), (k, im.size)
                dxt.save_dxt1(im, os.path.join(lh_dir, k + '.dds'))
                x0, y0, s = PORTRAIT_BUTTON_CROP.get(k, (36, 18, 280))
                btn = im.crop((x0, y0, x0 + s, y0 + s)).resize((64, 64), Image.LANCZOS).convert('RGBA')
                ddsio.save_a8r8g8b8(btn, os.path.join(lh_dir, k + '_btn.dds'))
                n['portrait'] += 1
            else:
                missing.append('portrait:' + k)
        if it['flag']:
            # flag emblem 128 x 128: painted white on black; brightness becomes alpha, colour is pure white
            p = os.path.join(PROD, 'flag', k + '.png')
            if os.path.exists(p):
                g = Image.open(p).convert('L')
                assert g.size == (128, 128), (k, g.size)
                white = Image.new('L', g.size, 255)
                ddsio.save_a8r8g8b8(Image.merge('RGBA', (white, white, white, g)), os.path.join(tc_dir, k + '_flag.dds'))
                n['flag'] += 1
            else:
                missing.append('flag:' + k)
        if it['icon']:
            p = os.path.join(PROD, 'icon', k + '.png')
            if os.path.exists(p):
                im = Image.open(p).convert('RGBA')
                assert im.size == (64, 64), (k, im.size)
                if it['kind'] == 'civ':
                    ddsio.save_a8r8g8b8(im, os.path.join(tc_dir, k + '_btn.dds'))
                else:
                    ddsio.save_a8r8g8b8(im, os.path.join(btn_dir, k + '.dds'))
                n['icon'] += 1
            else:
                missing.append('icon:' + k)""")
rep("""    print('packed: %(icon)d icons, %(splash)d splashes, %(event)d event pictures' % n)""",
    """    print('packed: %(icon)d icons, %(splash)d splashes, %(event)d event pictures, %(portrait)d leader pictures, %(flag)d flags' % n)""")
rep("""ART_HEAD = """, """# 64 x 64 leader buttons are cut from the 352 x 452 picture: (left, top, size) in picture pixels.  The default takes
# the upper middle; a scene module can override it per picture with its own PORTRAIT_BUTTON_CROP dict.
PORTRAIT_BUTTON_CROP = {}

ART_HEAD = """)
rep("""        for k in getattr(mod, 'ICONS', {}):""", """        PORTRAIT_BUTTON_CROP.update(getattr(mod, 'PORTRAIT_BUTTON_CROP', {}))
        for k in getattr(mod, 'ICONS', {}):""")
io.open(p, 'w', encoding='utf-8', newline='').write(t)
print('build_art.py patched')
