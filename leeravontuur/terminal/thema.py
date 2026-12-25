"""Kleurenthema's. Schermen vragen een ROL ("goed", "fout", "accent" …), nooit een kleur.

Zo werkt elk thema overal: standaard, kleurenblind (rood-groen of blauw-geel), hoog contrast
en geen kleur. Juist en fout hebben op het scherm altijd ook een symbool (✔ ✘ !), zodat kleur
nooit de enige aanwijzing is.
"""

import curses
from functools import lru_cache

# de zinsdelen (Taal, docs/taal.md): één vaste kleur per label, altijd met de afkorting erbij. Als een markeerstift
# (de ontwikkelaar, 8/11: de kleuren van de stiften thuis): zwarte tekst op een lichte achtergrond. pv geel, o blauw,
# lv groen, mv roze, het gezegde (wwg of nwg, nooit samen in een zin) oranje, de bwb paars.
ZINSDEEL_ROLLEN = ("z_pv", "z_o", "z_wwg", "z_nwg", "z_lv", "z_mv", "z_bwb")
# de woordsoorten (Taal T1, docs/taal.md): ook als een markeerstift. zn blauw, lidw grijs, bn groen, ww rood (zoals de
# pv: de pv is altijd een ww), telw geel, vz cyaan, bijw oranje, vw paars, vnw roze. Met 8 kleuren vallen er samen;
# de afkorting staat er altijd onder.
WOORDSOORT_ROLLEN = ("w_zn", "w_lidw", "w_bn", "w_ww", "w_telw", "w_vz", "w_bijw", "w_vw", "w_vnw")
_WOORDSOORTEN = {
    "w_zn": ("zwart", (111, "cyaan"), False), "w_lidw": ("zwart", (250, "wit"), False),
    "w_bn": ("zwart", (120, "groen"), False), "w_ww": ("zwart", (210, "rood"), False),
    "w_telw": ("zwart", (227, "geel"), False), "w_vz": ("zwart", (159, "cyaan"), False),
    "w_bijw": ("zwart", (215, "geel"), False), "w_vw": ("zwart", (183, "magenta"), False),
    "w_vnw": ("zwart", (218, "magenta"), False),
}
# kleurenblind (Okabe-Ito, zoals de zinsdelen): bn blauwgroen, ww oranje, vnw roodpaars, vw blauw
_WOORDSOORTEN_KLEURENBLIND = {
    **_WOORDSOORTEN, "w_bn": ("zwart", (79, "groen"), False), "w_ww": ("zwart", (214, "rood"), False),
    "w_vw": ("zwart", (147, "blauw"), False), "w_vnw": ("zwart", (175, "magenta"), False),
}
# de schermen met vakken (werk/afgewerkt/schermen.md, de ontwikkelaar 22/11): de vraag in oranje op een donkergrijze band, de cursor waar
# je invult donkergeel, de rand van een vak gedimd (het vak waar je typt: in een kleur). Een vraagstuk: de vraagzin in
# het oranje van de vraag, zonder band (de ontwikkelaar, 4/12; werk/afgewerkt/vraagstukken-scherm.md).
# Frans (F1, docs/plan.md D2): het lidwoord in een kleur, zodat het geslacht mee onthouden wordt: le blauw, la rood,
# l' en les een eigen kleur (die zeggen het geslacht niet). Het lidwoord staat er altijd bij (de kleur is een extra).
FRANS_ROLLEN = ("fr_le", "fr_la", "fr_l")
_FRANS = {"fr_le": ((75, "blauw"), -1, True), "fr_la": ((211, "rood"), -1, True), "fr_l": ((177, "magenta"), -1, True)}
# kleurenblind: niet cyaan en oranje, dat zijn daar goed en fout
_FRANS_KLEURENBLIND = {"fr_le": ((69, "blauw"), -1, True), "fr_la": ((213, "magenta"), -1, True),
                       "fr_l": ((229, "geel"), -1, True)}
VAK_ROLLEN = ("vraag", "band", "invulcursor", "rand", "rand_focus", "vraagzin")
ROLLEN = ("titel", "voet", "knop", "bold", "dim", "goed", "fout", "accent", "accent2",
          "cursor", "goedvak", "foutvak", "veld", "info", *ZINSDEEL_ROLLEN, *WOORDSOORT_ROLLEN, *VAK_ROLLEN,
          *FRANS_ROLLEN)

