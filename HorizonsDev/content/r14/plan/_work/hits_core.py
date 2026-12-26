import sys
sys.argv=[sys.argv[0]]
import dump_tree as d
tw=d.tw
before, plan, cols, after = d.load()
pic=tw.Picture(after); hit=pic.cells_hit_by_arrows()
GW=set(tw.GATEWAY_TYPES)
for (x,y) in sorted(hit):
    if x<40 or (x,y) in pic.cells: continue
    hs=hit[(x,y)]
    if len(hs)!=1: continue
    s,e=hs[0]
    if '_HZ_' in s or '_HZ_' in e or e in GW: continue
    print('%d,%d: %s(%d,%d)->%s(%d,%d) ands[%s]'%(x,y,after[s].name,after[s].x,after[s].y,after[e].name,after[e].x,after[e].y,','.join(after[q].name for q in after[e].ands)))
