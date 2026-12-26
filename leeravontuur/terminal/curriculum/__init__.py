"""Het leerplan als menu: Vak → Domein → Onderwerp, met per onderwerp de oefenvormen (modi).

De menu's, de Spiekbrieven en de groepering in de rapporten komen hieruit; geen ander menubestand bevat de namen
van vakken, domeinen of onderwerpen. De ids hier zijn menu-ids (vast). `opslag` wijst naar de ids die al in de
databank staan (de vaardigheden uit kern/vaardigheden.py en snelrekenen.<soort>); die veranderen nooit.
Een modus en een spiekbrief zijn functies f(app, kruimel) die een bestaand scherm starten."""

from dataclasses import dataclass, field
from typing import Callable

from ...kern import blad as BL
from ...kern.toetsen import matrijs as MX
from ...kern.wiskunde import eenheden as E

# modus -> wat er op de knop in de voetregel staat
MODI = {"reeks": "reeks", "vrij": "vrij", "60s": "60 s", "20sommen": "20 sommen", "tabel": "tabel-oefening",
        "schrijf": "schrijven"}
# de toets van elke modus op het gemarkeerde onderwerp; Enter start de eerste van ENTER die het onderwerp heeft
TOETS = {"vrij": "v", "60s": "t", "20sommen": "z", "tabel": "h"}
SPIEK_TOETS = "s"
ENTER = ("reeks", "60s", "20sommen", "schrijf")
MAX_PER_MENU = 10  # de cijfertoetsen 1–9 en 0 kiezen hoogstens 10 keuzes
GEMENGD = "Gemengd"  # het label van Gemengd onderaan een domein (gemengd_onderwerp)


@dataclass(frozen=True)
class Spiekbrief:
    titel: str
    toon: Callable


@dataclass(frozen=True)
class Onderwerp:
    id: str                       # "wiskunde.meten.lengte"; vast
    label: str                    # "Lengte (m)"
    modi: dict                    # modus -> f(app, kruimel)
    spiek: Spiekbrief | None
    opslag: tuple                 # ids in de databank
    uitleg: str = ""              # grijze tekst achter het label
    gemengd: bool = True          # mee in Gemengd oefenen (een leestekst niet: één vraag uit een lange tekst, T8)
    les: Callable | None = None   # Kijk en Probeer (schermen/les.py), als het onderwerp dat heeft

    def leerstof(self, app, kr):
        """De leerstof van dit onderwerp. True = het kind wil nu oefenen (dat start wie de leerstof opende)."""
        return (self.les or self.spiek.toon)(app, kr)


@dataclass(frozen=True)
class Domein:
    id: str
    label: str
    onderwerpen: tuple
    uitleg: str = ""
    lessen_erbij: tuple = ()      # een les in Leerstof van iets zonder eigen plaats in het menu: het Onderwerp waar het in zit, met een ander label


@dataclass(frozen=True)
class Vak:
    id: str
    label: str
    domeinen: tuple = field(default_factory=tuple)
    uitleg: str = ""


def gemengd_onderwerp(domein_id, label, id_=None):
    """Gemengd onderaan een domein (Taal, Frans, Wiskunde): de onderwerpen van dat domein door elkaar (een reeks).
    id_: een eigen menu-id als <domein>.gemengd al bezet is (Hoofdrekenen: dat is Snel gemengd); "Verder" komt dan
    via `menu` op dit item terug."""
    from . import modi as M
    gewoon = f"{domein_id}.gemengd"
    id_ = id_ or gewoon
    return Onderwerp(id_, GEMENGD, {"reeks": M.gemengd(domein_id, None if id_ == gewoon else id_)}, None, (),
                     f"alles van {label} door elkaar")


def _vakken():
    from .frans import FRANS
    from .taal import TAAL
    from .wiskunde import GROEPEN, WISKUNDE
    return (WISKUNDE, TAAL, FRANS), dict(GROEPEN)