# kleur = naam, of (nummer bij 256 kleuren, naam bij 8 kleuren); -1 = de achtergrond van het programma (_ACHTER).
# Het programma tekent zijn eigen donkere achtergrond en kiest vaste nummers (vanaf 16) uit het 256-palet: de eerste 16
# kleuren en de standaardkleuren kiest elke terminal zelf (een wit venster, groen op zwart …), en dan is een kleur niet
# meer te lezen of betekent ze iets anders. Alleen "geen kleur" volgt de terminal. Elke rol haalt een contrast van
# minstens 4,5 (WCAG AA, tests/test_contrast.py).
_ZWART, _WIT = "zwart", "wit"
_ACHTER, _TEKST = (233, "zwart"), (252, "wit")
eigen_achtergrond = True   # False: de terminal is zelf al donker (terminal/achtergrond.py), dan laten we haar zoals ze is
_VAST = {"zwart": 16, "wit": 255, "groen": 42, "rood": 203, "geel": 226, "cyaan": 38, "blauw": 75, "magenta": 177}
# in elk thema: gewone tekst, gedimde tekst (nog goed te lezen) en de rand van een vak. rol: (tekst, achtergrond, vet)
_GEWOON = {"": (_TEKST, -1, False), "bold": (_TEKST, -1, True), "veld": (_TEKST, -1, False),
           "dim": ((247, "wit"), -1, False), "rand": ((243, "wit"), -1, False)}

