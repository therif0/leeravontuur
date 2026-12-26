"""Kijk, Probeer en vervagen bij Frans (kern/kaart_les.py): per onderwerp de lessen, het geheugensteuntje, het korte blad en de stappen.

De stappen komen uit het kaartje zelf: het juiste antwoord of de code van een denkfout zegt welke regel erbij hoort. Het Frans van de
geheugensteuntjes (Moeilijk) staat in hulp_fr.py."""

import re

from ..kaart_les import bouw, keuze, kop
from . import woordenschat as W

KLINKER = "begint met een klinker of een h"
KLASSEN = ("mannelijk", "vrouwelijk", KLINKER, "meervoud")
_KLAS = {**dict.fromkeys(("le", "un", "du", "au", "ce", "mon", "ton", "son", "quel"), 0),
         **dict.fromkeys(("la", "une", "de la", "à la", "cette", "ma", "ta", "sa", "quelle"), 1),
         **dict.fromkeys(("l'", "de l'", "à l'", "cet"), 2),
         **dict.fromkeys(("les", "des", "aux", "ces", "mes", "tes", "ses", "nos", "vos", "leurs"), 3)}
WAT_VOOR_WOORD = "Wat voor woord is het? Kijk ook naar de eerste letter."
KLAS_WAAROM = ("Dat leer je samen met het woord: le of un.", "Dat leer je samen met het woord: la of une.",
               "Dan hoor je geen le of la, maar l'.", "Er is meer dan één.")
EEN_OF_MEER = ("één", "meer dan één")
MAN_VROUW = ("mannelijk", "vrouwelijk")


def _achter(zin):
    """Het woord achter het gat: Je bois ___ eau froide. → eau"""
    return re.split(r"[\s.,?!]", zin.partition("___ ")[2])[0]


def _klas(w, juist, hint=WAT_VOOR_WOORD):
    nr = _KLAS[juist.lower()]
    waarom = "Een uitzondering: deze h telt als een medeklinker." if w == "hamster" and nr == 0 else KLAS_WAAROM[nr]
    return keuze(f"{w}: ", KLASSEN, nr, waarom, hint)


# ---- lidwoorden en naamwoorden ---------------------------------------------------------------------------------------
def _lidwoord(k, soorten):
    if k["soort"] == "bepaald":
        return [_klas(k["woord"], k["juist"])]
    nr = ("un", "une", "des").index(k["juist"])
    return [keuze(f"{k['woord']}: ", (*MAN_VROUW, "meervoud"), nr, KLAS_WAAROM[(0, 1, 3)[nr]], "Is het mannelijk, vrouwelijk of meervoud?")]


LIDWOORD = dict(
    lessen={"bepaald": ("Le, la, l' of les", "la maison"), "onbepaald": ("Un, une of des", "une école")},
    steun={"bepaald": "Is het woord mannelijk, vrouwelijk of meervoud? En wat is de eerste letter?",
           "onbepaald": "Is het woord mannelijk of vrouwelijk? Is het er één, of meer?"},
    kort=kop("Frans: de lidwoorden",
              ("LE, LA, L', LES", "le: de of het, voor een mannelijk woord", "la: de of het, voor een vrouwelijk woord", "l': voor een klinker of een h", "les: in het meervoud"),
              ("UN, UNE, DES", "un: een, voor een mannelijk woord", "une: een, voor een vrouwelijk woord", "des: het meervoud van un en une")),
    stappen=_lidwoord, wat="woorden")

OVER = ("een deel of een hoeveelheid", "na pas, of na een woord zoals beaucoup", "na aimer, adorer of détester")
OVER_WAAROM = ("Wat brood, wat soep: niet alles.", "Dan wordt het lidwoord gewoon de.", "Je praat over iets in het algemeen.")
LETTER = ("een medeklinker", "een klinker of een h")


def _deel(k, soorten):
    nr = ("deel", "pas_de", "aimer").index(k["soort"])
    uit = [keuze("dit staat ", ("voor " + OVER[0], *OVER[1:]), nr, OVER_WAAROM[nr], "Kijk naar het werkwoord en naar het woord vóór het gat.")] if len(soorten) > 1 else []
    w = _achter(k["zin"])
    if k["soort"] == "pas_de":
        nr = int(k["juist"] == "d'")
        return uit + [keuze(f"{w}: begint met ", LETTER, nr, "Dan wordt de: d'." if nr else "Dan blijft het de.", "Kijk naar de eerste letter.")]
    return uit + [_klas(w, k["juist"])]


