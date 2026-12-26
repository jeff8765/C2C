import sys; sys.path.insert(0,'.')
import place_r8 as P, techweave as tw
pl=P.Placer()
t='TECH_HZ_PACKAGE_TOURS'
F=pl.res('Railroad'); print('F',pl.xof(F))
for x in range(74,84): print(x, pl.cols.label(x), pl.cols.era_of(x), x in pl.gw_cols, [y for y in tw.ROWS if (x,y) not in pl.occ and (x,y) not in pl.hit])
for b in pl.colx[79]+pl.colx[78]+pl.colx[77]: print(pl.nm(b), pl.xof(b), b in pl.mand, pl.builds_on(b,F), pl.after[b].era)
print(pl.cols.era_of(80), pl.after['TECH_ATOMIC_LIFESTYLE'].x)
