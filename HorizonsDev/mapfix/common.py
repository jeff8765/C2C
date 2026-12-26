# Shared helpers for the C2C_Sol map-fix investigation (Python 3, offline, read-only on the mod).
import os
import re
import xml.etree.ElementTree as ET

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HERE = os.path.dirname(os.path.abspath(__file__))
SOL = os.path.join(MOD, "PrivateMaps", "C2C_Sol.py")
P2K = os.path.join(MOD, "Assets", "Modules", "Pepper2000")
XMLT = os.path.join(MOD, "Assets", "XML", "Terrain")


def strip_ns(tag):
    if '}' in tag:
        return tag.split('}', 1)[1]
    return tag


def parse(path):
    """Parse a Civ4 XML file, returning the root with namespaces stripped from tags."""
    with open(path, 'rb') as f:
        data = f.read()
    root = ET.fromstring(data)
    for el in root.iter():
        el.tag = strip_ns(el.tag)
    return root


def child_text(el, name, default=None):
    c = el.find(name)
    if c is None or c.text is None:
        return default
    return c.text.strip()


def infos(root, info_tag):
    return [el for el in root.iter(info_tag)]
