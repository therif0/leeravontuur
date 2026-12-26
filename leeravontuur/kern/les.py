"""De leerstof van één soort vraag als voorbeeld in regels (werk/leerstof.md): eerst kijken, dan zelf de gaten invullen.

Het voorbeeld is een gewone vraag van het onderwerp met haar oplossing(v): er staan geen eigen teksten of getallen in dit
bestand. Een onderwerp doet mee met `Onderwerp.les` ({soort: (naam, een voorbeeld)}; een les mag ook meer soorten hebben: dan is
de sleutel een tuple) en zegt met `les_uitleg` wat er in elke regel gebeurt. Het is geen oefening: geen punten, geen fouten, en
er wordt niets bewaard. De terminal tekent (terminal/schermen/les.py)."""

import random
import re
import unicodedata
from dataclasses import dataclass, field
from fractions import Fraction

from .getal import fmt, lees_breuk, lees_getal
from .klad import lees_regel
from .leerjaren import LEERJAREN
from .werkwijze import LEEG, NOG_NIET

_GETAL = re.compile(r"\d{1,2}\.\d\d(?= u)|−?\d{1,3}(?: \d{3})+(?:,\d+)?(?![\d/])|−?\d+(?:,\d+)?(?:/\d+)?")   # een uur (9.45 u), een groot getal (5 876), een getal of een breuk
POGINGEN = 60     # zoveel keer zoeken naar getallen die in de tekening passen; anders komt er een voorbeeld zonder tekening
TEKENS = "0123456789,.-/: "
KLAAR = "Dat is de uitkomst."
KIJK_ERBOVEN = NOG_NIET + " Kijk naar de regel erboven."
EENVOUDIGER = "Dat is evenveel, maar het kan eenvoudiger."
ALLES_JUIST = "Alles klopt!"
ZO_KLOPT_HET = "Zo klopt het. Probeer het nu eens met andere {}."


def _los(tekst):
    """Zoekt dit getal, maar niet als stuk van een ander: niet de 5 van 25 of van 5,5."""
    return re.compile(rf"(?<![\d,]){re.escape(str(tekst))}(?![\d]|,\d)")


@dataclass(frozen=True)
class Regel:
    tekst: str                # "= 70 : 7 + 21 : 7"
    uitleg: str = ""          # wat er in deze regel gebeurt
    gat: tuple | None = None  # (begin, einde) in tekst van het getal dat het kind bij Probeer zelf invult
    hint: str = ""            # wat er bij Probeer staat vóór het juiste getal; daarna komt de uitleg

    @property
    def getal(self):
        return self.tekst[slice(*self.gat)] if self.gat else ""

    keuzes = ()       # alleen bij een Keuzeregel
    is_woord = False

    def past(self, teken):
        """Mag dit teken in het gat?"""
        return teken in TEKENS

    @property
    def is_uur(self):
        return "." in self.getal

    def kijk_na(self, tekst):
        """De melding bij een getypt getal, of niets als het juist is."""
        if self.is_uur:
            from .wiskunde.grootheden import lees_klok
            return "" if lees_klok(tekst) == lees_klok(self.getal) else KIJK_ERBOVEN
        waarde, eenvoudigst = _lees(tekst)
        if waarde is None or waarde != _lees(self.getal)[0]:
            return KIJK_ERBOVEN
        return "" if eenvoudigst or tekst.replace(" ", "") == self.getal else EENVOUDIGER


@dataclass(frozen=True)
class Keuzeregel(Regel):
    """Het kind kiest bij Probeer welke regel past, uit een lijst eronder."""
    keuzes: tuple = ()

    def past(self, teken):
        return False

    def kijk_na(self, tekst):
        return "" if tekst == self.getal else KIJK_ERBOVEN


@dataclass(frozen=True)
class Woordregel(Regel):
    """Het gat is een woord. Een trema hoeft het kind niet te typen: het ziet hem daarna staan. ook = andere juiste vormen (rij, rijd)."""
    ook: tuple = ()
    is_woord = True

    def past(self, teken):
        return teken.isalpha() or teken in "'’-. "

    def kijk_na(self, tekst):
        return "" if _kaal(tekst) in (_kaal(self.getal), _kaal(self.getal, True), *map(_kaal, self.ook)) else KIJK_ERBOVEN


