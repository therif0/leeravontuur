"""Frans › Lidwoorden en naamwoorden (F2, 0.67; werk/afgewerkt/frans/lidwoorden-naamwoorden.md). Zonder curses.

Zes onderwerpen uit nagekeken lijsten van kaartjes (inhoud/frans/, gemaakt met de woorden van de woordenlijst: het
geslacht komt altijd uit de lijst, het kind moet nooit raden):
- Le, la, un, une (`lw`, lidwoord.json): het bepaald en het onbepaald lidwoord, enkelvoud en meervoud;
- Du, de la, des (`dl`, deelaanduidend.json): het delend lidwoord; in het 6de ook pas de, beaucoup de en aimer le;
- Au, à la, du, de la (`sa`, samentrekking.json): à en de met le, la, l' en les;
- Petit, petite (`bn`, bijvoeglijk.json): de overeenkomst van het bijvoeglijk naamwoord (kiezen, in het 6de ook
  typen) en zijn plaats (vóór of ná het woord);
- À vélo, en été (`st`, structuren.json): vaste structuren (vervoer, tijd, avoir, het weer, plaats);
- De -e en de -s (`mk`, markeerders.json): de markeerders aanduiden in een zin (markeerders.py).
Altijd kiezen met één klik (behalve typen bij Petit, petite en aanduiden bij De -e en de -s); elke foute keuze is een denkfout met haar eigen uitleg.
"""

from ..kaart_les import met_les
from ..kaartjes import juiste
from . import lessen as L
from . import consignes as C
from . import taalniveau as T
from .kaartjes import FransKaartjes, invullen, met_lidwoord
from .markeerders import MARKEERDERS
from .woordenschat import DENKFOUTEN as DENKFOUTEN_WOORDEN

