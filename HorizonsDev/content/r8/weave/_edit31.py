p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
s+='''
OVR['TECH_HZ_COSMISM']['ors'] = [('Romanticism', 'draft'), ('Comparative Religion', 'a religious philosophy of the cosmos')]
'''
open(p,'w',encoding='utf-8',newline='\n').write(s)