def met_gat(tekst, uitleg, gat):
    """Een regel met een gat op de plaats van _. gat = wat het kind daar invult. De uitleg staat er bij Probeer al vóór het kind
    iets invult: ze verklapt het gat dus niet."""
    van, gat = tekst.index("_"), str(gat)
    return Regel(tekst.replace("_", gat), uitleg, (van, van + len(gat)), uitleg)


def met_keuze(voor, keuze, na, uitleg, keuzes):
    """Een regel waar het kind kiest."""
    return Keuzeregel(f"{voor}{keuze}{na}", uitleg, (len(voor), len(voor) + len(keuze)), uitleg, tuple(keuzes))


def zonder_voorbeeld(tekst):
    """Een regel van het blad zonder het voorbeeld dat er ver achter staat: "Op een s-klank alleen '.     Klaas' fiets"."""
    return re.split(r"(?<=\S) {3,}(?=\S)", tekst)[0]


def zonder_voorbeelden(brief):
    """Het blad zonder de voorbeelden: geen grijze regels, en niets dat ver achter een regel staat.
    Een regel met een eigen kleur (de kleuren van de zinsdelen) is een sleutel, geen voorbeeld."""
    uit = []
    for (tekst, rol), (_, volgende) in zip(brief, [*brief[1:], ("", "")]):
        if rol != "dim":
            tekst = tekst if rol else zonder_voorbeeld(tekst)
            uit.append((tekst[:-1] + "." if volgende == "dim" and tekst.endswith(":") else tekst, rol))
    return uit


def _kaal(tekst, zonder_trema=False):
    tekst = tekst.strip().lower().replace("’", "'")
    return "".join(c for c in unicodedata.normalize("NFD", tekst) if not unicodedata.combining(c)) if zonder_trema else tekst


def _lees(tekst):
    """(de waarde, staat ze in haar eenvoudigste vorm?) van een getal of een breuk."""
    breuk, getal = lees_breuk(tekst), lees_getal(tekst)
    if breuk is not None:
        return breuk.waarde, breuk.eenvoudigst
    return (None if getal is None else Fraction(getal)), True


@dataclass(frozen=True)
class Licht:
    """Een stuk van een regel dat samen met zijn deel van de tekening oplicht. deel = de naam in Raster.waar."""
    van: int
    tot: int
    deel: str
    gat: bool = False


@dataclass
class Voorbeeld:
    vraag: object
    regels: list
    tekening: object = None   # kern/tekeningen/: één tekening per regel, of niets
    wat: str = "getallen"     # wat er anders is in een ander voorbeeld (Onderwerp.les_wat)
    beeld: tuple | None = None    # het beeld van de vraag zelf (Onderwerp.les_beeld), of niets

    @property
    def rechts(self):
        """Staat er rechts iets getekend? Dan komt de uitleg daaronder."""
        return bool(self.tekening or self.beeld)

    def lichten(self, i, zoek=False):
        """[Licht] van regel i, van links naar rechts. zoek = het kind zoekt het getal nog: het gat licht niet op."""
        if not self.tekening:
            return []
        r, g, uit, vanaf = self.regels[i], self.tekening.raster(i, zoek=zoek), [], 0
        for tekst, deel in self.tekening.delen(i):
            if tekst is None:
                if not r.gat:
                    continue
                stuk = Licht(*r.gat, deel, True)
            else:       # het hele getal: niet de 5 van 25 of van 5,5
                m = _los(tekst).search(r.tekst, vanaf)
                if not m:
                    continue
                stuk = Licht(*m.span(), deel)
            vanaf = stuk.tot
            if g.cellen(deel) and not (zoek and stuk.gat):
                uit.append(stuk)
        return uit

    def verklapt(self):
        """Staat een getal dat het kind zoekt al in de tekening of in de tip, terwijl het niet in de regels staat? (toeval van de getallen)"""
        gezien = set()
        for i, r in enumerate(self.regels):
            if r.gat and self.tekening:
                mag = gezien | set(_GETAL.findall(r.tekst[:r.gat[0]] + " " + r.tekst[r.gat[1]:]))
                if r.getal not in mag and r.getal in _GETAL.findall(self.tekening.raster(i, zoek=True).tekst() + " " + r.hint):
                    return True
            gezien |= set(_GETAL.findall(r.tekst))
        return False


