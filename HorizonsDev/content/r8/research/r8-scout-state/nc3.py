import csv,sys
rows=[r for r in csv.reader(open(sys.argv[1],encoding='utf-8'),delimiter='\t')][1:]
idx={}
for r in rows:
    if len(r)>2: idx.setdefault(r[2].strip().lower(),[]).append(r[0]+':'+r[1])
for q in sys.argv[2:]:
    print('%-32s %s'%(q, idx.get(q.lower(),'-')))
