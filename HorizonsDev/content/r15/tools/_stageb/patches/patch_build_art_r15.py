"""Round 15's hooks in art/build_art.py (r14-tools, Stage B preparation 2026-12-06): the eight batches of the round-15
unit (tools/hz_r15.UNIT; LI is pictures only and never staged), their request tables in staging/<B>/_work, the round-15
technologies (content/r15/TECH_PLAN_R15.tsv), status / render / promote --r15, --no-r15, and the NEW picture kind
"plate" (LO's star-chart screen plate: art_LO.tsv kind plate; master 512 x 512 at art/out/r15_lo/<id>.png or
art/out/r15_lo/plate/<id>.png -> promote -> art/prod/plate/<id>.png -> pack -> opaque DXT1
Art/Interface/Screens/Horizons/<id>.dds, the path LO's own art define names; no shared define is written for it).
Event pictures of LS / LP are the existing kind "event" (256 x 256, Art/Event_Images/Horizons); promote --r15 also
checks their size. See patchkit.py."""
import sys
import patchkit

MARK = 'R15_BATCHES = _r15_batches()'
EDITS = [
    # 1. the docstring
    ("staging/<B>/_work/art_<B>.tsv; the technologies of content/r14/TECH_PLAN_R14.tsv are technologies (hz_tech_ ids);\n"
     "--no-r14 / HZ_NO_R14=1 leaves the round out.\n",
     "staging/<B>/_work/art_<B>.tsv; the technologies of content/r14/TECH_PLAN_R14.tsv are technologies (hz_tech_ ids);\n"
     "--no-r14 / HZ_NO_R14=1 leaves the round out.\n"
     "Round 15 \"The Long Voyages\" (r14-tools; content/r15/INSTALL_R15.md): status / render / promote --r15 (masters\n"
     "art/out/r15_<b>/<mode>/), the eight codes of tools/hz_r15.UNIT, tables in staging/<B>/_work/art_<B>.tsv, the\n"
     "technologies of content/r15/TECH_PLAN_R15.tsv; --no-r15 / HZ_NO_R15=1 leaves the round out. NEW kind \"plate\" (round 15\n"
     "only): a 512 x 512 screen plate, master art/out/r15_<b>/<id>.png or .../plate/<id>.png, promoted to prod/plate/<id>.png,\n"
     "packed as opaque DXT1 to Art/Interface/Screens/Horizons/<id>.dds (the batch's own art define names it).\n"),
    # 2. the registry
    ("def r14_wanted():\n    return r13_wanted() and '--no-r14' not in sys.argv and os.environ.get('HZ_NO_R14') != '1'\n",
     "def r14_wanted():\n    return r13_wanted() and '--no-r14' not in sys.argv and os.environ.get('HZ_NO_R14') != '1'\n\n\n"
     "# round 15 \"The Long Voyages\" (r14-tools): the eight codes of the install unit (tools/hz_r15.UNIT)\n"
     "def _r15_batches():\n"
     "    import importlib.util               # by path: content/r15/tools has an hz_r15 of its own\n"
     "    try:\n"
     "        sp = importlib.util.spec_from_file_location('hz_r15_tools', os.path.join(S, 'tools', 'hz_r15.py'))\n"
     "        hz_r15 = importlib.util.module_from_spec(sp)\n"
     "        sp.loader.exec_module(hz_r15)\n"
     "    except (SystemExit, ImportError, OSError):\n"
     "        return ()\n"
     "    return tuple(hz_r15.UNIT)\n\n\n"
     "R15_BATCHES = _r15_batches()\n"
     "R15_MODES = ('plate',)        # round 15: the kinds only round 15's tables may name (on top of round 8's)\n"
     "PLATE_FOLDER = 'art/interface/screens/horizons/'\n\n\n"
     "def r15_wanted():\n"
     "    return r14_wanted() and '--no-r15' not in sys.argv and os.environ.get('HZ_NO_R15') != '1'\n"),
    # 3. the manifest
    ("    if r14_wanted():\n        for batch in R14_BATCHES:\n            items.extend(load_r6_batch(batch, r7=True, r8=True, r9=True))\n",
     "    if r14_wanted():\n        for batch in R14_BATCHES:\n            items.extend(load_r6_batch(batch, r7=True, r8=True, r9=True))\n"
     "    # ---- round 15 \"The Long Voyages\" (2026-12-06): the same (unless --no-r15 / HZ_NO_R15=1); tables in _work; kind plate\n"
     "    if r15_wanted():\n"
     "        for batch in R15_BATCHES:\n"
     "            items.extend(load_r6_batch(batch, r7=True, r8=True, r9=True))\n"),
    ("        it.setdefault('subject', '')\n",
     "        it.setdefault('subject', '')\n        it.setdefault('plate', False)     # round 15\n"),
    ("                           (set(r.get('type', '').strip() for r in _tsv(os.path.join(S, 'content', 'r14', 'TECH_PLAN_R14.tsv')))\n"
     "                            if r14_wanted() else set()))\n",
     "                           (set(r.get('type', '').strip() for r in _tsv(os.path.join(S, 'content', 'r14', 'TECH_PLAN_R14.tsv')))\n"
     "                            if r14_wanted() else set()) |\n"
     "                           # round 15: the generation-r15 plan\n"
     "                           (set(r.get('type', '').strip() for r in _tsv(os.path.join(S, 'content', 'r15', 'TECH_PLAN_R15.tsv')))\n"
     "                            if r15_wanted() else set()))\n"),
    ("    if batch in R14_BATCHES and not os.path.isfile(p):         # round 14: the authors' tables may sit in _work\n",
     "    if (batch in R14_BATCHES or batch in R15_BATCHES) and not os.path.isfile(p):   # rounds 14, 15: tables in _work\n"),
    ("    modes = R8_MODES if r8 else (R7_MODES if r7 else R6_MODES)\n",
     "    modes = R8_MODES if r8 else (R7_MODES if r7 else R6_MODES)\n"
     "    if batch in R15_BATCHES:\n        modes = modes + R15_MODES    # round 15: + plate\n"),
    ("                        model='model' in ks, glyph='glyph' in ks, reskin='reskin' in ks, alias=m['alias'], batch=batch,\n",
     "                        model='model' in ks, glyph='glyph' in ks, reskin='reskin' in ks, alias=m['alias'], batch=batch,\n"
     "                        plate='plate' in ks,     # round 15: a screen plate (an untyped item, kind event)\n"),
    # 4. status / render / promote --r15
    ("    if '--r14' in argv:             # round 14 (r14-tools): the request tables of the round-14 unit\n",
     "    if '--r15' in argv:             # round 15 (r14-tools): the request tables of the round-15 unit (+ kind plate)\n"
     "        return cmd_status_r6(argv, R15_BATCHES, R8_MODES + R15_MODES, 'round 15')\n"
     "    if '--r14' in argv:             # round 14 (r14-tools): the request tables of the round-14 unit\n"),
    ("                                                      (set(R14_BATCHES) if '--r14' in argv else None)))))  # round 12, 13, 14\n",
     "                                                      (set(R14_BATCHES) if '--r14' in argv else\n"
     "                                                       (set(R15_BATCHES) if '--r15' in argv else None))))))  # rounds 12-15\n"),
    ("    rnd = 'r14' if '--r14' in argv else ('r13' if '--r13' in argv else ('r12' if '--r12' in argv else 'r11'))\n"
     "    items = [it for it in load_manifest() if it.get('batch') in {'r14': R14_BATCHES, 'r13': R13_BATCHES,\n",
     "    # round 15 (r14-tools): promote --r15, + the kind plate (a master may sit at the top of art/out/r15_<b>/)\n"
     "    rnd = 'r15' if '--r15' in argv else ('r14' if '--r14' in argv else ('r13' if '--r13' in argv else ('r12' if '--r12' in argv else 'r11')))\n"
     "    items = [it for it in load_manifest() if it.get('batch') in {'r15': R15_BATCHES, 'r14': R14_BATCHES, 'r13': R13_BATCHES,\n"),
    ("    for it in items:\n        for mode in ('icon', 'splash', 'event'):\n            if it.get(mode) and not it['alias'].get(mode):\n"
     "                want[(mode, it['id'])] = it['batch']\n",
     "    pmodes = ('icon', 'splash', 'event') + (R15_MODES if rnd == 'r15' else ())\n"
     "    for it in items:\n        for mode in pmodes:\n            if it.get(mode) and not it['alias'].get(mode):\n"
     "                want[(mode, it['id'])] = it['batch']\n"),
    ("                found.setdefault(k, []).append(p)\n    size = {'icon': (64, 64), 'splash': (720, 480)}\n",
     "                found.setdefault(k, []).append(p)\n"
     "        if rnd == 'r15':                # round 15: plates in <d>/plate/ or at the top of <d> (only ids asked for as plates)\n"
     "            for p in glob.glob(os.path.join(d, 'plate', '*.png')) + glob.glob(os.path.join(d, '*.png')):\n"
     "                k = ('plate', os.path.splitext(os.path.basename(p))[0].lower())\n"
     "                if k in want:\n"
     "                    found.setdefault(k, []).append(p)\n"
     "    size = {'icon': (64, 64), 'splash': (720, 480)}\n"
     "    if rnd == 'r15':\n        size.update({'event': (256, 256), 'plate': (512, 512)})   # what pack asserts\n"),
    # 5. pack_subset (test stages) and pack
    ("        for mode in ('icon', 'splash', 'event'):\n            if not it.get(mode):\n                continue\n            src = it['id']\n",
     "        if it.get('plate') and os.path.exists(os.path.join(PROD, 'plate', it['id'] + '.png')):     # round 15\n"
     "            dst = os.path.join(out_assets, *(PLATE_FOLDER + it['id'] + '.dds').split('/'))\n"
     "            os.makedirs(os.path.dirname(dst), exist_ok=True)\n"
     "            _dxt1(Image.open(os.path.join(PROD, 'plate', it['id'] + '.png')).convert('RGB'), dst)\n"
     "            out['files'].append(PLATE_FOLDER + it['id'] + '.dds')\n"
     "        for mode in ('icon', 'splash', 'event'):\n            if not it.get(mode):\n                continue\n            src = it['id']\n"),
    ("STANDIN_BATCHES = R8_BATCHES + R9_BATCHES + R11_BATCHES + R12_BATCHES + R13_BATCHES + R14_BATCHES   # rounds 11-14\n",
     "STANDIN_BATCHES = R8_BATCHES + R9_BATCHES + R11_BATCHES + R12_BATCHES + R13_BATCHES + R14_BATCHES + R15_BATCHES   # 11-15\n"),
    ("    c14 = dict((b, _c14(b)) for b in set(it.get('batch') for it in items) if b in R14_BATCHES)\n"
     "    items = [it for it in items if it.get('batch') not in R14_BATCHES or c14.get(it['batch'])]\n",
     "    c14 = dict((b, _c14(b)) for b in set(it.get('batch') for it in items) if b in R14_BATCHES)\n"
     "    items = [it for it in items if it.get('batch') not in R14_BATCHES or c14.get(it['batch'])]\n"
     "    # round 15: the same for round 15's batches (each carries a module or text file of its own)\n"
     "    c15 = dict((b, _c14(b)) for b in set(it.get('batch') for it in items) if b in R15_BATCHES)\n"
     "    items = [it for it in items if it.get('batch') not in R15_BATCHES or c15.get(it['batch'])]\n"),
    ("                else:\n                    missing.append('event:' + k)\n        except (AssertionError, OSError, ValueError, SyntaxError) as e:\n",
     "                else:\n                    missing.append('event:' + k)\n"
     "            if it.get('plate'):\n"
     "                # round 15: a screen plate 512 x 512 (opaque DXT1) where the batch's own art define points\n"
     "                p = os.path.join(PROD, 'plate', k + '.png')\n"
     "                if os.path.exists(p):\n"
     "                    im = Image.open(p).convert('RGB')\n"
     "                    assert im.size == (512, 512), (k, im.size)\n"
     "                    scr_dir = os.path.join(out_assets, 'art', 'Interface', 'Screens', 'Horizons')\n"
     "                    os.makedirs(scr_dir, exist_ok=True)\n"
     "                    _dxt1(im, os.path.join(scr_dir, k + '.dds'))\n"
     "                    n['plate'] = n.get('plate', 0) + 1\n"
     "                else:\n"
     "                    missing.append('plate:' + k)\n"
     "        except (AssertionError, OSError, ValueError, SyntaxError) as e:\n"),
    ("          '%(alias)d alias pictures' % n)\n",
     "          '%(alias)d alias pictures' % n)\n"
     "    if n.get('plate'):\n        print('packed: %d screen plates (round 15)' % n['plate'])\n"),
]

if __name__ == '__main__':
    sys.exit(patchkit.run('art/build_art.py', MARK, EDITS, sys.argv[1:]))
