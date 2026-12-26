# -*- coding: ascii -*-
"""Proves that verify_vb.py bites: each case damages a COPY of the delivered batch in one way and must make the checker
report an ERROR containing the expected words. The undamaged copy must pass with 0 errors.

    python selftest_vb.py [scratch folder]      (default: a folder next to this file, _selftest, removed afterwards)
"""
import os, sys, io, re, shutil, contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
STAGE = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import verify_vb as V

CIV = os.path.join("Modules", "Horizons", "Horizons_VB_CIV4CivicInfos.xml")
TXT = os.path.join("XML", "GameText", "Modules", "Horizons", "Horizons_VB_CIV4GameText.xml")
ART = "art_VB.tsv"


def entry_span(s, civic):
    i = s.index("<Type>%s</Type>" % civic)
    a = s.rindex("<CivicInfo>", 0, i)
    b = s.index("</CivicInfo>", i)
    return a, b


def in_entry(civic, old, new):
    def f(s):
        a, b = entry_span(s, civic)
        part = s[a:b]
        assert old in part, (civic, old)
        return s[:a] + part.replace(old, new, 1) + s[b:]
    return f


def add_to_entry(civic, xml):
    def f(s):
        a, b = entry_span(s, civic)
        return s[:b] + xml + "\n\t\t" + s[b:]
    return f


def text_repl(old, new):
    def f(s):
        assert old in s, old
        return s.replace(old, new, 1)
    return f


def pedia_of(civic, new_text):
    def f(s):
        key = "<Tag>TXT_KEY_%s_PEDIA</Tag>" % civic
        i = s.index(key)
        a = s.index("<English>", i) + len("<English>")
        b = s.index("</English>", a)
        return s[:a] + new_text + s[b:]
    return f


CASES = [
    ("no upkeep", CIV, in_entry("CIVIC_HZ_PEER_PRODUCTION", "\t\t\t<Upkeep>UPKEEP_MEDIUM</Upkeep>\n", ""), "no <Upkeep>"),
    ("charter with upkeep", CIV, add_to_entry("CIVIC_HZ_SOL_COMMONS", "\t<Upkeep>UPKEEP_LOW</Upkeep>"), "no Upkeep"),
    ("unknown tech", CIV, in_entry("CIVIC_HZ_LATIFUNDIA", "TECH_ARISTOCRACY", "TECH_ARISTOCRACIES"), "neither a live technology"),
    ("disabled tech", CIV, in_entry("CIVIC_HZ_LATIFUNDIA", "TECH_ARISTOCRACY", "TECH_CULTURAL_LONGEVITY"), "DISABLED technology"),
    ("unknown building", CIV, in_entry("CIVIC_HZ_MASS_HIGHER_EDUCATION", "BUILDING_UNIVERSITY", "BUILDING_UNIVERSITIES"), "is not a live building"),
    ("dead building", CIV, in_entry("CIVIC_HZ_MASS_HIGHER_EDUCATION", "BUILDING_UNIVERSITY", "BUILDING_INTERGALACTIC_LIBRARY"), "dead content"),
    ("inflation", CIV, add_to_entry("CIVIC_HZ_CLEARING_UNION", "\t<iInflation>5</iInflation>"), "iInflation must stay 0"),
    ("do-not-use tag", CIV, add_to_entry("CIVIC_HZ_CLEARING_UNION", "\t<iCityLimit>5</iCityLimit>"), "DO NOT USE"),
    ("anarchy in a free category", CIV, in_entry("CIVIC_HZ_NATIONAL_INSURANCE", "<iAnarchyLength>0</iAnarchyLength>", "<iAnarchyLength>1</iAnarchyLength>"), "iAnarchyLength 1"),
    ("language block missing", CIV, in_entry("CIVIC_HZ_PLAIN_LANGUAGE", "<CivicType>CIVIC_NONVERBAL</CivicType>", "<CivicType>CIVIC_TELEPATHIC_X</CivicType>"), "Language attitude block"),
    ("garbage block missing", CIV, in_entry("CIVIC_HZ_DEBRIS_MITIGATION", "<iAttitudeChange>-1</iAttitudeChange>", "<iAttitudeChange>-2</iAttitudeChange>"), "Garbage attitude block"),
    ("workforce specialists", CIV, in_entry("CIVIC_HZ_COLLECTIVE_BARGAINING", "SPECIALIST_DOCTOR", "SPECIALIST_PRIEST"), "keeps scientists"),
    ("currency without gold hurry", CIV, in_entry("CIVIC_HZ_WATER_STANDARD", "<HurryType>HURRY_GOLD</HurryType>", "<HurryType>HURRY_POPULATION</HurryType>"), "HURRY_GOLD"),
    ("charter cost for all", CIV, add_to_entry("CIVIC_HZ_SOL_COMMONS", "\t<CommerceModifiers>\n\t\t\t\t<iCommerce>-2</iCommerce>\n\t\t\t\t<iCommerce>0</iCommerce>\n\t\t\t\t<iCommerce>0</iCommerce>\n\t\t\t\t<iCommerce>0</iCommerce>\n\t\t\t</CommerceModifiers>"), "a cost for everybody"),
    ("charter cost on an early building", CIV, in_entry("CIVIC_HZ_SOL_COMMONS", "BUILDING_MARTIAN_ASTEROID_MINE", "BUILDING_GRANARY"), "space-age building"),
    ("charter property", CIV, add_to_entry("CIVIC_HZ_SOL_COMMONS", "\t<iCivicPercentAnger>5</iCivicPercentAnger>"), "not allowed on the charter"),
    ("unknown attitude target", CIV, in_entry("CIVIC_HZ_CLIMATE_PASSPORT", "CIVIC_HZ_RIGHT_OF_ASYLUM", "CIVIC_HZ_RIGHT_OF_ASYLUMS"), "neither a live civic"),
    ("AI weight off the table", CIV, in_entry("CIVIC_HZ_NATIONAL_INSURANCE", "<iAIWeight>3</iAIWeight>", "<iAIWeight>9</iAIWeight>"), "weight table"),
    ("wrong category", CIV, in_entry("CIVIC_HZ_LATIFUNDIA", "CIVICOPTION_AGRICULTURE", "CIVICOPTION_ECONOMY"), "the plan says CIVICOPTION_AGRICULTURE"),
    ("wrong button", CIV, in_entry("CIVIC_HZ_LATIFUNDIA", "hz_civic_latifundia", "hz_civic_estates"), "<Button>"),
    ("tech-less civic", CIV, in_entry("CIVIC_HZ_LATIFUNDIA", "<TechPrereq>TECH_ARISTOCRACY</TechPrereq>", "<TechPrereq>NONE</TechPrereq>"), "tech-less civic"),
    ("percent sign", TXT, pedia_of("CIVIC_HZ_LATIFUNDIA", "Great estates " + "and slaves " * 50 + "took 50% of the land."), "'%' in a text"),
    ("short pedia", TXT, pedia_of("CIVIC_HZ_LATIFUNDIA", "Great estates worked by slaves."), "Civilopedia text has"),
    ("long dash", TXT, pedia_of("CIVIC_HZ_LATIFUNDIA", "Great estates - " + "worked by slaves and freedmen alike " * 15 + "."), "long dash"),
    ("live text key", TXT, text_repl("<Tag>TXT_KEY_CIVIC_ATTITUDE_HZ_VB_SKY</Tag>", "<Tag>TXT_KEY_CIVIC_SPEAK_SAME</Tag>"), "already exists in the live game"),
    ("plan name", TXT, text_repl("<English>Latifundia</English>", "<English>Great Estates</English>"), "the plan says 'Latifundia'"),
    ("art row missing", ART, lambda s: "\n".join(l for l in s.split("\n") if not l.startswith("hz_civic_latifundia")), "icon ids"),
    ("language ladder value (round 11)", CIV, in_entry("CIVIC_HZ_PLAIN_LANGUAGE", "<iCommerce>53</iCommerce>", "<iCommerce>3</iCommerce>"), "the round-11 language ladder says"),
    ("language ladder: happiness back (round 11)", CIV, in_entry("CIVIC_HZ_LANGUAGE_ACADEMIES", "\t\t\t<iDistanceMaintenanceModifier>", "\t\t\t<iCivicHappiness>-1</iCivicHappiness>\n\t\t\t<iDistanceMaintenanceModifier>"), "the round-11 language ladder removed it"),
]


