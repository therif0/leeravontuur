"""Een datum kiezen (werk/afgewerkt/datum-invoer.md, #105): een vak met het patroon ../../.... (alleen cijfers, de / staan er al)
en een maandkalender eronder. Hier de logica en de teksten; de terminal tekent alleen (terminal/schermen/datumkeuze.py).
Rekenen met datums gebeurt met de standaardbibliotheek (datetime, calendar)."""

import calendar
from datetime import date, timedelta

from .rapporten import DAGEN, MAANDEN

PATROON = "../../...."
CIJFERS = 8
UITLEG = "Typ de datum, of kies een dag: ←→↑↓, PgUp PgDn (maand), klik."
GEOEFEND = "Gekleurde dagen: er werd geoefend."
ONGELDIG = "✘ Dat is geen geldige datum."
LEEG = "✘ Typ een datum of kies een dag."
KOLOM = 4  # elke dag in de kalender krijgt 4 kolommen (zoals rapporten.kalender_regels)


class DatumVeld:
    """De cijfers in het vak en de maand van de kalender. `gekozen` = de dag in het vak (alleen als het vak een geldige
    datum is); `maand` = (jaar, maand) die de kalender toont."""

    def __init__(self, vandaag, begin=None):
        self.vandaag = vandaag
        self.cijfers = ""
        self.maand = (vandaag.year, vandaag.month)
        if begin is not None:
            self.kies(begin)

    # ---- het vak ----
    def tekst(self):
        """Het vak zoals het kind (de ouder) het ziet: de getypte cijfers in het patroon, bv. '01/10/....'."""
        uit, i = [], 0
        for teken in PATROON:
            if teken == "." and i < len(self.cijfers):
                uit.append(self.cijfers[i])
                i += 1
            else:
                uit.append(teken)
        return "".join(uit)

    def cursor(self):
        """De plaats van de cursor in het vak (de / worden overgeslagen); achter het laatste cijfer als het vol is."""
        n = len(self.cijfers)
        if n >= CIJFERS:
            return len(PATROON)
        return [i for i, t in enumerate(PATROON) if t == "."][n]

    def typ(self, teken):
        """Een getypt teken: alleen een cijfer telt. Is het vak al vol, dan begint een cijfer een nieuwe datum (na een
        onmogelijke datum hoeft niemand 8 keer Backspace te drukken). Een volledige geldige datum zet de kalender erop."""
        if teken is None or len(teken) != 1 or not "0" <= teken <= "9":
            return False
        if len(self.cijfers) >= CIJFERS:
            self.cijfers = ""
        self.cijfers += teken
        d = self.datum()
        if d is not None:
            self.maand = (d.year, d.month)
        return True

    def terug(self):
        """Backspace: het laatste cijfer weg."""
        self.cijfers = self.cijfers[:-1]

    def datum(self):
        """De datum in het vak, of None (onvolledig of onmogelijk, bv. 31/02/2026)."""
        if len(self.cijfers) != CIJFERS:
            return None
        c = self.cijfers
        try:
            return date(int(c[4:]), int(c[2:4]), int(c[:2]))
        except ValueError:
            return None

    def fout(self):
        """Wat Enter zegt als er (nog) geen datum is: None als het vak een geldige datum is."""
        if self.datum() is not None:
            return None
        return LEEG if not self.cijfers else ONGELDIG

    # ---- de kalender ----
    @property
    def gekozen(self):
        return self.datum()

    def kies(self, d):
        """Een dag kiezen (pijltje, klik, de begindatum): het vak krijgt die datum, de kalender die maand."""
        if not 1 <= d.year <= 9999:
            return
        self.cijfers = d.strftime("%d%m") + f"{d.year:04d}"
        self.maand = (d.year, d.month)

    def schuif(self, dagen):
        """←→ (1 dag) en ↑↓ (7 dagen) vanaf de gekozen dag, of vanaf vandaag als er nog geen dag gekozen is."""
        basis = self.gekozen or self._in_maand(self.vandaag)
        try:
            self.kies(basis + timedelta(days=dagen))
        except OverflowError:
            pass

    def blader(self, maanden):
        """PgUp/PgDn: een maand terug of verder. Een gekozen dag gaat mee (31 januari → 28 of 29 februari)."""
        jaar, maand = self.maand
        maand += maanden
        jaar, maand = jaar + (maand - 1) // 12, (maand - 1) % 12 + 1
        if not 1 <= jaar <= 9999:
            return
        d = self.gekozen
        if d is None:
            self.maand = (jaar, maand)
        else:
            self.kies(date(jaar, maand, min(d.day, calendar.monthrange(jaar, maand)[1])))

    def kies_dag(self, dag):
        """Een klik op een dag van de getoonde maand."""
        self.kies(date(*self.maand, dag))

    def kop(self):
        """Boven de kalender: de maand en het jaar, bv. 'December 2026'."""
        jaar, maand = self.maand
        return f"{MAANDEN[maand - 1].capitalize()} {jaar}"

    def _in_maand(self, d):
        """Vandaag, of de eerste dag van de getoonde maand als die een andere maand is."""
        return d if (d.year, d.month) == self.maand else date(*self.maand, 1)


DAGEN_KOP = "".join(f"{d:>2}".ljust(KOLOM) for d in DAGEN).rstrip()


def kalender_plekken(jaar, maand):
    """Waar elke dag in de kalender staat: {dag: (week, kolom)}; week 0 = de eerste week, kolom vanaf 0 (maandag)."""
    plekken = {}
    for w, week in enumerate(calendar.Calendar(firstweekday=0).monthdayscalendar(jaar, maand)):
        for i, d in enumerate(week):
            if d:
                plekken[d] = (w, i * KOLOM)
    return plekken
