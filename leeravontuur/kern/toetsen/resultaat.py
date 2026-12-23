"""Wat een ingeleverde toets zegt, voor de leraar en daarna voor het kind (werk/toetsen.md, "Het verslag").

De afname zelf (afname.py) verandert niet meer. Wat de leraar ermee doet, staat ernaast, in `algemeen`:
`toetsresultaat:<kind>:<ID>:<poging>`: de verbeteringen met hun reden, wanneer hij vrijgaf, en of het kind opnieuw mag.

Vrijgeven = meetellen. Pas dan gaan de antwoorden naar `antwoorden`, zoals de leraar ze verbeterde en met de dag van de toets
zelf, en komen de foute vragen in de herhaalbak. Tot dan weet de rest van het programma niets van de toets."""

import json
from collections import Counter, namedtuple
from datetime import datetime
from fractions import Fraction

from .. import catalogus, herhaling, klok, reeks
from ..bewaarvorm import Onleesbaar, pak_uit
from . import afname as AF
from . import controles
from . import matrijs as M
from . import publicatie as PB
from . import spelfout

RESULTAAT = "toetsresultaat"
MODUS = "toets"                  # zo staan de antwoorden na het vrijgeven in de tabel `antwoorden`
GOED, HALF, FOUT, LEEG = "goed", "half", "fout", "leeg"
SPELFOUT = "spelfout?"           # bijna juist, bij een kind bij wie een spelfout niet telt: de leraar beslist
DEEL = {GOED: Fraction(1), HALF: Fraction(1, 2), FOUT: Fraction(0), LEEG: Fraction(0), SPELFOUT: Fraction(0)}
ZIT_GOED, BIJNA, NOG_OEFENEN, WEINIG = "zit goed", "bijna", "nog oefenen", "te weinig vragen om iets te zeggen"
VANAF = ((Fraction(4, 5), ZIT_GOED), (Fraction(3, 5), BIJNA))    # anders NOG_OEFENEN

# hoe: GOED, HALF, FOUT, LEEG of SPELFOUT, zoals de leraar het verbeterde; eerst = wat het programma zei
Regel = namedtuple("Regel", "nummer stuk vraag staat hoe eerst reden punten meest")
Groep = namedtuple("Groep", "naam gehaald meest aantal zekerheid woord denkfouten")
Stop = namedtuple("Stop", "wat begin einde seconden reden")            # een pauze of onderbreking


