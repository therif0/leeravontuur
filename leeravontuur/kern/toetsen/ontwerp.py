"""Een toets die de leraar aan het maken is (werk/toetsen.md, "De leraar maakt een toets").

Alles staat meteen in `algemeen` als `toetsontwerp:<id>`: sluit het venster, dan gaat de leraar verder waar hij was. Wat hij al
nakeek, blijft nagekeken als hij de matrijs verandert: alleen de vragen die er niet meer in passen, gaan weg. Publiceren maakt
er een Publicatie van en wist het ontwerp. Een gepubliceerde toets verandert nooit meer: `kopie` en `variant_b` beginnen een nieuw
ontwerp."""

import json
import random
import re
from dataclasses import dataclass, replace
from datetime import datetime

from .. import klok, reeks
from ..bewaarvorm import Onleesbaar, pak, pak_uit
from ..herhaling import BEHEERST
from . import automatisch
from . import controles as C
from . import matrijs as M
from . import publicatie as PB
from . import raming as R
from . import recept
from .voorstel import verdeel, voorstel, zoveel

ONTWERP = "toetsontwerp"
NAKIJKEN = 3                  # de stap van de bouwer waar de vragen er zijn; een variant B begint daar
MEEST_VRAGEN, MEEST_PUNTEN = 60, 10     # per onderwerp, en per vraag
VRAGEN, PUNTEN = "vragen", "punten"     # wat er in de matrijs te veranderen is, naast een niveau (een nummer)
NIET_GELEERD, NIET_GEZIEN, GEOEFEND, KENT = "nog niet geleerd", "nog niet gezien", "geoefend", "beheerst"


