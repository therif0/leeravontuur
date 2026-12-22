"""De instaptoets (kern/instaptoets.py): na *Wat vind je moeilijk?* één keer aangeboden, vrijwillig, per vak.

Het kind kiest een vak; per domein komen er 3 vragen (zonder tips of tweede kans: het is een korte meting). Daarna:
per domein *sterk*, *bijna* of *hier gaan we oefenen*, zonder score. Later = bij de volgende start opnieuw gevraagd.
"""

import random
from dataclasses import replace

from ...kern import instaptoets as IT
from ...kern import reeks
from .. import curriculum as CU
from ..scherm import ENTER, ESC, TerugNaar

KR = ["Leeravontuur", "Instaptoets"]
WOORD = {"beheerst": "✔ sterk", "bijna": "bijna", "oefenen": "! hier gaan we samen oefenen"}


def _bewaar(app, **velden):
    app.inst = replace(app.inst, **velden)
    app.basis = replace(app.basis, **velden)
    app.bewaar()


def aanbieden(app):
    """Eén keer na de eerste start van het kind (tot het ja of nee zegt; Esc of Later = de volgende keer)."""
    if app.kind is None or app.inst.instap_klaar or not app.inst.moeilijk_klaar:
        return
    k = app.s.menu(KR, f"{app.inst.naam}, wil je een korte instaptoets doen?",
                   [("Ja, nu", "± 10 minuten per vak, 3 vragen per onderwerp"),
                    ("Later", "dan vraagt het programma het de volgende keer"),
                    ("Nee, dank je", "je kan meteen oefenen")],
                   info=["Geen punten en geen score: zo weten we waar je kan beginnen."])
    if k == 2:
        _bewaar(app, instap_klaar=True)
    if k != 0:
        return
    kies_vak(app)


def kies_vak(app):
    """"Welk vak?" tot Klaar (ook langs Voor jou, voor wie eerst Nee zei)."""
    app.gebruik.onderwerp("instaptoets")
    while True:
        vakken = [v for v in CU.VAKKEN if domeinen(v)]
        kv = app.s.menu(KR, "Welk vak?", [(v.label, f"{len(domeinen(v))} onderwerp" + ("en" if len(domeinen(v)) != 1 else ""))
                                       for v in vakken]
                        + [("Klaar", "naar het hoofdmenu")])
        if kv is None or kv >= len(vakken):
            _bewaar(app, instap_klaar=True)
            return
        try:
            doe(app, vakken[kv])
        except TerugNaar as t:
            if t.niveau == 0:  # "Leeravontuur": naar het hoofdmenu; "Instaptoets": opnieuw "Welk vak?"
                raise


def check(app, vak_id, themas):
    """De korte check na 6 weken (★ Voor jou): dezelfde toets, alleen voor deze domeinen, en daarna "zo ben je gegroeid".
    Ook na een check die meteen stopte, komt ze pas over een week terug."""
    app.gebruik.onderwerp("check")
    check_later(app)
    doe(app, next(v for v in CU.VAKKEN if v.id == vak_id), themas)


def check_later(app):
    _bewaar(app, check_later=IT.check_later())


def domeinen(vak):
    return [(d.id, d.label, [i for i in ids if reeks.bestaat(i)]) for v, d, ids in CU.gemengd_themas()
            if v is vak and any(reeks.bestaat(i) for i in ids)]


class _Vragen:
    """De vragen van de toets: elke vraag pas als ze aan de beurt is (het leerjaar hangt af van de vorige)."""

    def __init__(self, app, toets):
        self.app, self.toets, self.vragen, self.vermijd = app, toets, [], set()

    def __len__(self):
        return len(self.toets)

    def __getitem__(self, i):
        while len(self.vragen) <= i < len(self.toets):
            _, vid, jaar = self.toets.stap(len(self.vragen))
            v = reeks.maak_vraag(self.app.opslag, self.app.kind.id, vid, jaar, self.vermijd)
            self.vermijd.add(v.sleutel)
            self.vragen.append((reeks.onderwerp_van(vid), v))
        return self.vragen[i]

    def __iter__(self):
        return (self[i] for i in range(len(self)))


def doe(app, vak, alleen=None):
    """De instaptoets van één vak; bewaart de uitslag en toont ze. alleen = de thema-ids van een korte check."""
    from ..oefenaar import Oefenaar
    naam = "Instaptoets" if alleen is None else "Korte check"
    oud = app.inst.instap
    toets = IT.Toets([d for d in domeinen(vak) if alleen is None or d[0] in alleen], app.inst.leerjaar_voor(vak.id), random)
    if not len(toets):
        return
    kr = [KR[0], naam, vak.label]

    class Meten(Oefenaar):
        def verwerk(self, o, v, goed, item=None):   # geen herhaalbak, geen punten: alleen meten
            toets.antwoord(item, goed)

    oef = Meten(app, kr, [], vak.label)
    oef.hulp = reeks.Hulp.EXAMEN
    items = [toets.domeinen[i // IT.VRAGEN][0] for i in range(len(toets))]
    labels = {tid: label for tid, label, _ in toets.domeinen}
    soorten = [f"{naam} {vak.label} · {labels[t]}" for t in items]
    weg = None
    try:
        oef.speel(kr, f"{naam} {vak.label}", IT.MODUS, app.inst.leerjaar_voor(vak.id),
                  _Vragen(app, toets), items=items, vaardigheid=IT.MODUS, soorten=soorten)
    except TerugNaar as t:  # Ja op de broodkruimel: eerst bewaren wat er al is, dan naar dat menu
        weg = t
    uitslag = toets.uitslag()
    if uitslag:
        _bewaar(app, instap=IT.bewaar(app.inst.instap, uitslag))
    if weg:
        raise weg
    if not uitslag:
        return
    if alleen is not None:
        gegroeid = any(IT.gegroeid(oud[t]["staat"], s) for t, s in uitslag.items())
        regels = [("Zo ben je gegroeid!" if gegroeid else "Goed gedaan! Nu weten we weer waar je staat.", "bold"),
                  ("Vergeleken met de vorige keer:", "dim"), ("", "")]
    else:
        regels = [("Nu weten we waar je kan beginnen.", "bold"), ("", "")]
    for tid, label, _ in toets.domeinen:
        if tid in uitslag and alleen is not None:
            tekst, rol = IT.groei(oud[tid]["staat"], uitslag[tid])
            regels.append((f"  {label:<26} {tekst}", rol))
        elif tid in uitslag:
            s = uitslag[tid]
            regels.append((f"  {label:<26} {WOORD.get(s, s)}", "goed" if s == "beheerst" else
                           "accent" if s == "oefenen" else ""))
    regels += [("", ""), ("★ Voor jou in het hoofdmenu stelt voor waar je best begint.", "dim")]
    app.s.lezer(kr + ["Klaar"], regels, [("Enter", "verder", ("ok",))], {k: None for k in (*ENTER, ESC, ("ok",))},
                scroll_uitleg="")