DENKFOUTEN = {
    "fr_lidwoord": "het verkeerde lidwoord (le en la verward: mannelijk of vrouwelijk)",
    "fr_lidwoord_l": "le of la voor een klinker of h (le école in plaats van l'école)",
    "fr_h_aspire": "l' voor een woord met een h die als medeklinker telt (l'hamster)",
    "fr_meervoud": "enkelvoud en meervoud verward (le chiens, un frites)",
    "fr_onbepaald": "un, une of des gekozen waar de of het staat",
    "fr_bepaald": "le, la, l' of les gekozen waar een staat",
    "fr_deel_bepaald": "le of la gekozen waar het een deel is (je mange le pain)",
    "fr_pas_de": "du, de la of des na pas of na een hoeveelheid (pas du pain)",
    "fr_pas_d": "de voor een klinker (pas de eau)",
    "fr_aimer": "du of de na aimer (j'aime du chocolat)",
    "fr_a_le": "à le in plaats van au (à l'école is wel juist)",
    "fr_a_les": "à les in plaats van aux",
    "fr_de_le": "de le in plaats van du",
    "fr_de_les": "de les in plaats van des",
    "fr_bn_vrouwelijk": "de -e van het vrouwelijk vergeten (une petit maison)",
    "fr_bn_mannelijk": "een -e bij een mannelijk woord (un petite chien)",
    "fr_bn_meervoud": "de -s van het meervoud vergeten (des chats noir)",
    "fr_bn_enkelvoud": "een -s bij een woord in het enkelvoud",
    "fr_bn_beide": "mannelijk/vrouwelijk én enkelvoud/meervoud verkeerd",
    "fr_bn_orange": "orange veranderd (oranges): het verandert nooit",
    "fr_bn_plaats_na": "het bijvoeglijk naamwoord vóór het woord gezet (une rouge voiture)",
    "fr_bn_plaats_voor": "petit, grand, beau, jeune of vieux ná het woord gezet (une maison petite)",
    "fr_letterlijk": "een vaste uitdrukking woord voor woord vertaald (avec le vélo)",
    "fr_vervoer_a": "en of au bij te voet, de fiets of het paard (en vélo)",
    "fr_vervoer_en": "à bij een auto, bus, trein … (à voiture)",
    "fr_seizoen": "au en en verward bij de seizoenen (en printemps, au été)",
    "fr_maand": "een lidwoord bij een maand (au mai)",
    "fr_tijd_a": "en of au bij een uur (en midi)",
    "fr_tijd_le": "een voorzetsel bij 's morgens, 's avonds, elke zaterdag (au matin)",
    "fr_avoir": "être bij leeftijd, honger, dorst, koud of pijn (je suis dix ans)",
    "fr_weer_fait": "il est of il a bij het weer (il est beau)",
    "fr_il_y_a": "il fait bij de zon of de wind (il fait du soleil)",
    "fr_uur": "il fait bij het uur (il fait huit heures)",
    "fr_land_stad": "à en en verward bij een land en een stad (à Belgique)",
}
DENKFOUTEN.update({c: DENKFOUTEN_WOORDEN[c] for c in DENKFOUTEN if c in DENKFOUTEN_WOORDEN})   # één omschrijving
TEKST = {
    "fr_lidwoord": "Bijna! Is het woord mannelijk of vrouwelijk? Dat bepaalt het lidwoord.",
    "fr_lidwoord_l": "Bijna! Kijk naar de eerste letter: begint het woord met een klinker of een h?",
    "fr_h_aspire": "Hamster is een uitzondering: die h telt als een medeklinker.",
    "fr_meervoud": "Kijk goed: staat het woord in het enkelvoud of in het meervoud?",
    "fr_onbepaald": "Er staat de of het: dan kies je le, la, l' of les.",
    "fr_bepaald": "Er staat een (of niets, bij een meervoud): dan kies je un, une of des.",
    "fr_deel_bepaald": "Het gaat over een deel of een hoeveelheid (wat brood, wat soep): gebruik du, de la, de l' of des.",
    "fr_pas_de": "Na pas (een ontkenning) en na een hoeveelheid (beaucoup, un verre …) wordt het gewoon de.",
    "fr_pas_d": "Bijna! Voor een klinker wordt de: d'.",
    "fr_aimer": "Na aimer, adorer en détester praat je over iets in het algemeen: dan zeg je le, la, l' of les.",
    "fr_a_le": "à + le kan niet: samen wordt dat au.",
    "fr_a_les": "à + les kan niet: samen wordt dat aux.",
    "fr_de_le": "de + le kan niet: samen wordt dat du.",
    "fr_de_les": "de + les kan niet: samen wordt dat des.",
    "fr_bn_vrouwelijk": "Het woord is vrouwelijk: dan krijgt het bijvoeglijk naamwoord meestal een -e.",
    "fr_bn_mannelijk": "Het woord is mannelijk: dan krijgt het bijvoeglijk naamwoord geen -e.",
    "fr_bn_meervoud": "Het woord staat in het meervoud: dan krijgt het bijvoeglijk naamwoord meestal een -s.",
    "fr_bn_enkelvoud": "Het woord staat in het enkelvoud: dan krijgt het bijvoeglijk naamwoord geen -s.",
    "fr_bn_beide": "Kijk naar twee dingen: is het woord mannelijk of vrouwelijk, en enkelvoud of meervoud?",
    "fr_bn_orange": "Orange is ook de naam van een vrucht: dat woord verandert nooit.",
    "fr_bn_plaats_na": "De meeste bijvoeglijke naamwoorden (zoals de kleuren) staan in het Frans ná het woord.",
    "fr_bn_plaats_voor": "Een paar korte woorden staan vóór het woord: petit, grand, beau, jeune en vieux.",
    "fr_letterlijk": "Dit is een vaste uitdrukking: je mag ze niet woord voor woord vertalen.",
    "fr_vervoer_a": "Zit je óp iets (een fiets, een paard) of ga je te voet? Dan zeg je à.",
    "fr_vervoer_en": "Zit je ín iets (een auto, een bus, een trein)? Dan zeg je en.",
    "fr_seizoen": "Bij de seizoenen kijk je naar de eerste letter: is het een klinker of niet?",
    "fr_maand": "Bij een maand gebruik je in het Frans geen lidwoord.",
    "fr_tijd_a": "Om … uur (ook om middernacht en om 12 uur 's middags): dan zeg je à.",
    "fr_tijd_le": "'s Morgens, 's avonds, elke zaterdag: dan gebruik je het lidwoord le.",
    "fr_avoir": "Je leeftijd, honger, dorst, koud en pijn ‘heb’ je in het Frans: met avoir (j'ai, tu as, il a).",
    "fr_weer_fait": "Over het weer zeg je il fait: il fait beau, il fait froid.",
    "fr_il_y_a": "De zon, de wind, de sneeuw: daarbij zeg je il y a (er is).",
    "fr_uur": "Hoe laat is het? Dan zeg je il est … heures.",
    "fr_land_stad": "Bij een stad zeg je à, bij een land zoals België of Frankrijk: en.",
}


