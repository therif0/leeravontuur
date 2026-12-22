"""Demogegevens (werk/afgewerkt/verkoopklaar.md, deel C4): alleen met `--demo`.

Een **demokind** (voor een ouder die het programma probeert) of een **democlas** (voor een demonstratie op school),
met een paar weken oefengeschiedenis: antwoorden, sessies en punten, zodat de rapporten, de kalender, Voor jou en
zeggen tegenover meten meteen iets tonen. Alles gaat via de opslag zoals bij een echt kind; de ids van de demokinderen
staan in `algemeen` (`demo_kinderen`), zodat ze met één keuze weer weg zijn. Geen migratie.

De kern kent het leerplan niet: wie dit aanroept, geeft de thema's mee als [(thema-id, label, vaardigheden)].
"""

import json
import random
from datetime import timedelta

from . import klok, reeks
from .instellingen import Instellingen

_SLEUTEL = "demo_kinderen"
DAGEN = 21
DOMEINEN = 8      # zoveel domeinen krijgen geschiedenis (de eerste van het leerplan)
KIND = [("Mila (demo)", "5")]
KLAS = [("Mila (demo)", "5"), ("Noah (demo)", "5"), ("Lina (demo)", "5"), ("Sem (demo)", "5"), ("Yara (demo)", "5")]


def geladen(opslag):
    """De ids van de demokinderen die er nog zijn."""
    try:
        ids = json.loads(opslag.algemeen(_SLEUTEL) or "[]")
    except (TypeError, ValueError):
        ids = []
    bestaand = {k.id for k in opslag.kinderen()}
    return [i for i in ids if i in bestaand]


def weg(opslag):
    """Alle demokinderen wissen (met hun antwoorden). Geeft hoeveel."""
    ids = geladen(opslag)
    for i in ids:
        opslag.verwijder_kind(i)
    opslag.zet_algemeen(_SLEUTEL, "[]")
    return len(ids)


def laad(opslag, themas, klas=False, rng=None, dagen=DAGEN):
    """Maakt het demokind (of de democlas) met `dagen` dagen geschiedenis. Geeft de nieuwe kinderen."""
    rng = rng or random.Random(2026)
    themas = [(tid, label, [v for v in ids if reeks.bestaat(v)]) for tid, label, ids in themas]
    themas = [t for t in themas if t[2]][:DOMEINEN]  # genoeg antwoorden per domein om iets te meten
    bestaand = {k.naam.lower() for k in opslag.kinderen()}
    nieuw = []
    nu = klok.nu()
    try:
        for naam, jaar in (KLAS if klas else KIND):
            if naam.lower() in bestaand:
                continue
            kans = {tid: rng.uniform(0.45, 0.97) for tid, _, _ in themas}     # sterk en zwak per domein
            # het zwakste en het sterkste domein "zegt" het kind moeilijk: zo toont het rapport elke duiding
            # (klopt, kan meer dan het denkt, en een blinde vlek bij het tweede zwakste)
            volgorde = [tid for tid, _ in sorted(kans.items(), key=lambda x: x[1])]
            moeilijk = [volgorde[0], volgorde[-1]] if len(volgorde) > 1 else volgorde
            kind = opslag.nieuw_kind(naam, jaar, Instellingen(moeilijk=moeilijk, moeilijk_klaar=True,
                                                              instap_klaar=True))
            nieuw.append(kind)
            # meteen onthouden: sluit het programma tijdens het laden, dan is ook een half demokind nog weg te halen
            opslag.zet_algemeen(_SLEUTEL, json.dumps([*geladen(opslag), kind.id]))
            for d in range(dagen, 0, -1):
                if rng.random() > 0.7:  # niet elke dag
                    continue
                for uur in (16, 17):  # twee korte reeksen op een oefendag
                    klok.zet(nu.replace(hour=uur, minute=rng.randrange(60), second=0, microsecond=0)
                             - timedelta(days=d))
                    _sessie(opslag, kind, jaar, themas, kans, rng)
    finally:
        klok.zet(None)
    return nieuw


def _sessie(opslag, kind, jaar, themas, kans, rng):
    tid, _, vaardigheden = rng.choice(themas)
    vid = rng.choice(vaardigheden)
    sessie = opslag.start_sessie(kind.id, "reeks", vid, jaar)
    vermijd = set()
    for _ in range(rng.randint(6, 10)):
        try:
            v = reeks.maak_vraag(opslag, kind.id, vid, jaar, vermijd)
        except Exception:  # noqa: BLE001 (een onderwerp dat hier niet lukt: overslaan)
            break
        vermijd.add(v.sleutel)
        juist = rng.random() < kans[tid]
        antwoord = str(getattr(v, "antwoord", ""))
        opslag.bewaar_antwoord(sessie, kind.id, vid, jaar, "reeks", v.sleutel, v.tekst,
                               antwoord if juist else "?", juist, tijd_ms=rng.randint(4000, 45000),
                               verwacht=antwoord)
        if juist:
            opslag.punten_bij(kind.id, 2, "demo")
    opslag.sluit_sessie(sessie)
