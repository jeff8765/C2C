# -*- coding: utf-8 -*-
"""Round 9 proof of the font tool (tools/core_units.py) for batch BR's 14 glyph cells in font row 13
(FontButtonIndex -100 ... -87). Works on COPIES only: the original textures are copied out of the game (the
*.pre-horizons.bak beside the live fonts - read, never written) into a scratch folder.

    python tools/proofs_r9/prove_fonts_r9.py [<out folder>]

  F1  the round-8 cells alone (the bonus art defines and religion / corporation / property files of final/, round 8's
      assembly) rebuild the textures installed in the game byte for byte - the tool path is the one round 8 used
  F2  round 8 + BR: every pixel outside BR's 14 cells is identical to F1's textures, in both files (no live cell
      changes); the 14 cells are row 13 columns 0-13 and were empty before
  F3  refusals: index -40 (row 15) and -20 (row 16 column 5): extra symbols, -101 (row 12, the property row), -125, a used cell (-76 made used on a scratch copy; -68 = row 14 column 7,
      free, is taken), a bonus cell on the same square as a property code cell
  F4  the BR cells with their pictures as the tool finds them now (painted glyph, else the reduced icon, else a stand-in
      disc) - picture of rows 11-17 of both textures, 4x enlarged: <out>/rows11-17_<file>.png
Exit 1 when a proof fails.
"""
import hashlib, io, os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
HZ = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS)
import core_units as CU     # noqa: E402

MOD = os.path.dirname(HZ)
FINAL_M = os.path.join(HZ, 'final', 'Assets', 'Modules', 'Horizons')
BR_DEFS = os.path.join(HZ, 'staging', 'BR', 'Modules', 'Horizons', 'Horizons_BR_CIV4ArtDefines_Bonus.xml')
RESULTS = []


def result(name, ok, detail):
    RESULTS.append((name, ok, detail))
    print('%s  %s - %s' % ('PASS' if ok else 'FAIL', name, detail))


def sha(b):
    return hashlib.sha256(b).hexdigest()


def r8_inputs():
    defs = sorted(os.path.join(FINAL_M, f) for f in os.listdir(FINAL_M) if f.lower().endswith('_civ4artdefines_bonus.xml'))
    codes = sorted(os.path.join(FINAL_M, f) for f in os.listdir(FINAL_M) if any(f.lower().endswith(k[0]) for k in CU.FONT_KINDS))
    return defs, codes


def build(orig, defs, codes, standin=True):
    cells, lines, problems = CU.font_plan(defs, orig, standin=standin)
    ccells, clines, cprob = CU.font_plan_codes(codes, orig, standin=standin) if codes else ({}, [], [])
    return CU.font_build_all(orig, cells, ccells), cells, ccells, problems + cprob, lines + clines


def pixels(data):
    from PIL import Image
    im = Image.open(io.BytesIO(data))
    im.load()
    return im.convert('RGBA')


