# -*- coding: ascii -*-
"""Name list of the four infill batches of r14-infill-a (helper): prints the names_r14.py arguments per batch.
    python names_all.py ZI        -> BUILDING_HZ_X="Name" ... (feed to names_r14.py)"""
import re, sys

NAMES = {
    'ZI': ["Armillary Workshop", "Bureau of Historiography", "Robing Room", "Clepsydra Tower", "Fabri Hall",
           "Bronze Mirror Foundry", "Fossors' Lodge", "Wakala", "Monastic Grange", "Dike Reeve's Court",
           "Sluice House", "Covered Slipway", "Pest House", "Regalia Treasury", "Weir Keeper's House", "Polder Mill"],
    'ZJ': ["Consistory Court", "Assay Office", "Learned Journal Press", "Air-Pump Laboratory",
           "Moral Treatment Retreat", "Watch House", "Hue and Cry Office", "Masquing House", "River Police Office",
           "Board of Longitude Office", "Horse Infirmary", "Mirror Silvering Works", "Burial Club",
           "Lamplighters' Depot", "River Conservancy"],
    'ZK': ["X-Ray Tube Works", "Transformer Works", "Canal Pilot Station", "Swing Bridge", "Tank Farm",
           "Diver Training School", "Chilled Water Plant", "Railhead Stockyards", "Carbon Electrode Works", "Film Archive",
           "Seed Testing Station", "Cryogenic Laboratory", "Children's Aid Society", "Canal Colony", "Headworks"],
    'ZN': ["Key Management Vault", "Community Land Trust", "Zero Boil-Off Tank Farm", "Ancient DNA Clean Lab",
           "Sediment Core DNA Store", "Remote Surgery Theatre", "Landing Beacon Array", "Habitat Mock-up Hall",
           "Radiation Shielding Test Cell", "Gene Drive Monitoring Station", "Digital Continuity Office",
           "Future Generations Office", "Low-Gravity Paediatric Clinic", "Genetic Diversity Registry",
           "Biomining Leach Heap", "Spirulina Bioreactor"],
}


def typ(name):
    return 'BUILDING_HZ_' + re.sub(r'_+', '_', re.sub(r"[^A-Z0-9]+", '_', name.upper().replace("'", ''))).strip('_')


if __name__ == '__main__':
    for n in NAMES[sys.argv[1]]:
        print('%s=%s' % (typ(n), n))
