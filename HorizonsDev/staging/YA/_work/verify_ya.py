# -*- coding: ascii -*-
"""verify_ya.py - print the passages of the fetched sources (src/) that carry each claim of the YA texts.
    python -I verify_ya.py [group]      groups: items, stories (default: all)
Each check: (source file, regex); prints the first hit with context or MISSING. Used for factcheck_YA.md."""
import os
import re
import sys

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
W = 140

CHECKS = {
    'items': [
        ('Nilometer', r'715'), ('Nilometer', r'Mutawakkil'), ('Nilometer', r'Farghani|Alfraganus'),
        ('Nilometer', r'tax'), ('Roda_Island', r'nilometer'),
        ('Medinet_Habu', r'1186'), ('Medinet_Habu', r'7,000'), ('Medinet_Habu', r'Battle of the Delta'),
        ('Via_Claudia', r'15 BC'), ('Via_Claudia', r'Drusus'), ('Via_Claudia', r'46|47'),
        ('Via_Claudia', r'Reschen|Resia'), ('Via_Claudia', r'milestone'), ('Via_Claudia', r'Raeti|Noricum'),
        ('Via_Claudia', r'Augsburg|Augusta Vindelicorum'), ('Via_Claudia', r'wheeled|wagon|pack'),
        ('Roman_Warm_Period', r'glacier|Alp'),
        ('English_wine', r'Northamptonshire'), ('English_wine', r'Domesday'), ('English_wine', r'Mass|monaster'),
        ('English_wine', r'Bordeaux|Gascon|Aquitaine'), ('English_wine', r'warm'),
        ('Brattahl', r'1961'), ('Brattahl', r'144'), ('Brattahl', r'Kujataa|2017'), ('Brattahl', r'15th|fifteenth'),
        ('Brattahl', r'best'), ('Brattahl', r'steep'), ('Brattahl', r'school'), ('Brattahl', r'first church|Americas'),
        ('L_Anse', r'eight'), ('L_Anse', r'800'), ('L_Anse', r'1021'), ('L_Anse', r'993'), ('L_Anse', r'1978'),
        ('L_Anse', r'undisputed|only'), ('L_Anse', r'base camp|boat repair|repair'), ('L_Anse', r'sod'),
        ('L_Anse', r'iron'), ('L_Anse', r'solar|cosmic'),
        ('River_Thames', r'Charles II'), ('River_Thames', r'two months'),
        ('Hunters_in_the_Snow', r'1565'), ('Hunters_in_the_Snow', r'five'), ('Hunters_in_the_Snow', r'fox'),
        ('Hunters_in_the_Snow', r'1564|harsh'), ('Hunters_in_the_Snow', r'mill'), ('Hunters_in_the_Snow', r'crow'),
        ('Hunters_in_the_Snow', r'Kunsthistorisches'), ('Hunters_in_the_Snow', r'dog'),
        ('Hunters_in_the_Snow', r'Little Ice Age'),
        ('Ice_palace', r'1739|1740'), ('Ice_palace', r'Eropkin|Yeropkin'), ('Ice_palace', r'Krafft'),
        ('Ice_palace', r'Ottoman|Turk'), ('Ice_palace', r'elephant'), ('Ice_palace', r'cannon'),
        ('Ice_palace', r'bed'), ('Ice_palace', r'wedding'), ('Ice_palace', r'water'), ('Ice_palace', r'Neva'),
        ('Ice_palace', r'tree|bird'), ('Anna_of_Russia', r'1740'), ('Georg_Wolfgang_Krafft', r'Ice'),
        ('Ice_House', r'Ice'),
        ('Summit_Camp', r'1989'), ('Summit_Camp', r'3,216'), ('Summit_Camp', r'year-round'),
        ('Summit_Camp', r'observ'), ('Greenland_Ice_Sheet_Project', r'July 1, 1993'),
        ('Greenland_Ice_Sheet_Project', r'Crete'), ('Greenland_Ice_Sheet_Project', r'years|110,000|100,000'),
        ('1257_Samalas', r'Crete'),
        ('University_of_Hohenheim', r'1818'), ('University_of_Hohenheim', r'18 students|eighteen'),
        ('University_of_Hohenheim', r'Schwerz'), ('University_of_Hohenheim', r'three|3 '),
        ('University_of_Hohenheim', r'oldest'), ('University_of_Hohenheim', r'Tambora|famine|Summer'),
        ('Cannstatter', r'1818'), ('William_I_of_W', r'Hohenheim|famine|1816'),
        ('Rh_ne_Glacier', r'1,300|1300'), ('Rh_ne_Glacier', r'60'), ('Rh_ne_Glacier', r'Furka'),
        ('Rh_ne_Glacier', r'19th|nineteenth|observ'),
        ('Retreat_of_glaciers', r'1940'), ('Retreat_of_glaciers', r'1980'), ('Retreat_of_glaciers', r'black carbon|soot'),
        ('World_Glacier_Monitoring', r'Zurich'), ('World_Glacier_Monitoring', r'1986'),
    ],
    'stories': [
        ('African_humid', r'Barth'), ('African_humid', r'Hassanein'), ('African_humid', r'Nile Valley'),
        ('African_humid', r'pollen'), ('African_humid', r'precession'), ('African_humid', r'6,000|5,000'),
        ('Cave_of_Swimmers', r'1933'), ('Cave_of_Swimmers', r'footnote'), ('Cave_of_Swimmers', r'Nun|dead'),
        ('4_2_kiloyear', r'Amorite'), ('4_2_kiloyear', r'180'), ('4_2_kiloyear', r'Akkad'),
        ('4_2_kiloyear', r'2150'), ('4_2_kiloyear', r'Indus|southeast'), ('Tell_Leilan', r'abandon|2200'),
        ('Ankhtifi', r'hunger'), ('Ankhtifi', r'Mo.alla|Moalla'), ('Ankhtifi', r'Hierakonpolis|Edfu'),
        ('Meghalayan', r'2018'), ('Meghalayan', r'Mawmluh'), ('Meghalayan', r'Ganges|Yangtze|Indus'),
        ('Meghalayan', r'criticis|critic|debate'), ('4_2_kiloyear', r'Meghalayan'),
        ('Tempest_Stele', r'torch'), ('Tempest_Stele', r'papyrus'), ('Tempest_Stele', r'silver'),
        ('Tempest_Stele', r'Thera'), ('Tempest_Stele', r'1550|Ahmose'),
        ('Minoan_eruption', r'1627'), ('Minoan_eruption', r'century'), ('Minoan_eruption', r'2018|IntCal'),
        ('Minoan_eruption', r'Greenland|ice core'), ('Minoan_eruption', r'Egypt'),
        ('Ugarit', r'severe hunger'), ('Ugarit', r'seven ships'), ('Ugarit', r'threshing'),
        ('Ugarit', r'Hatti|Lukka'), ('Ugarit', r'Ammurapi'), ('Merneptah', r'Ugarit|grain'),
        ('Late_Bronze_Age', r'1198'), ('Late_Bronze_Age', r'juniper'), ('Late_Bronze_Age', r'storm'),
        ('Late_Bronze_Age', r'Hittite'),
        ('Columella', r'Saserna'), ('columella_1_1', r'Saserna'), ('columella_1_1', r'clement'),
        ('columella_1_1', r'astronom'), ('Roman_Warm_Period', r'2019|regional|global'),
        ('Schnidejoch', r'2003'), ('Schnidejoch', r'400'), ('Schnidejoch', r'bow'), ('Schnidejoch', r'2,756|2756'),
        ('Schnidejoch', r'Roman'), ('Schnidejoch', r'six|millennia'),
        ('Climate_of_ancient_Rome', r'Ptolemy'), ('Climate_of_ancient_Rome', r'155'),
        ('Climate_of_ancient_Rome', r'controversy'),
        ('Volcanic_winter_of_536', r'brightness'), ('Volcanic_winter_of_536', r'Cassiodorus'),
        ('Volcanic_winter_of_536', r'shadow'), ('Volcanic_winter_of_536', r'without heat'),
        ('Volcanic_winter_of_536', r'apples|grapes'), ('Volcanic_winter_of_536', r'famine'),
        ('Volcanic_winter_of_536', r'failure of bread'), ('Volcanic_winter_of_536', r'Belfast|542'),
        ('Volcanic_winter_of_536', r'Greenland|Antarctic'), ('Late_Antique_Little_Ice_Age', r'2016|coined'),
        ('Late_Antique_Little_Ice_Age', r'plague|migration'), ('Cassiodorus', r'praetorian|prefect'),
        ('Procopius', r'Vandal|Africa'),
        ('Greenland', r'favourable|favorable'), ('Eastern_Settlement', r'985'), ('Eastern_Settlement', r'4,000|4000'),
        ('Medieval_Warm_Period', r'950'), ('Medieval_Warm_Period', r'global|uniform'),
        ('Andrew_Ellicott_Douglass', r'HH-39'), ('Andrew_Ellicott_Douglass', r'June 22, 1929|22 June 1929'),
        ('Andrew_Ellicott_Douglass', r'Mesa Verde'), ('Mesa_Verde', r'1285'), ('Andrew_Ellicott_Douglass', r'astronom'),
        ('1257_Samalas', r'15,000|20,000'), ('1257_Samalas', r'Matthew Paris'), ('1257_Samalas', r'Germany|Holland'),
        ('1257_Samalas', r'1990s'), ('1257_Samalas', r'Babad Lombok'), ('1257_Samalas', r'Pamatan'),
        ('1257_Samalas', r'1980'), ('1257_Samalas', r'1988'), ('1257_Samalas', r'2013'), ('1257_Samalas', r'August'),
        ('1257_Samalas', r'barons|magnates|Henry III'),
        ('Hvalsey', r'1408'), ('Hvalsey', r'Iceland'), ('Eastern_Settlement', r'seal|marine'),
        ('Little_Ice_Age', r'Fiesch|1678'), ('physorg_fiesch', r'1678'), ('physorg_fiesch', r'pope'),
        ('Little_Ice_Age', r'villages'), ('Aletsch', r'3.2|km'),
        ('Laki', r'eight months'), ('Laki', r'20'), ('Laki', r'clouded moon'), ('Benjamin_Franklin', r'Laki'),
        ('Benjamin_Franklin', r'Paris|France'),
        ('Year_Without_a_Summer', r'Venetz'), ('Year_Without_a_Summer', r'forty|40'), ('Year_Without_a_Summer', r'June'),
        ('Year_Without_a_Summer', r'Drais'), ('Year_Without_a_Summer', r'tunnel|drain'),
        ('Karl_Drais', r'12 June 1817|June 12, 1817'), ('Karl_Drais', r'7 km|kilomet'), ('Karl_Drais', r'hour'),
        ('Karl_Drais', r'forest'), ('Dandy_horse', r'horses'),
        ('River_Thames', r'elephant'), ('River_Thames', r'1831'), ('River_Thames', r'embank'),
        ('River_Thames', r'four days'), ('Little_Ice_Age', r'19th century|1850'),
        ('Eunice_Newton_Foote', r'many times'), ('Eunice_Newton_Foote', r'higher temperature'),
        ('Eunice_Newton_Foote', r'Albany|August'), ('Eunice_Newton_Foote', r'Joseph Henry'),
        ('Guy_Stewart_Callendar', r'coal|fossil'), ('Guy_Stewart_Callendar', r'stations|147'),
        ('Guy_Stewart_Callendar', r'deadly glaciers'), ('Guy_Stewart_Callendar', r'coincidence'),
        ('Tassili', r'15,000'), ('Tassili', r'antelopes and crocodiles'), ('Tassili', r'unpredictable climate'),
        ('Tassili', r'complete desertification'), ('Tassili', r'chariots'), ('Tassili', r'Camel \(1000 BCE'),
        ('Tassili', r'caravans'), ('Tassili', r'reconstructed'), ('Tassili', r'damaging paintings'),
        ('Mer_de_Glace_ice_cave', r'every year'), ('Mer_de_Glace_ice_cave', r'1863'), ('Mer_de_Glace_ice_cave', r'1872'),
        ('Mer_de_Glace_ice_cave', r'1946'), ('Mer_de_Glace_ice_cave', r'forty years'), ('Mer_de_Glace_ice_cave', r'1983'),
        ('Mer_de_Glace_ice_cave', r'hundred metres'), ('Mer_de_Glace_ice_cave', r'580 steps'),
        ('Mer_de_Glace_ice_cave', r'Montenvers'), ('Mer_de_Glace_ice_cave', r'Glacier des Bois'),
    ],
}


def load(sub):
    out = []
    for f in sorted(os.listdir(SRC)):
        if sub.lower() in f.lower():
            out.append((f, re.sub(r'\s+', ' ', open(os.path.join(SRC, f), encoding='utf-8', errors='replace').read())))
    return out


def main(argv):
    groups = argv or sorted(CHECKS)
    for g in groups:
        print('#####', g)
        for sub, rx in CHECKS[g]:
            hit = None
            for f, t in load(sub):
                m = re.search(rx, t, re.I)
                if m:
                    a, b = max(0, m.start() - W), m.end() + W
                    hit = '[%s] ...%s...' % (f, t[a:b])
                    break
            print('%-28s %-24s %s' % (sub[:28], rx[:24], (hit or 'MISSING').encode('ascii', 'replace').decode()))


if __name__ == '__main__':
    main(sys.argv[1:])
