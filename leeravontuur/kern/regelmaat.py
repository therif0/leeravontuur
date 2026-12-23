"""Regelmaat (1.4.0, werk/afgewerkt/motivatie.md): een dagdoel in minuten en de week. Zonder curses.

- Een minuut oefenen = de tijd van de antwoorden, hoogstens 3 minuten per vraag: het programma open laten staan telt niet.
- Het dagdoel halen geeft één keer per dag punten, 5 van de 7 dagen in een week (maandag tot zondag) nog eens. De regel in het
  puntenlogboek ("dagdoel:JJJJ-MM-DD", "weekdoel:<maandag>") is meteen het bewijs: een gehaalde dag blijft gehaald, ook als
  ouder/leraar het doel later verandert.
- Wegblijven kost niets: geen punten weg, geen teller die op nul springt.
"""

from dataclasses import dataclass, field
from datetime import date, timedelta

from . import klok, winkeltijd
from .instellingen import WINKEL_DICHT, WINKEL_NA_DOEL

KEUZES = (0, 10, 20, 30, 40)   # minuten per dag (0 = uit)
STANDAARD = 20
MAX_MS = 3 * 60 * 1000         # zoveel telt één vraag hoogstens mee
DAGEN_PER_WEEK = 5
PUNTEN_DAG = 20
PUNTEN_WEEK = 50
LANG_WEG = 7                   # dagen
DAGEN = ("ma", "di", "wo", "do", "vr", "za", "zo")
DAG, WEEK = "dagdoel:", "weekdoel:"

GEHAALD, GEMIST, VANDAAG, LEEG = "gehaald", "gemist", "vandaag", "leeg"


def keuze_tekst(minuten):
    return f"{minuten} minuten" if minuten else "uit"


def maandag(d):
    return d - timedelta(days=d.weekday())


def _vandaag():
    return klok.nu().date()


def begin(opslag, kind_id, inst):
    """Vanaf wanneer het dagdoel telt: de eerste keer dat het kind er een heeft. Dagen ervoor zijn niet gemist.
    `inst` kan startargumenten bevatten (--ascii, --contrast): enkel de datum gaat naar de bewaarde instellingen."""
    if inst.dagdoel and not inst.dagdoel_sinds:
        inst.dagdoel_sinds = klok.dag()
        bewaard = opslag.instellingen_van(kind_id)
        bewaard.dagdoel_sinds = inst.dagdoel_sinds
        opslag.bewaar_instellingen(kind_id, bewaard)


def zet_doel(inst, minuten):
    """Ouder/leraar kiest een ander dagdoel. Van uit naar aan: de dagen ertussen zijn niet gemist."""
    if minuten and not inst.dagdoel:
        inst.dagdoel_sinds = ""
    inst.dagdoel = minuten


def na_antwoord(opslag, kind_id):
    """Na elk antwoord (Sessie): is het dagdoel of het weekdoel nu gehaald? Boekt de punten hoogstens één keer en geeft
    [(punten, tekst voor het kind)]."""
    doel = opslag.instellingen_van(kind_id).dagdoel
    if not doel:
        return []
    d = _vandaag()
    dag, eerste = d.isoformat(), maandag(d)
    if opslag.punten_dagen(kind_id, DAG, dag, dag) or \
            opslag.oefentijd(kind_id, dag, dag, MAX_MS).get(dag, 0) < doel * 60000:
        return []
    uit = [(PUNTEN_DAG, f"Dagdoel gehaald: {PUNTEN_DAG} punten extra.")]
    opslag.punten_bij(kind_id, PUNTEN_DAG, "dagdoel gehaald", DAG + dag)
    zondag = (eerste + timedelta(days=6)).isoformat()
    if len(opslag.punten_dagen(kind_id, DAG, eerste.isoformat(), zondag)) >= DAGEN_PER_WEEK and \
            not opslag.punten_dagen(kind_id, WEEK, eerste.isoformat(), zondag):
        opslag.punten_bij(kind_id, PUNTEN_WEEK, "weekdoel gehaald", WEEK + eerste.isoformat())
        uit.append((PUNTEN_WEEK, f"Weekdoel gehaald: nog eens {PUNTEN_WEEK} punten extra!"))
    return uit