VAKKEN, GROEPEN = _vakken()  # VAKKEN: volgorde = volgorde in het hoofdmenu
# vakken die er nog niet zijn maar al grijs in het hoofdmenu staan (label, uitleg); weg zodra het vak in VAKKEN staat
BINNENKORT = tuple(v for v in (("Taal", "binnenkort"),) if v[0] not in {x.label for x in VAKKEN})
# GROEPEN: bewaarde id die bij meer onderwerpen hoort -> één naam in de rapporten (de zeven maten: "Maten")


def domeinen():
    return [d for v in VAKKEN for d in v.domeinen]


def onderwerpen():
    return [o for d in domeinen() for o in d.onderwerpen]


def zoek(id_):
    """Het onderwerp met dit menu-id, of None."""
    return next((o for o in onderwerpen() if o.id == id_), None)


LOG_NAMEN = {"herhalen": "Mijn herhaalvragen", "gemengd": "Gemengd oefenen", "instaptoets": "Instaptoets",
             "check": "Korte check"}

# Een uitdaging voor wie Heel moeilijk van een domein beheerst: (menu-id, modus). Een ander domein, zodat het kind
# toepast wat het kan, of snelrekenen tegen de klok. Een domein dat hier niet staat (Frans door elkaar), heeft er geen.
_SPEURNEUS, _OPLOSSEN = ("wiskunde.vraagstukken.speurneus", "reeks"), ("wiskunde.vraagstukken.oplossen", "reeks")
_SNEL, _HEEL_FRANS = ("wiskunde.hoofdrekenen.tafels", "60s"), ("frans.door_elkaar.alles", "reeks")
_TEKST = ("taal.lezen.ordenen", "reeks")
UITDAGING = {
    "wiskunde.hoofdrekenen": _SNEL, "wiskunde.vraagstukken": _SNEL,
    **{f"wiskunde.{d}": _OPLOSSEN for d in ("cijferen", "breuken", "procenten", "meten", "tijd_geld_snelheid")},
    **{f"wiskunde.{d}": _SPEURNEUS for d in ("getallen", "meetkunde", "data")},
    **{f"taal.{d}": _TEKST for d in ("zinsontleding", "werkwoordspelling", "woordsoorten", "spelling", "woordenschat")},
    "taal.lezen": ("taal.woordenschat.uitdrukkingen", "reeks"),
    **{f"frans.{d}": _HEEL_FRANS for d in ("woordenschat", "lidwoorden", "werkwoorden", "voornaamwoorden", "zinnen",
                                           "lezen", "cultuur")},
}


def domein_naam(domein):
    """De naam van een domein buiten zijn vak (Voor jou, het rapport): met het vak erbij als er twee zo heten
    ("Woordenschat (Frans)")."""
    dubbel = sum(d.label == domein.label for d in domeinen()) > 1
    return f"{domein.label} ({vak_van(domein).label})" if dubbel else domein.label


def log_naam(id_):
    """De naam van een id uit het gebruikslog: "Breuken · Vergelijken" (een onbekend id blijft zoals het is)."""
    o = zoek(id_)
    return f"{domein_naam(domein_van(o))} · {o.label}" if o else LOG_NAMEN.get(id_, id_)


def domein_van(onderwerp):
    return next(d for d in domeinen() if onderwerp in d.onderwerpen)


def vak_van(domein):
    return next(v for v in VAKKEN if domein in v.domeinen)


def van_opslag(opslag_id):
    """De onderwerpen die bij een bewaarde id horen (de zeven maten delen er één)."""
    return [o for o in onderwerpen() if opslag_id in o.opslag]


def indeling():
    """Voor de rapporten (gewone data, de kern kent het menu niet): {bewaarde id: (vak, domein, onderwerp)}, in de
    volgorde van het leerplan. Snelrekenen.<soort> hoort bij zijn onderwerp (Tafels, Optellen en aftrekken, Gemengd)."""
    uit = {}
    for v in VAKKEN:
        for d in v.domeinen:
            for o in d.onderwerpen:
                for i in o.opslag:
                    uit.setdefault(i, (v.label, d.label, GROEPEN.get(i, o.label)))
    return uit