DEEL = dict(
    lessen={"deel": ("Een deel van iets", "du pain"), "pas_de": ("Na pas en beaucoup", "pas de pain"), "aimer": ("Na aimer", "j'aime le pain")},
    steun={"deel": "Welk lidwoord hoort bij het woord: le, la, l' of les? Welk woord maak je er dan van?",
           "pas_de": "Staat er pas of een hoeveelheid? Wat blijft er dan over van het lidwoord?",
           "aimer": "Gaat het over een deel, of over iets in het algemeen?"},
    kort=kop("Frans: het delend lidwoord",
              ("DU, DE LA, DE L', DES", "Een deel of een hoeveelheid van iets:", "le wordt du", "la wordt de la", "l' wordt de l'", "les wordt des"),
              ("NA PAS EN NA EEN HOEVEELHEID", "Altijd de, en voor een klinker d'."),
              ("NA AIMER", "Na aimer, adorer en détester: le, la, l' of les.")),
    stappen=_deel)


def _samen(k, soorten):
    return [_klas(_achter(k["zin"]), k["juist"], "Welk lidwoord hoort bij het woord?")]


SAMEN = dict(
    lessen={"a": ("à met le, la, l', les", "au parc"), "de": ("de met le, la, l', les", "du voisin")},
    steun={"a": "Welk lidwoord hoort bij het woord? Welke 2 smelten samen met à?",
           "de": "Welk lidwoord hoort bij het woord? Welke 2 smelten samen met de?"},
    kort=kop("Frans: à en de met het lidwoord",
              ("À + LE, LA, L', LES", "à + le = au", "à + la = à la", "à + l' = à l'", "à + les = aux"),
              ("DE + LE, LA, L', LES", "de + le = du", "de + la = de la", "de + l' = de l'", "de + les = des")),
    stappen=_samen)

PLAATS_BN = ("petit, grand, beau, jeune of vieux", "een ander woord, zoals een kleur")


def _bijvoeglijk(k, soorten):
    if k["soort"] == "plaats":
        nr = int("fr_bn_plaats_na" in k["fout"].values())
        return [keuze("het is ", PLAATS_BN, nr, "Dat staat na het naamwoord." if nr else "Dat staat vóór het naamwoord.", "Welk soort bijvoeglijk naamwoord is het?")]
    w = W.woord(k["woord"])
    codes, vrouw = set(k["fout"].values()), w["g"].startswith("v")
    meer = "fr_bn_meervoud" in codes or "fr_bn_enkelvoud" not in codes and bool(re.search(r"\b(les|des|mes|tes|ses|ces)\b", k["zin"], re.I))
    return [keuze(f"{W.zonder_lidwoord(w['fr'])}: ", MAN_VROUW, int(vrouw), f"Met zijn lidwoord: {'une' if vrouw else 'un'}.", "Over welk woord gaat het? Is het mannelijk of vrouwelijk?"),
                keuze("er is er ", EEN_OF_MEER, int(meer), "Dan komt er meestal een -s bij." if meer else "Dan komt er geen -s bij.", "Kijk naar het woordje ervoor: un, une, le, la of les, des?")]


_VORM = "Is het woord mannelijk of vrouwelijk? Is het er één, of meer? Welke letter komt er dan bij?"
BIJVOEGLIJK = dict(
    lessen={("kies", "typ"): ("Petit, petite, petits, petites", "une petite maison"), "plaats": ("Voor of na het woord", "une voiture rouge")},
    steun={"kies": _VORM, "typ": _VORM, "plaats": "Is het een van de 5 korte woorden, of een ander, zoals een kleur?"},
    kort=kop("Frans: het bijvoeglijk naamwoord",
              ("PETIT, PETITE, PETITS, PETITES", "vrouwelijk: + e, en in het meervoud: + s", "Staat die letter er al? Dan komt er geen tweede."),
              ("ONREGELMATIG (6de leerjaar)", "blanc, beau, vieux, gentil en violet hebben een eigen vorm.", "orange verandert nooit"),
              ("DE PLAATS (6de leerjaar)", "meestal ná het woord", "vóór het woord: petit, grand, beau, jeune en vieux")),
    stappen=_bijvoeglijk)

