"""De instaptoets (werk/verkoopklaar.md, stap 2): vrijwillig, kort, per vak.

Per domein VRAGEN vragen, te beginnen op het eigen leerjaar. Juist = de volgende vraag een jaar hoger, fout = een jaar
lager. Per domein komt er een staat uit (beheerst, bijna, oefenen), zonder score voor het kind. De antwoorden worden
gewoon bewaard (modus "instap"); de staat per domein komt in de instellingen van het kind (`instap`), zodat Voor jou
(kern/voor_jou.py) er al iets mee kan zolang er nog te weinig gewone antwoorden zijn. Geen migratie.

De kern kent het leerplan niet: wie dit aanroept, geeft de domeinen mee als [(thema-id, label, vaardigheden)].
"""

from . import klok, leerjaren
from . import voor_jou as VJ

VRAGEN = 3          # per domein
MODUS = "instap"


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
