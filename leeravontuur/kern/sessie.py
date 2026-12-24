"""Een oefensessie: houdt de tijd per vraag bij en bewaart elk antwoord."""

import time

from . import punten as P
from . import regelmaat


class Sessie:
    def __init__(self, opslag, kind_id, modus, vaardigheid, leerjaar, na_antwoord=None, eigen_leerjaar=None,
                 punten=True, pot=None):
        self.opslag = opslag
        self.kind_id = kind_id
        self.modus = modus
        self.vaardigheid = vaardigheid
        self.leerjaar = leerjaar
        self.na_antwoord = na_antwoord  # bv. om de titelbalk bij te werken
        self.id = opslag.start_sessie(kind_id, modus, vaardigheid, leerjaar)
        self.aantal = 0
        self.juist = 0
        self.gesloten = False
        self._start = None
        self.laatste_tijd_ms = 0
        self.eigen_leerjaar = eigen_leerjaar or leerjaar
        self.laatste_punten = 0   # punten voor het laatste antwoord (incl. bonus)
        self.pot = pot            # een lopende reeks (kern/lopend.py): haar punten wachten tot ze af is, of None
        self.op_rij = pot.op_rij if pot else 0   # aantal juist na elkaar
        self.punten = pot.pot if pot else 0      # totaal in deze sessie (of in de pot)
        self.regelmaat = []       # de teksten van een dagdoel of weekdoel dat in deze sessie gehaald werd
        self.al_bezig = 0         # seconden die al naar de vraag gingen vóór het programma dichtging
        self.met_punten = punten  # False: geen punten (later een examen, kern/reeks.Hulp)

    def vraag_getoond(self):
        """Roep dit één keer op wanneer een nieuwe vraag verschijnt: daar start de tijdmeting."""
        self._start = time.monotonic() - self.al_bezig
        self.al_bezig = 0

    def bezig(self):
        """Zoveel seconden is het kind al bezig met deze vraag."""
        return time.monotonic() - self._start if self._start is not None else 0

    def pauze(self, seconden):
        """Zoveel seconden tellen niet mee voor de vraag (bv. het kader "Wil je stoppen?", #33)."""
        if self._start is not None:
            self._start += seconden

    def antwoord(self, sleutel, vraag, gegeven, juist, diagnose=None, hulp=False, extra=None, verwacht=None,
                 vaardigheid=None, leerjaar=None):
        """Bewaart een antwoord. vaardigheid/leerjaar: als ze per vraag verschillen (bv. snelrekenen gemengd). Een
        juist antwoord heeft geen denkfout, ook als het onderwerp er een teruggeeft."""
        diagnose = None if juist else diagnose
        vaardigheid = vaardigheid or self.vaardigheid
        leerjaar = leerjaar or self.leerjaar
        tijd_ms = int((time.monotonic() - self._start) * 1000) if self._start is not None else 0
        self._start = None
        if not self.opslag.heeft_sessie(self.id):   # het begin raakte niet bewaard (volle schijf): nu misschien wel
            self.id = self.opslag.start_sessie(self.kind_id, self.modus, self.vaardigheid, self.leerjaar)
            if self.pot:
                self.pot.sessies.append(self.id)
        al_juist = self.opslag.al_juist(self.kind_id, sleutel)
        self.opslag.bewaar_antwoord(self.id, self.kind_id, vaardigheid, leerjaar, self.modus, sleutel,
                                    vraag, gegeven, juist, diagnose, tijd_ms, hulp, extra, verwacht)
        self.laatste_tijd_ms = tijd_ms
        self.aantal += 1
        self.juist += bool(juist)
        p, reden = P.voor_antwoord(juist, self.eigen_leerjaar, leerjaar, self.modus, al_juist, extra)
        if not self.met_punten:
            p = 0
        self.op_rij = self.op_rij + 1 if juist else 0
        if p:
            self._boek(p, reden, sleutel)
        if juist and self.met_punten and self.op_rij % P.OP_RIJ == 0:
            self._boek(P.BONUS_OP_RIJ, f"{self.op_rij} juist op rij")
            p += P.BONUS_OP_RIJ
        self.laatste_punten = p
        self.punten += p
        self.regelmaat += [tekst for _, tekst in regelmaat.na_antwoord(self.opslag, self.kind_id)]
        if self.na_antwoord:
            self.na_antwoord()

    def _boek(self, punten, reden, sleutel=None):
        if self.pot is not None:
            self.pot.boek(punten, reden, sleutel)
        else:
            self.opslag.punten_bij(self.kind_id, punten, reden, sleutel)

    def bonus(self, punten, reden):
        if not self.met_punten:
            return
        self._boek(punten, reden)
        self.punten += punten

    def sluit(self):
        if not self.gesloten:
            self.gesloten = True
            self.opslag.sluit_sessie(self.id)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.sluit()
        return False