@dataclass
class Ontwerp:
    id: str
    zaad: int
    soort: str = "toets"
    leerjaar: str = "5"
    titel: str = ""
    kinderen: tuple = ()          # de ids van de kinderen voor wie de toets is; leeg = niet gekozen
    regels: tuple = ()
    limiet: int | None = None
    eigen_limiet: bool = False    # koos de leraar de tijdslimiet zelf? Anders volgt ze de raming
    toets: recept.Toets | None = None
    nagekeken: tuple = ()         # de sleutels van de vragen die de leraar zag
    weg: tuple = ()               # de sleutels van de vragen die hij wegdeed
    stap: int = 0                 # waar hij is in de bouwer, en bij welke vraag
    nr: int = 0
    van: str = ""
    tot: str = ""
    variant_van: str = ""         # een variant B: het ID van de eerste toets
    volgorde: str = M.GEMENGD     # de onderwerpen door elkaar, of per onderwerp
    meteen: bool = False          # ziet het kind zijn resultaat meteen na het inleveren?
    gemaakt: str = ""

    # ---- bewaren ----

    def bewaar(self, opslag):
        opslag.zet_algemeen(f"{ONTWERP}:{self.id}", json.dumps(pak(self), ensure_ascii=False))

    def wis(self, opslag):
        opslag.verwijder_algemeen(f"{ONTWERP}:{self.id}")

    # ---- de matrijs ----

    @property
    def matrijs(self):
        return M.Matrijs(self.titel, self.soort, self.leerjaar, tuple(r for r in self.regels if r.totaal), self.limiet,
                         M.SOORTEN[self.soort].delen, self.volgorde)

    def kies_soort(self, soort, leerjaar, kinderen):
        """Een andere soort of een ander leerjaar: een nieuw voorstel voor de onderwerpen die er al waren."""
        anders = (soort, leerjaar) != (self.soort, self.leerjaar)
        self.soort, self.leerjaar, self.kinderen = soort, leerjaar, tuple(kinderen)
        if anders:
            self.regels = tuple(voorstel(soort, "", leerjaar, blijft).regels) if (
                blijft := [replace(r, aantal=()) for r in self.regels if M.NORMAAL in M.niveaus(r, leerjaar)]) else ()
            self.toets = None

    def kies_stof(self, regels):
        """De gekozen onderwerpen. Wat er al was, houdt zijn aantallen; is alles nieuw, dan het voorstel voor deze soort."""
        al = {(r.vaardigheid, r.maat): r for r in self.regels}
        nieuw = [r for r in regels if (r.vaardigheid, r.maat) not in al]
        if len(nieuw) == len(regels):
            self.regels = tuple(voorstel(self.soort, "", self.leerjaar, regels).regels) if regels else ()
            return
        self.regels = tuple(al.get((r.vaardigheid, r.maat)) or self._erbij(r) for r in regels)

    def _erbij(self, regel):
        return voorstel("toets", "", self.leerjaar, [replace(regel, aantal=())]).regels[0] if M.is_tekst(regel) else zoveel(
            regel, self.leerjaar, M.AANWIJZING_VANAF)

    def kies_automatisch(self, opslag, kinderen, stof, minuten):
        """Het programma kiest de onderwerpen uit stof. False als de kinderen er nog niets van oefenden: dan komt het uit het leerjaar."""
        keuze = automatisch.kies(opslag, kinderen, stof, self.soort, self.leerjaar, minuten, self.zaad)
        self.regels, self.toets = keuze.regels, None
        return keuze.geoefend

    def zet(self, i, wat, erbij):
        """Eén meer of minder in regel i. wat = VRAGEN (verdeeld over Makkelijk en Normaal), PUNTEN of een niveau.
        "" als het lukt, anders waarom niet."""
        r = self.regels[i]
        aantal = dict(r.aantal)
        if wat == PUNTEN:
            if 1 <= r.punten + erbij <= MEEST_PUNTEN:
                self._regel(i, replace(r, punten=r.punten + erbij))
            return ""
        if wat == VRAGEN and not M.is_tekst(r):
            hoger = {n: k for n, k in aantal.items() if n > M.NORMAAL and k}
            n = r.totaal - sum(hoger.values()) + erbij
            nieuw = {**dict(verdeel(max(0, n), r, self.leerjaar)), **hoger}
        else:
            niveau = M.NORMAAL if wat == VRAGEN else wat
            if niveau not in M.niveaus(r, self.leerjaar):
                return f"{M.naam(r)} heeft dit niveau niet."
            nieuw = {**aantal, niveau: max(0, aantal.get(niveau, 0) + erbij)}
        r = replace(r, aantal=tuple(sorted((n, k) for n, k in nieuw.items() if k)))
        if erbij > 0:
            if r.totaal > MEEST_VRAGEN:
                return f"Hoogstens {MEEST_VRAGEN} per onderwerp."
            if (er := M.tekort(r, self.leerjaar)) is not None:
                return f"Van {M.naam(r)} zijn er hier maar {er} verschillende {'teksten' if M.is_tekst(r) else 'vragen'}."
        self._regel(i, r)
        return ""

    def _regel(self, i, regel):
        self.regels = self.regels[:i] + (regel,) + self.regels[i + 1:]

    # ---- de vragen ----

    def stel_samen(self, kinderen=()):
        """De vragen bij de matrijs van nu; wat er al was en nog past, blijft. TeWeinigVragen als het niet kan."""
        if self.toets and self.toets.matrijs.regels == self.matrijs.regels:
            self._orden()
            return
        gezien = {s for k in kinderen for s in k.gezien}
        self.toets = recept.maak(self.matrijs, self.zaad, gezien | set(self.weg), self.toets)

    def kies_volgorde(self, volgorde):
        """Dezelfde vragen, met andere nummers. Wat nagekeken is, blijft het."""
        self.volgorde = volgorde
        self._orden()

    def _orden(self):
        m = self.toets and self.toets.matrijs
        if m and m.volgorde != self.volgorde:
            self.toets = recept.orden(replace(self.toets, matrijs=replace(m, volgorde=self.volgorde)), self.zaad)

    def aantal(self):
        """(vragen, punten) volgens de matrijs; bij een tekst ongeveer, tot de vragen er zijn."""
        vragen = punten = 0
        for r in self.matrijs.regels:
            n = round(sum(k * M.vragen_per_tekst(r, self.leerjaar, niveau)[2] for niveau, k in r.aantal)) if M.is_tekst(r) else r.totaal
            vragen, punten = vragen + n, punten + n * r.punten
        return vragen, punten

    @property
    def plaatsen(self):
        """Bij elke vraag, in volgorde: de plaats van haar stuk."""
        return [p for p, s in enumerate(self.toets.stukken) for _ in s.vragen]

    def andere(self, nr, kinderen=()):
        """Een andere vraag (of tekst) in de plaats van vraag nr (vanaf 0). False als er geen andere is."""
        plaats = self.plaatsen[nr]
        weg = tuple(v.sleutel for v in self.toets.stukken[plaats].vragen)
        gezien = {s for k in kinderen for s in k.gezien}
        nieuw = recept.vervang(self.toets, plaats, f"{self.zaad}:{len(self.weg)}", gezien | set(self.weg))
        if nieuw is None:
            return False
        self.toets, self.weg, self.nr = nieuw, self.weg + weg, self.plaatsen.index(plaats)
        self.nagekeken = tuple(s for s in self.nagekeken if s not in weg)
        return True

    def haal_weg(self, nr):
        """Vraag nr (met haar hele tekst) uit de toets. False als het de laatste is, of bij een variant B: die heeft evenveel vragen
        als de eerste toets."""
        nieuw = None if self.variant_van else recept.zonder(self.toets, self.plaatsen[nr])
        if nieuw is None:
            return False
        self.weg += tuple(v.sleutel for v in self.toets.stukken[self.plaatsen[nr]].vragen)
        self.toets, self.regels = nieuw, nieuw.matrijs.regels
        self.nr = min(nr, len(self.plaatsen) - 1)
        return True

    def zag(self, nr):
        sleutel = self.toets.vragen[nr][1][1].sleutel
        if sleutel not in self.nagekeken:
            self.nagekeken += (sleutel,)

    def standen(self):
        """Bij elke vraag: nagekeken?"""
        al = set(self.nagekeken)
        return [v.sleutel in al for _, (_, v) in self.toets.vragen]

    # ---- de tijd ----

    def raming(self, kinderen=()):
        """In minuten, met de echte vragen als die er zijn."""
        if self.toets and self.toets.matrijs.regels == self.matrijs.regels:
            return R.van_toets(self.toets, kinderen)
        return R.van_matrijs(self.matrijs, kinderen)

    def reken_limiet(self, kinderen=()):
        """De tijdslimiet volgt de raming, tot de leraar ze zelf kiest."""
        if not self.eigen_limiet:
            self.limiet = R.tijdslimiet(self.raming(kinderen)) if M.SOORTEN[self.soort].limiet and self.matrijs.regels else None

    # ---- klaar ----

    def controleer(self, opslag, kinderen=()):
        """De controles van de kern, en of alle vragen nagekeken zijn."""
        titels = [p.toets.matrijs.titel for p in PB.alle(opslag)]
        lijst = C.controleer(self.matrijs, kinderen, self.toets, titels, nieuw=not self.variant_van)
        nog = self.standen().count(False)
        return [*lijst, C.Controle("nagekeken", C.LET_OP if nog else C.GOED, (
            f"Je keek {nog} van de {len(self.plaatsen)} vragen nog niet na.",) if nog else ())]

    def af(self):
        """De toets zoals ze gepubliceerd wordt."""
        self._orden()
        return replace(self.toets, matrijs=self.matrijs)

    def publiceer(self, opslag):
        """De Publicatie. Het ontwerp is dan weg."""
        p = PB.Publicatie(self.af(), self.van, self.tot, gemaakt=klok.iso(), variant_van=self.variant_van, meteen=self.meteen)
        with opslag.samen():
            PB.bewaar(opslag, p)
            self.wis(opslag)
        return p