class Resultaat:
    def __init__(self, opslag, afname):
        self.opslag, self.afname, self.toets = opslag, afname, afname.toets
        self.kind = opslag.kind(afname.kind_id)
        d = self._lees()
        self.verbeterd = {int(n): v for n, v in (d.get("verbeterd") or {}).items()}   # {nummer: {"hoe", "reden", "uur"}}
        self.vrijgegeven = d.get("vrijgegeven") or ""
        self.gezien = bool(d.get("gezien"))                    # zag het kind zijn resultaat al?
        self.opnieuw = d.get("opnieuw") or ""                  # de reden waarom het kind de toets nog eens mag maken

    @property
    def _sleutel(self):
        return f"{RESULTAAT}:{self.afname.kind_id}:{self.toets.id}:{self.afname.poging}"

    def _lees(self):
        try:
            d = json.loads(self.opslag.algemeen(self._sleutel) or "{}")
            return d if isinstance(d, dict) else {}
        except ValueError:
            return {}

    def bewaar(self):
        self.opslag.zet_algemeen(self._sleutel, json.dumps(
            {v: getattr(self, v) for v in ("verbeterd", "vrijgegeven", "gezien", "opnieuw")}, ensure_ascii=False))

    @property
    def ingeleverd(self):
        return self.afname.staat == AF.INGELEVERD

    # ---- de punten ----

    @property
    def regels(self):
        """Een Regel per vraag, volgens het vaste nummer."""
        uit = []
        for nummer, (stuk, v) in self.toets.vragen:
            staat = self.afname.staten[nummer]
            eerst = LEEG if not staat.antwoord else GOED if staat.antwoord["goed"] else FOUT
            anders = self.verbeterd.get(nummer) or {}
            hoe, meest = anders.get("hoe") or (SPELFOUT if self._misschien(stuk, v, staat) else eerst), self.toets.matrijs.regels[stuk.regel].punten
            uit.append(Regel(nummer, stuk, v, staat, hoe, eerst, anders.get("reden") or "", DEEL[hoe] * meest, meest))
        return uit

    def _misschien(self, stuk, vraag, staat):
        """Na het vrijgeven is wat de leraar niet verbeterde gewoon fout."""
        return bool(self.afname.aanpassing.spelfout and not self.vrijgegeven and staat.antwoord) and spelfout.misschien(
            vraag, self.toets.matrijs.regels[stuk.regel].vaardigheid, staat.antwoord)

    @property
    def na_te_kijken(self):
        """Hoeveel antwoorden op de leraar wachten: misschien alleen een spelfout."""
        return sum(r.hoe == SPELFOUT for r in self.regels) if self.ingeleverd else 0

    @property
    def score(self):
        """(gehaald, te halen)"""
        regels = self.regels
        return sum((r.punten for r in regels), Fraction(0)), sum(r.meest for r in regels)

    @property
    def groepen(self):
        """Een Groep per onderwerp (examen: per domein), in de volgorde van de matrijs."""
        matrijs, per = self.toets.matrijs, {}
        for r in self.regels:
            per.setdefault(controles.groep_van(matrijs, matrijs.regels[r.stuk.regel]), []).append(r)
        uit = []
        for naam, los, teksten in controles.groepen(matrijs, self.toets):
            mijn, zekerheid = per[naam], M.oordeel(los, teksten)
            gehaald, meest = sum((r.punten for r in mijn), Fraction(0)), sum(r.meest for r in mijn)
            fouten = Counter(r.staat.antwoord["diagnose"] for r in mijn if r.hoe == FOUT and r.staat.antwoord["diagnose"])
            uit.append(Groep(naam, gehaald, meest, len(mijn), zekerheid, woord(gehaald, meest, zekerheid),
                             [(catalogus.denkfout(d), n) for d, n in fouten.most_common()]))
        return uit

    # ---- wat er gebeurde ----

    @property
    def stops(self):
        """Elke pauze, en elke keer dat de toets onderbroken was. seconden = None: nog niet verder."""
        uit, open_ = [], None
        for g in self.afname.gebeurd:
            wat = g["wat"]
            if wat == AF.SLIEP:
                uit.append(Stop(wat, "", g["uur"], g.get("duur", 0), ""))
            elif wat in (AF.PAUZE, AF.GESTOPT, AF.WEG):
                open_ = open_ or g      # viel het programma in een pauze stil, dan is dat dezelfde onderbreking
            elif open_ and wat in (AF.VERDER, AF.HERVAT, AF.AFGESLOTEN):
                duur = (datetime.fromisoformat(g["uur"]) - datetime.fromisoformat(open_["uur"])).total_seconds()
                uit.append(Stop(open_["wat"], open_["uur"], g["uur"], max(0, round(duur)), g.get("reden") or open_.get("reden") or ""))
                open_ = None
        return uit + ([Stop(open_["wat"], open_["uur"], "", None, open_.get("reden") or "")] if open_ else [])

    # ---- wat de leraar doet ----

    def verbeter(self, nummer, hoe, reden):
        """Alsnog goed of half goed, met een reden; of toch fout, bij een mogelijke spelfout. hoe = "": terug naar wat het programma zei. Na het vrijgeven kan het niet meer."""
        if self.vrijgegeven:
            raise ValueError("al vrijgegeven")
        if hoe:
            self.verbeterd[nummer] = {"hoe": hoe, "reden": reden, "uur": klok.iso()}
        else:
            self.verbeterd.pop(nummer, None)
        self.bewaar()

    def geef_vrij(self):
        """Vanaf nu telt de toets mee en ziet het kind zijn resultaat. Een lege vraag zegt niets over wat het kind kan: die telt voor
        de punten, maar komt niet bij de antwoorden."""
        if self.vrijgegeven or not self.ingeleverd:
            return
        opslag, kind_id, begin = self.opslag, self.afname.kind_id, self.afname.begin
        with opslag.samen():
            ses = opslag.start_sessie(kind_id, MODUS, f"{MODUS}:{self.toets.id}", self.toets.matrijs.leerjaar, uur=begin)
            for r in self.regels:
                o = M.onderwerp(self.toets.matrijs.regels[r.stuk.regel], r.vraag.leerjaar)
                vaardigheid, a = reeks.vaardigheid_van(o, r.vraag), r.staat.antwoord
                if a:
                    opslag.bewaar_antwoord(ses, kind_id, vaardigheid, r.vraag.leerjaar, MODUS, r.vraag.sleutel, reeks.vraagtekst(r.vraag),
                                           a["gegeven"], r.hoe == GOED, a["diagnose"] if r.hoe == FOUT else None,
                                           round(r.staat.tijd * 1000), extra=extra(a), verwacht=r.vraag.verwacht, uur=a["uur"])
                if r.hoe != GOED:
                    herhaling.fout(opslag, kind_id, vaardigheid, o.onderwerp(r.vraag), o.herhaal_data(r.vraag))
            opslag.sluit_sessie(ses, uur=self.afname.einde)
            self.vrijgegeven = klok.iso()
            self.bewaar()

    def mag_opnieuw(self, reden):
        """Een nieuwe poging: alleen de leraar beslist dat, met een reden."""
        self.opnieuw = reden
        self.bewaar()

    def zag(self):
        if not self.gezien:
            self.gezien = True
            self.bewaar()