class _Lidwoorden(FransKaartjes):
    denkfouten = DENKFOUTEN
    DENKFOUT_TEKST = TEKST

    def vul_aan(self, k):
        return f"Vul aan: {k['zin']}   ({k['zin_nl']})"

    def frans(self, k, v, taal):
        """Vul aan (#180): Normaal met de Nederlandse zin erbij (de zin zelf beslist het antwoord niet), Moeilijk
        alleen Frans."""
        if taal == T.MOEILIJK:
            return f"{C.fr('vul_aan')} {k['zin']}"
        return f"{C.fr('vul_aan')} {k['zin']}   ({k['zin_nl']})"


# ---- Le, la, un, une -------------------------------------------------------------------------------------------------
@met_les(**L.LIDWOORD)
class Lidwoord(_Lidwoorden):
    id = "frans.lidwoorden.lidwoord"
    naam = "Le, la, un, une"
    omschrijving = "het bepaald en het onbepaald lidwoord: le, la, l', les, un, une, des"
    lijst_pad = "frans/lidwoord.json"
    prefix = "lw"
    TIPS = {
        "bepaald": ["Is het woord mannelijk (le) of vrouwelijk (la)? Begint het met een klinker of een h? Dan l'.",
                    "Staat het in het meervoud? Dan is het altijd les."],
        "onbepaald": ["een = un (mannelijk) of une (vrouwelijk); in het meervoud: des.",
                      "Bij een woord met l' zie je niet of het mannelijk of vrouwelijk is: dat moet je kennen."],
    }
    KOP = {"bepaald": "LE, LA, L', LES", "onbepaald": "UN, UNE, DES"}
    SPIEKBRIEF = [
        ("Frans: de lidwoorden", "accent"), ("", ""),
        ("LE, LA, L', LES", "accent"),
        ("  le  = de/het, voor een mannelijk woord   le chien", "fr_le"),
        ("  la  = de/het, voor een vrouwelijk woord  la maison", "fr_la"),
        ("  l'  = voor een klinker of een h           l'école", "fr_l"),
        ("  les = in het meervoud                     les chiens", "fr_l"),
        ("", ""),
        ("UN, UNE, DES", "accent"),
        ("  un  = een, voor een mannelijk woord   un chien", "fr_le"),
        ("  une = een, voor een vrouwelijk woord  une école", "fr_la"),
        ("  des = het meervoud van un en une      des chiens", "fr_l"),
        ("", ""),
        ("  de hond = le chien      een hond = un chien", ""),
        ("  de honden = les chiens  honden = des chiens", ""),
        ("", ""),
        ("Leer een woord altijd met zijn lidwoord:", "dim"),
        ("bij l'école zie je niet dat het une école is.", "dim"),
    ]

    def tekst(self, k):
        return f"Welk lidwoord past?   ___ {k['woord']}   ({k['nl']})"

    # de Nederlandse betekenis zegt welk soort lidwoord (de ontwikkelaar, het huis / een huis): in het Frans dezelfde hint
    HINT = {"bepaald": "le, la, l' ou les?", "onbepaald": "un, une ou des?"}

    def frans(self, k, v, taal):
        return f"{C.fr('lidwoord')}   ___ {k['woord']}   ({self.HINT[k['soort']]})"

    def uitleg_auto(self, k):
        j, w = k["juist"], k["woord"]
        uit = [f"{met_lidwoord(j, w)} = {k['nl']}"]
        man = k["geslacht"].startswith("m")
        enk = k.get("enkelvoud")
        if j in ("les", "des"):
            uit.append(T.tweetalig(f"{j}: het woord staat in het meervoud." + (f" Enkelvoud: {enk}." if enk else ""),
                                   f"{j}: le mot est au pluriel." + (f" Au singulier: {enk}." if enk else "")))
        elif j == "l'":
            uit.append(T.tweetalig(
                f"l': {w} begint met een klinker of een h. Het is {'mannelijk' if man else 'vrouwelijk'}.",
                f"l': {w} commence par une voyelle ou un h. C'est un mot {'masculin' if man else 'féminin'}."))
        elif k["id"] == "b_hamster":
            uit.append(T.tweetalig("le hamster: deze h telt als een medeklinker (een uitzondering).",
                                   "le hamster: ce h compte comme une consonne (une exception)."))
        else:
            uit.append(T.tweetalig(f"{j}: {w} is {'mannelijk' if man else 'vrouwelijk'}.",
                                   f"{j}: {w} est {'masculin' if man else 'féminin'}."))
        return uit


