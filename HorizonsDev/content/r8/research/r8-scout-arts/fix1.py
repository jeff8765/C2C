import sys
P = sys.argv[1]
s = open(P, encoding="utf-8").read()
reps = [
 ("Television\t\tPersonal Computers; Virtual Reality\t", "Television\t\tPersonal Computers\t"),
 ("Bone Working\t\tAnimism; Pottery\t", "Bone Working\t\tAnimism\t"),
 ("Mask Carver (building); Masks of Nahal Hemar", "Mask Carver (existing, on Personal Adornments, can move here); Masks of Nahal Hemar"),
 ("Paris Opera Ballet (wonder, Paris 1669); Mariinsky Theatre (wonder, St Petersburg 1860); Ballet School (building)\tB", "Paris Opera Ballet (wonder, Paris 1669); Mariinsky Theatre (wonder, St Petersburg 1860); Ballet School (existing round-7 building on Opera, can move here)\tC"),
 ("House of Wisdom (wonder, Baghdad c. 830)", "House of Wisdom (existing wonder, on Theology, can move here)"),
 ("Hammam (building)", "Hammam (existing, on Canal Systems, can move here)"),
 ("Amusement Park (existing, can move here); Disneyland (wonder, Anaheim 1955)", "Amusement Park (existing, on Psychology, can move here); Disneyland (existing wonder, on Animation and Civil Engineering, can move here)"),
 ("AEG Turbine Factory (wonder, Berlin 1909); Design Studio (building)", "AEG Turbine Factory (wonder, Berlin 1909); Product Design Office (building)"),
 ("Lion-man Cave (wonder, Hohlenstein-Stadel c. 40,000 BP); Venus of Dolni Vestonice (wonder, Moravia c. 29,000 BP)", "Lion-Man of Hohlenstein (existing round-1 wonder, on Scraping, can move here); Venus of Willendorf (existing wonder, on Carving, can move here); Venus of Dolni Vestonice (wonder, Moravia c. 29,000 BC)"),
 ("Deep Blue Match Hall (wonder, New York 1997); AlphaGo Match (wonder, Seoul 2016)", "Deep Blue Match Hall (wonder, New York 1997); The AlphaGo Match (existing round-2 wonder, on Neural Networks, can move here)"),
 ("Memory of Mankind (wonder, Hallstatt 2012); Rosetta Disk (wonder, 2008)", "Memory of Mankind (wonder, Hallstatt 2012); Rosetta Project (existing, on Universal Translator, can move here)"),
 ("Nubian Monuments Campaign (existing project, can move here)", "Nubian Monuments Campaign (existing project, on Tourism, can move here); UNESCO Heritage Site (existing, on Globalization, can move here)"),
 ("World Cyber Games (wonder, Seoul 2000)", "World Cyber Games (wonder, Seoul 2001)"),
 ("Kalevala Society (national wonder, Helsinki 1831)", "Finnish Literature Society (national wonder, Helsinki 1831)"),
 ("the Arabian foundation sires of the Thoroughbred (1680s-1720s), the Jockey Club (c. 1750), the Palio di Siena (from 1656):", "the three Arabian foundation sires of the Thoroughbred (1680s-1730), the Jockey Club (c. 1750), the Palio of Siena (17th century):"),
 ("Newmarket Heath (wonder, England 1660s); Palio di Siena (wonder, Siena 1656);", "Newmarket Heath (wonder, England 1660s); Palio of Siena (wonder, Siena 17th century);"),
 ("Capture Stage (building); ABBA Arena (wonder, London 2022);", "Capture Stage (building); Avatar Concert Hall (building);"),
 ("the fired-clay Venus of Dolni Vestonice (about 29,000 years ago)", "the fired-clay Venus of Dolni Vestonice (about 30,000 years ago)"),
 ("Card games are first recorded in Tang China (the 'leaf game', 9th century),", "Card games are first recorded in Tang China (the 'leaf game' of 868 is usually read as the first mention),"),
 ("then Paris (Boulanger's restorative broths 1765,", "then Paris (by tradition Boulanger's restorative broths of 1765,"),
]
for a, b in reps:
    n = s.count(a)
    if n != 1:
        print("MISS", n, a[:60])
    s = s.replace(a, b)
open(P, "w", encoding="utf-8").write(s)
print("ok")