def woord(gehaald, meest, zekerheid):
    if zekerheid == M.GEEN:
        return WEINIG
    return next((w for vanaf, w in VANAF if gehaald >= vanaf * meest), NOG_OEFENEN)


def extra(antwoord):
    """Wat het scherm bij dit antwoord bewaarde (het klad, de tabel ...), of None."""
    try:
        return pak_uit(antwoord.get("extra"))
    except Onleesbaar:
        return None


def klad(antwoord):
    e = extra(antwoord) if antwoord else None
    return [r for r in e.get("klad") or [] if isinstance(r, str) and r.strip()] if isinstance(e, dict) else []


# ---- zoeken -------------------------------------------------------------------------------------------------------------

def laad(opslag, kind_id, toets, poging=None):
    """Het Resultaat van dit kind (poging None = de laatste), of None. Onleesbaar als de afname niet te lezen is."""
    a = AF.Afname.laad(opslag, kind_id, toets, poging or AF.laatste_poging(opslag, kind_id, toets.id))
    return Resultaat(opslag, a) if a else None


def van_toets(opslag, toets):
    """([Resultaat], hoeveel er niet te lezen zijn): elke poging van elk kind, per naam."""
    uit, stuk = [], 0
    for kind_id, poging in AF.pogingen(opslag, toets.id):
        try:
            uit.append(laad(opslag, kind_id, toets, poging))
        except Onleesbaar:
            stuk += 1
    return sorted((r for r in uit if r and r.kind), key=lambda r: (r.kind.naam.lower(), r.kind.id, r.afname.poging)), stuk


def laatste(resultaten):
    """Van elk kind alleen de laatste poging."""
    return list({r.kind.id: r for r in resultaten}.values())


def nieuw_voor(opslag, kind_id):
    """[(Publicatie, Resultaat)] die de leraar vrijgaf en die het kind nog niet zag."""
    uit = []
    for sleutel, tekst in opslag.algemeen_met(f"{RESULTAAT}:{kind_id}:"):
        _, _, id_, poging = sleutel.split(":")
        p = PB.laad(opslag, id_)
        try:
            r = laad(opslag, kind_id, p.toets, int(poging)) if p else None
        except Onleesbaar:
            continue
        if r and r.vrijgegeven and not r.gezien:
            uit.append((p, r))
    return uit


# ---- de klas ------------------------------------------------------------------------------------------------------------

Moeilijk = namedtuple("Moeilijk", "nummer vraag regel fout aantal antwoorden")   # antwoorden = [(fout antwoord, hoeveel keer)]


def per_vraag(resultaten):
    """Een Moeilijk per vraag, de moeilijkste eerst: hoeveel kinderen hadden ze niet juist, en wat antwoordden ze?"""
    uit = []
    for rij in zip(*(r.regels for r in resultaten if r.ingeleverd)):
        fout = [x for x in rij if x.hoe != GOED]
        gegeven = Counter(x.staat.antwoord["gegeven"] for x in fout if x.staat.antwoord)
        uit.append(Moeilijk(rij[0].nummer, rij[0].vraag, rij[0].stuk.regel, len(fout), len(rij), gegeven.most_common(3)))
    return sorted(uit, key=lambda m: (-m.fout, m.nummer))


def met_hetzelfde(resultaten, resultaat, nummer):
    """De andere resultaten met hetzelfde antwoord op deze vraag, die de leraar nog kan verbeteren en nog niet verbeterde."""
    mijn = resultaat.afname.staten[nummer].antwoord
    return [r for r in resultaten if mijn and r.ingeleverd and not r.vrijgegeven and r._sleutel != resultaat._sleutel
            and nummer not in r.verbeterd and (a := r.afname.staten[nummer].antwoord) and not a["goed"]
            and a["gegeven"] == mijn["gegeven"]]
