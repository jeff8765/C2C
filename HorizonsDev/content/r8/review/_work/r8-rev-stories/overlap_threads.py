"""Read-only: search the GameText of every staged round-8 thread / destiny batch (staging\C?, D?, X?, J?, W?) for the
episodes the story batches ZD ZE ZF ZG tell. Usage: python overlap_threads.py  (prints hits; edit STORIES when a
story is replaced)."""
import os, re, glob

S = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\staging"
STORIES = {
    "ZD_E01_GAMES_AGAINST_HUNGER": r"Lydian|knucklebone|eighteen years of famine",
    "ZD_E01_WALL_IN_A_CRATE": r"Varro|Murena|Comitium|cut out of brick",
    "ZD_E01_NOISE_OF_THE_BATHS": r"Seneca|Lucilius|hair-plucker",
    "ZD_E02_FOOLS_ARE_MY_LIVING": r"Xenophon|Syracus|lives on the fools",
    "ZD_E02_BOY_WHO_WEPT": r"Thucydides|Herodotus.{0,80}Olympia",
    "ZD_E03_THREE_PURSES": r"Buerse|Beurze|Beurs|three purses",
    "ZD_E04_ECLIPSE_FIRST": r"Eclipse first|rest nowhere|O'Kelly|racehorse Eclipse",
    "ZD_E04_LAUNDRY_LIST": r"Senefelder|laundry|washerwoman",
    "ZD_E04_PAINTING_AND_CARPENTRY": r"Ben Jonson|Expostulation|soul of masque",
    "ZD_E05_CHERRY_TREE": r"cherry tree|Goddard",
    "ZD_E05_ROYAL_DIP": r"Weymouth|Fanny Burney|bathing machine",
    "ZD_E06_TENNIS_ON_A_SCREEN": r"Tennis for Two|Higinbotham",
    "ZD_E06_ROLLER_COASTER_SCREEN": r"This Is Cinerama|roller coaster|pop-eyed",
    "ZD_E07_SIGNED_WITH_A_FORMULA": r"Belamy|Christie",
    "ZD_E08_SEALED_UNTIL_8113": r"Crypt of Civilization|Oglethorpe|8113",
    "ZE_E00_WATER_POURER": r"Djehutihotep|wet sand",
    "ZE_E01_SMOKE_COLUMN": r"Avtinas|incense makers",
    "ZE_E01_FIRE_AND_VINEGAR": r"vinegar|Hannibal",
    "ZE_E02_SUN_FIRE": r"Vesta|Olympic flame",
    "ZE_E03_BURNING_KITE": r"Kim Yu|Bidam|Silla",
    "ZE_E04_SECRET_DOUBLET": r"Dollond|Chester Moor Hall|achromatic doublet",
    "ZE_E04_GONESSE_MONSTER": r"Gonesse|Robert brothers|Jacques Charles",
    "ZE_E04_REBECCA_GATES": r"Rebecca|tollgates",
    "ZE_E05_DRAKES_FOLLY": r"Titusville|Edwin Drake|Drake's Folly",
    "ZE_E06_NOT_AT_OPENING": r"Sogo|Shima Hideo|Tokaido",
    "ZE_E06_AIRBOAT_TICKET": r"Airboat|Jannus|Pheil",
    "ZE_E08_LIFE_ON_EARTH": r"search for life on Earth|Galileo.{0,60}Earth",
    "ZE_E08_NANOCAR_RACE": r"nanocar|molecule car|Nanocar",
    "ZE_E08_NEVER_EMPTY": r"Expedition 1|uninterrupted human presence|2 November 2000",
    "ZE_E09_ARTISTS_CRATERS": r"Mercury.{0,80}crater|crater.{0,40}Bach",
    "ZF_E01_WALK_THE_WALL": r"Urshanabi|wall of Uruk",
    "ZF_E01_OUT_OF_MY_SUNLIGHT": r"Diogenes",
    "ZF_E02_NICOMEDIA_FIRE": r"Nicomedia|Pliny the Younger",
    "ZF_E02_BLANK_TABLET": r"Demaratus|Gorgo|wax tablet",
    "ZF_E03_LETTER_SENT_BACK": r"Rossignol|Realmont",
    "ZF_E03_THIRTY_DAYS": r"Ragusa|Dubrovnik|trentino|Mrkan",
    "ZF_E04_ENVOY_REFUSED": r"Macartney|Qianlong",
    "ZF_E04_EMPTY_STAR": r"Palmanova",
    "ZF_E04_THURSDAY_DEBATES": r"Ibadat|Fatehpur",
    "ZF_E06_CALLING_ALL_STATIONS": r"Jack Binns|CQD|RMS Republic|Republic.{0,30}1909",
    "ZF_E08_ALPINE_RULE": r"Toerbel|Torbel|Ostrom",
    "ZF_E08_BROKEN_IN_AN_HOUR": r"SIKE|isogeny",
    "ZF_E08_NOT_ONE_PICTURE": r"Manod|caves and cellars|not one picture",
    "ZF_E09_SHORT_NOTICE": r"Siding Spring",
    "ZF_E10_LIFE_ON_MARS": r"Martians are only microbes|belongs to the Martians",
    "ZG_E01_GIRAFFE_PARADE": r"Callixen|Ptolemy II.{0,80}procession|grand procession",
    "ZG_E02_PRINCE_PLANTED": r"Lysander|Cyrus the Younger|Sardis",
    "ZG_E02_FALLEN_HALL": r"Simonides|Scopas",
    "ZG_E03_RAIN_VESSEL": r"Munjong|Cheugugi|rain gauge",
    "ZG_E04_LAST_HERD": r"Pere David|milu|Woburn|Nanyuan",
    "ZG_E04_OAKS_FOR_THE_FLEET": r"Visings",
    "ZG_E04_AJAX": r"Harington|Ajax|jakes",
    "ZG_E04_HANNAH_MILLS": r"Hannah Mills|York Retreat|the Retreat|Tuke",
    "ZG_E04_GLASS_CYLINDERS": r"Eunice|Foote\b",
    "ZG_E05_PUFFING_BILLY": r"Puffing Billy|Hubert Cecil Booth|Booth's",
    "ZG_E05_TALKING_CURE": r"Anna O\.|Pappenheim|talking cure|Breuer",
    "ZG_E06_FROZEN_STALLION": r"Frozen Zoo|cloned Przewalski|Przewalski",
    "ZG_E06_LEAVE_THE_ROOM": r"\bELIZA\b|Weizenbaum",
    "ZG_E07_OVERNIGHT_FLUENT": r"neural machine translation|Google Translate|translation service",
    "ZG_E08_BALLOON_GROUNDED": r"SCoPEx|Esrange|Saami Council",
    "ZG_E08_MUSHROOM_TOWER": r"Hy-Fi|MoMA PS1|mycelium brick",
    "ZG_E08_MEMORY_CODE": r"memory prosthesis|Wake Forest|hippocampal prosthe",
    "ZG_E09_COOL_SWAMPS": r"swamp tortoise",
}
SKIP = {"ZD", "ZE", "ZF", "ZG", "ZA", "ZB", "ZC"}
R8OTHER = {"DA","FA","FB","FC","JA","MA","MB","MC","MD","MS","MU","NS","NT","NV","VA","VB","VP","WA","WC","WI","WT","XA","YE","YP","YS"}
r8dirs = [d for d in sorted(os.listdir(S)) if re.fullmatch(r"C[A-Z]|D[SVGCKF]", d) or d in R8OTHER]
seen = []
for d in r8dirs:
    for p in glob.glob(os.path.join(S, d, "XML", "GameText", "**", "*.xml"), recursive=True):
        seen.append(d)
        raw = open(p, encoding="utf-8", errors="replace").read()
        raw = re.sub(r"<!--.*?-->", lambda m: " " * len(m.group(0)), raw, flags=re.S)
        for k, v in re.findall(r"<Tag>(.*?)</Tag>\s*<English>(.*?)</English>", raw, re.S):
            for story, pat in STORIES.items():
                m = re.search(pat, v)
                if m:
                    i = m.start()
                    print("%-36s %-4s %-48s ...%s..." % (story, d, k[:48], v[max(0, i - 90):i + 110].replace("\n", " ")))
print("batches with GameText:", sorted(set(seen)))
