"""De instaptoets (werk/afgewerkt/verkoopklaar.md, stap 2): vrijwillig, kort, per vak.

Per domein VRAGEN vragen, te beginnen op het eigen leerjaar. Juist = de volgende vraag een jaar hoger, fout = een jaar
lager. Per domein komt er een staat uit (beheerst, bijna, oefenen), zonder score voor het kind. De antwoorden worden
gewoon bewaard (modus "instap"); de staat per domein komt in de instellingen van het kind (`instap`), zodat Voor jou
(kern/voor_jou.py) er al iets mee kan zolang er nog te weinig gewone antwoorden zijn. Geen migratie.

De kern kent het leerplan niet: wie dit aanroept, geeft de domeinen mee als [(thema-id, label, vaardigheden)].
"""

from datetime import date, timedelta

from . import klok, leerjaren
from . import voor_jou as VJ

VRAGEN = 3          # per domein
MODUS = "instap"
# de korte check (stap 3): na een tijd opnieuw, alleen voor wat het kind intussen oefende
CHECK_NA = 42       # dagen na de vorige meting van een domein
CHECK_GEOEFEND = 8  # zoveel antwoorden sinds dan, anders valt er niets nieuws te meten
CHECK_DOMEINEN = 5  # hoogstens zoveel domeinen in één check (15 vragen)
CHECK_LATER = 7     # dagen: na een check of "Verder" vraagt het programma het zo lang niet meer


def volgend_jaar(jaar, goed):
    """Het leerjaar van de volgende vraag: een hoger na een juist antwoord, een lager na een fout (binnen de grenzen)."""
    lijst = list(leerjaren.LEERJAREN)
    i = lijst.index(jaar) if jaar in lijst else lijst.index("5")
    return lijst[max(0, min(len(lijst) - 1, i + (1 if goed else -1)))]


def staat(goed):
    """De staat van een domein uit de antwoorden (True/False), of None zonder antwoorden."""
    if not goed:
        return None
    juist = sum(1 for g in goed if g)
    if juist == len(goed):
        return VJ.STAAT_BEHEERST
    if juist >= len(goed) - 1 and len(goed) >= 2:
        return VJ.STAAT_BIJNA
    return VJ.OEFENEN


class Toets:
    """Een instaptoets voor één vak: de domeinen na elkaar, VRAGEN per domein, het leerjaar past zich aan.
    domeinen = [(thema-id, label, vaardigheden)]; kies(vaardigheden, rng) = welke vaardigheid nu."""

    def __init__(self, domeinen, leerjaar, rng):
        self.domeinen = [d for d in domeinen if d[2]]
        self.start = leerjaar
        self.rng = rng
        self.goed = {tid: [] for tid, _, _ in self.domeinen}
        self.jaar = {tid: leerjaar for tid, _, _ in self.domeinen}

    def __len__(self):
        return VRAGEN * len(self.domeinen)

    def stap(self, i):
        """(thema-id, vaardigheid, leerjaar) voor vraag i."""
        tid, _, vaardigheden = self.domeinen[i // VRAGEN]
        return tid, self.rng.choice(list(vaardigheden)), self.jaar[tid]

    def antwoord(self, tid, goed):
        self.goed[tid].append(bool(goed))
        self.jaar[tid] = volgend_jaar(self.jaar[tid], goed)

    def uitslag(self):
        """{thema-id: staat} van de domeinen die minstens één antwoord kregen."""
        return {tid: s for tid in self.goed if (s := staat(self.goed[tid]))}


def bewaar(inst_instap, uitslag, dag=None):
    """De nieuwe waarde van Instellingen.instap: {thema-id: {"staat": …, "dag": …}} (de nieuwste wint)."""
    dag = dag or klok.dag()
    uit = dict(inst_instap or {})
    for tid, s in uitslag.items():
        uit[tid] = {"staat": s, "dag": dag}
    return uit


# ---- de korte check na 6 weken -----------------------------------------------------------

def _dag(tekst):
    try:
        return date.fromisoformat(tekst)
    except (TypeError, ValueError):
        return None


def check(vakken, instap, telling_sinds, later="", vandaag=None):
    """(vak-id, [thema-ids]) voor een korte check, of None als het nog geen tijd is.

    vakken = [(vak-id, [(thema-id, onderwerp-ids)])], instap = Instellingen.instap, telling_sinds(dag) =
    {onderwerp-id: aantal antwoorden vanaf die dag}. Eén vak per check: dat met de meeste domeinen die aan de beurt
    zijn; daarvan de meest geoefende, in de volgorde van het leerplan."""
    vandaag = vandaag or klok.nu().date()
    if (_dag(later) or vandaag) > vandaag:
        return None
    tellingen, beste = {}, None
    for vak, themas in vakken:
        beurt = []
        for tid, ids in themas:
            vorig = instap.get(tid) or {}
            dag = _dag(vorig.get("dag"))
            if dag is None or vorig.get("staat") not in _RANG or (vandaag - dag).days < CHECK_NA:
                continue
            if dag not in tellingen:
                tellingen[dag] = telling_sinds(dag.isoformat())
            n = sum(tellingen[dag].get(i, 0) for i in ids)
            if n >= CHECK_GEOEFEND:
                beurt.append((n, tid))
        if beurt and (beste is None or len(beurt) > len(beste[1])):
            beste = vak, beurt
    if beste is None:
        return None
    vak, beurt = beste
    gekozen = {tid for _, tid in sorted(beurt, reverse=True)[:CHECK_DOMEINEN]}
    return vak, [tid for _, tid in beurt if tid in gekozen]


def check_later(vandaag=None):
    return ((vandaag or klok.nu().date()) + timedelta(days=CHECK_LATER)).isoformat()


_RANG = {VJ.OEFENEN: 0, VJ.STAAT_BIJNA: 1, VJ.STAAT_BEHEERST: 2}
_WOORD = {VJ.OEFENEN: "nog oefenen", VJ.STAAT_BIJNA: "bijna", VJ.STAAT_BEHEERST: "sterk"}


def gegroeid(oud, nieuw):
    """Is het kind in dit domein vooruitgegaan?"""
    return _RANG.get(nieuw, 0) > _RANG.get(oud, 2)


def groei(oud, nieuw):
    """(tekst, rol) voor het kind: vroeger tegenover nu, zonder score. Achteruit klinkt nooit als falen."""
    if gegroeid(oud, nieuw):
        return f"✔ van {_WOORD[oud]} naar {_WOORD[nieuw]}", "goed"
    if oud == nieuw == VJ.STAAT_BEHEERST:
        return "✔ nog altijd sterk", "goed"
    if oud == nieuw == VJ.STAAT_BIJNA:
        return "nog altijd bijna", ""
    return ("hier blijven we samen oefenen" if oud == nieuw else "dit frissen we samen op"), "accent"
