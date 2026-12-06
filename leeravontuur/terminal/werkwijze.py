"""De vaste werkwijze van elke oefening (docs/architectuur.md): de soorten invoer en hun hints, de tweede kans, het
klad, de teksten na een tip. Eén plaats voor de Oefenaar en de vakken die hij tekent (oefenscherm, taalvakken,
vraagstukvakken)."""

from . import balk as B
from . import rooster as R
from . import tabel as T
from . import vraagstuk as VI
from . import werkwoord as WW
from . import zinsdelen as ZD

REEKS = 10
LOF = ["Goed zo!", "Super!", "Knap gedaan!", "Prima!", "Helemaal juist!", "Top!"]
HINTS = {"getal": "Kommagetal? Gebruik een komma: 0,25. Negatief? Typ een min: -5",
         "janee": "Typ ja of nee en druk Enter.",
         "lijn": "Pijl ▼ op het juiste streepje en Enter. Ligt het ertussen? Zoom in met +",
         "breuk": "Typ een breuk met /: 3/4 · een gemengd getal met een spatie: 1 3/4",
         "vergelijk": "Typ < (kleiner dan), > (groter dan) of = (gelijk aan) en druk Enter.",
         "duur": "Typ uren en minuten, bv. 2 u 15 min (of 2u15).",
         "klok": "Typ zoals altijd: 11.15 of 1115 (de : komt vanzelf). Backspace = terug.",
         "woord": "Typ scherp, recht, stomp, gestrekt of vol en druk Enter.",
         "plek": "Eerst de letter (of x), dan het getal (of y): bv. C4 of (3, −2).",
         "klokwoord": "Typ in woorden, bv. kwart over drie of vijf voor half vier."}
ONLEESBAAR = {"janee": "Typ ja of nee.", "breuk": "Typ een breuk, bv. 3/4 (of 1 3/4).",
              "vergelijk": "Typ <, > of =.",
              "duur": "Typ uren en minuten, bv. 2 u 15 min. Minuten: hoogstens 59.",
              "klok": "Typ een tijdstip, bv. 11.15 u. Minuten: hoogstens 59.",
              "woord": "Typ scherp, recht, stomp, gestrekt of vol.",
              "plek": "Typ bv. C4 (of (3, −2) in een assenstelsel).",
              "klokwoord": "Typ bv. kwart over drie, half vier of vijf voor half vier."}
VAK = {"klokwoord": 22}  # breedte van het antwoordvak (standaard 12)
LINKS = 60  # met een klokvenster blijft de tekst links van deze kolom (het venster is hoogstens een kwart breed)
# invoersoorten met een eigen invoer-object
INVOER = {**R.INVOER, **B.INVOER, **VI.INVOER, **T.INVOER, "zinsdelen": ZD.ZinsdelenInvoer,
          "werkwoord": WW.WerkwoordInvoer}
# de vaste werkwijze: geen tweede kans waar raden te makkelijk is, of waar het object zelf stap voor stap nakijkt
# (een invoer-object zegt dat zelf met `geen_tweede_kans = True`)
GEEN_TWEEDE_KANS = {"janee", "vergelijk"} | {k for k, c in INVOER.items() if getattr(c, "geen_tweede_kans", False)}
TAB, KLAD, ANTWOORD = 9, "klad", "antwoord"
KLAD_BREED = 54
KLAD_HINT = "Rekenregel + Enter (bv. 70 : 7 = 10) · lege regel of Tab = antwoord"
MEER_HULP = " Nog hulp nodig? Druk nog eens F1: de leerstof."  # na de laatste tip (#20)
KORT_HULP = " Nog eens F1: de leerstof."  # na de hulp van een invoer-object


def vraagtekst(v):
    """De vraag zoals in het rapport ('7 × 8 = ?'; een vraagstuk eindigt zelf al op een vraagteken, een zin om te
    ontleden is de zin zelf, een zin met een gat ook)."""
    zin = getattr(INVOER.get(v.invoer), "vraag_is_zin", False)
    return v.tekst if v.tekst.endswith("?") or zin else v.tekst + " ?"
