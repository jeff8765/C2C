# -*- coding: utf-8 -*-
"""Check candidate culture names against every Type string in the live XML (core + modules incl. Horizons) and texts.
Prints which candidates have no BUILDING_CULTURE_ / BONUS_ / CIVILIZATION_ of that name and how often the bare word appears."""
import os, re, sys
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets"
types = set()
alltext = []
for dp, dn, fn in os.walk(MOD):
    for f in fn:
        if not f.lower().endswith(".xml"): continue
        p = os.path.join(dp, f)
        try:
            s = open(p, "rb").read().decode("utf-8", "replace")
        except Exception:
            continue
        s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
        for m in re.finditer(r"<Type>([A-Z0-9_]+)</Type>", s):
            types.add(m.group(1))
        if "GameText" in p:
            alltext.append(s.upper())
text = "\n".join(alltext)
cands = """SOGDIAN TOCHARIAN ELAMITE URARTIAN AMORITE ARAMEAN KASSITE PALMYRENE CIRCASSIAN ALAN NURAGIC MYCENAEAN FRISIAN NOVGOROD COSSACK
KYRGYZ TANGUT NANZHAO BALHAE GOGURYEO SILLA YAYOI RYUKYUAN SRIVIJAYA MAJAPAHIT PYU MON LAO HMONG BALINESE BUGIS TORAJA
YORUBA IGBO WOLOF MOSSI KUBA SHONA SAN XHOSA SOTHO TSWANA NDEBELE OROMO AMHARA GARAMANTES MEROITIC
ALEUT TLINGIT KWAKWAKAWAKW SALISH NEZ_PERCE SHOSHONE UTE PAWNEE OSAGE SHAWNEE MUSCOGEE CREEK CHOCTAW CHICKASAW NATCHEZ CALUSA TAINO LENAPE
MIKMAQ POWHATAN YAQUI TEOTIHUACAN LENCA MISKITO GUNA TIWANAKU PARACAS CHARRUA KAYAPO MARAJOARA TEHUELCHE
LAPITA PALAUAN MARSHALLESE KIRIBATI MORIORI ASMAT YAPESE TORRES_STRAIT
SARDINIAN CORNISH SCYTHIAN SAMNITE OSCAN LIGURIAN VOLSCI MESSAPIAN DORIAN IONIAN
JURCHEN KHITAN KARA_KHITAI MOHE TUYUHUN TABGACH ROURAN YUEZHI WUSUN DAYUAN
HARAPPAN MAURYA GUPTA PALLAVA PANDYA CHERA VIJAYANAGARA RAJPUT MARATHA SIKH AHOM NAGA
SWAHILI ZULU MANDE SONINKE KANURI HAUSA FANTE BAMANA DOGON BEMBA LOZI MANGBETU TUTSI HUTU BUGANDA BUNYORO
SELKNAM KAWESQAR WARAO MACHIGUENGA SHIPIBO ASHANINKA NASCA RECUAY CHINCHA
CHUMASH OJIBWE ANISHINAABE MENOMINEE HO_CHUNK MANDAN ARIKARA CROW KIOWA WICHITA CADDO""".split()
seen = set()
rows = []
for c in cands:
    if c in seen: continue
    seen.add(c)
    hits = [t for t in types if t in ("BUILDING_CULTURE_" + c, "BONUS_" + c, "CIVILIZATION_" + c, "CIVILIZATION_HZ_" + c)]
    anytype = [t for t in types if re.search(r"(^|_)" + c + r"(_|$)", t)]
    n = len(re.findall(r"\b" + c.replace("_", "[ _]") + r"\b", text))
    rows.append((c, ",".join(sorted(hits)), len(anytype), ",".join(sorted(anytype)[:4]), n))
for r in rows:
    print("%-16s culture/bonus/civ=%-50s types_with_word=%-3d %-80s text_mentions=%d" % r)