def run(stage):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = V.main(stage)
    out = buf.getvalue()
    return code, [l for l in out.splitlines() if l.startswith("ERROR")]


def main():
    scratch = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, "_selftest")
    copy = os.path.join(scratch, "VB")
    if os.path.isdir(scratch):
        shutil.rmtree(scratch)
    ok = bad = 0

    def fresh():
        if os.path.isdir(copy):
            shutil.rmtree(copy)
        os.makedirs(copy)
        for rel in (CIV, TXT, ART, "notes_VB.md"):
            os.makedirs(os.path.dirname(os.path.join(copy, rel)) or copy, exist_ok=True)
            shutil.copyfile(os.path.join(STAGE, rel), os.path.join(copy, rel))

    fresh()
    code, errs = run(copy)
    if code == 0 and not errs:
        print("OK    undamaged copy passes")
        ok += 1
    else:
        print("FAIL  undamaged copy: %s" % errs[:3])
        bad += 1
    for name, rel, damage, want in CASES:
        fresh()
        p = os.path.join(copy, rel)
        s = open(p, encoding="ascii").read()
        try:
            s2 = damage(s)
        except (AssertionError, ValueError) as ex:
            print("FAIL  %-34s could not apply the damage: %s" % (name, ex))
            bad += 1
            continue
        open(p, "w", encoding="ascii", newline="\n").write(s2)
        code, errs = run(copy)
        hit = [e for e in errs if want in e]
        if code != 0 and hit:
            print("OK    %-34s %s" % (name, hit[0][:110]))
            ok += 1
        else:
            print("FAIL  %-34s expected an ERROR with %r; got %s" % (name, want, errs[:2]))
            bad += 1
    shutil.rmtree(scratch, ignore_errors=True)
    print("selftest_vb: %d OK, %d FAIL (%d cases + the undamaged copy)" % (ok, bad, len(CASES)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
