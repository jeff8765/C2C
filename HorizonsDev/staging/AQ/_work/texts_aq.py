# -*- coding: utf-8 -*-
# Civilopedia texts for batch AQ (ASCII only, 120-200 words each). Sources for every claim: notes_AQ.md section 3.
# Revised after the round-6 fact-check (staging\review_parts\R6_facts_AQ.md); item numbers in notes_AQ.md section 6.

LEADER_PEDIA = {
    'TAMAR': (
        "Tamar ruled Georgia at the height of its medieval power. Her father, George III, crowned her co-ruler in 1178, "
        "and from his death in 1184 until her own in 1213 she reigned alone, with the title mepe, the word for a "
        "reigning king; her coins call her king of kings and queen of queens. The great lords tried to bind her to a "
        "council of their own; she outmanoeuvred them, divorced her first husband, the Russian prince Yuri Bogolyubsky, "
        "when he proved unruly, and married the Alan prince David Soslan. Her armies under David Soslan and the brothers "
        "Zakaria and Ivane Mkhargrdzeli won at Shamkor in 1195 and at Basiani in 1202 or 1203, and in 1204 Georgian "
        "troops helped the Komnenos princes Alexios and David, raised at her court, found the Empire of Trebizond. The "
        "cave monastery of Vardzia, begun by her father, was completed under her, and a fresco there still shows her "
        "beside him; Shota Rustaveli dedicated to her The Knight in the Panther's Skin, the national epic. Her "
        "chroniclers praised her because no one was put to death or maimed in her reign. The Georgian church venerates "
        "her as Saint Tamar."),
    'MATTHIAS': (
        "Matthias Corvinus, born in Kolozsvar in 1443, was the younger son of John Hunyadi, the general who had broken "
        "the Ottoman siege of Belgrade. In January 1458, aged fourteen, he was elected king of Hungary while still a "
        "prisoner in Prague, and he had to buy the Holy Crown back from the emperor Frederick III before he could be "
        "crowned in 1464. To free himself from the great lords he raised taxes without precedent and paid a standing "
        "professional army, later called the Black Army, with which he took Jajce from the Ottomans, was elected king of "
        "Bohemia by the Catholic estates in 1469 and won Moravia, Silesia and Lusatia, and in 1485 entered Vienna, where "
        "he died in 1490. His court at Buda and Visegrad was one of the first Renaissance courts outside Italy: Italian "
        "humanists, builders and sculptors, and a library, the Bibliotheca Corviniana, of perhaps two thousand volumes, "
        "many richly illuminated, of which about two hundred survive. The heavy taxes were resented in his lifetime, but "
        "folk tales remember him as Matthias the Just, a king who wandered in disguise to punish greedy officials."),
    'DANDOLO': (
        "Enrico Dandolo was already very old, in his eighties by the traditional reckoning, and had been blind for many "
        "years when he was elected doge of Venice in 1192. He reformed the city's laws and introduced the silver grosso, "
        "a coin that became a standard of Mediterranean trade. In 1201 Venice contracted to build and man a fleet for "
        "the Fourth Crusade, but the crusaders arrived with far too little money. Dandolo proposed that they pay in "
        "service: in 1202 the fleet took Zara, a Christian city of the king of Hungary, and Pope Innocent III "
        "excommunicated the attackers. The fleet then sailed to Constantinople to set the exiled prince Alexios on the "
        "Byzantine throne. During the assault of July 1203 the old doge stood in the prow of his galley under the "
        "banner of Saint Mark and shamed his captains into landing. In April 1204 the crusaders stormed and sacked the "
        "city. Venice took three eighths of the empire, with harbours and islands that became the core of its maritime "
        "state, and Dandolo died in Constantinople in 1205. He was buried in Hagia Sophia."),
    'ATTILA': (
        "Attila ruled the Huns from about 434, at first jointly with his brother Bleda and alone from about 445. Their "
        "empire, centred on the Hungarian plain, held Goths, Gepids, Alans and many other peoples under Hunnic lords, and "
        "lived on war and tribute. In 441-443 and again in 447 Attila broke the Danube frontier, sacked Naissus, "
        "Viminacium and Sirmium, and forced Constantinople to pay six thousand pounds of gold in arrears and over two "
        "thousand pounds a year. The historian Priscus, who visited his court in 449, saw a wooden palace and a king who "
        "ate from a wooden plate while his guests used silver; Jordanes, drawing on him, called Attila restrained in "
        "action and gracious to suppliants. In 451 he invaded Gaul and was checked by Aetius and the Visigoths on the "
        "Catalaunian Plains; in 452 he destroyed Aquileia and withdrew from Italy after meeting an embassy led by Pope "
        "Leo I. He died in 453 on the night of his wedding. Within a year his sons had lost the empire at the river "
        "Nedao. Later Christian writers called him the Scourge of God."),
    'LAUTARO': (
        "Lautaro, in Mapudungun Leftraru, swift hawk as it is usually translated (the traru is the caracara, a hawk-like "
        "bird), was born about 1534, probably in the lands near the Itata and Biobio rivers. Captured by the Spaniards as "
        "a boy of about eleven, he served the conquistador Pedro de Valdivia as a page and groom, learned to ride, and "
        "watched how the Spanish fought and how their horses could be killed. Around 1552 he escaped to his people and "
        "became a war leader beside the toqui Caupolican. On 25 December 1553 Lautaro's warriors destroyed Valdivia's "
        "column at Tucapel; the governor was taken and killed. In February 1554 he routed Francisco de Villagra at "
        "Marihuenu, and the next year he burned the rebuilt city of Concepcion. He gave the Mapuche their first cavalry, "
        "drilled his men in disciplined squadrons that relieved one another in turn, and chose his ground with care. In "
        "1556 he marched north towards Santiago, but at dawn at the end of April 1557 Villagra surprised his camp on the "
        "Mataquito and Lautaro fell in the first fighting, aged about twenty-three. Alonso de Ercilla, who fought "
        "against his people, made him a hero of the epic La Araucana."),
    'TECUMSEH': (
        "Tecumseh, whose name refers to a shooting star or a panther crossing the sky, was born about 1768 in the Shawnee "
        "country of southern Ohio. His father fell at Point Pleasant in 1774, and he grew up in the long war "
        "for the Ohio valley, fighting at Fallen Timbers in 1794 and refusing to sign the Treaty of Greenville that "
        "followed. From 1805 his brother Tenskwatawa, the Prophet, preached a return to Native ways, and in 1808 the "
        "brothers founded Prophetstown on the Wabash. Tecumseh turned the revival into a political cause: Indian land "
        "belonged to all the nations in common, so no single chief could sell it. He said so to Governor William Henry "
        "Harrison's face at Vincennes in 1810 after the Treaty of Fort Wayne, and travelled from the Great Lakes to the "
        "Creek towns of the south to build an alliance. While he was away Harrison destroyed Prophetstown at Tippecanoe "
        "in 1811. In the War of 1812 Tecumseh joined the British, helped take Detroit, and was killed at the Battle of the "
        "Thames in Upper Canada on 5 October 1813."),
    'TOUSSAINT': (
        "Toussaint Louverture was born into slavery about 1743 on the Breda plantation near Cap-Francais in French "
        "Saint-Domingue. Freed by 1776, he was a coachman and leased a small coffee farm worked by enslaved labourers, "
        "like many free people of colour in the colony. When the great slave uprising began in August 1791 he rose as a "
        "commander, fought for a time for Spain, and in 1794, after the French Republic abolished slavery, brought his "
        "army over to France. He drove out the British, defeated his rival Andre Rigaud and in 1801 entered Santo "
        "Domingo, ceded to France in 1795 but still Spanish-run. His constitution of 1801 declared slavery abolished "
        "forever and named him governor for life; he also bound the freed labourers to the "
        "plantations. In 1802 Napoleon sent an army under Leclerc to restore French rule. Toussaint was lured to a "
        "meeting, seized and shipped to France, and died a prisoner at Fort de Joux in April 1803. He is said to have "
        "told his captors that they had cut down only the trunk of the tree of liberty of the Black people, which would "
        "grow back from its roots, for they were many and deep."),
    'BOLIVAR': (
        "Simon Bolivar was born in Caracas in 1783 into a rich Creole family. Orphaned young and widowed early, he found "
        "his cause in the collapse of Spanish rule after 1808. His Admirable Campaign of 1813 retook Caracas and earned "
        "him the title Liberator, but the republic fell, and in exile in Jamaica and Haiti he rebuilt his cause; the "
        "Haitian president Alexandre Petion gave him arms on condition that he free the enslaved. In 1819 he led an army "
        "across the flooded llanos and over the Andes and won at Boyaca, and the Congress of Angostura proclaimed the "
        "Republic of Colombia, which historians call Gran Colombia. Carabobo decided the war in Venezuela in 1821; his "
        "lieutenant Sucre won Pichincha in 1822 and Ayacucho in 1824, and Bolivia took its name from him. Bolivar dreamed "
        "of a league of the American republics and called a congress at Panama in 1826, but regional quarrels tore his "
        "state apart. His dictatorship of 1828 brought an attempt on his life. He resigned in 1830 and died, most likely "
        "of tuberculosis, at Santa Marta that December, as Venezuela and Ecuador broke away."),
}

