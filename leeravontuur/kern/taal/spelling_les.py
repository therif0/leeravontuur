"""Kijk en Probeer bij een regel van Spelling (werk/leerstof.md, vorm B): kijk naar het woord, kies de regel, schrijf het woord.

De regels komen van het blad (SPIEKBRIEF), de woorden uit de woordenlijsten. Hier staat alleen wat je aan het woord ziet of hoort."""

from ..les import Keuzeregel, Regel, Woordregel

STEUN = {"mv": "Zeg het meervoud hardop. Hoe eindigt het woord, en is de klank kort of lang?",
         "vk": "Kijk naar het einde van het woord. Is de klank ervoor kort of lang?"}
WELKE_REGEL = "Welke regel past hier?"
SCHRIJF = "Schrijf nu het hele woord."
KLAAR = "Zo schrijf je het."
DAAROM = "Daarom past deze regel."

# {lijst: {regel (of twee regels die op het blad samen staan): de naam in het menu}}
NAMEN = {
    "mv": {"en": "Meestal -en", "s": "Met -s", "eren": "Met -eren", "verdubbel": "Korte klank: verdubbelen",
           "open": "Lange klank: één letter", ("f_v", "s_z"): "f wordt v, s wordt z", "apostrof": "Met 's",
           "ie_ee": "Na -ie en -ee: -ën", "afwijkend": "Uitzonderingen"},
    "vk": {"je": "Met -je", "tje": "Met -tje", "pje": "Met -pje", "etje": "Korte klank: -etje", "kje": "Op -ing: -inkje",
           "klinker": "Op a, o of u", "onregelmatig": "Uitzonderingen"},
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
}


def op_blad(brief, begin):
    """(de regel van het blad die zo begint, haar voorbeeld eronder)."""
    i = next(i for i, (tekst, _) in enumerate(brief) if tekst.strip().startswith(begin))
    return brief[i][0].strip(), brief[i + 1][0].strip()


def lessen(soort, brief, begin):
    """`Onderwerp.les`: {regel: (naam, een voorbeeld van het blad)}. begin = {regel: hoe ze op het blad begint}."""
    return {r: (naam, op_blad(brief, begin[r[0] if isinstance(r, tuple) else r])[1].split(",")[0].split(" (")[0])
            for r, naam in NAMEN[soort].items()}


def regels(soort, w, juist, vraag, voor, brief, begin, mogelijk):
    """De regels van het voorbeeld. mogelijk = de spellingregels van dit leerjaar: daaruit kiest het kind bij Probeer."""
    regel = op_blad(brief, begin[w["regel"]])[0]
    keuzes = tuple(dict.fromkeys(op_blad(brief, begin[r])[0] for r in begin if r in mogelijk))
    return [Regel(vraag),
            Regel(f"{w['woord']}: {WAT[soort][w['regel']](w['woord'])}", STEUN[soort], None, STEUN[soort]),
            Keuzeregel(regel, DAAROM, (0, len(regel)), WELKE_REGEL, keuzes),
            Woordregel(f"{voor} {juist}", KLAAR, (len(voor) + 1, len(voor) + 1 + len(juist)), SCHRIJF)]