# per soort: (het begin, de mogelijkheden, waarom); welke het is, zegt de code van de denkfout
STRUCTUUR = {
    "vervoer": ("je zit ", ("óp iets, of je gaat te voet", "ín iets"), ("Dan zeg je à.", "Dan zeg je en.")),
    "tijd": ("het is ", ("een seizoen", "een maand", "een uur, of midi", "een deel van de dag, of elke …"),
             ("Voor een klinker en, anders au.", "Dan zeg je en, zonder lidwoord.", "Dan zeg je à.", "Dan staat er gewoon le.")),
    "weer": ("je zegt ", ("hoe het weer is", "dat er zon, wind of sneeuw is", "hoe laat het is"), ("Dan zeg je il fait.", "Dan zeg je il y a.", "Dan zeg je il est.")),
    "plaats": ("het is ", ("een stad", "een land", "links, rechts of thuis"), ("Dan zeg je à.", "Dan zeg je en.", "Dat zijn vaste uitdrukkingen met à.")),
}
STRUCTUUR_NR = {"fr_vervoer_a": 0, "fr_vervoer_en": 1, "fr_seizoen": 0, "fr_maand": 1, "fr_tijd_a": 2, "fr_tijd_le": 3, "fr_weer_fait": 0, "fr_il_y_a": 1, "fr_uur": 2}
WIE_AVOIR = ("je", "tu", "il, elle of 1 naam", "nous", "vous", "meer dan één")
_AVOIR = {"j'ai": 0, "ai": 0, "as": 1, "a": 2, "avons": 3, "avez": 4, "ont": 5}


def _structuren(k, soorten):
    if k["soort"] == "avoir":
        return [keuze("wie: ", WIE_AVOIR, _AVOIR[k["juist"].lower()], "In het Frans ‘heb’ je je leeftijd, honger, dorst en pijn.", "Over wie gaat het?")]
    voor, opties, waarom = STRUCTUUR[k["soort"]]
    codes = set(k["fout"].values())
    if k["soort"] == "plaats":
        nr = 2 if "fr_land_stad" not in codes else 0 if k["juist"] == "à" else 1
    else:
        nr = next(STRUCTUUR_NR[c] for c in codes if c in STRUCTUUR_NR)
    return [keuze(voor, opties, nr, waarom[nr], "Lees de Nederlandse zin: waarover gaat het?")]


STRUCTUREN = dict(
    lessen={"vervoer": ("Te voet, met de fiets, met de bus", "à vélo"), "tijd": ("Seizoen, maand, uur", "en été"), "avoir": ("Leeftijd, honger, pijn", "j'ai dix ans"),
            "weer": ("Het weer en het uur", "il fait beau"), "plaats": ("Waar?", "à gauche")},
    steun={"vervoer": "Zit je óp iets, of ín iets?", "tijd": "Is het een seizoen, een maand, een uur of een deel van de dag?",
           "avoir": "Bén je het in het Frans, of héb je het? En wie?", "weer": "Zeg je hoe het weer is, wat er is, of hoe laat het is?",
           "plaats": "Is het een stad, een land of een vaste uitdrukking?"},
    kort=kop("Frans: vaste structuren",
              ("VERVOER", "te voet, of óp iets: à", "ín iets: en"),
              ("TIJD", "een seizoen: en, maar au voor printemps", "een maand: en", "een uur: à", "een deel van de dag, of elke zaterdag: le"),
              ("AVOIR", "leeftijd, honger, dorst, koud, pijn: met avoir"),
              ("HET WEER EN HET UUR", "hoe het weer is: il fait", "er is zon of wind: il y a", "hoe laat het is: il est"),
              ("PLAATS", "links, rechts, thuis en een stad: à", "een land: en")),
    stappen=_structuren)

MEESTE_WOORDEN = 5
MARKEERDER = ("een markeerder", "hoort bij het woord zelf", "de uitgang van een werkwoord")


def _markeerders(k, soorten):
    letter, zonder = ("e", k["mannelijk"]) if k["soort"] == "vrouwelijk" else ("s", k["enkelvoud"])
    waarom = {"woord": f"Haal de -{letter} weg: dan blijft er geen goed woord over.", "ww": "Iemand doet dit: het is een werkwoord."}
    uit = []
    for w in dict.fromkeys(re.findall(r"[\w'’-]+", k["zin"])):
        soort = k["valkuil"].get(w)
        if w in k["juist"] or soort:
            uit.append(keuze(f"{w}: ", MARKEERDER, 0 if not soort else 1 if soort == "woord" else 2, waarom[soort] if soort else f"Zonder de -{letter}: {zonder[w]}.",
                             f"Wat blijft er over zonder de -{letter}?"))
    while len(uit) > MEESTE_WOORDEN:     # anders past het niet op het scherm: een woord dat geen markeerder heeft, valt weg
        uit.remove(next(r for r in reversed(uit) if r.getal != MARKEERDER[0]))
    return uit


