p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
s+='''
OVR['TECH_HZ_ADAPTIVE_OPTICS']['prio'] = 1
'''
open(p,'w',encoding='utf-8',newline='\n').write(s)