PALETTEN = {
    "standaard": {
        **_GEWOON,
        "titel": ("zwart", "cyaan", False), "voet": ("zwart", "cyaan", False),
        "knop": ("cyaan", "zwart", True),
        "goed": ("groen", -1, True), "fout": ("rood", -1, True),
        "accent": ("geel", -1, True), "accent2": ("cyaan", -1, True),
        "cursor": ("zwart", "geel", False), "goedvak": ("zwart", "groen", False),
        "foutvak": ("wit", (160, "rood"), True), "info": ("cyaan", -1, False),
        "z_pv": ("zwart", (227, "geel"), False), "z_o": ("zwart", (117, "cyaan"), False),
        "z_lv": ("zwart", (120, "groen"), False), "z_mv": ("zwart", (213, "magenta"), False),
        "z_wwg": ("zwart", (215, "rood"), False), "z_nwg": ("zwart", (215, "rood"), False),
        "z_bwb": ("zwart", (183, "wit"), False), **_WOORDSOORTEN, **_FRANS,
        "vraag": ((208, "geel"), (236, "zwart"), True), "band": (_WIT, (236, "zwart"), False),
        "invulcursor": ("zwart", (178, "geel"), False), "rand_focus": ("cyaan", -1, True),
        "vraagzin": ((208, "geel"), -1, True),
    },
    # Okabe-Ito-kleuren: blauw en oranje blijven te onderscheiden bij rood-groen-kleurenblindheid
    "rood-groen": {
        **_GEWOON,
        "titel": (_WIT, (25, "blauw"), True), "voet": (_WIT, (25, "blauw"), False),
        "knop": ((117, "cyaan"), "zwart", True),
        "goed": ((33, "cyaan"), -1, True), "fout": ((208, "geel"), -1, True),
        "accent": (_WIT, -1, True), "accent2": ((117, "magenta"), -1, True),
        "cursor": ("zwart", (255, "wit"), False), "goedvak": (_WIT, (25, "blauw"), True),
        "foutvak": ("zwart", (208, "geel"), False), "info": ((117, "cyaan"), -1, False),
        "z_pv": ("zwart", (227, "geel"), False), "z_o": ("zwart", (117, "cyaan"), False),
        "z_lv": ("zwart", (36, "groen"), False), "z_mv": ("zwart", (175, "magenta"), False),
        "z_wwg": ("zwart", (214, "rood"), False), "z_nwg": ("zwart", (214, "rood"), False),
        "z_bwb": (_WIT, (25, "blauw"), True), **_WOORDSOORTEN_KLEURENBLIND, **_FRANS_KLEURENBLIND,
        "vraag": (_WIT, (236, "zwart"), True), "band": (_WIT, (236, "zwart"), False),  # oranje = fout hier
        "invulcursor": ("zwart", (255, "wit"), False), "rand_focus": (_WIT, -1, True),
        "vraagzin": (_WIT, -1, True),  # oranje = fout hier
    },
    # bij blauw-geel-kleurenblindheid blijven rood en blauwgroen goed te onderscheiden
    "blauw-geel": {
        **_GEWOON,
        "titel": (_WIT, (124, "rood"), True), "voet": (_WIT, (124, "rood"), False),
        "knop": ((210, "rood"), "zwart", True),
        "goed": ((37, "cyaan"), -1, True), "fout": ((203, "rood"), -1, True),
        "accent": (_WIT, -1, True), "accent2": ((201, "magenta"), -1, True),
        "cursor": ("zwart", (255, "wit"), False), "goedvak": ("zwart", (37, "cyaan"), False),
        "foutvak": (_WIT, (160, "rood"), True), "info": ((37, "cyaan"), -1, False),
        "z_pv": ("zwart", (227, "geel"), False), "z_o": ("zwart", (117, "cyaan"), False),
        "z_lv": ("zwart", (36, "groen"), False), "z_mv": ("zwart", (175, "magenta"), False),
        "z_wwg": ("zwart", (214, "rood"), False), "z_nwg": ("zwart", (214, "rood"), False),
        "z_bwb": (_WIT, (25, "blauw"), True), **_WOORDSOORTEN_KLEURENBLIND, **_FRANS_KLEURENBLIND,
        "vraag": (_WIT, (236, "zwart"), True), "band": (_WIT, (236, "zwart"), False),  # oranje = fout hier
        "invulcursor": ("zwart", (255, "wit"), False), "rand_focus": (_WIT, -1, True),
        "vraagzin": (_WIT, -1, True),  # oranje = fout hier
    },
    "contrast": {
        **_GEWOON, "dim": ("wit", -1, False), "rand": ("wit", -1, False),
        "titel": ("zwart", "wit", False), "voet": ("zwart", "wit", False),
        "knop": ("wit", "zwart", True),
        "goed": ("wit", -1, True), "fout": ("wit", -1, True),
        "accent": ("wit", -1, True), "accent2": ("wit", -1, True),
        "cursor": ("zwart", "wit", False), "goedvak": ("zwart", "wit", False),
        "foutvak": ("zwart", "wit", False), "info": ("wit", -1, False),
        **{rol: ("wit", -1, True) for rol in FRANS_ROLLEN},  # het lidwoord staat er altijd bij
        **{rol: ("zwart", "wit", False) for rol in (*ZINSDEEL_ROLLEN, *WOORDSOORT_ROLLEN)},  # hoog contrast: het verschil zit in de afkorting
        "vraag": ("zwart", "wit", True), "band": ("zwart", "wit", False), "invulcursor": ("zwart", "wit", False),
        "rand_focus": ("wit", -1, True), "vraagzin": ("wit", -1, True),
    },
}

# Zonder kleur: alleen vet, onderlijnd, omgekeerd (ook voor terminals zonder kleuren)
def _mono():
    A = curses
    return {
        "titel": A.A_REVERSE, "voet": A.A_REVERSE, "knop": A.A_REVERSE | A.A_BOLD,
        "bold": A.A_BOLD, "dim": A.A_DIM, "goed": A.A_BOLD, "fout": A.A_BOLD | A.A_UNDERLINE,
        "accent": A.A_BOLD, "accent2": A.A_UNDERLINE, "cursor": A.A_REVERSE,
        "goedvak": A.A_REVERSE, "foutvak": A.A_REVERSE | A.A_UNDERLINE,
        "veld": A.A_UNDERLINE, "info": 0, "": 0,
        **{rol: A.A_REVERSE | (A.A_UNDERLINE if rol == "z_pv" else 0) for rol in ZINSDEEL_ROLLEN},
        **{rol: A.A_REVERSE for rol in WOORDSOORT_ROLLEN},
        "fr_le": A.A_BOLD, "fr_la": A.A_BOLD | A.A_UNDERLINE, "fr_l": A.A_UNDERLINE,
        "vraag": A.A_REVERSE | A.A_BOLD, "band": A.A_REVERSE, "invulcursor": A.A_REVERSE,
        "rand": A.A_DIM, "rand_focus": A.A_BOLD, "vraagzin": A.A_BOLD,
    }


