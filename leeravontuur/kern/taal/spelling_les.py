"""Kijk en Probeer bij een regel van Spelling (werk/leerstof.md, vorm B): kijk naar het woord, kies de regel, schrijf het woord.

De regels komen van het blad (SPIEKBRIEF), de woorden uit de woordenlijsten. Hier staat alleen wat je aan het woord ziet of hoort.
Een regel zonder plaats op het blad (REGEL_OP_BLAD) heeft geen les: dat woord moet je onthouden."""

import random
import re

from ..les import Keuzeregel, Regel, Woordregel, zonder_voorbeeld

STEUN = {"mv": "Zeg het meervoud hardop. Hoe eindigt het woord, en is de klank kort of lang?",
         "vk": "Kijk naar het einde van het woord. Is de klank ervoor kort of lang?",
         "lg": "Klap het woord in stukken. Hoor je een lange of een korte klank?",
         "el": "Maak het woord langer. Wat hoor je dan op het einde?",
         "dk": "Zeg het woord hardop. Waar hoor je de doffe klank: vooraan of op het einde?",
         "tk": "Is het van iemand? Valt er iets weg? Botsen er klinkers? Of is het een afkorting?",
         "lw": "Dit woord komt uit een andere taal. Welke klank schrijf je anders dan je hoort?"}
WELKE_REGEL = "Welke regel past hier?"
SCHRIJF = "Schrijf nu het hele woord."
KLAAR = "Zo schrijf je het."
DAAROM = "Daarom past deze regel."
WAT_HOOR_JE = "Wat hoor je nu op het einde?"
LETTER = "Die letter schrijf je ook in het korte woord."
MAX_KEUZES = 7     # zoveel regels om uit te kiezen, dan blijft het een korte lijst

# {lijst: {regel (of twee regels die op het blad samen staan): de naam in het menu}}
NAMEN = {
    "mv": {"en": "Meestal -en", "s": "Met -s", "eren": "Met -eren", "verdubbel": "Korte klank: verdubbelen",
           "open": "Lange klank: één letter", ("f_v", "s_z"): "f wordt v, s wordt z", "apostrof": "Met 's",
           "ie_ee": "Na -ie en -ee: -ën", "afwijkend": "Uitzonderingen"},
    "vk": {"je": "Met -je", "tje": "Met -tje", "pje": "Met -pje", "etje": "Korte klank: -etje", "kje": "Op -ing: -inkje",
           "klinker": "Op a, o of u", "onregelmatig": "Uitzonderingen"},
    "lg": {"open": "Lange klank: één letter", "gesloten": "Korte klank: verdubbelen", "vrije_klinker": "Op het einde van een woord"},
    "el": {("d", "t", "b", "p", "g"): "Maak het woord langer", "cht": "Vóór een t: altijd ch", "ds": "Met -ds"},
    "dk": {"ig": "Met -ig", "lijk": "Met -lijk", "heid": "Met -heid", "voorvoegsel": "be-, ge- en ver-"},
    "tk": {("bezit_apostrof", "bezit_s", "bezit_sklank"): "Van iemand", "weglating": "Er valt iets weg", "accent": "Accent",
           "trema": "Trema", ("koppelteken", "aardrijkskunde"): "Koppelteken",
           ("afkorting", "initiaal", "letterwoord"): "Afkortingen"},
    "lw": {"a_open": "Lange a", ("c_s", "c_k", "cc_k", "cc_ks", "x"): "c, cc en x", ("ch_sj", "ge_zj", "j_zj"): "ch, ge en j",
           ("eau", "ou_oe", "er", "e_accent"): "eau, ou, er en é", ("i", "y"): "i en y", ("th", "q"): "th en qu",
           ("tie", "teit", "eum", "ium"): "Op -tie, -teit, -um", ("isch", "air", "ieel", "iaal", "eaal", "ueel"): "Op -isch, -air, -eel"},
}
KLINKERS = "aeiouy"


def _einde(w, *einden):
    return next(e for e in einden if w.endswith(e))