# ---- Du, de la, des --------------------------------------------------------------------------------------------------
DEEL_REGEL = {
    "du": "du: een deel van iets mannelijks (le pain → du pain).",
    "de la": "de la: een deel van iets vrouwelijks (la soupe → de la soupe).",
    "de l'": "de l': een deel van iets met een klinker of h (l'eau → de l'eau).",
    "des": "des: een deel van iets in het meervoud (les frites → des frites).",
    "de": "Na pas en na een hoeveelheid (beaucoup, un verre …) wordt het de.",
    "d'": "Na pas en na een hoeveelheid wordt het de; voor een klinker d'.",
}
AIMER_REGEL = "Na aimer, adorer en détester: le, la, l' of les (iets in het algemeen)."


@met_les(**L.DEEL)
class Deelaanduidend(_Lidwoorden):
    id = "frans.lidwoorden.deel"
    naam = "Du, de la, des"
    omschrijving = "het delend lidwoord (du pain), pas de, beaucoup de, aimer le"
    lijst_pad = "frans/deelaanduidend.json"
    prefix = "dl"
    TIPS = {
        "deel": ["Gaat het over een deel of een hoeveelheid (wat brood, wat soep)? Dan du, de la, de l' of des.",
                 "Is het woord mannelijk, vrouwelijk of meervoud? Begint het met een klinker?"],
        "pas_de": ["Staat er pas (ne … pas) of een hoeveelheid (beaucoup, un peu, un verre)?",
                   "Dan wordt du, de la en des gewoon de (voor een klinker d')."],
        "aimer": ["Staat er aimer, adorer of détester? Dan praat je over iets in het algemeen.",
                  "Ook na ne … pas aimer blijft het le, la, l' of les."],
    }
    KOP = {"deel": "DU, DE LA, DE L', DES", "pas_de": "NA PAS EN NA EEN HOEVEELHEID", "aimer": "NA AIMER"}
    SPIEKBRIEF = [
        ("Frans: het delend lidwoord", "accent"), ("", ""),
        ("DU, DE LA, DE L', DES", "accent"),
        ("  Een deel of een hoeveelheid van iets:", ""),
        ("  le pain   → du pain     (brood)", "fr_le"),
        ("  la soupe  → de la soupe (soep)", "fr_la"),
        ("  l'eau     → de l'eau    (water)", "fr_l"),
        ("  les frites → des frites (frietjes)", "fr_l"),
        ("  In het Nederlands staat er vaak geen lidwoord.", "dim"),
        ("", ""),
        ("NA PAS EN NA EEN HOEVEELHEID", "accent"),
        ("  Je ne mange pas de pain. · pas d'eau", ""),
        ("  beaucoup de, un peu de, un verre de", ""),
        ("", ""),
        ("NA AIMER", "accent"),
        ("  aimer, adorer, détester + le, la, l', les:", ""),
        ("  J'aime le chocolat. Je n'aime pas la soupe.", ""),
    ]

    def tekst(self, k):
        return self.vul_aan(k)

    def uitleg_auto(self, k):
        j = k["juist"]
        return [f"{invullen(k['zin'], j)} = {k['zin_nl']}", DEEL_REGEL.get(j, AIMER_REGEL)]


