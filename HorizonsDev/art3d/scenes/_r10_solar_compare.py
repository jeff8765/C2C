# -*- coding: utf-8 -*-
"""Round 10 group A: the five solar ground Types side by side at game zoom (they must differ at a glance), plus a
verify pass over every written file (nifkit.verify on each NIF, texkit.verify_dds on each texture).
    python scenes/_r10_solar_compare.py    -> art3d/out/r10/_compare_<terrain>.png, verification lines on stdout
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r10_solar_common as sc  # noqa: E402

NAMES = ['hz_impr_solar_panels', 'hz_impr_photovoltaic_park', 'hz_impr_tandem_solar_park',
         'hz_impr_colony_solar_array', 'hz_impr_rectenna_field']
SINGLE = ['hz_impr_wind_turbine', 'hz_impr_offshore_turbine', 'hz_impr_groundwater_well']     # 2026-11-17


def verify_all():
    ok = True
    for n in NAMES + SINGLE:
        d = os.path.join(sc.OUT, n)
        for f in sorted(os.listdir(d)):
            p = os.path.join(d, f)
            try:
                if f.endswith('.nif'):
                    r = sc.nifkit.verify(p)
                    print('OK  %-40s %4d tris %3d blocks %7d bytes' % (f, r['tris'], r['blocks'], os.path.getsize(p)))
                elif f.endswith('.dds'):
                    r = sc.tk.verify_dds(p)
                    print('OK  %-40s %s %d mips %7d bytes' % (f, r.get('fmt', ''), r['mips'], os.path.getsize(p)))
            except AssertionError as e:
                ok = False
                print('BAD %s: %s' % (f, e))
    print('ALL VERIFIED' if ok else 'PROBLEMS FOUND')
    return ok


if __name__ == '__main__':
    verify_all()
    for t in ('grassland', 'desert', 'barren'):
        print(sc.compare_all(NAMES, os.path.join(sc.OUT, '_compare_%s.png' % t), t))
    print(sc.compare_all(NAMES[3:4] + NAMES[4:5], os.path.join(sc.OUT, '_compare_lunar_regolith.png'), 'lunar_regolith'))