def main(argv):
    out = argv[0] if argv else os.path.join(tempfile.gettempdir(), 'hz_fonts_r9_proof')
    os.makedirs(out, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix='hz_fonts_r9_')
    try:
        orig = CU.font_originals(MOD, os.path.join(tmp, 'orig'))          # copies of the originals (backups)
        live = dict((fn, open(p, 'rb').read()) for fn, p in CU.font_paths(MOD))
        defs, codes = r8_inputs()
        # ---- F1
        a, cells_a, ccells_a, prob_a, _ = build(orig, defs, codes, standin=False)
        same = [fn for fn in a if a[fn] == live[fn]]
        result('F1 round 8 cells rebuild the installed textures', len(same) == 2 and not prob_a,
               '%d resource cells + %d code cells; %s; problems %d' % (
                   len(cells_a), len(ccells_a), ', '.join('%s %s' % (fn, '= installed' if fn in same else 'DIFFERS')
                                                         for fn in sorted(a)), len(prob_a)))
        # ---- F2
        b, cells_b, ccells_b, prob_b, lines_b = build(orig, defs + [BR_DEFS], codes, standin=True)
        new = sorted(set(cells_b) - set(cells_a))
        fp = CU.font_patch_module()
        ok2, det = True, []
        for fn, spec in fp.SPEC.items():
            pa, pb = pixels(a[fn]), pixels(b[fn])
            boxes = [fp.cell_box(spec, i) for i in new]
            W, H = pa.size
            A_, B_ = pa.load(), pb.load()
            outside = inside = 0
            for y in range(H):
                for x in range(W):
                    if A_[x, y] != B_[x, y]:
                        if any(b0[0] <= x < b0[2] and b0[1] <= y < b0[3] for b0 in boxes):
                            inside += 1
                        else:
                            outside += 1
            empty_before = all(pa.crop(bx).getchannel('A').getextrema()[1] <= 24 for bx in boxes)
            ok2 = ok2 and outside == 0 and inside > 0 and empty_before
            det.append('%s: %d pixels changed inside the new cells, %d outside; cells empty before: %s'
                       % (fn, inside, outside, empty_before))
        rows = sorted(set((17 + i // 25, i % 25) for i in new))
        want = [(13, c) for c in range(14)]
        ok2 = ok2 and rows == want and not [p for p in prob_b if p not in prob_a]
        result('F2 round 8 + BR: no live cell changes', ok2, '%d new cells %s; %s; problems %d' % (
            len(new), 'row 13 columns 0-13' if rows == want else rows, '; '.join(det), len(prob_b)))
        # ---- F3 refusals
        ref = []
        for idx in (-40, -20, -101, -125):
            ref.append((idx, CU.neg_cell_forbidden(idx) is not None))
        # a used cell: the first index of row 16 columns 0-7 is forbidden anyway; take a USED cell of the bonus block
        # through font_plan (it is "shared", never painted) and a negative cell made used on a scratch copy
        from PIL import Image
        scratch = os.path.join(tmp, 'used')
        shutil.copytree(orig, scratch)
        for fn, spec in fp.SPEC.items():
            im = Image.open(os.path.join(scratch, fn))
            im.load()
            x0, y0, x1, y1 = fp.cell_box(spec, -76)
            px = im.load()
            for y in range(y0 + 2, y1 - 2):
                for x in range(x0 + 2, x1 - 2):
                    px[x, y] = (255, 0, 0, 255)
            im.save(os.path.join(scratch, fn), rle=True)
        probe = os.path.join(tmp, 'probe_bonus.xml')
        with open(probe, 'w', encoding='ascii') as f:
            f.write('<?xml version="1.0"?><Civ4ArtDefines><BonusArtInfos>' + ''.join(
                '<BonusArtInfo><Type>ART_DEF_BONUS_HZ_PROBE_%d</Type><Button>Art/x.dds</Button><FontButtonIndex>%d'
                '</FontButtonIndex></BonusArtInfo>' % (abs(i), i) for i in (-40, -101, -76, -68)) +
                '</BonusArtInfos></Civ4ArtDefines>')
        cells_p, lines_p, prob_p = CU.font_plan([probe], scratch, standin=True)
        used_refused = any('-76' in p and 'not empty' in p for p in prob_p) and -76 not in cells_p
        free_taken = -68 in cells_p
        try:
            CU.patch_cells('GameFont.tga', orig, {-100: cells_b[-100][0]}, {8800: cells_b[-100][0]})
            overlap = False
        except SystemExit as e:
            overlap = 'overlap' in str(e)
        ok3 = all(r for i, r in ref) and used_refused and free_taken and overlap and -40 not in cells_p and -101 not in cells_p
        result('F3 refusals', ok3, 'index -40 (row 15) / -20 (row 16 column 5) / -101 / -125 refused %s; a used row-13 cell refused %s; a free one taken %s; '
                                   'bonus -100 on the square of property code 8800 refused %s'
               % ([r for i, r in ref], used_refused, free_taken, overlap))
        # ---- F4 picture
        for fn, spec in fp.SPEC.items():
            im = pixels(b[fn])
            y0 = spec['y0'] + 11 * spec['pitch']
            y1 = spec['y0'] + 18 * spec['pitch']
            crop = im.crop((0, y0, im.size[0], y1))
            bg = Image.new('RGBA', crop.size, (40, 40, 48, 255))
            bg.alpha_composite(crop)
            bg = bg.resize((crop.size[0] * 4, crop.size[1] * 4), Image.NEAREST)
            p = os.path.join(out, 'rows11-17_%s.png' % fn[:-4])
            bg.convert('RGB').save(p)
        srcs = {}
        for i in new:
            srcs[cells_b[i][2]] = srcs.get(cells_b[i][2], 0) + 1
        result('F4 picture of rows 11-17', True, 'BR cells from: %s; %s' % (
            ', '.join('%s %d' % kv for kv in sorted(srcs.items())), out))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    nf = sum(1 for r in RESULTS if not r[1])
    print('%d proofs, %d failed' % (len(RESULTS), nf))
    return 1 if nf else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
