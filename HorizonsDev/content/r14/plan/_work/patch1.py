import re
p='r14_rows.py'
s=open(p,encoding='utf-8').read()
head,body=s.split('ROWS = r"""\n',1)
body,tail=body.split('\n"""',1)
L=body.split('\n')
D={l.split('|')[1]:l.split('|') for l in L}
order=[l.split('|')[1] for l in L]
def setf(name,**kw):
    f=D[name]
    idx={'thread':0,'era':2,'slot':3,'row':4,'or_':5,'ands':6,'to':7,'why':8}
    for k,v in kw.items(): f[idx[k]]=v
def drop(name):
    del D[name]; order.remove(name)
def add(line,after=None):
    f=line.split('|'); D[f[1]]=f
    order.insert(order.index(after)+1 if after else len(order),f[1])
for n in ('Gauge Blocks','Cross-Cultural Survey','Conservation Science'): drop(n)
setf('Colorimetry',to='Expressionism:a')
setf('Blood Banking',to='')
setf('Number Theory',to='')
setf('Lead Roofing',to='Water Closets:c',why='cast lead sheet on cathedral roofs; the plumber, his pipes and cisterns')
setf('Electoral Colleges',to='Social Contract:c')
setf('Wool Staple',to='Double-Entry Bookkeeping:c',why='the compulsory wool market (Staple of Calais, 1363); the wool merchants of Florence and Prato kept the first double-entry books')
setf('Colour Theory',to='Synthetic Dyes:c',why="Newton's spectrum, Le Blon's three colours, Chevreul's law of contrast at the Gobelins dye works")
setf('Symbolic Algebra',to='Mechanical Computation:c',why='letters for unknowns and constants (Viete, 1591): formulas a machine can be built to work')
setf('Assize of Measures',ands='Steelyard Balance;Common Law')
setf('Decimal Classification',slot='119',row='13',or_='Albedo Modification',why='Dewey (1876), the Universal Decimal Classification (1905), the card catalogue; required by Information Retrieval (layout arrow)')
setf('Information Retrieval',slot='A1',row='13',or_='Decimal Classification')
setf('Peacekeeping',slot='A1',row='7',or_='Opinion Polling')
setf('Monument Protection',why='monument law and the charters of Athens (1931) and Venice (1964), the raising of the Vasa (1961); required by Digital Heritage')
setf('Intensive Care',ands='Trained Nursing;Blood Banking')
setf('Digital Heritage',ands='Monument Protection;World Heritage')
setf('Mass Spectrometry',to='Biological Warfare:a;Radiometric Dating:c')
setf('Reliability Engineering',to='Personal Computers:a;Space Stations:c')
# Information: two columns
setf('Peacebuilding',slot='N1',row='1')
setf('Palliative Care',era='INFORMATION',slot='N1',row='3',or_='Gerontology',ands='Intensive Care;Bioethics',to='Anti-Aging Medicine:c',why="St Christopher's Hospice (Saunders, 1967), the WHO definition of 1990: care when cure is over")
setf('Colour Management',slot='N1',row='5',to='')
setf('Telework',era='INFORMATION',slot='N1',row='7',or_='Analog Missions',ands='Office Management;Online Community',to='Ubiquitous Computing:c')
setf('Moving-Block Signalling',slot='N1',row='11',to='')
add('NK|Predictive Maintenance|INFORMATION|N1|13|Thermal Protection Systems|Reliability Engineering;Machine Learning||condition monitoring and prognostics (1990s-2010s): the part is changed before it fails; required by Remanufacturing and Self-Healing Materials','Moving-Block Signalling')
setf('Election Observation',slot='N1',row='15',or_='Language Models',ands='Proportional Representation;International Organizations')
setf('Decommissioning',slot='N1',row='17',or_='Existential Risk Studies')
setf('Quantum Standards',slot='N1',row='19',ands='Assize of Measures;Atomic Timekeeping;Superconductors')
setf('Humanitarian Demining',slot='N2',row='1',or_='Peacebuilding',ands='Disaster Robots')
setf('Trauma Systems',era='INFORMATION',slot='N2',row='3',or_='Palliative Care',ands='Paramedicine;Highway Systems',to='Rapid Recuperation:c',why='the trauma centre, the golden hour, triage by protocol (1966-90)')
setf('Digital Typography',era='INFORMATION',slot='N2',row='5',or_='Colour Management',ands='Phototypesetting',to='Universal Translator:c',why='outline fonts, page description and one code for every script (1984-91): every writer a typesetter, in any language')
setf('Land Information Systems',era='INFORMATION',slot='N2',row='7',or_='Telework',ands='Land Consolidation;Satellite Altimetry',to='Automated Urbanization:c',why='the digital cadastre and the parcel database (1980s-2000s)')
setf('Base Tunnels',slot='N2',row='11',or_='Moving-Block Signalling',ands='Alpine Tunnels')
add('NL|Remanufacturing|INFORMATION|N2|13|Predictive Maintenance|Recycling;Rapid Prototyping|Personal Fabrication:c|used products rebuilt to as-new specification (Lund, 1984), repair as an industry','Base Tunnels')
drop_old=[n for n in order if n=='Remanufacturing']
setf('Cultural Repatriation',slot='N2',row='15',or_='Election Observation',ands='Participant Observation;Minority Rights')
# Nanotech: two columns
for n,(sl,row,o) in {'Geological Disposal':('K1','1','Explosive Excavation'),'Assisted Evolution':('K1','3','Ancient DNA'),'Self-Healing Materials':('K1','7','Pressurized Rovers'),'Material Passports':('K1','11','Deep-Time Archives'),'Solar Roofing':('K1','13','Grown Architecture'),'Care Robotics':('K1','15','Telerobotics')}.items():
    setf(n,slot=sl,row=row,or_=o)
