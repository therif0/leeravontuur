"""Starters voor de modi: elk een functie f(app, kruimel) die een bestaand oefenscherm opent.

Ze doen wat de oude menu's deden na de keuze van de vorm: het niveau vragen (waar dat nu gebeurt), de oefening
onthouden voor 'Verder' en ze starten. Met functools.partial vastgezet in de registry."""

from functools import partial

from ...kern import catalogus
from ...kern import snelrekenen as SR
from ..oefenaar import Oefenaar, vorm_naam
from ..schermen import eenheden as EH
from ..schermen.snelrekenen import Snelrekenen

_EENHEDEN_VORM = {"vrij": "Vrij oefenen", "reeks": "Reeks van 10", "tabel": "Tabel-oefening"}


def _oefenaar(vid, vorm, domein, app, kr):
    o = catalogus.ONDERWERPEN[vid]
    scherm = Oefenaar(app, kr, [o], domein)
    niveau = scherm.kies_niveau(kr + [vorm_naam(o, vorm)], o)
    if niveau is None:
        return
    app.onthoud_oefening({"onderwerp": "oefenaar", "vaardigheid": o.id, "vorm": vorm, "niveau": niveau,
                          "domein": domein})
    scherm.start(o, vorm, niveau)


def _eenheden(maat, vorm, app, kr):
    EH.maten_oefenaar(app, kr).oefen(vorm, maat, kr + [_EENHEDEN_VORM[vorm]])


def _snel(soort, modus, app, kr):
    Snelrekenen(app).ronde(kr + [SR.MODI[modus]], soort, modus)


def _gemengd(domein_id, menu, app, kr):
    from ..schermen.gemengd import Gemengd
    Gemengd(app, kr).domein(domein_id, menu)


def _vak_gemengd(vak_id, app, kr):
    from ..schermen.gemengd import Gemengd
    Gemengd(app, kr).vak(vak_id)


GEEN_EIGEN_TEKST = [("Er staat nog geen eigen tekst klaar.", "bold"), ("", ""),
                    ("Je ouder of leraar kan hier een tekst zetten om van buiten te leren", ""),
                    ("(een versje, een liedje, je les): Ouder/leraar › Eigen inhoud.", ""), ("", ""),
                    ("Tot dan kan je de andere teksten hierboven leren.", "dim")]


def _met_eigen_tekst(starter, app, kr):
    """Mijn eigen tekst (Frans › Van buiten leren): alleen als de ouder er een klaarzette, anders zeggen hoe."""
    from ...kern.frans import uit_het_hoofd as UH
    if UH.heeft_woorden(UH.EIGEN["regels"]):
        starter(app, kr)
    else:
        from ..scherm import ENTER, ESC
        app.s.lezer(kr, GEEN_EIGEN_TEKST, [("Enter", "ok", ("ok",))], {k: None for k in (*ENTER, ESC, ("ok",))})


def _spiek_oefenaar(vid, app, kr):
    o = catalogus.ONDERWERPEN[vid]
    Oefenaar(app, kr, [o], "").spiekbrief(kr, o)


def _les(vid, app, kr):
    from ..schermen.les import Les
    return Les(app, catalogus.ONDERWERPEN[vid]).kies(kr)


def zelf_schrijven(app, kr):
    from ..schermen.schrijven import Schrijven
    Schrijven(app, kr).kies()


def spiek_schrijven(app, kr):
    from ..schermen.schrijven import Schrijven
    Schrijven(app, kr).stappen(kr)


def _spiek_eenheden(app, kr):
    EH.spiekbrief(app, kr)


def oefenaar(vid, vorm, domein):
    return partial(_oefenaar, vid, vorm, domein)


def eenheden(maat, vorm):
    return partial(_eenheden, maat, vorm)


def snel(soort, modus):
    return partial(_snel, soort, modus)


def gemengd(domein_id, menu=None):
    """Gemengd in het menu van een domein: de onderwerpen van dat domein door elkaar (een reeks van 10). menu = het
    item als het elders staat (Frans › Door elkaar › Alle woorden), zodat "Verder" daar terugkomt."""
    return partial(_gemengd, domein_id, menu)


def vak_gemengd(vak_id):
    """Door elkaar › Heel <vak>: alle domeinen van een vak door elkaar (Frans, F8)."""
    return partial(_vak_gemengd, vak_id)


def met_eigen_tekst(starter):
    """Een starter (een modus of de spiekbrief) die alleen start als er een eigen tekst klaarstaat."""
    return partial(_met_eigen_tekst, starter)


def spiek_oefenaar(vid):
    return partial(_spiek_oefenaar, vid)


def les(kern):
    """Kijk en Probeer voor een onderwerp van de kern, of None als het dat niet heeft."""
    return partial(_les, kern.id) if kern.les else None


spiek_eenheden = _spiek_eenheden
