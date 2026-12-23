"""Frans typen en nakijken (F1, 0.66): accenten, snelcodes, het lidwoord. Zonder curses.

- Accenten: een Belgisch toetsenbord heeft é è à ç ù; voor de andere zijn er snelcodes (e' wordt é, e` è, e^ ê,
  e" ë, c, ç …) en een rij letters om op te klikken onder het antwoordvak (terminal). In de ASCII-modus (geen speciale
  tekens op het scherm) tellen de accenten niet mee.
- œ: geen toetsenbord heeft die letter. Typ oe: in een woord met œ (soeur, coeur, oeuf …) wordt het vanzelf œ zodra
  het woord er staat (`oe_woord`, de ontwikkelaar 14/12); poème, Noël of coefficient blijven zoals ze zijn.
- Nakijken: kleine letters, ’ wordt ', œ wordt oe (soeur telt dus ook als juist), "l' école" wordt "l'école", een punt of
  uitroepteken op het einde telt niet.
- Het lidwoord: le, la, l', les (bepaald) en un, une, des (onbepaald) vooraan.
"""

import re
import unicodedata

from ..werkwijze import hoofdletter

ACCENTEN = "éèêëàâçîïôùû"   # de rij om op te klikken
SNELCODES = {"e'": "é", "e`": "è", "e^": "ê", 'e"': "ë", "a`": "à", "a^": "â", "c,": "ç", "i^": "î", 'i"': "ï",
             "o^": "ô", "u`": "ù", "u^": "û"}
SNEL_TEKENS = "'’`^\"," # de tekens die een snelcode afsluiten (het antwoordvak neemt ze)
OE_WOORDEN = ("sœur", "cœur", "œuf", "bœuf", "œil", "nœud", "vœu", "œuvre")   # meervoud: de s komt er gewoon achter
_OE = {w.replace("œ", "oe"): w for w in OE_WOORDEN}
_LAATSTE_WOORD = re.compile(r"[^\W\d_]+$")
BEPAALD = ("le", "la", "l'", "les")
ONBEPAALD = ("un", "une", "des")


def snelcode(buf):
    """Na elk getypt teken: e' wordt é (ook E' wordt É), e` è …; soeur wordt sœur (`oe_woord`). Wat geen snelcode is,
    blijft staan."""
    if len(buf) >= 2:
        staart = buf[-2:].replace("’", "'")
        nieuw = SNELCODES.get(staart.lower())
        if nieuw is not None:
            return buf[:-2] + (nieuw.upper() if staart[0].isupper() else nieuw)
    return oe_woord(buf)


def oe_woord(buf):
    """Staat er op het einde een heel woord met oe dat met œ geschreven wordt (soeur, Coeur, oeuf), dan wordt het œ.
    Alleen die woorden: poème en Noël hebben geen œ. In de ASCII-modus niet (daar staat œ er toch als oe)."""
    from ..taal import spelling as SP   # hier, niet bovenaan: spelling gebruikt de kern al bij het laden
    m = _LAATSTE_WOORD.search(buf)
    if not m or SP.ZONDER_TEKENS or (nieuw := _OE.get(m.group().lower())) is None:
        return buf
    if m.group()[0].isupper():
        nieuw = hoofdletter(nieuw)   # Soeur → Sœur, Oeuf → Œuf
    return buf[:m.start()] + nieuw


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


# Hier houdt de spelling van 1990 de û: anders is het een ander woord (du, sur, mur, mure).
_HOUDT_DAKJE = re.compile(r"\b(?:dû|sûre?s?|mûre?s?)\b")


def spelling_1990(tekst):
    """Hetzelfde in de spelling van 1990 (Bijlage 1, de scholen in Wallonië en Brussel): geen ^ op i en u (aout, diner)."""
    if _HOUDT_DAKJE.search(tekst):
        return tekst
    return tekst.translate(str.maketrans("îûÎÛ", "iuIU"))


def gelijk(getypt, juist, accenten=True):
    """Is het getypte hetzelfde als het juiste antwoord (na normaal)? De spelling van 1990 is ook juist (diner = dîner), een ^ te veel
    niet. accenten=False: zonder op de accenten te letten (de ASCII-modus)."""
    a, b = normaal(getypt), normaal(juist)
    return a in (b, spelling_1990(b)) if accenten else zonder_accent(a) == zonder_accent(b)