MARKEERDERS = dict(
    lessen={"vrouwelijk": ("De -e van het vrouwelijk", "petite"), "meervoud": ("De -s van het meervoud", "les chats")},
    steun={"vrouwelijk": "Haal de -e weg. Blijft er een goed mannelijk woord over?", "meervoud": "Staat de -s er omdat er meer dan één is?"},
    kort=kop("Frans: de markeerders",
              ("DE -E VAN HET VROUWELIJK", "Zonder de -e blijft er een mannelijk woord over.", "Hoort de -e bij het woord, of is het een werkwoord? Dan niet."),
              ("DE -S VAN HET MEERVOUD", "De -s staat er omdat er meer dan één is.", "Hoort de -s bij het woord, of is het een werkwoord? Dan niet.")),
    stappen=_markeerders)

# ---- voornaamwoorden -------------------------------------------------------------------------------------------------
GEMENGD = "Is er iets mannelijks bij? Dan telt de hele groep als mannelijk."


def _onderwerp(k, soorten):
    j, d = k["juist"].lower(), k["deel"]
    if k["soort"] == "nous_vous":
        nr = int(j == "vous")
        return [keuze("erbij hoort ", ("ik (moi)", "jij (toi)"), nr, ("Wij: nous.", "Jullie: vous.")[nr], "Wie hoort er bij de groep?")]
    vrouw, meer = j.startswith("elle"), j.endswith("s")
    return [keuze(f"{d}: ", EEN_OF_MEER, int(meer), "Dan eindigt het op een -s." if meer else "Dan komt er geen -s.", "Is het er één, of zijn het er meer?"),
            keuze("en het is ", MAN_VROUW, int(vrouw), "Alles in de groep is vrouwelijk." if vrouw and meer else "Dan is het elle." if vrouw else GEMENGD if meer else "Dan is het il.", GEMENGD if meer else "Ook een ding is mannelijk of vrouwelijk.")]


_IL = "Is het er één, of meer? En is het mannelijk of vrouwelijk?"
ONDERWERP = dict(
    lessen={"mensen": ("Een mens", "Léa is elle"), "groepen": ("Een groep", "Léa et Lucas zijn ils"), "dingen": ("Een ding of een dier", "la table is elle"),
            "nous_vous": ("Nous of vous", "Papa et moi")},
    steun={"mensen": _IL, "groepen": _IL + " Telt de hele groep mee?", "dingen": _IL, "nous_vous": "Wie hoort er bij de groep: ik of jij?"},
    kort=kop("Frans: il, elle, ils, elles",
              ("IL, ELLE, ILS, ELLES", "il: één, mannelijk", "elle: één, vrouwelijk", "ils: meer dan één, mannelijk", "elles: meer dan één, alleen vrouwelijk", "Is er iets mannelijks bij? Dan ils."),
              ("NOUS EN VOUS", "Ik hoor erbij: nous", "Jij hoort erbij: vous")),
    stappen=_onderwerp)

WIE = {"moi": "je (ik)", "toi": "tu (jij)", "lui": "il (hij)", "elle": "elle (zij)", "nous": "nous (wij)", "vous": "vous (jullie)", "eux": "ils (zij)", "elles": "elles (zij)"}


def _beklemtoond(k, soorten):
    j = k["juist"].lower()
    groep = ("nous", "vous", "eux", "elles") if k["soort"] == "meervoud" else ("moi", "toi", "lui", "elle")
    if j not in groep:
        groep = tuple(WIE)[:7] if j != "elles" else tuple(WIE)[1:]
    return [keuze("het gaat over ", [WIE[g] for g in groep], groep.index(j), "Het korte woord krijgt hier een andere, sterke vorm.", "Lees het Nederlands tussen haakjes: over wie gaat het?")]


