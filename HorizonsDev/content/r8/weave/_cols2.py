import sys; sys.path.insert(0,'.')
import place_r8 as P, techweave as tw
pl=P.Placer()
for x in list(range(34,45))+list(range(96,141)):
    ts=sorted(pl.colx.get(x,[]),key=lambda t:pl.after[t].y)
    print(x, pl.cols.label(x), (pl.cols.era_of(x) or '')[:4], ' | '.join('%d:%s%s'%(pl.after[t].y,pl.after[t].name,'' if t in pl.mand else '(o)') for t in ts))
