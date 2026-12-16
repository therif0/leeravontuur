"""De vaste werkwijze van elke oefening (docs/architectuur.md): de soorten invoer en hun hints, de tweede kans, het
klad. De teksten voor het kind staan in kern/werkwijze.py. Eén plaats voor de Oefenaar en de vakken die hij tekent (oefenscherm, taalvakken,
vraagstukvakken)."""

from ..kern.frans import accenten as FA
from ..kern.frans import taalniveau as FT
from . import balk as B
from . import invultabel as IT
from . import keuzes as K
from . import leestekst as LT
from . import rasterveld as RV
from . import rooster as R
from . import schatten as SC
from . import spellingstappen as ST
from . import speurneus as SP
from . import tabel as T
from . import vraagstuk as VI
from . import werkwoord as WW
from . import woordsoorten as WS
from . import zinsdelen as ZD

REEKS = 10
VAK = {"klokwoord": 22, "getalwoord": 44, "tekst": 24, "spelling": 20, "frans": 24}  # breedte van het antwoordvak (anders VAK_STANDAARD)
EXTRA_TEKENS = {"spelling": "'’", "frans": FA.SNEL_TEKENS}  # wat een gewoon antwoordvak hier ook neemt (Scherm.bewerk): auto's
VAK_STANDAARD = 12
VAK_ZIN = 44   # een Franse zin typen (Naar het Frans, F7): het vak groeit mee met de verwachte zin

# invoersoorten met een eigen invoer-object
INVOER = {**R.INVOER, **B.INVOER, **K.INVOER, **IT.INVOER, **RV.INVOER, **VI.INVOER, **SP.INVOER, **SC.INVOER,
          **T.INVOER, **LT.INVOER, "zinsdelen": ZD.ZinsdelenInvoer,
          "woordsoorten": WS.WoordsoortenInvoer, "werkwoord": WW.WerkwoordInvoer,
          "spellingstappen": ST.SpellingInvoer}
# de vaste werkwijze: geen tweede kans waar raden te makkelijk is, of waar het object zelf stap voor stap nakijkt
# (een invoer-object zegt dat zelf met `geen_tweede_kans = True`)
GEEN_TWEEDE_KANS = {"janee", "vergelijk"} | {k for k, c in INVOER.items() if getattr(c, "geen_tweede_kans", False)}
KLAD, ANTWOORD = "klad", "antwoord"
KLAD_BREED = 54


def vraagtekst(v):
    """De vraag zoals in het rapport ('7 × 8 = ?'; een vraagstuk eindigt zelf al op een vraagteken, een zin om te
    ontleden is de zin zelf, een zin met een gat ook)."""
    zin = getattr(INVOER.get(v.invoer), "vraag_is_zin", False)
    tekst = FT.vaste_tekst(v)   # Frans (#180): de vraag op het niveau, ook als F4 nu het Nederlands toont
    if (getattr(v, "data", None) or {}).get("zin_vraag"):   # de kern zegt het (F7): "Wat betekent:   J'ai un chat noir." is al een vraag
        return tekst
    return tekst if tekst.endswith("?") or zin else tekst + " ?"   # de bewaarde vraag van de andere onderwerpen blijft


def vak_lengte(v):
    """Zoveel tekens neemt het antwoordvak: per soort invoer (VAK), een Franse zin krijgt een breed vak (de kern zegt
    het met data["zin_typen"], want ook een andere juiste vorm moet passen: Où est-ce que tu habites?)."""
    if v.invoer == "frans" and v.data.get("zin_typen"):
        return VAK_ZIN
    return VAK.get(v.invoer, VAK_STANDAARD)