BEKLEMTOOND = dict(
    lessen={"moi_toi": ("Moi en toi", "avec moi"), "lui_elle": ("Lui en elle", "chez lui"), "meervoud": ("Nous, vous, eux, elles", "avec eux")},
    steun=dict.fromkeys(("moi_toi", "lui_elle", "meervoud"), "Over wie gaat het? Welke sterke vorm hoort daarbij?"),
    kort=kop("Frans: moi, toi, lui",
              ("MOI, TOI, LUI …", "je wordt moi, tu wordt toi", "il wordt lui, ils wordt eux", "elle, elles, nous en vous blijven", "Na avec, pour, chez, na c'est, alleen of vooraan.")),
    stappen=_beklemtoond)

VAN_WIE = ("mijn", "jouw", "zijn of haar", "ons of onze", "jullie", "hun")
_WIE_NR = {"mijn": 0, "jouw": 1, "je": 1, "zijn": 2, "haar": 2, "ons": 3, "onze": 3, "jullie": 4, "hun": 5}
_BEZIT = ("mon, ma, mes", "ton, ta, tes", "son, sa, ses", "notre, nos", "votre, vos", "leur, leurs")
KLASSEN_BEZIT = (*MAN_VROUW, "vrouwelijk, met een klinker of een h", "meervoud")


def _bezittelijk(k, soorten):
    nr, j = _WIE_NR[k["nl"].split()[0].lower()], k["juist"].lower()
    uit = [keuze("van wie: ", VAN_WIE, nr, f"Dan kies je uit: {_BEZIT[nr]}.", "Lees het Nederlands: van wie is het?")]
    if nr > 2:
        meer = int(j.endswith("s"))
        return uit + [keuze(f"{k['woord']}: ", EEN_OF_MEER, meer, "Kijk naar het woord, niet naar wie het heeft.", "Is het er één, of zijn het er meer?")]
    klas = 3 if j.endswith("s") else 1 if j in ("ma", "ta", "sa") else 2 if k["lidwoord"].startswith("une ") or k["lidwoord"].endswith("vrouwelijk") else 0
    waarom = ("Kijk naar het woord, niet naar wie het heeft.", "Kijk naar het woord, niet naar wie het heeft.", "Dan gebruik je de mannelijke vorm: dat spreekt vlotter uit.", "Er is meer dan één.")
    return uit + [keuze(f"{k['woord']}: ", KLASSEN_BEZIT, klas, waarom[klas], WAT_VOOR_WOORD)]


_BEZ = "Van wie is het? En is het woord mannelijk, vrouwelijk of meervoud?"
BEZITTELIJK = dict(
    lessen={"mijn": ("Mijn", "mon vélo"), "jouw": ("Jouw", "ta sœur"), "zijn_haar": ("Zijn of haar", "sa maison"), "ons_hun": ("Ons, jullie, hun", "notre classe")},
    steun={"mijn": _BEZ, "jouw": _BEZ, "zijn_haar": "Kijk naar het woord, niet naar wie het heeft. Is het mannelijk, vrouwelijk of meervoud?",
           "ons_hun": "Van wie is het? Is het er één, of zijn het er meer?"},
    kort=kop("Frans: mon, ma, mes",
              ("MON, MA, MES", "mijn: mon, ma, mes", "jouw: ton, ta, tes", "zijn of haar: son, sa, ses", "ons: notre, nos", "jullie: votre, vos", "hun: leur, leurs", "Vrouwelijk, met een klinker of een h: de mannelijke vorm."),
              ("ZIJN OF HAAR?", "Het woord beslist, niet wie het heeft.")),
    stappen=_bezittelijk, wat="woorden")

KLASSEN_CE = ("mannelijk", "vrouwelijk", "mannelijk, met een klinker of een h", "meervoud")


def _aanwijzend(k, soorten):
    nr, w = _KLAS[k["juist"].lower()], k["woord"]
    waarom = ("Een uitzondering: deze h telt als een medeklinker." if w == "hamster" else "Kijk naar het lidwoord tussen haakjes.", "Dan maakt de eerste letter niet uit.",
              "Dan krijgt ce een -t: zo spreek je het vlot uit.", "Er is meer dan één.")
    return [keuze(f"{w}: ", KLASSEN_CE, nr, waarom[nr], WAT_VOOR_WOORD)]