# ---- Au, à la, du, de la ---------------------------------------------------------------------------------------------
SAMEN_REGEL = {"au": "à + le = au", "à la": "à + la = à la", "à l'": "à + l' = à l'", "aux": "à + les = aux",
               "du": "de + le = du", "de la": "de + la = de la", "de l'": "de + l' = de l'", "des": "de + les = des"}


@met_les(**L.SAMEN)
class Samentrekking(_Lidwoorden):
    id = "frans.lidwoorden.samen"
    naam = "Au, à la, du, de la"
    omschrijving = "à en de met le, la, l', les: au, aux, du, des"
    lijst_pad = "frans/samentrekking.json"
    prefix = "sa"
    TIPS = {
        "a": ["Welk lidwoord hoort bij het woord: le, la, l' of les?",
              "à + le wordt au, à + les wordt aux. à la en à l' blijven."],
        "de": ["Welk lidwoord hoort bij het woord: le, la, l' of les?",
               "de + le wordt du, de + les wordt des. de la en de l' blijven."],
    }
    KOP = {"a": "À + LE, LA, L', LES", "de": "DE + LE, LA, L', LES"}
    SPIEKBRIEF = [
        ("Frans: à en de met het lidwoord", "accent"), ("", ""),
        ("À + LE, LA, L', LES", "accent"),
        ("  à + le  = au     Je vais au parc.", "fr_le"),
        ("  à + la  = à la   Je vais à la piscine.", "fr_la"),
        ("  à + l'  = à l'   Je vais à l'école.", "fr_l"),
        ("  à + les = aux    J'ai mal aux dents.", "fr_l"),
        ("  ook: jouer au foot, avoir mal à la tête", "dim"),
        ("", ""),
        ("DE + LE, LA, L', LES", "accent"),
        ("  de + le  = du     le livre du professeur", "fr_le"),
        ("  de + la  = de la  le toit de la maison", "fr_la"),
        ("  de + l'  = de l'  le vélo de l'élève", "fr_l"),
        ("  de + les = des    la chambre des enfants", "fr_l"),
        ("  ook: jouer de la guitare", "dim"),
    ]

    def tekst(self, k):
        return self.vul_aan(k)

    def uitleg_auto(self, k):
        j = k["juist"]
        return [f"{invullen(k['zin'], j)} = {k['zin_nl']}", SAMEN_REGEL[j]]


# ---- Petit, petite ---------------------------------------------------------------------------------------------------
ONREGELMATIG = {"blanc": "blanc, blanche", "beau": "beau, belle, beaux", "vieux": "vieux, vieille",
                "gentil": "gentil, gentille", "violet": "violet, violette", "orange": "orange verandert nooit",
                "gris": "gris: al een s, dus geen tweede s"}
