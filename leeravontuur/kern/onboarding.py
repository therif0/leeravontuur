"""De eerste start (onboarding, werk/afgewerkt/verkoopklaar.md): eerst ouder/leraar, dan het kind.

1. **Elke installatie** die de eerste start nog niet deed (ook een bestaande, de ontwikkelaar 21/12): welkom, ouder
   of leraar, het wachtwoord, de kinderen. Is er al een wachtwoord, dan vraagt het programma dat eerst (een kind kan
   het dus niet doen). Esc = later: bij de volgende start komt het terug, tot het gedaan is.
2. **Elk kind** (ook een bestaand) krijgt één keer twee vragen: *Wat heb je nog niet geleerd?* (kern/niet_geleerd.py) en,
   voor de rest, *Wat vind je moeilijk?*. Wat het moeilijk vindt, ziet ouder/leraar bij het kind, en het staat klaar in
   Gemengd oefenen. Esc = overslaan; beide vragen blijven staan bij Voor jou.
3. **Een kind dat vóór 1.24.0 al iets moeilijk noemde**, krijgt één keer de vraag wat het daarvan nog niet geleerd heeft.

De rol (ouder of leraar) verandert alleen de woorden, niet wat het programma kan. Alles in `algemeen` en in de
instellingen van het kind: geen migratie.
"""

from dataclasses import replace

from . import niet_geleerd as NG

OUDER, LERAAR = "ouder", "leraar"
ROLLEN = (OUDER, LERAAR)
_ROL, _KLAAR = "rol", "onboarding"

# de woorden per rol (de rest van het programma zegt "ouder/leraar")
WOORDEN = {
    OUDER: {"wie": "ouder", "kinderen": "je kinderen", "kind": "je kind", "nog": "Nog een kind toevoegen"},
    LERAAR: {"wie": "leraar", "kinderen": "je leerlingen", "kind": "een leerling", "nog": "Nog een leerling toevoegen"},
}


def nodig(opslag):
    """Moet de eerste start nog gebeuren? Ja, tot ze één keer helemaal doorlopen is (ook bij een bestaande
    installatie)."""
    return opslag.algemeen(_KLAAR) != "klaar"


def klaar(opslag):
    """De eerste start is doorlopen. Een kind dat eerder alleen begon en de vragen oversloeg, krijgt ze nu nog een keer
    (anders lijkt het na de eerste start of er voor het kind niets komt)."""
    opslag.zet_algemeen(_KLAAR, "klaar")
    for kind in opslag.kinderen():
        inst = opslag.instellingen_van(kind.id)
        opnieuw = {veld: False for veld, antwoord in (("moeilijk_klaar", inst.moeilijk or inst.niet_geleerd),
                                                         ("niet_geleerd_klaar", inst.moeilijk or inst.niet_geleerd),
                                                         ("instap_klaar", inst.instap))
                   if getattr(inst, veld) and not antwoord}
        if opnieuw:
            opslag.bewaar_instellingen(kind.id, replace(inst, **opnieuw))


def rol(opslag):
    r = opslag.algemeen(_ROL)
    return r if r in ROLLEN else OUDER


def zet_rol(opslag, r):
    if r in ROLLEN:
        opslag.zet_algemeen(_ROL, r)


def woorden(opslag):
    return WOORDEN[rol(opslag)]


def moeilijk_vragen(inst):
    """Moet het kind de twee vragen nog krijgen? (Ook een bestaand kind, één keer.)"""
    return not inst.moeilijk_klaar


def geleerd_vragen(inst):
    """Noemde het kind iets moeilijk vóór het programma "nog niet geleerd" kende? Dan vraagt het één keer het verschil."""
    return inst.moeilijk_klaar and bool(inst.moeilijk) and not inst.niet_geleerd_klaar


def zet_niet_geleerd(inst, gekozen, domeinen):
    """Het antwoord van het kind (gekozen = de aangevinkte domein-ids, domeinen = [(domein-id, [onderwerp-ids])]): de nieuwe
    waarden als dict (voor dataclasses.replace). Wat nog niet geleerd is, is niet moeilijk en komt niet in Gemengd."""
    niet = NG.zet_domeinen(inst.niet_geleerd, gekozen, domeinen)
    weg = set(NG.hele_domeinen(niet, domeinen))
    eigen = [t for t in inst.gemengd_themas or [] if t not in weg]
    return {"niet_geleerd": niet, "niet_geleerd_klaar": True, "moeilijk": [t for t in inst.moeilijk if t not in weg],
            "gemengd_themas": eigen or None}


def zet_moeilijk(inst, themas, alle):
    """Het antwoord van het kind (themas = de aangevinkte thema-ids, alle = alle thema-ids, in volgorde).
    Bewaart het, zet het als keuze klaar in Gemengd oefenen, en vraagt het niet opnieuw. Geeft de nieuwe waarden
    als dict (voor dataclasses.replace)."""
    gekozen = [t for t in alle if t in set(themas or [])]
    uit = {"moeilijk": gekozen, "moeilijk_klaar": True}
    if gekozen:
        uit["gemengd_themas"] = None if gekozen == list(alle) else gekozen
    elif inst.moeilijk and inst.gemengd_themas == inst.moeilijk:
        uit["gemengd_themas"] = None   # alles uitgevinkt: ook de keuze die daaruit kwam, vervalt
    return uit