_ACHT = {"zwart": "COLOR_BLACK", "rood": "COLOR_RED", "groen": "COLOR_GREEN", "geel": "COLOR_YELLOW",
         "blauw": "COLOR_BLUE", "magenta": "COLOR_MAGENTA", "cyaan": "COLOR_CYAN", "wit": "COLOR_WHITE"}


def _kleur(k, veel):
    if k == -1 and not eigen_achtergrond:
        return -1
    nummer, naam = _ACHTER if k == -1 else k if isinstance(k, tuple) else (_VAST[k], k)
    return nummer if veel else getattr(curses, _ACHT[naam])


def maak(naam, kleuren=True):
    """Geeft {rol: curses-attribuut}. Zonder (mogelijke) kleuren: het mono-thema."""
    mono = _mono()
    if naam == "geen-kleur" or not kleuren:
        return mono
    try:
        if not curses.has_colors():
            return mono
        curses.start_color()
        _paren.clear()  # op Windows wist start_color() alle kleurparen: de pixels maken de hunne opnieuw
        try:
            curses.use_default_colors()  # "geen kleur" (later gekozen) volgt de terminal
        except curses.error:
            pass
        veel = curses.COLORS >= 256
        attrs = dict(mono)
        for i, (rol, (vg, ag, vet)) in enumerate(PALETTEN.get(naam, PALETTEN["standaard"]).items(), 1):
            curses.init_pair(i, _kleur(vg, veel), _kleur(ag, veel))
            attrs[rol] = curses.color_pair(i) | (curses.A_BOLD if vet else 0)
        attrs["veld"] |= curses.A_UNDERLINE
        if not veel:  # 8 kleuren: geen grijs, dan dimt de terminal
            attrs["dim"] |= curses.A_DIM
            attrs["rand"] |= curses.A_DIM
        return attrs
    except curses.error:
        return mono


# ---- pixels (avatar) ------------------------------------------------------------
# Kleurparen voor pixels worden pas gemaakt als ze nodig zijn, vanaf paarnummer _EERSTE.

_EERSTE = 46  # na de kleurparen van het palet (een test bewaakt het)
_paren = {}


def _hoeveel_paren():
    """Zoveel kleurparen kunnen we gebruiken: een teken onthoudt zijn paar in 8 bits (curses.color_pair(300) geeft paar 44), ook als de
    terminal er 65.536 belooft. Erboven krijgt een pixel de kleuren van een ander paar."""
    return min(curses.COLOR_PAIRS, 256)


_ACHT_RGB = {"COLOR_BLACK": (0, 0, 0), "COLOR_RED": (205, 49, 49), "COLOR_GREEN": (13, 188, 121),
             "COLOR_YELLOW": (229, 229, 16), "COLOR_BLUE": (36, 114, 200), "COLOR_MAGENTA": (188, 63, 188),
             "COLOR_CYAN": (17, 168, 205), "COLOR_WHITE": (229, 229, 229)}


def _rgb(hexkleur):
    return tuple(int(hexkleur[i:i + 2], 16) for i in (1, 3, 5))


@lru_cache(maxsize=None)
def _naar_256(hexkleur):
    r, g, b = _rgb(hexkleur)
    stap = lambda c: 0 if c < 48 else 1 if c < 115 else (c - 35) // 40
    ri, gi, bi = stap(r), stap(g), stap(b)
    kubus = 16 + 36 * ri + 6 * gi + bi
    niveaus = [0, 95, 135, 175, 215, 255]
    fout_kubus = sum((a - niveaus[i]) ** 2 for a, i in zip((r, g, b), (ri, gi, bi)))
    grijs = round((r + g + b) / 3)
    gi_ = max(0, min(23, round((grijs - 8) / 10)))
    gv = 8 + 10 * gi_
    fout_grijs = sum((a - gv) ** 2 for a in (r, g, b))
    return 232 + gi_ if fout_grijs < fout_kubus else kubus


@lru_cache(maxsize=None)
def _naar_8(hexkleur):
    r, g, b = _rgb(hexkleur)
    beste = min(_ACHT_RGB, key=lambda n: sum((a - c) ** 2 for a, c in zip((r, g, b), _ACHT_RGB[n])))
    return getattr(curses, beste)