ONREGELMATIG_FR = {"orange": "orange ne change jamais", "gris": "gris: il y a déjà un s, donc pas de deuxième s"}


@met_les(**L.BIJVOEGLIJK)
class Bijvoeglijk(_Lidwoorden):
    id = "frans.lidwoorden.bijvoeglijk"
    naam = "Petit, petite"
    omschrijving = "het bijvoeglijk naamwoord: mannelijk, vrouwelijk, meervoud en zijn plaats"
    lijst_pad = "frans/bijvoeglijk.json"
    prefix = "bn"
    TIPS = {
        "kies": ["Over welk woord gaat het? Is het mannelijk of vrouwelijk, enkelvoud of meervoud?",
                 "Vrouwelijk: + e. Meervoud: + s. Staat er al een e of een s, dan komt er geen tweede."],
        "typ": ["Over welk woord gaat het? Is het mannelijk of vrouwelijk, enkelvoud of meervoud?",
                "Vrouwelijk: + e. Meervoud: + s. é typ je met e' (of klik op de letter)."],
        "plaats": ["De meeste bijvoeglijke naamwoorden staan ná het woord: une voiture rouge.",
                   "Een paar korte staan ervóór: petit, grand, beau, jeune, vieux."],
    }
    KOP = {"kies": "PETIT, PETITE, PETITS, PETITES", "typ": "PETIT, PETITE, PETITS, PETITES",
           "plaats": "DE PLAATS (6de leerjaar)"}
    SPIEKBRIEF = [
        ("Frans: het bijvoeglijk naamwoord", "accent"), ("", ""),
        ("PETIT, PETITE, PETITS, PETITES", "accent"),
        ("  Het past zich aan aan het woord:", ""),
        ("  vrouwelijk: + e    un petit chien, une petite maison", ""),
        ("  meervoud:   + s    les petits chats", ""),
        ("  al een e? geen tweede e: rouge → une chaise rouge", "dim"),
        ("  al een s? geen tweede s: gris → des pantalons gris", "dim"),
        ("", ""),
        ("ONREGELMATIG (6de leerjaar)", "accent"),
        ("  blanc → blanche      beau → belle, beaux", ""),
        ("  vieux → vieille      gentil → gentille", ""),
        ("  violet → violette    orange verandert nooit", ""),
        ("", ""),
        ("DE PLAATS (6de leerjaar)", "accent"),
        ("  meestal ná het woord: une voiture rouge", ""),
        ("  vóór het woord: petit, grand, beau, jeune, vieux", ""),
        ("  une petite maison, un grand jardin", "dim"),
    ]

    def tekst(self, k):
        if k["soort"] == "plaats":
            return f"Hoe zeg je ‘{k['zin_nl']}’ in het Frans?"
        if k["soort"] == "typ":
            return f"Typ de juiste vorm van {k['bn']}:   {k['zin']}   ({k['zin_nl']})"
        return f"Vul aan met {k['bn']}:   {k['zin']}   ({k['zin_nl']})"

    def frans(self, k, v, taal):
        if k["soort"] == "plaats":   # Normaal: vertalen; Moeilijk: de keuzes hebben dezelfde woorden, alleen de plaats
            return C.fr("plaats_bn") if taal == T.MOEILIJK else C.fr("hoe_zeg_je", k["zin_nl"])
        opdracht = C.fr("juiste_vorm_van" if k["soort"] == "typ" else "vul_aan_met", k["bn"])
        return f"{opdracht}   {k['zin']}" + ("" if taal == T.MOEILIJK else f"   ({k['zin_nl']})")

    def uitleg_auto(self, k):
        if k["soort"] == "plaats":
            return [f"{k['juist']} = {k['zin_nl']}", next(iter(TEKST[c] for c in k["fout"].values()))]
        j = juiste(k)[0]
        uit = [f"{invullen(k['zin'], j)} = {k['zin_nl']}"]
        if k["bn"] in ONREGELMATIG:
            uit.append(T.tweetalig(f"Onthoud: {ONREGELMATIG[k['bn']]}.",
                                   f"Retiens: {ONREGELMATIG_FR.get(k['bn'], ONREGELMATIG[k['bn']])}."))
        else:
            uit.append("Vrouwelijk: + e. Meervoud: + s (staat er al een e of s, dan niet nog eens).")
        return uit