setf('Self-Healing Materials',ands='Predictive Maintenance;Biomimetics')
setf('Gas Fermentation',slot='K2',row='3',or_='Assisted Evolution',to='Closed Ecosystems:c')
add('NL|Design for Disassembly|NANOTECH|K2|7|Self-Healing Materials|Remanufacturing;Industrial Ecology|Nano-Disassembly:c|products made to be taken apart (design-for-disassembly rules of the 1990s-2020s, right-to-repair law)','Gas Fermentation')
setf('Urban Mining',slot='K2',row='11',or_='Material Passports')
setf('Microbial Electrosynthesis',to='Habitat Aquaculture:c')
setf('Lunar Biorepository',to='Planet Engineering:c')
setf('Pulsar Timescale',to='Stellar Computing:c')
setf('Deep-Time Engineering',to='Stellar Husbandry:c')
setf('Engineered Radioresistance',slot='176',row='19',or_='Posthumanism')
# the old NANOTECH Remanufacturing line was replaced by add() (same key) - make sure it is listed once
seen=set(); order2=[]
for n in order:
    if n in seen: continue
    seen.add(n); order2.append(n)
body='\n'.join('|'.join(D[n]) for n in order2)
head=head.replace("""    'A2': (85, 9, 'ATOMIC', 'Atomic end, second: what grew out of them by the 1980s'),
    'N1': (98, 3, 'INFORMATION', 'Information end: peace, standards, tunnels and decommissioning around 2000-2030'),
    'K': (109, 3, 'NANOTECH', 'Nanotech end: circular industry, care, disposal, assisted nature'),""","""    'N1': (98, 3, 'INFORMATION', 'Information end, first: care, peace, standards, signalling and maintenance, 1990-2030'),
    'N2': (98, 4, 'INFORMATION', 'Information end, second: what follows them'),
    'K1': (109, 3, 'NANOTECH', 'Nanotech end, first: disposal, assisted nature, care, materials that last'),
    'K2': (109, 4, 'NANOTECH', 'Nanotech end, second: the circular industries'),""")
tail=tail.replace("('C', 'M', 'R', 'I', 'A1', 'A2', 'N1', 'K')","('C', 'M', 'R', 'I', 'A1', 'N1', 'N2', 'K1', 'K2')")
open(p,'w',encoding='utf-8').write(head+'ROWS = r"""\n'+body+'\n"""'+tail)
print(len(order2))