_CE = "Is het woord mannelijk, vrouwelijk of meervoud? Begint een mannelijk woord met een klinker?"
AANWIJZEND = dict(
    lessen={"enkelvoud": ("Ce of cette", "ce livre"), "cet": ("Met een klinker of h", "cet ami"), "meervoud": ("Ces", "ces livres")},
    steun=dict.fromkeys(("enkelvoud", "cet", "meervoud"), _CE),
    kort=kop("Frans: ce, cet, cette, ces",
              ("CE, CET, CETTE, CES", "ce: mannelijk", "cet: mannelijk, met een klinker of een h", "cette: vrouwelijk", "ces: meervoud")),
    stappen=_aanwijzend, wat="woorden")


def _vragend(k, soorten):
    j = k["juist"].lower()
    vrouw, meer = j.startswith("quelle"), j.endswith("s")
    w = k["lidwoord"].partition(":")[0]
    return [keuze(f"{w}: ", MAN_VROUW, int(vrouw), "Dan schrijf je quelle: met -le." if vrouw else "Dan schrijf je quel.", "Bij welk woord hoort het? Is dat mannelijk of vrouwelijk?"),
            keuze("er is er ", EEN_OF_MEER, int(meer), "Er komt een -s bij." if meer else "Dan komt er geen -s.", "Is het er één, of zijn het er meer?")]


VRAGEND = dict(
    lessen={"enkelvoud": ("Quel of quelle", "quelle heure"), "meervoud": ("Quels of quelles", "quels livres")},
    steun=dict.fromkeys(("enkelvoud", "meervoud"), "Bij welk woord hoort het? Is dat mannelijk of vrouwelijk, één of meer?"),
    kort=kop("Frans: quel, quelle",
              ("QUEL, QUELLE", "quel: mannelijk", "quelle: vrouwelijk", "quels: mannelijk, meer dan één", "quelles: vrouwelijk, meer dan één", "Je hoort het verschil niet: kijk naar het woord.")),
    stappen=_vragend)

LV = ("mannelijk", "vrouwelijk", "meervoud", "het werkwoord begint met een klinker of een h")
WAAR = ("vóór het werkwoord", "na het werkwoord")


def _lijdend(k, soorten):
    if k["soort"] == "plaats":
        return [keuze("le, la en les staan ", WAAR, 0, "In het Nederlands staat het erna: ik zie hem.", "Waar staat het kleine woord in het Frans?")]
    nr = ("le", "la", "les", "l'").index(k["juist"])
    waarom = ("Je vervangt een mannelijk woord.", "Je vervangt een vrouwelijk woord.", "Je vervangt meer dan één ding.", "Dan maakt mannelijk of vrouwelijk niet uit.")
    return [keuze("kijk: ", LV, nr, waarom[nr], "Welk woord vervang je? En met welke letter begint het werkwoord achter het gat?")]


LIJDEND = dict(
    lessen={"vorm": ("Le, la, l' of les", "je la mange"), "plaats": ("De plaats in de zin", "je le vois")},
    steun={"vorm": "Welk woord vervang je? En met welke letter begint het werkwoord?", "plaats": "Waar staat het kleine woord in het Frans: voor of na het werkwoord?"},
    kort=kop("Frans: le, la, les (lijdend voorwerp)",
              ("LE, LA, LES", "le: voor een mannelijk woord", "la: voor een vrouwelijk woord", "les: voor het meervoud", "l': het werkwoord begint met een klinker of een h", "Ze staan vóór het werkwoord.")),
    stappen=_lijdend)

# ---- zinnen ----------------------------------------------------------------------------------------------------------
NIET = ("niet", "niet meer", "nooit")


def _ontkennen(k, soorten):
    j = k["juist"]
    if k["soort"] == "plus_jamais":
        nr = 1 if " plus" in j else 2 if " jamais" in j else 0
        return [keuze("er staat ", NIET, nr, ("Dat is ne … pas.", "Dat is ne … plus.", "Dat is ne … jamais.")[nr], "Lees het Nederlands: welk woord maakt de zin ontkennend?")]
    klinker = int(bool(re.search(r"\bn'", j)))
    uit = [keuze("het werkwoord begint met ", LETTER, klinker, "Dan wordt ne: n'." if klinker else "Dan blijft het ne.", "Zoek het werkwoord. Kijk naar de eerste letter.")]
    if k["soort"] == "lidwoord":
        nr = int(any(f" pas {x}" in j for x in ("le ", "la ", "les ", "l'")))
        uit.append(keuze("in de zin staat ", ("un, une, des, du of de la", "le, la, l' of les"), nr, "Dat blijft na pas gewoon staan." if nr else "Dat wordt na pas: de of d'.", "Welk lidwoord staat er in de zin?"))
    return uit