def te_leren():
    """[(domein-id, [onderwerp-ids])] voor "nog niet geleerd" (kern/niet_geleerd.py): de domeinen van Gemengd oefenen, met al
    hun onderwerpen waarvan er antwoorden bewaard worden (Gemengd zelf is geen leerstof)."""
    return [(d.id, [o.id for o in d.onderwerpen if o.opslag]) for _, d, _ in gemengd_themas()]


def geleerd_namen():
    """[(naam van het domein, [(onderwerp-id, label)])] bij te_leren(), voor lijstjes en vragen over "nog niet geleerd"."""
    per = {d.id: d for d in domeinen()}
    return [(domein_naam(per[i]), [(o, zoek(o).label) for o in ids]) for i, ids in te_leren()]


def gemengd_themas():
    """De thema's van Gemengd oefenen (kern/reeks.py): elk domein met onderwerpen die een reeks hebben, per vak.
    [(vak, domein, (bewaarde ids, ...))]. Een nieuw vak (Taal) komt er vanzelf bij."""
    uit = []
    for v in VAKKEN:
        for d in v.domeinen:
            ids = tuple(dict.fromkeys(i for o in d.onderwerpen if "reeks" in o.modi and o.gemengd
                                     for i in o.opslag))
            if ids:
                uit.append((v, d, ids))
    return uit


def toets_stof(vak, leerjaar):
    """[(domein, [(label, Regel)])]: wat er van dit vak in een toets kan in dit leerjaar (kern/toetsen/matrijs.py)."""
    uit = []
    for d in vak.domeinen:
        rij = [(label, r) for o in d.onderwerpen for label, r in _toets_regels(o, d) if MX.NORMAAL in MX.niveaus(r, leerjaar)]
        if rij:
            uit.append((d, rij))
    return uit


def _toets_regels(o, domein):
    """[(label, Regel)] voor dit onderwerp, leeg als het niet in een toets kan. De maten delen één bewaard id."""
    if o.id == "wiskunde.meten.maten_zelf_kiezen":   # dat is Maten gemengd
        return []
    maat = o.id.rsplit(".", 1)[1]
    regels = [MX.Regel(i, maat=maat if i == E.OMZETTEN.id and maat in E.EENHEDEN else "", menu=o.id, domein=domein.id)
              for i in o.opslag]
    mee = [r for r in regels if MX.doet_mee(r)]
    return [(MX.naam(r) if n else o.label, r) for n, r in enumerate(mee)]


def bladen(domein):
    """[(label, Bron)]: de onderwerpen van dit domein voor een blad op papier (kern/blad.py), zonder Gemengd en zonder Maten zelf kiezen.
    Een onderwerp dat alleen op het scherm bestaat (Uit het geheugen), heeft een bron zonder regels."""
    uit = []
    for o in domein.onderwerpen:
        if o.opslag and o.id != "wiskunde.meten.maten_zelf_kiezen":
            uit.append((o.label, BL.Bron(o.id, o.label, tuple(r for _, r in _toets_regels(o, domein)))))
    return uit


def gemengd_blad(ding):
    """De Bron van een heel domein of een heel vak, door elkaar."""
    domeinen_ = ding.domeinen if isinstance(ding, Vak) else (ding,)
    regels = tuple(dict.fromkeys(r for d in domeinen_ for _, b in bladen(d) for r in b.regels))
    naam = ding.label if isinstance(ding, Vak) else domein_naam(ding)
    return BL.Bron(ding.id, f"{naam}, gemengd", regels)


def tekstbladen(domein):
    """De bronnen van dit domein die enkel uit leesteksten bestaan: op een gemengd blad komen die nooit."""
    return tuple(b for _, b in bladen(domein) if b.regels and all(BL.M.is_tekst(r) for r in b.regels))


def bladbronnen():
    """{id: Bron} van alles waaruit een blad gemaakt kan worden: zo kent een code haar bronnen."""
    per = [b for d in domeinen() for _, b in bladen(d)]
    return {b.id: b for b in per + [gemengd_blad(x) for x in (*domeinen(), *VAKKEN)]}