# ---- beginnen -------------------------------------------------------------------------------------------------------

def nieuw(soort="toets", leerjaar="5", **velden):
    zaad = random.SystemRandom().getrandbits(recept.ZAAD_BITS)
    return Ontwerp(f"{klok.iso()}:{zaad}", zaad, soort, leerjaar, gemaakt=klok.iso(), **velden)


def _van(publicatie, **velden):
    m = publicatie.toets.matrijs
    return nieuw(m.soort, m.leerjaar, regels=m.regels, limiet=m.limiet, eigen_limiet=True, meteen=publicatie.meteen, **velden)


def kopie(publicatie, titel):
    """Dezelfde vragen, om te veranderen: een nieuwe toets met een eigen titel en een eigen ID."""
    alles = tuple(v.sleutel for _, (_, v) in publicatie.toets.vragen)
    return _van(publicatie, titel=titel, toets=publicatie.toets, nagekeken=alles, volgorde=publicatie.toets.matrijs.volgorde or M.GEMENGD)


def variant_b(publicatie):
    """Zelfde matrijs, andere vragen: voor wie ziek was of ernaast zit."""
    alles = tuple(v.sleutel for _, (_, v) in publicatie.toets.vragen)
    m = publicatie.toets.matrijs
    o = _van(publicatie, titel=m.titel, weg=alles, variant_van=publicatie.id, volgorde=m.volgorde)
    o.stap = NAKIJKEN
    return o


def uur(tekst):
    """(uur, minuten) uit wat de leraar typt: 9, 9.00, 9:05, 9u30 of 0930. None als het geen uur is."""
    m = re.fullmatch(r"(\d{1,2})(?:\s*[.:uh]?\s*(\d{2})?)\s*u?", tekst.strip().lower())
    u, minuten = (int(m[1]), int(m[2] or 0)) if m else (24, 0)
    return (u, minuten) if u < 24 and minuten < 60 else None


def moment(dag, tijd):
    """Deze dag en dit (uur, minuten) op deze computer, zoals een Publicatie het bewaart."""
    return klok.iso(datetime(dag.year, dag.month, dag.day, *tijd).astimezone())


def lees(tekst):
    """Het ontwerp in deze tekst, of None als het niet te lezen is."""
    try:
        o = pak_uit(json.loads(tekst))
        return o if isinstance(o, Ontwerp) and o.matrijs else None
    except (Onleesbaar, ValueError, TypeError, AttributeError):
        return None


def alle(opslag):
    """De ontwerpen op deze computer, het nieuwste eerst."""
    lijst = [o for _, tekst in opslag.algemeen_met(f"{ONTWERP}:") if (o := lees(tekst))]
    return sorted(lijst, key=lambda o: o.gemaakt, reverse=True)


# ---- wat de kinderen al kunnen --------------------------------------------------------------------------------------

def stand(opslag, kinderen, regel):
    """Naast een onderwerp: hoe ver de gekozen kinderen ermee staan ("" zonder kinderen)."""
    standen = [_stand(opslag, k, regel) for k in kinderen]
    if len(standen) < 2:
        return "".join(standen)
    return " · ".join(f"{s} {standen.count(s)}" for s in (KENT, GEOEFEND, NIET_GEZIEN, NIET_GELEERD) if s in standen)


def _stand(opslag, kind, regel):
    if regel.menu in opslag.instellingen_van(kind.id).niet_geleerd:
        return NIET_GELEERD
    st = automatisch.stand_van(opslag, kind, regel)
    return NIET_GEZIEN if st is None else KENT if st[0] in (BEHEERST, reeks.FRIS) else GEOEFEND
