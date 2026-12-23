"""Laadt alle vaardigheden, zodat het register (kern/vaardigheden.py) volledig is."""

from . import vaardigheden
from .onderwerp import ONDERWERPEN  # noqa: F401
from .wiskunde import (breuken, breuken_zien, cijferen, data, echt, eenheden, figuren, getallen, grootheden,  # noqa: F401
                       hoofdrekenen, klok,
                       meetkunde, procenten, spiegelen, verhoudingen, vraagstukken)  # (registreren zich bij het importeren)
from .taal import (alle_tijden, bijzondere_vormen, lezen, schrijven, spelling, werkwoorden,  # noqa: F401
                   woordenboek, woordenschat,
                   taaldossier, woordsoorten, zinnen_bouwen, zinsontleding)
from .frans import woordenschat as frans_woordenschat  # noqa: F401  (F1, 0.66)
from .frans import getallen as frans_getallen, lidwoorden as frans_lidwoorden, woordveld as frans_woordveld  # noqa: F401  (F2)
from .frans import werkwoorden as frans_werkwoorden  # noqa: F401  (F3)
from .frans import tijden as frans_tijden  # noqa: F401  (F4)
from .frans import voornaamwoorden as frans_voornaamwoorden  # noqa: F401  (F5)
from .frans import zinnen as frans_zinnen  # noqa: F401  (F6)
from .frans import lezen as frans_lezen  # noqa: F401  (F7)
from .frans import cultuur as frans_cultuur, uit_het_hoofd as frans_uit_het_hoofd  # noqa: F401  (F8)


def naam(vaardigheid_id):
    v = vaardigheden.REGISTER.get(vaardigheid_id)
    return v.naam if v else vaardigheid_id


def denkfout(code):
    return vaardigheden.DENKFOUTEN.get(code, code)
