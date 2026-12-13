"""Frans typen en nakijken (F1, 0.66): accenten, snelcodes, het lidwoord. Zonder curses.

- Accenten: een Belgisch toetsenbord heeft é è à ç ù; voor de andere zijn er snelcodes (e' wordt é, e` è, e^ ê,
  e" ë, c, ç …) en een rij letters om op te klikken onder het antwoordvak (terminal). In de ASCII-modus (geen speciale
  tekens op het scherm) tellen de accenten niet mee.
- Nakijken: kleine letters, ’ wordt ', œ wordt oe (niemand kan œ typen), "l' école" wordt "l'école", een punt of
  uitroepteken op het einde telt niet.
- Het lidwoord: le, la, l', les (bepaald) en un, une, des (onbepaald) vooraan.
"""

import re
import unicodedata

ACCENTEN = "éèêëàâçîïôùû"   # de rij om op te klikken
SNELCODES = {"e'": "é", "e`": "è", "e^": "ê", 'e"': "ë", "a`": "à", "a^": "â", "c,": "ç", "i^": "î", 'i"': "ï",
             "o^": "ô", "u`": "ù", "u^": "û"}
SNEL_TEKENS = "'’`^\"," # de tekens die een snelcode afsluiten (het antwoordvak neemt ze)
BEPAALD = ("le", "la", "l'", "les")
ONBEPAALD = ("un", "une", "des")


def snelcode(buf):
    """Na elk getypt teken: e' wordt é (ook E' wordt É), e` è … Wat geen snelcode is, blijft staan."""
    if len(buf) < 2:
        return buf
    staart = buf[-2:].replace("’", "'")
    nieuw = SNELCODES.get(staart.lower())
    if nieuw is None:
        return buf
    return buf[:-2] + (nieuw.upper() if staart[0].isupper() else nieuw)


def zonder_accent(tekst):
    """De letters zonder accent (é → e, ç → c, œ → oe)."""
    t = (tekst or "").replace("œ", "oe").replace("Œ", "Oe")
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")


def normaal(tekst):
    """Zo kijken we na: kleine letters, ’ → ', œ → oe, geen spatie na l' (of j', d'), geen . ! ? op het einde."""
    t = (tekst or "").replace("’", "'").replace("‘", "'").replace("œ", "oe").replace("Œ", "oe").lower()
    t = " ".join(t.split()).rstrip(" .!?")
    return re.sub(r"\b([ldjmnst]|qu)' +", r"\1'", t)


def lidwoord(tekst):
    """(lidwoord, de rest): "le chien" → ("le", "chien"), "l'école" → ("l'", "école"), "chien" → (None, "chien")."""
    t = normaal(tekst)
    if t.startswith("l'"):
        return "l'", t[2:]
    if t.startswith("l ") and len(t) > 2:   # l zonder apostrof (een tikfout: de diagnose zegt het)
        return "l", t[2:]
    eerste, _, rest = t.partition(" ")
    if rest and eerste in BEPAALD + ONBEPAALD:
        return eerste, rest
    return None, t


def kaal(tekst):
    """Het woord zonder lidwoord."""
    return lidwoord(tekst)[1]


def gelijk(a, b, accenten=True):
    """Zijn a en b hetzelfde (na normaal)? accenten=False: zonder op de accenten te letten (de ASCII-modus)."""
    a, b = normaal(a), normaal(b)
    return a == b if accenten else zonder_accent(a) == zonder_accent(b)