@dataclass
class Invullen:
    """Probeer: het voorbeeld met gaten. `plaatsen` = de nummers van de regels met een gat."""
    voorbeeld: Voorbeeld
    getypt: dict = field(default_factory=dict)   # regel -> tekst
    juist: set = field(default_factory=set)
    getoond: set = field(default_factory=set)    # het kind vroeg het getal
    denkfout: int | None = None                  # de regel waar het laatste getal de denkfout was die de tekening kan tonen

    def __post_init__(self):
        self.plaatsen = [i for i, r in enumerate(self.voorbeeld.regels) if r.gat]

    def breedte(self, i):
        """Zoveel tekens passen er in het gat van regel i: overal evenveel, zodat de plaats niets verklapt. Een keuze is zo
        breed als de langste, een woord heeft altijd plaats over."""
        r = self.voorbeeld.regels[i]
        if r.keuzes:
            return max(map(len, r.keuzes))
        if r.is_woord:
            return max(16, len(r.getal) + 4)
        return max(6, *(len(self.voorbeeld.regels[p].getal) for p in self.plaatsen))

    def kies(self, i, n):
        """Keuze n (0 = de eerste) in regel i."""
        keuzes = self.voorbeeld.regels[i].keuzes
        if i not in self.juist and 0 <= n < len(keuzes):
            self.getypt[i] = keuzes[n]

    def schuif(self, i, stap):
        """De keuze erboven (−1) of eronder (1)."""
        keuzes, nu = self.voorbeeld.regels[i].keuzes, self.getypt.get(i)
        self.kies(i, (keuzes.index(nu) + stap) % len(keuzes) if nu in keuzes else 0 if stap > 0 else len(keuzes) - 1)

    @property
    def open(self):
        return [p for p in self.plaatsen if p not in self.juist]

    @property
    def klaar(self):
        return len(self.juist) == len(self.plaatsen)

    def slot(self):
        """(de melding, haar rol) als alles ingevuld is, anders niets."""
        if not self.klaar:
            return "", ""
        return (ZO_KLOPT_HET.format(self.voorbeeld.wat), "info") if self.getoond else (ALLES_JUIST, "goed")

    def volgende(self, i):
        """Het eerstvolgende gat dat nog open is, na regel i en dan weer van voren (of i zelf als alles juist is)."""
        return next((p for p in self.open if p > i), self.open[0] if self.open else i)

    def verborgen(self, i):
        """De getallen die het kind boven regel i nog moet zoeken. In die regel en de regels erna verklappen ze dus iets."""
        regels = self.voorbeeld.regels[:i]
        open_ = {r.getal for p, r in enumerate(regels) if r.gat and p not in self.juist}
        zichtbaar = " ".join(r.tekst[:r.gat[0]] + " " + r.tekst[r.gat[1]:] if r.gat else r.tekst for r in regels[:1 + min(self.open, default=0)])
        return open_ - set(_GETAL.findall(zichtbaar))

    def rond_gat(self, i):
        """(wat er voor het gat van regel i staat, wat erachter staat), met een ? voor wat het kind erboven nog zoekt:
        30 + 165 = … verklapt anders de twee regels erboven."""
        r, weg = self.voorbeeld.regels[i], self.verborgen(i)
        return tuple(_GETAL.sub(lambda m: "?" if m[0] in weg else m[0], stuk) for stuk in (r.tekst[:r.gat[0]], r.tekst[r.gat[1]:]))

    def typ(self, i, teken):
        """Eén teken erbij in gat i, als het past. De punt van het klavier rechts is een komma, behalve in een uur."""
        tekst, regel = self.getypt.get(i, ""), self.voorbeeld.regels[i]
        if i in self.juist or not regel.past(teken) or len(tekst) >= self.breedte(i) or teken == " " and not tekst:
            return
        self.denkfout = None
        if regel.is_woord:
            self.getypt[i] = tekst + teken
            return
        self.getypt[i] = tekst + ("−" if teken == "-" else "," if teken == "." and not regel.is_uur else teken)

    def wis(self, i):
        self.denkfout = None
        if i not in self.juist:
            self.getypt[i] = self.getypt.get(i, "")[:-1]

    def kijk_na(self, i):
        """Geeft (de melding, haar rol) voor het gat in regel i."""
        if i in self.juist:
            return "", ""
        tekst = self.getypt.get(i, "").strip()
        if not tekst:
            return LEEG, "info"
        melding, tekening = self.voorbeeld.regels[i].kijk_na(tekst), self.voorbeeld.tekening
        if melding:
            self.denkfout = i if tekening and tekening.is_denkfout(i, _lees(tekst)[0]) else None
            return melding, "info" if melding == EENVOUDIGER else "fout"
        self.juist.add(i)
        if self.voorbeeld.regels[i].is_woord:
            self.getypt[i] = self.voorbeeld.regels[i].getal    # met zijn trema
        return self.slot()

    def toon(self, i):
        """Het kind vraagt het getal: dat mag altijd. Geeft de melding zoals kijk_na."""
        self.denkfout = None
        if i not in self.juist:
            self.getypt[i] = self.voorbeeld.regels[i].getal
            self.juist.add(i)
            self.getoond.add(i)
        return self.slot()