ONTKENNEN = dict(
    lessen={"ne_pas": ("Ne … pas", "je ne mange pas"), "lidwoord": ("Na pas: de", "pas de chien"), "plus_jamais": ("Niet meer en nooit", "ne … plus")},
    steun={"ne_pas": "Waar staat het werkwoord? Wat komt er vlak voor, en wat vlak na?", "lidwoord": "Welk lidwoord staat er in de zin? Verandert het na pas?",
           "plus_jamais": "Is het niet, niet meer of nooit?"},
    kort=kop("Frans: ne … pas",
              ("NE … PAS", "ne vóór het werkwoord, pas er meteen na", "ne voor een klinker of een h: n'"),
              ("NA PAS: DE", "un, une, des, du en de la worden de (d')", "le, la, l' en les blijven"),
              ("NIET MEER, NOOIT", "niet meer: ne … plus", "nooit: ne … jamais")),
    stappen=_ontkennen)

VRAAG_NAAR = ("een plaats", "een tijd", "hoe iets gaat of is", "een persoon", "een getal of een prijs", "een reden")
_VRAAGWOORD = ("où", "quand", "comment", "qui", "combien", "pourquoi")
_VERTAALD = ("waar", "wanneer", "hoe", "wie", "hoeveel", "waarom")


def _vragen(k, soorten):
    j = k["juist"]
    if k["soort"] == "vraagwoord":
        nr = _VRAAGWOORD.index(j.lower())
        return [keuze("het antwoord is ", VRAAG_NAAR, nr, f"Dan vraag je {_VERTAALD[nr]}.", "Lees het antwoord: waarover gaat het?")]
    if k["soort"] == "est_ce_que":
        nr = int("qu'" in j)
        return [keuze("de zin begint met ", LETTER, nr, "Dan wordt que: qu'." if nr else "Dan blijft het que.", "Kijk naar het eerste woord van de gewone zin."),
                keuze("daarna ", ("blijft de zin zoals hij is", "wisselen wie en het werkwoord"), 0, "Est-ce que maakt er al een vraag van.", "Verandert de volgorde na est-ce que?")]
    nr = int(j.startswith("Qu"))
    return [keuze("het antwoord is ", ("ja of nee", "een ding"), nr, "Dan vraag je wat." if nr else "Dan vraag je niet wat.", "Lees het antwoord.")]


VRAGEN = dict(
    lessen={"vraagwoord": ("Waar, wanneer, wie …", "Où?"), "est_ce_que": ("Est-ce que", "Est-ce que tu viens?"), "quest_ce_que": ("Est-ce que of qu'est-ce que", "Qu'est-ce que?")},
    steun={"vraagwoord": "Waarover gaat het antwoord: een plaats, een tijd, een persoon, een getal, een reden?",
           "est_ce_que": "Waar zet je est-ce que? Verandert de rest van de zin?", "quest_ce_que": "Is het antwoord ja of nee, of is het een ding?"},
    kort=kop("Frans: vragen stellen",
              ("VRAAGWOORDEN", "een plaats: où, een tijd: quand, een persoon: qui", "hoe: comment, een getal: combien, een reden: pourquoi"),
              ("EST-CE QUE", "Zet het vóór de gewone zin; voor een klinker: est-ce qu'.", "Is het antwoord een ding? Dan qu'est-ce que.")),
    stappen=_vragen)

_NAAR = (("où", 0), ("quand", 1), ("à quelle heure", 1), ("quelle heure", 1), ("quel jour", 1), ("avec qui", 3), ("qui", 3), ("combien", 4), ("quel âge", 4), ("pourquoi", 5))


def _antwoorden(k, soorten):
    if k["soort"] == "ja_nee":
        nr = int(k["begin"] == "Non")
        return [keuze(f"{k['begin']}: ", ("de zin gewoon", "de zin ontkennend"), nr, "Dan staat er ne … pas in." if nr else "Dan staat er geen ne … pas in.", "Is het ja of nee?")]
    nr = next((n for w, n in _NAAR if k["zin"].lower().startswith(w)), 2)
    if k["zin"].startswith("Qu'est-ce"):
        return [keuze("de vraag gaat over ", (*VRAAG_NAAR[:2], "een ding", *VRAAG_NAAR[3:]), 2, "Zoek het antwoord dat een ding noemt.", "Kijk naar het begin van de vraag.")]
    return [keuze("de vraag gaat over ", VRAAG_NAAR, nr, "Zoek het antwoord dat daarop past.", "Kijk naar het vraagwoord.")]