# ---- À vélo, en été --------------------------------------------------------------------------------------------------
STRUCTUUR_REGEL = {
    "vervoer": "à: te voet en óp iets (à vélo, à cheval); en: ín iets (en bus, en voiture).",
    "tijd": "au printemps, en été · en mai · à midi · le matin, le samedi (elke zaterdag)",
    "avoir": "Je leeftijd, honger, dorst, koud en pijn: met avoir (j'ai dix ans, j'ai faim).",
    "weer": "il fait beau, il fait froid · il y a du soleil · il est huit heures",
    "plaats": "à gauche, à droite, à la maison · à + een stad, en + een land (en Belgique)",
}


@met_les(**L.STRUCTUREN)
class Structuren(_Lidwoorden):
    id = "frans.lidwoorden.structuren"
    naam = "À vélo, en été"
    omschrijving = "vaste structuren: vervoer, tijd, avoir, het weer, plaats"
    lijst_pad = "frans/structuren.json"
    prefix = "st"
    TIPS = {s: ["Lees de Nederlandse zin. Vertaal niet woord voor woord: het Frans zegt het soms anders.",
                "Kijk op de spiekbrief (F1 nog eens): welke vaste uitdrukking hoort hierbij?"]
            for s in STRUCTUUR_REGEL}
    KOP = {"vervoer": "VERVOER", "tijd": "TIJD", "avoir": "AVOIR", "weer": "HET WEER EN HET UUR", "plaats": "PLAATS"}
    SPIEKBRIEF = [
        ("Frans: vaste structuren", "accent"),
        ("Niet woord voor woord vertalen!", "dim"), ("", ""),
        ("VERVOER", "accent"),
        ("  à pied, à vélo, à cheval (te voet, óp iets)", ""),
        ("  en bus, en voiture, en train, en avion (ín iets)", ""),
        ("", ""),
        ("TIJD", "accent"),
        ("  au printemps · en été, en automne, en hiver", ""),
        ("  en mai, en juillet · à midi, à neuf heures", ""),
        ("  le matin, le soir · le samedi = elke zaterdag", ""),
        ("", ""),
        ("AVOIR", "accent"),
        ("  j'ai dix ans (ik bén tien jaar), j'ai faim,", ""),
        ("  j'ai soif, j'ai froid, j'ai mal au ventre", ""),
        ("", ""),
        ("HET WEER EN HET UUR", "accent"),
        ("  il fait beau, il fait froid, il fait chaud", ""),
        ("  il y a du soleil, il y a du vent", ""),
        ("  il est huit heures (het is acht uur)", ""),
        ("", ""),
        ("PLAATS", "accent"),
        ("  à gauche, à droite, à la maison (thuis)", ""),
        ("  à Bruxelles, à Liège · en Belgique, en France", ""),
    ]

    def tekst(self, k):
        return self.vul_aan(k)

    def uitleg_auto(self, k):
        return [f"{invullen(k['zin'], k['juist'])} = {k['zin_nl']}", STRUCTUUR_REGEL[k["soort"]]]


LIDWOORD = Lidwoord()
DEEL = Deelaanduidend()
SAMEN = Samentrekking()
BIJVOEGLIJK = Bijvoeglijk()
STRUCTUREN = Structuren()
ONDERWERPEN = (LIDWOORD, DEEL, SAMEN, BIJVOEGLIJK, STRUCTUREN, MARKEERDERS)
