"""Starters voor de modi: elk een functie f(app, kruimel) die een bestaand oefenscherm opent.

Ze doen wat de oude menu's deden na de keuze van de vorm: het niveau vragen (waar dat nu gebeurt), de oefening
onthouden voor 'Verder' en ze starten. Met functools.partial vastgezet in de registry."""

from functools import partial

from ...kern import catalogus
from ...kern import snelrekenen as SR
from ..beta import oefenaar_klasse
from ..oefenaar import Oefenaar
from ..schermen import eenheden as EH
from ..schermen.snelrekenen import Snelrekenen

_VORM_NAAM = {"vrij": "Vrij oefenen", "reeks": "Reeks van 10"}
_EENHEDEN_VORM = {"vrij": "Vrij oefenen", "reeks": "Reeks van 10", "tabel": "Tabel-oefening"}


def _oefenaar(vid, vorm, domein, app, kr):
    o = catalogus.ONDERWERPEN[vid]
    scherm = oefenaar_klasse(domein, app)(app, kr, [o], domein)  # de nieuwe schermen als ze aan staan (beta.aan)
    niveau = scherm.kies_niveau(kr + [_VORM_NAAM[vorm]], o)
    if niveau is None:
        return
    app.onthoud_oefening({"onderwerp": "oefenaar", "vaardigheid": o.id, "vorm": vorm, "niveau": niveau,
                          "domein": domein})
    scherm.start(o, vorm, niveau)


def _eenheden(maat, vorm, app, kr):
    EH.maten_oefenaar(app, kr).oefen(vorm, maat, kr + [_EENHEDEN_VORM[vorm]])


def _snel(soort, modus, app, kr):
    Snelrekenen(app).ronde(kr + [SR.MODI[modus]], soort, modus)


def _spiek_oefenaar(vid, app, kr):
    o = catalogus.ONDERWERPEN[vid]
    Oefenaar(app, kr, [o], "").spiekbrief(kr, o)


def _spiek_eenheden(app, kr):
    EH.spiekbrief(app, kr)


def oefenaar(vid, vorm, domein):
    return partial(_oefenaar, vid, vorm, domein)


def eenheden(maat, vorm):
    return partial(_eenheden, maat, vorm)


def snel(soort, modus):
    return partial(_snel, soort, modus)


def spiek_oefenaar(vid):
    return partial(_spiek_oefenaar, vid)


spiek_eenheden = _spiek_eenheden
