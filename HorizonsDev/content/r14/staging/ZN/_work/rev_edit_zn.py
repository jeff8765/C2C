# reviewer r14-rev-f, 2026-12-05: one-off edit of gen_zn.py (four space items become add-ons of their live same-tech
# buildings, see review_ZN.md). Exact replacements; fails loudly if a text is not found. Run once.
import io, os, sys

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_zn.py')
s = io.open(P, encoding='ascii').read()

R = [
    ("  eff=[('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(8))],\n"
     "  flav=[('PRODUCTION', 3), ('GOLD', 2)],\n"
     "  summary='+6 production, +8 gold (space)',",
     "  # reviewer: add-on of the live Propellant Transfer Bay (same tech; it already sells and keeps the fuel)\n"
     "  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_PROPELLANT_TRANSFER_BAY']))],\n"
     "  eff=[('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(8))],\n"
     "  flav=[('PRODUCTION', 3), ('GOLD', 2)],\n"
     "  summary='+6 production, +8 gold; needs a Propellant Transfer Bay (space)',"),
    ("  strategy=\"Cooled propellant tanks in orbit fuel ships and industry: production and gold for a space city.\",",
     "  strategy=\"Cooled propellant tanks beside a transfer bay fuel ships and industry: production and gold for a \"\n"
     "           \"space city.\","),
    ("  eff=[('CommerceChanges', commerce(8, 0, 0, 4)), ('iMaintenanceModifier', -5), ('iEspionageDefense', 10)],\n"
     "  flav=[('GOLD', 3), ('ESPIONAGE', 1)],\n"
     "  summary='+8 gold, +4 espionage, -5 percent maintenance, espionage defence 10 (space)',",
     "  # reviewer: add-on of the live State Data Exchange (same tech; its text already keeps copies of the registries\n"
     "  # on other worlds)\n"
     "  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_STATE_DATA_EXCHANGE']))],\n"
     "  eff=[('CommerceChanges', commerce(8, 0, 0, 4)), ('iMaintenanceModifier', -5), ('iEspionageDefense', 10)],\n"
     "  flav=[('GOLD', 3), ('ESPIONAGE', 1)],\n"
     "  summary='+8 gold, +4 espionage, -5 percent maintenance, espionage defence 10; needs a State Data Exchange '\n"
     "          '(space)',"),
    ("  props=[('AIR_POLLUTION', -15)], flav=[('CULTURE', 2), ('GROWTH', 2)],\n"
     "  summary='+2 happiness, +10 culture, air pollution -15 (space)',",
     "  # reviewer: add-on of the live Generations Chamber (same tech, the same idea and the same air line)\n"
     "  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_GENERATIONS_CHAMBER']))],\n"
     "  props=[('AIR_POLLUTION', -15)], flav=[('CULTURE', 2), ('GROWTH', 2)],\n"
     "  summary='+2 happiness, +10 culture, air pollution -15; needs a Generations Chamber (space)',"),
    ("  eff=[('iHealth', 3), ('CommerceChanges', commerce(0, 10))],\n"
     "  flav=[('GROWTH', 3), ('SCIENCE', 2)],\n"
     "  summary='+3 health, +10 research (space)',\n"
     "  pedia=\"When a new population",
     "  # reviewer: add-on of the live Settler Exchange (same tech; its records of descent are this registry's work)\n"
     "  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_SETTLER_EXCHANGE']))],\n"
     "  eff=[('iHealth', 3), ('CommerceChanges', commerce(0, 10))],\n"
     "  flav=[('GROWTH', 3), ('SCIENCE', 2)],\n"
     "  summary='+3 health, +10 research; needs a Settler Exchange (space)',\n"
     "  pedia=\"When a new population"),
]
for a, b in R:
    if s.count(a) != 1:
        sys.exit('NOT FOUND ONCE: ' + a[:80])
    s = s.replace(a, b)
io.open(P, 'w', encoding='ascii', newline='\n').write(s)
print('edited', len(R))
