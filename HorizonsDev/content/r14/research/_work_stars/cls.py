import pickle,re
d=pickle.load(open('scan.pkl','rb')); T=d['techs']; tx=d['text']
dead=[t for t,x in T.items() if x.get('bDisable')=='1' and t!='TECH_DUMMY']
FTL=re.compile(r'(?i)faster[- ]than[- ]light|\bftl\b|warp|hyperspace|wormhole|fold(ing)? space|alcubierre|superluminal|tachyon|instantaneous|jump ?drive|subspace')
FAN=re.compile(r'(?i)time travel|multiverse|parallel universe|dimension|deit|god|spirit|telekin|psychokin|soul|reality|simulation|omega point|immortal|universe')
o=open('dead_tech_class.txt','w',encoding='utf-8')
for t in sorted(dead,key=lambda t:int(T[t].get('iGridX',0))):
    p=tx.get(T[t].get('Civilopedia',''),'') or ''
    n=tx.get(T[t].get('Description',''),'')
    f=sorted(set(m.group(0).lower() for m in FTL.finditer(p+' '+n)))
    g=sorted(set(m.group(0).lower() for m in FAN.finditer(p+' '+n)))
    o.write('%s\t%s\t%s\t%s\t%s\t%s\n'%(T[t].get('iGridX'),t,n,','.join(f),','.join(g),re.sub(r'\s+',' ',p)[:160]))
