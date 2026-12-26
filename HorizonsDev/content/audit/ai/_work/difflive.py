import difflib,sys,os
d=os.path.dirname(os.path.abspath(__file__))+'/src'
for f in sys.argv[1:]:
    a=open(d+'/base_'+f,encoding='latin-1').read().splitlines()
    b=open(d+'/live_'+f,encoding='latin-1').read().splitlines()
    out=open(d+'/diff_'+f+'.txt','w',encoding='latin-1')
    for l in difflib.unified_diff(a,b,'base/'+f,'live/'+f,n=0,lineterm=''):
        out.write(l+'\n')
    out.close()
    print(f, sum(1 for l in open(d+'/diff_'+f+'.txt',encoding='latin-1') if l.startswith('@@')),'hunks')