ANTWOORDEN = dict(
    lessen={"ja_nee": ("Oui of non", "Oui, j'ai faim."), "vraag_antwoord": ("Vraag en antwoord", "Où? À Namur.")},
    steun={"ja_nee": "Is het ja of nee? En over wie gaat het antwoord?", "vraag_antwoord": "Welk vraagwoord staat er? Waarover gaat het dus?",
           "gesprek": "Wat zei de andere net? Wat zeg jij dan?"},
    kort=kop("Frans: antwoorden",
              ("OUI OF NON", "Oui: de zin gewoon. Non: de zin ontkennend.", "tu wordt je, vous (jullie) wordt nous"),
              ("VRAAG EN ANTWOORD", "Où: een plaats. Quand: een tijd.", "Qui: een persoon. Combien: een getal.", "Pourquoi: een reden."),
              ("EEN GESPREKJE", "Lees wat er net gezegd is. Blijf beleefd.")),
    stappen=_antwoorden)

_VW = {"et": 0, "mais": 1, "ou": 2, "parce que": 3, "parce qu'": 3, "alors": 4, "quand": 0, "si": 1, "s'": 1}
VW = {"voegwoord": (("en", "maar", "of", "omdat", "dus"), ("Je voegt iets toe.", "Het is anders dan je verwacht.", "Je kiest tussen twee dingen.", "Je zegt waarom.", "Je zegt wat er daardoor gebeurt.")),
      "meer": (("wanneer, of toen", "als (op voorwaarde dat)"), ("Het gaat over een tijd.", "Eerst moet er iets anders gebeuren."))}


def _verbinden(k, soorten):
    (opties, waarom), nr = VW[k["soort"]], _VW[k["juist"].lower()]
    return [keuze("het betekent: ", opties, nr, waarom[nr], "Hoe hangen de twee delen samen? Lees het Nederlands.")]


VERBINDEN = dict(
    lessen={"voegwoord": ("En, maar, of, omdat, dus", "et, mais, ou"), "meer": ("Quand en si", "quand il pleut")},
    steun={"voegwoord": "Hoe hangen de twee delen samen: en, maar, of, omdat of dus?", "meer": "Gaat het over een tijd, of over een voorwaarde?"},
    kort=kop("Frans: zinnen verbinden",
              ("ZINNEN VERBINDEN", "en: et", "maar: mais", "of: ou", "omdat: parce que, voor een klinker parce qu'", "dus: alors", "wanneer, toen: quand", "als (op voorwaarde dat): si, en s' voor il")),
    stappen=_verbinden)

VRAAG_BEGIN = ("Een vraagwoord of est-ce que staat vooraan.", "Waarmee begint een vraag?")
VOLGORDE = ("Eerst wie het doet, dan het werkwoord, dan de rest.", "Welk stuk komt er nu?")
_BIJ_STUK = {"ne": ("Ne staat vóór het werkwoord.", "Wat staat er vlak vóór het werkwoord?"), "pas": ("Pas staat meteen na het werkwoord.", "Wat komt er meteen na het werkwoord?")}


def _bouwen(k, soorten):
    waarom = [VRAAG_BEGIN if k["soort"] == "vraag" and i == 0 else _BIJ_STUK["ne"] if s.startswith("n'") else _BIJ_STUK.get(s, VOLGORDE) for i, s in enumerate(k["juist"])]
    return bouw(k["juist"], waarom)


BOUWEN = dict(
    lessen={"zin": ("Een gewone zin", "Je mange une pomme."), "ontkennend": ("Met ne … pas", "Je ne mange pas."), "vraag": ("Een vraag", "Où est mon livre?")},
    steun={"zin": "Wie doet het? Wat is het werkwoord? En dan de rest.", "ontkennend": "Waar staat het werkwoord? Wat komt er vlak voor, en wat vlak na?",
           "vraag": "Waarmee begint een vraag? Wat komt er dan?", "lang": "Uit welke 2 delen bestaat de zin? Wat staat ertussen?"},
    stappen=_bouwen)