@dataclass
class Week:
    doel: int                                  # minuten per dag
    minuten: int = 0                           # vandaag al geoefend
    dagen: list = field(default_factory=list)  # [(naam, stand)], maandag tot zondag
    week_vandaag: bool = False                 # het weekdoel is vandaag gehaald
    terug: bool = False                        # een week of langer niet geoefend

    @property
    def gehaald(self):
        """Is het dagdoel van vandaag gehaald?"""
        return self.minuten >= self.doel


def week(opslag, kind_id, inst):
    """De week van vandaag, of None zonder dagdoel."""
    if not inst.dagdoel:
        return None
    d = _vandaag()
    dag, eerste = d.isoformat(), maandag(d)
    klaar = opslag.punten_dagen(kind_id, DAG, eerste.isoformat(), dag)
    w = Week(inst.dagdoel, opslag.oefentijd(kind_id, dag, dag, MAX_MS).get(dag, 0) // 60000)
    if dag in klaar:   # gehaald blijft gehaald, ook met een hoger doel
        w.minuten = max(w.minuten, w.doel)
    for i, naam in enumerate(DAGEN):
        x = (eerste + timedelta(days=i)).isoformat()
        w.dagen.append((naam, GEHAALD if x in klaar else VANDAAG if x == dag else
                        LEEG if x > dag or x < (inst.dagdoel_sinds or dag) else GEMIST))
    w.week_vandaag = dag in opslag.punten_dagen(kind_id, WEEK, eerste.isoformat(), dag)
    vorige = opslag.vorige_oefendag(kind_id, dag)
    w.terug = bool(vorige) and (d - date.fromisoformat(vorige)).days >= LANG_WEG and dag not in klaar
    return w


def regel(w):
    """De regel in het hoofdmenu als stukken [(tekst, rol)]."""
    nu = f"{DAGEN[_vandaag().weekday()]} {w.minuten} van {w.doel} min"
    if w.terug:
        return [("Fijn dat je er weer bent!  ", "goed"), (nu, "accent")]
    uit = [("Deze week  ", "")]
    vandaag = DAGEN[_vandaag().weekday()]
    for naam, stand in w.dagen:
        if stand == VANDAAG:
            uit.append((nu, "accent"))
        elif stand == GEHAALD:
            erbij = "" if naam != vandaag else f" weekdoel! +{PUNTEN_WEEK} punten" if w.week_vandaag else \
                f" +{PUNTEN_DAG} punten"
            uit.append((f"{naam} ✔{erbij}", "goed"))
        else:
            uit.append((f"{naam} ·" if stand == GEMIST else f"{naam}  ", "dim"))
        uit.append(("  ", ""))
    return uit


BLIJVEN = "Je punten blijven staan."


def winkel_dicht(opslag, kind_id, inst):
    """Waarom de winkel nu dicht is: (kort voor het hoofdmenu, [regels in de winkel]), of None als ze open is. Ouder/
    leraar kiest: altijd open, pas na het dagdoel, of dicht; en hoelang per dag (winkeltijd.py)."""
    if inst.winkel == WINKEL_DICHT:
        return "nu dicht, je punten blijven staan", ["Je ouder of leraar deed de winkel dicht.", BLIJVEN]
    if winkeltijd.is_op(opslag, kind_id, inst):
        return "morgen weer open", winkeltijd.GESLOTEN
    if inst.winkel != WINKEL_NA_DOEL or not inst.dagdoel:
        return None
    w = week(opslag, kind_id, inst)
    nog = w.doel - w.minuten
    if nog <= 0:
        return None
    return f"open na je dagdoel: nog {nog} min", [
        f"Ze gaat open als je dagdoel gehaald is: nog {nog} {'minuut' if nog == 1 else 'minuten'}.", BLIJVEN]


def rapport_weken(opslag, kind_id, van, tot):
    """[(maandag, gehaalde dagen, weekdoel?)] in een periode, alleen de weken met een gehaalde dag."""
    weken = {}
    for x in sorted(opslag.punten_dagen(kind_id, DAG, van.isoformat(), tot.isoformat())):
        m = maandag(date.fromisoformat(x))
        weken[m] = weken.get(m, 0) + 1
    klaar = {maandag(date.fromisoformat(x)) for x in
             opslag.punten_dagen(kind_id, WEEK, van.isoformat(), tot.isoformat())}
    return [(m, n, m in klaar) for m, n in weken.items()]
