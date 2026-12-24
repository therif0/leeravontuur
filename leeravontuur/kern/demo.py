"""De demo (1.7.0, werk/licentie.md): alles is open, zonder licentie, maar er wordt niets bewaard. Met `--demo`, of vanzelf als de
licenties aan staan en er geen geldige is.

De databank zit in het geheugen (`Opslag(":memory:")`), en wat verder op schijf zou komen, gaat naar een tijdelijke map
(`zonder_sporen`). De echte gegevens op deze computer blijven waar ze zijn. Zo heeft het geen zin om de licentie te omzeilen: zonder
bewaarde vooruitgang zijn er geen herhaalvragen, rapporten of punten van gisteren.

Om iets te tonen kan een **demokind** (voor een ouder) of een **democlas** (voor een school) geladen worden, met een paar weken
oefengeschiedenis: antwoorden, sessies en punten. De kern kent het leerplan niet: wie dit aanroept, geeft de thema's mee als
[(thema-id, label, vaardigheden)].
"""

import os
import random
import tempfile
from contextlib import contextmanager
from datetime import timedelta
from decimal import Decimal

from . import klok, reeks
from .getal import fmt
from .instellingen import Instellingen
from .modellen import LETTERS, juiste_opties

DAGEN = 21
DOMEINEN = 8      # zoveel domeinen krijgen geschiedenis (de eerste van het leerplan)
KIND = [("Mila (demo)", "5")]
KLAS = [("Mila (demo)", "5"), ("Noah (demo)", "5"), ("Lina (demo)", "5"), ("Sem (demo)", "5"), ("Yara (demo)", "5")]


@contextmanager
def zonder_sporen():
    """Zolang de demo draait: wat het programma op schijf zou zetten (logboeken, opmerkingen), gaat naar een tijdelijke map die daarna
    verdwijnt. De databank van de demo zit in het geheugen."""
    oud = os.environ.get("LEERAVONTUUR_DATA")
    with tempfile.TemporaryDirectory(prefix="leeravontuur-demo-", ignore_cleanup_errors=True) as map_:
        os.environ["LEERAVONTUUR_DATA"] = map_
        try:
            yield
        finally:
            if oud is None:
                os.environ.pop("LEERAVONTUUR_DATA", None)
            else:
                os.environ["LEERAVONTUUR_DATA"] = oud


def laad(opslag, themas, klas=False, rng=None, dagen=DAGEN):
    """Maakt het demokind (of de democlas) met `dagen` dagen geschiedenis. Geeft de nieuwe kinderen."""
    rng = rng or random.Random(2026)
    themas = [(tid, label, [v for v in ids if reeks.bestaat(v)]) for tid, label, ids in themas]
    themas = [t for t in themas if t[2]][:DOMEINEN]  # genoeg antwoorden per domein om iets te meten
    nieuw = []
    nu = klok.nu()
    try:
        for naam, jaar in (KLAS if klas else KIND):
            kans = {tid: rng.uniform(0.45, 0.97) for tid, _, _ in themas}     # sterk en zwak per domein
            # het zwakste en het sterkste domein "zegt" het kind moeilijk: zo toont het rapport elke duiding
            # (klopt, kan meer dan het denkt, en een blinde vlek bij het tweede zwakste)
            volgorde = [tid for tid, _ in sorted(kans.items(), key=lambda x: x[1])]
            moeilijk = [volgorde[0], volgorde[-1]] if len(volgorde) > 1 else volgorde
            kind = opslag.nieuw_kind(naam, jaar, Instellingen(moeilijk=moeilijk, moeilijk_klaar=True, niet_geleerd_klaar=True,
                                                              instap_klaar=True))
            nieuw.append(kind)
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
        opslag.bewaar_antwoord(sessie, kind.id, vid, jaar, "reeks", v.sleutel, reeks.vraagtekst(v),
                               _getypt(v, juist, rng), juist, tijd_ms=rng.randint(4000, 45000), verwacht=v.verwacht)
        if juist:
            opslag.punten_bij(kind.id, 2, "demo")
    opslag.sluit_sessie(sessie)


def _getypt(v, juist, rng):
    """Wat het demokind typte, zoals een echt kind: een letter bij een keuze, een getal dat er net naast zit bij een fout."""
    if v.invoer == "meerkeuze":
        goed = juiste_opties(v.model)
        return rng.choice([letter for letter, x in zip(LETTERS, v.model.opties) if (x in goed) == juist] or ["…"])
    if v.invoer == "janee" and v.antwoord in ("ja", "nee"):
        return v.antwoord if juist else "nee" if v.antwoord == "ja" else "ja"
    if juist:
        return fmt(v.antwoord) if isinstance(v.antwoord, Decimal) and not v.verwacht_tekst else v.verwacht
    if not isinstance(v.antwoord, Decimal):
        return "…"
    stap = Decimal(1).scaleb(v.antwoord.normalize().as_tuple().exponent)   # 2,5 → 2,6 of 2,4; 40 → 50 of 30
    return fmt(v.antwoord + (stap if v.antwoord <= stap else rng.choice((stap, -stap))))
