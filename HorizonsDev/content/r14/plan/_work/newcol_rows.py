import sys, os
sys.argv=[sys.argv[0]]
import dump_tree as d
tw=d.tw
before, plan, cols, after = d.load()
for X in (46,60,77,95,119,137,151,166):
    g={}
    for t,x in after.items():
        c=x.copy(); 
        if tw.visible(c) and c.x>X: c.x+=1
        g[t]=c
    pic=tw.Picture(g); hit=pic.cells_hit_by_arrows()
    out=[]
    for y in tw.ROWS:
        if (X+1,y) in hit: out.append('%d*[%s]'%(y,'; '.join('%s(%d,%d)->%s(%d,%d)'%(g[s].name,g[s].x,g[s].y,g[e].name,g[e].x,g[e].y) for s,e in hit[(X+1,y)])))
        else: out.append(str(y))
    print('new column after live',X,':',' '.join(out))