def _klank(w):
    """(de klank, de medeklinkers erachter) aan het einde van een woord: maan → aa, n; ring → i, ng."""
    begin = len(w)
    while w[begin - 1] not in KLINKERS:
        begin -= 1
    van = begin
    while van and w[van - 1] in KLINKERS:
        van -= 1
    return w[van:begin], w[begin:]


def _op_klank(w):
    klank, rest = _klank(w)
    return f"eindigt op een klank ({klank})" if not rest else f"eindigt op een {rest[-1]}, zonder korte klank net ervoor"


# wat je ziet of hoort aan het woord, per regel; het verklapt het juiste woord niet
WAT = {
    "mv": {
        "en": lambda w: "een gewoon einde, er verandert niets aan het woord",
        "s": lambda w: f"eindigt op -{_einde(w, 'el', 'em', 'en', 'er', 'je', 'e')}",
        "eren": lambda w: "zeg het hardop, je hoort er een extra stukje bij",
        "verdubbel": lambda w: "een korte klank ({}), dan {}".format(*_klank(w)),
        "open": lambda w: "een lange klank ({}), dan {}".format(*_klank(w)),
        "f_v": lambda w: "eindigt op een f, en in het meervoud hoor je een v",
        "s_z": lambda w: "eindigt op een s, en in het meervoud hoor je een z",
        "apostrof": lambda w: f"eindigt op een {w[-1]}",
        "ie_ee": lambda w: f"eindigt op -{w[-2:]}, met de klemtoon erop",
        "afwijkend": lambda w: "het meervoud klinkt anders dan je verwacht",
    },
    "vk": {
        "je": lambda w: f"eindigt op een {w[-1]}",
        "tje": _op_klank,
        "pje": lambda w: "eindigt op een m, zonder korte klank net ervoor",
        "etje": lambda w: "een korte klank ({}), dan {}".format(*_klank(w)),
        "kje": lambda w: "eindigt op -ing, met de klemtoon net ervoor",
        "klinker": lambda w: f"eindigt op een {w[-1]}",
        "onregelmatig": lambda w: "in het verkleinwoord hoor je een langere klank",
    },
    "lg": {
        "open": lambda w: "je hoort een lange klank ({})".format(_klank(w)[0]),
        "gesloten": lambda w: "je hoort een korte klank ({}), dan {}".format(*_klank(w)),
        "vrije_klinker": lambda w: "een lange klank, helemaal op het einde",
    },
    "el": {"cht": lambda w: "je hoort een korte klank, en er staat een t achter het gat",
           "ds": lambda w: "je kan het niet langer maken: denk aan het woord waar het van komt"},
    "dk": {"ig": lambda w: "het einde klinkt als -ug", "lijk": lambda w: "het einde klinkt als -luk",
           "heid": lambda w: "het einde klinkt als -hut", "voorvoegsel": lambda w: "de doffe klank staat vooraan"},
    "tk": {
        "bezit_apostrof": lambda w: f"de naam eindigt op een {w[-1]}",
        "bezit_s": lambda w: f"de naam eindigt op een {w[-1]}",
        "bezit_sklank": lambda w: f"de naam eindigt op een s-klank ({w[-1]})",
        "weglating": lambda w: "er valt een stuk van een woord weg",
        "accent": lambda w: "een klinker met een eigen klank of de klemtoon",
        "trema": lambda w: "twee klinkers na elkaar, en je leest ze apart",
        "koppelteken": lambda w: "twee woorden samen, en hun klinkers botsen",
        "aardrijkskunde": lambda w: "een naam uit twee stukken",
        "afkorting": lambda w: "je leest het voluit",
        "initiaal": lambda w: "je zegt elke letter apart",
        "letterwoord": lambda w: "je leest het als één woord",
    },
    "lw": {r: (lambda w, klank=klank: klank) for r, klank in {
        "a_open": "je hoort een lange a", "c_s": "je hoort een s", "c_k": "je hoort een k", "cc_k": "je hoort een k",
        "cc_ks": "je hoort ks", "x": "je hoort ks", "ch_sj": "je hoort sj", "ge_zj": "je hoort zj", "j_zj": "je hoort zj",
        "eau": "je hoort oo op het einde", "ou_oe": "je hoort oe", "er": "je hoort ee op het einde",
        "e_accent": "je hoort ee op het einde", "i": "je hoort ie", "y": "je hoort ie op het einde", "th": "je hoort een t",
        "q": "je hoort kw of k", "tie": "het einde klinkt als -sie", "teit": "het einde klinkt als -tijt",
        "eum": "het einde klinkt als -jum", "ium": "het einde klinkt als -jum", "isch": "het einde klinkt als -ies",
        "air": "het einde klinkt als -èr", "ieel": "het einde klinkt als -jeel", "iaal": "het einde klinkt als -jaal",
        "eaal": "het einde klinkt als -ejaal", "ueel": "het einde klinkt als -uweel"}.items()},
}