CIV_PEDIA = {
    'GEORGIA': (
        "Georgia lies between the Greater and Lesser Caucasus, where the ancient kingdoms of Colchis on the Black Sea and "
        "Iberia, or Kartli, in the east grew rich on gold, wine and trade. Traces of wine in clay jars found south of "
        "Tbilisi are about eight thousand years old. Kartli accepted Christianity in the fourth century through the "
        "preaching of Saint Nino, and by the fifth century the Georgians wrote their language in their own alphabet. "
        "Bagrat III united the Georgian lands in 1008, and David IV, called the Builder, beat the Seljuks at Didgori in "
        "1121 and made Tbilisi his capital. Under Tamar the kingdom stretched from the Black Sea towards the Caspian and "
        "lived a golden age of churches, monasteries, frescoes and poetry. Mongol invasions in the thirteenth century and "
        "Timur's in the fourteenth broke that power, and after 1490 the realm split into the kingdoms of Kartli, Kakheti "
        "and Imereti and several principalities, squeezed between Ottoman Turkey and Safavid Persia. Russia annexed "
        "eastern Georgia in 1801. Georgia regained its independence in 1918, lost it in 1921, and won it again in 1991."),
    'HUNGARY': (
        "The Magyars, a people speaking a Finno-Ugric language, crossed the Carpathians into the plain of the Danube about "
        "895 under Arpad. For two generations their horsemen raided deep into Europe, until the German king Otto I broke "
        "them on the Lechfeld in 955. Arpad's descendant Stephen was crowned king in the year 1000 and made Hungary a "
        "Christian kingdom; the Holy Crown that bears his name became the symbol of the state itself. The kingdom, joined "
        "with Croatia from 1102, survived the Mongol invasion of 1241, and under the Angevin kings and Matthias Corvinus "
        "became a power of central Europe, rich in gold and silver from its mountain mines. The Ottoman victory at Mohacs "
        "in 1526 and the fall of Buda in 1541 split the land among the Habsburgs, the Ottomans and the princes of "
        "Transylvania for a century and a half. Reunited under the Habsburgs, Hungary rose in revolution in 1848, won "
        "equal partnership in Austria-Hungary in 1867, and lost more than two thirds of its territory after the First "
        "World War."),
    'VENICE': (
        "Venice grew from refugee settlements on the islands of a lagoon at the head of the Adriatic, where mainlanders "
        "fled the invasions of the fifth and sixth centuries. Nominally Byzantine, it governed itself under an elected "
        "doge, and in 828 Venetian merchants brought the relics of Saint Mark from Alexandria; the saint's winged lion "
        "became the city's sign. Trading privileges won from Byzantium in 1082, and the spoils of the Fourth Crusade in "
        "1204, built a maritime state of harbours and islands from Dalmatia to Crete that Venetians called the Stato da "
        "Mar. Its galleys were built in the state Arsenal, one of the largest workshops of preindustrial Europe. The "
        "Great Council was closed to new families in 1297, and the Most Serene Republic was ruled for five centuries by a "
        "patrician oligarchy famous for its stability and its secrecy. In the fifteenth century Venice conquered a "
        "mainland domain from Friuli to Bergamo. It fought the Ottomans for three hundred years, losing Cyprus and "
        "Crete, and ended in 1797, when the last doge abdicated before Napoleon's army."),
    'HUNS': (
        "The Huns first appear in Roman writing about 370, when they crossed the Don, broke the Alans and the Gothic "
        "kingdom of Ermanaric, and drove tens of thousands of Goths to seek refuge across the Danube. Their origins were "
        "long debated; ancient DNA now links part of their elite to the Xiongnu of the Chinese frontier, though the Huns "
        "were a people of mixed origins, and only a few names survive of their language. They fought as mounted archers "
        "with powerful composite bows stiffened with bone, and by the 420s their kings ruled from the Hungarian plain "
        "over Goths, Gepids, Alans, Sciri and other peoples, whose warriors made up much of their armies. Under Rua and "
        "then Attila they took gold from the Eastern Roman Empire as tribute and served the Western one for pay. "
        "Archaeologists know them through large bronze cauldrons, gold diadems set with garnets and a custom of binding "
        "infants' heads that spread among many peoples under their rule. Roman writers such as Ammianus Marcellinus "
        "described them with fear and contempt; Priscus, who met them, saw a court of many languages. Their power broke "
        "at the river Nedao in 454, a year after Attila's death."),
    'MAPUCHE': (
        "The Mapuche, the people of the land, live in the south of present-day Chile and the neighbouring part of "
        "Argentina. They were farmers of maize, potatoes and quinoa, herders of llamas and later of sheep and horses, "
        "living in scattered houses called ruka in kin groups, lof, each led by a lonko; in war the lof joined into larger "
        "alliances that chose a war leader, the toqui. Their spiritual life centres on the machi, healers who play the "
        "kultrun drum and climb the carved step-pole called the rewe, and on the great communal prayer, the nguillatun. "
        "The Inca advance stopped in central Chile, between the Maipo and the Maule. The Spaniards founded towns south "
        "of the Biobio after 1550, but the Mapuche rising of 1598 destroyed seven of them, and in 1641 the parliament of "
        "Quilin recognised the Biobio as the frontier of Mapuche land. For over two centuries the Mapuche traded and "
        "treated with Spain as an independent people, famous for their silverwork and their horsemen. Between 1861 and "
        "1885 Chile and Argentina conquered the Mapuche country, Wallmapu, and the pampas. Today the Mapuche are the "
        "largest Indigenous people of Chile, and Mapudungun is still spoken."),
    'SHAWNEE': (
        "The Shawnee are an Algonquian-speaking people of the Ohio valley. They lived in five divisions, Chalahgawtha, "
        "Hathawekela, Mekoche, Pekowi and Kispoko, each with its own duties for the whole nation: by tradition the "
        "Chalahgawtha and Hathawekela supplied its political leaders, the Mekoche its healers and counsellors, the "
        "Pekowi its ritual leaders and the Kispoko its war leaders. Their towns were often named after the division "
        "that lived there; the names Chillicothe and Piqua come from two of them. Wars of the seventeenth century "
        "scattered them as far as South Carolina, Alabama, Pennsylvania and Illinois, which gave them a reputation as "
        "travellers and go-betweens. By the 1750s most had gathered again north of the Ohio river, where they farmed "
        "maize, beans and squash and hunted across Kentucky. For sixty years they defended that country against the "
        "advance of colonial and American settlers: at Point Pleasant in 1774, in the defeat of Arthur St. Clair's army "
        "in 1791 under Blue Jacket and Little Turtle, at Fallen Timbers in 1794, and in Tecumseh's confederacy. In the "
        "1830s the United States removed the Ohio Shawnee to Kansas and Indian Territory, where the three federally "
        "recognised Shawnee tribes live today."),
    'HAITI': (
        "The Taino called their island Ayiti, land of high mountains. Spain colonised it after 1492, and in 1697 France "
        "gained its western third, which as Saint-Domingue became the richest colony in the world, producing sugar, "
        "coffee, indigo and cotton with the forced labour of some half a million enslaved Africans. In August 1791 the "
        "enslaved of the northern plain rose in revolt. Over twelve years of war they won their freedom, held off Spanish "
        "and British invaders under Toussaint Louverture, and defeated Napoleon's army at Vertieres in November 1803. On "
        "1 January 1804 Jean-Jacques Dessalines declared the independence of Haiti, the first nation founded by people "
        "who had freed themselves from slavery and the second independent country of the Americas. The young state was "
        "shunned by the slave-holding powers, and in 1825 France forced it to pay a huge indemnity for its own "
        "recognition. Haiti in turn gave shelter and arms to Simon Bolivar. Its people built the Citadelle Laferriere on "
        "a mountain above Milot, and created a living culture of Kreyol language, Vodou, painting and music."),
    'GRAN_COLOMBIA': (
        "Gran Colombia is the name historians give to the Republic of Colombia of 1819 to 1831, the state created by "
        "Simon Bolivar from the former Spanish viceroyalty of New Granada. The Congress of Angostura proclaimed it in "
        "December 1819, after the victory of Boyaca had opened the way to Bogota, and the Congress of Cucuta gave it a "
        "constitution in 1821, with Bogota as capital, Bolivar as president and Francisco de Paula Santander governing "
        "as vice-president. At its height it joined the lands of present-day Colombia, Venezuela, Ecuador and Panama, "
        "and claimed lands now in Peru, Brazil and Guyana. It abolished the tribute paid by Indigenous people, passed a "
        "law of free birth for the children of the enslaved, and sent its armies south to finish the wars of "
        "independence in Peru. But the great distances, regional rivalries and the quarrel between Bolivar and "
        "Santander pulled it apart. Venezuela under Jose Antonio Paez and Ecuador under Juan Jose Flores seceded in "
        "1830, and the remaining Republic of New Granada later became today's Colombia. Colombia, Venezuela and Ecuador "
        "still fly flags of yellow, blue and red."),
}