@dataclass(frozen=True)
class Draai:
    """Een getal (of een woord: drievoud, maart) in de vraag dat het kind bij Speel verandert. Een onderwerp geeft alleen
    waarden die uitkomen."""
    waarden: object     # een rij van klein naar groot
    nu: object          # de waarde die er staat
    vraag: object       # waarde -> de vraag met dat getal; de andere getallen mogen meeschuiven, zodat ze blijft uitkomen
    tekst: str = ""     # hoe het in de vraag staat (9.15 u, drievoud); leeg = het getal zelf

    @property
    def staat(self):
        return self.tekst or fmt(self.nu)


def dichtste(waarden, w):
    """De waarde die het dichtst bij w ligt (de kleinste bij gelijke afstand)."""
    if isinstance(waarden, range):      # soms een miljoen getallen: alleen de twee buren bekijken
        i = max(0, min(len(waarden) - 1, int((w - waarden.start) // waarden.step)))
        waarden = waarden[i:i + 2]
    return min(waarden, key=lambda x: (abs(x - w), x))


class Spelen:
    """Speel: het kind verandert zelf een getal, en het voorbeeld verandert mee."""

    def __init__(self, o, voorbeeld, leerjaar):
        self.o, self.leerjaar, self.nu = o, o.jaar_voor(leerjaar), 0     # nu = het gekozen getal in de vraag
        self.vorige = None
        self._zet(voorbeeld)

    def _zet(self, voorbeeld):
        self.voorbeeld = voorbeeld
        self.zoek, self.draaien = self.o.les_speel(voorbeeld.vraag, self.o.parameters(self.leerjaar))
        self.plaatsen, vanaf = [], 0      # (begin, einde) in de vraag; een ander getal in de vraag (π = 3,14) blijft zoals het is
        for d in self.draaien:
            self.plaatsen.append(_los(d.staat).search(voorbeeld.regels[0].tekst, vanaf).span())
            vanaf = self.plaatsen[-1][1]

    def kies(self, i):
        self.nu = i % len(self.draaien)

    def draai(self, stap):
        """Zoveel waarden verder of terug, tot het einde. Geeft of er iets veranderde. Een voorbeeld met een tekening houdt ze:
        een waarde die er niet in past, slaat hij over."""
        d = self.draaien[self.nu]
        i, kant = d.waarden.index(d.nu), 1 if stap > 0 else -1
        naar = max(0, min(len(d.waarden) - 1, i + stap))
        for j in (*range(naar, len(d.waarden) if stap > 0 else -1, kant), *range(naar - kant, i, -kant)):
            if j == i:
                break
            v = d.vraag(d.waarden[j])
            v.leerjaar = self.leerjaar
            tekening = self.o.les_tekening(v) if self.o.les_soort(v) in self.o.les_getekend else None
            if tekening or not self.voorbeeld.tekening:
                self.vorige = self.voorbeeld
                self._zet(Voorbeeld(v, _regels(self.o, v, tekening), tekening))
                return True
        return False

    def veranderd(self, i):
        """[(begin, einde)] van de getallen in regel i die door de laatste draai anders werden."""
        nieuw = list(_GETAL.finditer(self.voorbeeld.regels[i].tekst))
        if self.vorige is None:
            return []
        oud = [m[0] for m in _GETAL.finditer(self.vorige.regels[i].tekst)] if i < len(self.vorige.regels) else []
        return [m.span() for j, m in enumerate(nieuw) if j >= len(oud) or oud[j] != m[0]]


def speelt(o, voorbeeld, leerjaar):
    """Kan het kind in dit voorbeeld zelf getallen veranderen?"""
    return o.les_speel(voorbeeld.vraag, o.parameters(o.jaar_voor(leerjaar))) is not None


def soorten(o, leerjaar):
    """[(soort, naam, voorbeeld)] van de lessen van dit onderwerp in dit leerjaar, in de volgorde van Onderwerp.les."""
    return [(s, naam, bv) for s, (naam, bv) in o.les.items() if _leden(o, s, leerjaar)]


def naam(o, soort):
    """De naam van de les waar deze soort vraag bij hoort, of niets: geen les."""
    return next((n for s, (n, _) in o.les.items() if soort == s or isinstance(s, tuple) and soort in s), "")


def _leden(o, soort, leerjaar):
    """De soorten vragen van een les die dit leerjaar aan de beurt komen."""
    kan = o.les_soorten(o.parameters(o.jaar_voor(leerjaar)) or {})
    return [s for s in (soort if isinstance(soort, tuple) else (soort,)) if s in kan]


def jaar_met(o, soort, leerjaar):
    """Dit leerjaar, of het dichtste waarin deze soort aan de beurt komt: een herhaalvraag houdt haar soort, ook als het
    kind intussen in een ander leerjaar oefent."""
    hier = LEERJAREN.index(leerjaar) if leerjaar in LEERJAREN else 0
    return next((j for j in sorted(LEERJAREN, key=lambda j: abs(LEERJAREN.index(j) - hier)) if _leden(o, soort, j)), leerjaar)


def voorbeeld(o, soort, leerjaar, vorige=None, rng=random, door_elkaar=False):
    """Een nieuw voorbeeld van deze soort, met andere getallen dan het vorige. Een les met meer soorten toont ze om beurten.
    door_elkaar = van eender welke les (bij regels moet het kind zelf zoeken welke past)."""
    if door_elkaar:
        soort = rng.choice([s for s, _, _ in soorten(o, leerjaar)])
    vermijd, leden = (vorige.vraag.sleutel,) if vorige else (), _leden(o, soort, leerjaar)
    nu = o.les_soort(vorige.vraag) if vorige else None
    lid = rng.choice(leden) if door_elkaar else leden[(leden.index(nu) + 1) % len(leden)] if nu in leden else leden[0]
    p = o.les_parameters(o.parameters(o.jaar_voor(leerjaar)), lid)
    for _ in range(POGINGEN):
        v = o.maak(leerjaar, vermijd=vermijd, rng=rng, data=o.les_data(lid), p=p)
        eigen = o.les_regels(v, o.parameters(o.jaar_voor(leerjaar)))
        if eigen:
            return Voorbeeld(v, eigen, wat=o.les_wat, beeld=o.les_beeld(v))
        if eigen is not None:
            continue
        tekening = o.les_tekening(v) if lid in o.les_getekend else None
        vb = Voorbeeld(v, _regels(o, v, tekening), tekening)
        if lid not in o.les_getekend or tekening and not vb.verklapt():
            return vb
    return Voorbeeld(v, _regels(o, v), None)


_TYP_BV = re.compile(r" \(typ bv\. [^)]*\)| +Typ <, > of =")   # hoe je antwoordt: dat hoort niet bij een voorbeeld, en naast een vraag kan het haar antwoord zijn


def vraagtekst(v):
    """De vraag boven een voorbeeld."""
    tekst = _TYP_BV.sub("", v.tekst).rstrip(" =")
    return f"{tekst} {v.eenheid}" if tekst.endswith("= ?") and v.eenheid else tekst


def _regels(o, v, tekening=None):
    """De oplossing regel per regel, onder de vraag."""
    vraag, stappen = vraagtekst(v), o.oplossing(v).stappen
    teksten = _teksten(vraag, [st.reken for st in stappen])
    waarom = " ".join(st.waarom for st in stappen if st.waarom)
    eigen = o.les_uitleg(v, teksten)     # ze verklapt niets; het waarom van een oplossing wel
    uitleg = eigen or [o.tip(v), waarom if len(teksten) > 2 else ""]
    uitleg = [*uitleg, *[""] * (len(teksten) - len(uitleg))]
    hints = uitleg if eigen else uitleg[:1] + [""] * (len(teksten) - 1)
    uitleg = [*uitleg[:-1], uitleg[-1] or KLAAR]
    if tekening:
        hints = [tekening.hint(i) or hint for i, hint in enumerate(hints, 1)]
        uitleg = [tekening.uitleg(i) for i in range(1, len(teksten) + 1)]
    uit, bekend = [Regel(vraag, tekening.uitleg(0) if tekening else "")], set(_GETAL.findall(vraag))
    for i, tekst in enumerate(teksten):
        gat = _plek(tekst, tekening.gaten.get(i + 1, -1)) if tekening else _gat(tekst, bekend, i == len(teksten) - 1)
        uit.append(Regel(tekst, uitleg[i], gat, hints[i]))
        bekend = set(_GETAL.findall(tekst)) | (set() if tekst.startswith("=") else bekend)
    return uit


def _teksten(vraag, stappen):
    """De regels van een oplossing. Een stap met één =-teken is één regel (82 × 10 = 820). Een ketting (2 × 15 = 20 + 10 = 30), en
    een oplossing met maar één stap, krijgt een regel per =-teken. Is de vraag zelf de som, dan staat ze er geen tweede keer."""
    uit = []
    for reken in stappen:
        delen = reken.split(" = ")
        if len(delen) < 3 and len(stappen) > 1:
            uit.append(reken)
            continue
        if not uit and delen[0] == vraag:
            delen = delen[1:]
        elif uit or not _is_som(vraag, delen[0]):
            uit.append(delen.pop(0))
        uit += ["= " + deel for deel in delen]
    return uit


def _is_som(vraag, links):
    """Is de vraag een som die evenveel is als dit begin van de oplossing? (3 1/3 − 1 1/3 en 10/3 − 4/3)"""
    som = re.sub(r"(\d+) (\d+/\d+)", r"(\1 + \2)", vraag)     # 3 1/3 leest het klad als 3 + 1/3
    return not re.search("[=?…]", vraag) and lees_regel(f"{som} = {links}").juist is True


def _plek(tekst, hoeveelste):
    """(begin, einde) van het hoeveelste getal in deze regel; −1 = het laatste."""
    return [m.span() for m in _GETAL.finditer(tekst)][hoeveelste]


def _gat(tekst, bekend, laatste):
    """In de laatste regel de uitkomst. Anders het laatste getal dat niet in de regels erboven staat (liever de minuten dan het uur);
    staan ze er allemaal, dan het laatste."""
    plaatsen = list(_GETAL.finditer(tekst))
    nieuw = [] if laatste else [m for m in plaatsen if m[0] not in bekend]
    nieuw = [m for m in nieuw if "." not in m[0]] or nieuw
    return (nieuw or plaatsen)[-1].span()