def op_blad(brief, begin):
    """(de regel van het blad die zo begint, haar voorbeeld: op dezelfde regel, of eronder)."""
    begin = begin if isinstance(begin, str) else begin[-1]      # "Open: …", en eronder de regel zelf
    i = next(i for i, (tekst, _) in enumerate(brief) if tekst.strip().startswith(begin))
    regel = zonder_voorbeeld(brief[i][0])
    voorbeeld = brief[i][0][len(regel):] or next(tekst for tekst, rol in brief[i:] if rol == "dim")
    return regel.strip(), voorbeeld.strip()


def lessen(soort, brief, begin):
    """`Onderwerp.les`: {regel: (naam, een voorbeeld van het blad)}. begin = {regel: hoe ze op het blad begint}."""
    return {r: (naam, op_blad(brief, begin[r[0] if isinstance(r, tuple) else r])[1].split(",")[0].split(" (")[0])
            for r, naam in NAMEN[soort].items()}


def _keuzes(brief, begin, mogelijk, regel, woord):
    """De regels om uit te kiezen, in de volgorde van het blad. Zijn het er te veel, dan kiest het woord zelf welke: zo blijft
    de lijst bij dit woord altijd dezelfde."""
    alle = list(dict.fromkeys(op_blad(brief, begin[r])[0] for r in begin if r in mogelijk or len(mogelijk) == 1))
    andere = random.Random(woord).sample([a for a in alle if a != regel], min(len(alle), MAX_KEUZES) - 1)
    return tuple(a for a in alle if a == regel or a in andere)


def regels(soort, w, juist, vraag, zin, kijk, brief, begin, mogelijk):
    """De regels van het voorbeeld. zin = waar het juiste woord in staat (op _); kijk = het woord zoals het kind het ziet of hoort;
    mogelijk = de spellingregels van dit leerjaar: daaruit kiest het kind bij Probeer."""
    regel, van = w["regel"], zin.index("_")
    klaar = Woordregel(zin.replace("_", juist), KLAAR, (van, van + len(juist)), SCHRIJF)
    if soort == "el" and regel not in WAT[soort]:
        langer = f"{w['lang']} {w['verlengd']}"
        return [Regel(vraag), Woordregel(langer, WAT_HOOR_JE, (len(w["lang"]) + 1, len(langer)), STEUN[soort]),
                Keuzeregel(f"Je hoort een {regel}.", LETTER, (13, 13 + len(regel)), WAT_HOOR_JE, _letters(w["gat"])), klaar]
    tekst = op_blad(brief, begin[regel])[0]
    return [Regel(vraag),
            Regel(f"{kijk}: {WAT[soort][regel](kijk)}", STEUN[soort], None, STEUN[soort]),
            Keuzeregel(tekst, DAAROM, (0, len(tekst)), WELKE_REGEL, _keuzes(brief, begin, mogelijk, tekst, juist)), klaar]


def _letters(gat):
    """"hon[d|t]" → ("d", "t")."""
    return tuple(sorted(re.search(r"\[(.*)\]", gat)[1].split("|")))