def pixels_mogelijk():
    """Kunnen we gekleurde pixels tekenen? (anders gebruikt de avatar een tekstgezichtje)"""
    try:
        return curses.has_colors() and _hoeveel_paren() > _EERSTE + 8
    except curses.error:
        return False


# Pixels die een kleur van het thema volgen (bv. het cm²-rooster): pixelrol → rol in het palet, of een eigen kleur
PIXELROLLEN = {"vulling": "accent2", "rand": "accent", "lijn": ((240, "wit"),)}


def _pixelkleur(rol, thema_naam, veel):
    if rol is None:
        return _kleur(-1, veel)
    bron = PIXELROLLEN[rol]
    spec = bron[0] if isinstance(bron, tuple) else PALETTEN.get(thema_naam, PALETTEN["standaard"])[bron][0]
    return _kleur(spec, veel)


def _paar(voor, achter):
    """Het kleurpaar voor deze twee kleurnummers, gemaakt als het nog niet bestaat. 0 als de paren op zijn."""
    if (voor, achter) not in _paren:
        nummer = _EERSTE + len(_paren)
        try:
            if nummer >= _hoeveel_paren():
                return 0
            curses.init_pair(nummer, voor, achter)
            _paren[voor, achter] = curses.color_pair(nummer)
        except curses.error:
            return 0
    return _paren[voor, achter]


def nieuw_beeld():
    """Bij het begin van een scherm: zijn meer dan de helft van de paren op, begin dan opnieuw. Alles wordt toch
    opnieuw getekend, dus geen enkele pixel houdt een oude kleur."""
    if _paren and len(_paren) > (_hoeveel_paren() - _EERSTE) // 2:
        _paren.clear()


def achtergrond_mogelijk():
    """Een achtergrond achter de avatar vraagt veel kleurparen: een oude terminal (8 kleuren, 64 paren) heeft er te
    weinig, en toont de avatar dan zonder."""
    try:
        return _hoeveel_paren() >= 256
    except (curses.error, AttributeError):
        return False


def landschap_mogelijk():
    """Het titelscherm: 256 kleuren, en genoeg kleurparen voor elk beeld van de laars die stapt."""
    return achtergrond_mogelijk() and curses.COLORS >= 256


def rol_pixel(boven, onder=None, thema_naam="standaard"):
    """Curses-attribuut voor een halfblok met de kleuren van twee pixelrollen ("vulling", "rand", "lijn" of None)
    in dit thema. 0 als het niet kan (bv. de kleurparen zijn op)."""
    try:
        veel = curses.COLORS >= 256
        return _paar(_pixelkleur(boven, thema_naam, veel), _pixelkleur(onder, thema_naam, veel))
    except curses.error:
        return 0


def pixel(voor, achter=None):
    """Curses-attribuut voor een halfblok met deze voorgrond- en achtergrondkleur ('#rrggbb' of None)."""
    try:
        omzet = _naar_256 if curses.COLORS >= 256 else _naar_8
        return _paar(omzet(voor), omzet(achter) if achter else _kleur(-1, curses.COLORS >= 256))
    except curses.error:
        return 0


# ---- pixels van een beeld in xterm-nummers (het dagboek) ---------------------------

def nummer(hexkleur):
    """Het nummer in het 256-palet dat het dichtst bij deze kleur ligt."""
    return _naar_256(hexkleur)


def vakje(voor, achter):
    """Curses-attribuut voor tekst op een beeld, met kleurnummers uit het 256-palet."""
    return _paar(voor, achter)


def halfblok(boven, onder):
    """(teken, attribuut) voor 2 pixels boven elkaar, met kleurnummers uit het 256-palet. Zuinig met kleurparen: het omgekeerde paar
    is ook goed (▄), en voor 2 gelijke pixels volstaat elk paar waar die kleur in zit. Teken dus eerst de ongelijke."""
    if boven != onder:
        if (boven, onder) not in _paren and (onder, boven) in _paren:
            return "▄", _paren[onder, boven]
        return "▀", _paar(boven, onder)
    for (voor, achter), attr in _paren.items():
        if boven in (voor, achter):
            return " ", attr if boven == achter else attr | curses.A_REVERSE
    return " ", _paar(255 if boven != 255 else 16, boven)
