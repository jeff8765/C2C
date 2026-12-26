p='r14_rows.py'
s=open(p,encoding='utf-8').read()
head,body=s.split('ROWS = r"""\n',1)
body,tail=body.split('\n"""',1)
L=body.split('\n')
D={l.split('|')[1]:l.split('|') for l in L}
order=[l.split('|')[1] for l in L]
IDX={'thread':0,'era':2,'slot':3,'row':4,'or_':5,'ands':6,'to':7,'why':8}
def setf(name,**kw):
    for k,v in kw.items(): D[name][IDX[k]]=v
def drop(name):
    del D[name]; order.remove(name)
def put(line,after=None):
    f=line.split('|')
    if f[1] in D: order.remove(f[1])
    D[f[1]]=f
    order.insert(order.index(after)+1 if after else len(order),f[1])
for n in ('Moving-Block Signalling','Base Tunnels','Remanufacturing','Design for Disassembly','Solar Roofing'): drop(n)
setf('Proportional Representation',to='')
setf('Slate Quarrying',why='Welsh and Angevin slate: the roof of the terraced suburb')
# Atomic end: three columns
put('NP|Peacebuilding|ATOMIC|A2|7|Peacekeeping|||An Agenda for Peace (1992) and its forerunners (Namibia, 1989): disarmament, courts and schools after the ceasefire; required by Humanitarian Demining','Peacekeeping')
put('JU|Palliative Care|ATOMIC|A2|11|Intensive Care|Bioethics|Gerontology:c|St Christopher\'s Hospice (Saunders, 1967): care when cure is over','Intensive Care')
put('JR|Trauma Systems|ATOMIC|A2|3|Paramedicine|Intensive Care;Highway Systems|Medical Imaging:c|the trauma centre, the golden hour, triage by protocol (1966-76)','Paramedicine')
put('JY|Digital Typography|ATOMIC|A2|1|Phototypesetting|Personal Computers|Hypertext:c|outline fonts and page description (1977-85): every writer a typesetter','Phototypesetting')
put('JN|Cultural Repatriation|ATOMIC|A2|5|Monument Protection|Participant Observation;Minority Rights|Digitization:c|the return of collections and remains (first laws 1989-90): research with consent, copies in place of trophies','Monument Protection')
put('JN|Cross-Cultural Survey|ATOMIC|A2|13|Information Retrieval|Participant Observation|Computational Sociology:c|the Human Relations Area Files (Yale, 1949): cultures indexed, coded and compared','Information Retrieval')
put('JD|Land Information Systems|ATOMIC|A2|15|Satellite Altimetry|Land Consolidation|E-Government:c|the digital cadastre and the parcel database (1970s-80s)','Satellite Altimetry')
put('JE|Telework|ATOMIC|A2|17|Office Management|Computer Networks|Virtual Society:c|the telecommuting studies of 1973: the office leaves the building','Office Management')
put('JG|Vitrification|ATOMIC|A2|19|Single-Cell Protein|Nuclear Power;Technical Ceramics||high-level waste cast into glass (Marcoule, 1978); required by Decommissioning (layout arrow)','Single-Cell Protein')
put('NP|Humanitarian Demining|ATOMIC|A3|7|Peacebuilding|Robotics|Disaster Robots:c|mine action after 1988 (Afghanistan, Cambodia, Mozambique): clearance to a civilian standard','Peacebuilding')
put('JV|Election Observation|ATOMIC|A3|13|Cross-Cultural Survey|Proportional Representation;International Organizations|Citizens\' Assemblies:c|international observers and independent election commissions (Namibia 1989, Nicaragua 1990)','Cross-Cultural Survey')
put('NL|Urban Mining|ATOMIC|A3|15|Land Information Systems|Recycling|Rare Earth Processing:c|the city as an ore body (Nanjo, 1988): metals from scrap electronics and old buildings','Land Information Systems')
put('JG|Decommissioning|ATOMIC|A3|19|Vitrification|Robotics|Renewable Energy:c|reactors taken apart (Shippingport, 1989): the full life of a nuclear plant','Vitrification')
# Information: takeovers only
put('JO|Colour Management|INFORMATION|129|15|Wearable Computers|Colorimetry;Digital Imaging|Organic Photonics:a|device profiles (ICC, 1993): the same colour on every screen and press; emissive displays are built to them','Reef Restoration')
put('NK|Predictive Maintenance|INFORMATION|134|5|Asteroid Mining|Reliability Engineering;Machine Learning|Jovian Exploration:a|condition monitoring and prognostics (1990s-2010s): a probe that must work ten years unattended','Colour Management')
put('JM|Quantum Standards|INFORMATION|134|9|Micromechanics|Assize of Measures;Atomic Timekeeping;Superconductors|Graphene Alloys:a|the Josephson volt and the quantum Hall ohm (1990), the SI on fixed constants (2019); graphene is the working resistance standard','Predictive Maintenance')
# Nanotech: takeovers only
put('JU|Care Robotics|NANOTECH|142|19|Gene Jurisprudence|Palliative Care;Automated Robotics|Rapid Recuperation:a|lifting, fetching and rehabilitation machines for the old and the sick (research since the 2000s)','Quantum Standards')
put('JO|Structural Colour|NANOTECH|146|9|Amplified Wavelengths|Colour Management;Metamaterials|Quantum Computing:a;Planetary Sunshades:c|colour from structure, not from dye (photonic crystals and films): the cavities of photonic computing, optical coatings by the square kilometre','Virtual Coupling')
put('NK|Self-Healing Materials|NANOTECH|146|13|Superstrong Alloys|Predictive Maintenance;Biomimetics|Ion Beams:a;Self-Repairing Machines:c|microcapsule polymers (2001), self-healing concrete (2006), metals that mend radiation damage','Structural Colour')
setf('Virtual Coupling',ands='Automatic Train Control;Mesh Networks')
# Transhuman
setf('Ocean Alkalinity Enhancement',ands='Carbon Capture;Reef Restoration')
put('JG|Geological Disposal|TRANSHUMAN|163|11|Gossamer Structures|Decommissioning;Subterranean Exploration||WIPP (1999), Onkalo (2025): waste sealed in rock for 100,000 years; required by Waste Transmutation and Rolling Stewardship (layout arrow)','Emergency Preservation')
put('NH|Gas Fermentation|TRANSHUMAN|163|19|Solid-State Greenhouse|Single-Cell Protein;Carbon Capture||hydrogen-oxidising bacteria fed on hydrogen and carbon dioxide (NASA studies, 1960s; pilot plants, 2020s); required by Microbial Electrosynthesis','Automated Mathematics')
put('NH|Microbial Electrosynthesis|TRANSHUMAN|164|19|Gas Fermentation|Artificial Photosynthesis|Habitat Aquaculture:c|microbes fed with electrons at a cathode (Nevin and Lovley, 2010): feed and food from current','Gas Fermentation')
put('NL|Material Passports|TRANSHUMAN|164|1|Natural Capital Accounts|Urban Mining;Distributed Ledgers||every building a register of its materials (Buildings as Material Banks, 2015-19); required by Landfill Mining','Microbial Electrosynthesis')
put('NL|Landfill Mining|TRANSHUMAN|165|19|Microbial Electrosynthesis|Urban Mining;Material Passports|Earth Restoration:c|enhanced landfill mining (a European proposal of 2008-): the dumps of the industrial age leached, dug out and closed','Material Passports')
put('NR|Assisted Evolution|TRANSHUMAN|166|15|Gene Drives|Reef Restoration;Genome Editing|Astroecology:c|selective breeding and conditioning of corals for warmer seas (van Oppen and Gates, 2015)','Waste Transmutation')
setf('Lunar Biorepository',to='Jovian Terraforming:c')
setf('Engineered Radioresistance',to='Artificial Stars:c')
body='\n'.join('|'.join(D[n]) for n in order)
i=head.index("    'N1':"); j=head.index("}\n",i)
head=head[:i]+"""    'A2': (85, 9, 'ATOMIC', 'Atomic end, second: what grew out of them by the 1980s'),
    'A3': (85, 10, 'ATOMIC', 'Atomic end, third: the works of 1988-90'),
"""+head[j:]
tail=tail.replace("('C', 'M', 'R', 'I', 'A1', 'N1', 'N2', 'K1', 'K2')","('C', 'M', 'R', 'I', 'A1', 'A2', 'A3')")
open(p,'w',encoding='utf-8').write(head+'ROWS = r"""\n'+body+'\n"""'+tail)
import collections
print(len(order), collections.Counter(D[n][2] for n in order))
