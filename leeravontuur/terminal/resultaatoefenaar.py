"""Een ingeleverde toets vraag per vraag: links de vraag, rechts wat het kind antwoordde en de uitwerking.

De leraar ziet elke vraag, met het klad en de tijd, en kan een fout antwoord alsnog goed of half goed rekenen. Het kind bespreekt na
het vrijgeven alleen wat nog niet juist was."""

from ..kern.toetsen import verslag as VS
from ..kern.toetsen.resultaat import FOUT, GOED, HALF, SPELFOUT
from .nakijkoefenaar import NakijkOefenaar

TERUG_NAAR_FOUT = "zoals het was"


class ResultaatOefenaar(NakijkOefenaar):
    def __init__(self, app, kruimel, resultaat, leraar=True):
        super().__init__(app, kruimel, resultaat.toets, None, lambda _: None, wissel=False, haal_weg=False)
        self.resultaat, self.leraar, self.wat = resultaat, leraar, resultaat.kind.naam
        self.regels = [r for r in resultaat.regels if leraar or r.hoe != GOED]
        self.vragen = [(r.nummer, (r.stuk, r.vraag)) for r in self.regels]

    def toon(self, nr, melding=""):
        nieuw = {r.nummer: r for r in self.resultaat.regels}      # de leraar kan intussen iets verbeterd hebben
        self.regels = [nieuw[r.nummer] for r in self.regels]
        return super().toon(nr, melding)

    @property
    def regel_nu(self):
        return self.regels[self.nr]

    def tekens(self):
        return [VS.TEKEN[r.hoe][0] for r in self.regels]

    def uitwerking_leraar(self):
        o, v, r = self.onderwerp_nu, self.vraag_nu, self.regel_nu
        eerst = VS.antwoord(r) if self.leraar else VS.antwoord(r, "Jij typte")
        return self.taal([*eerst, (f"Juist: {v.verwacht}", "bold"), *(VS.bij_antwoord(r) if self.leraar else []), ("", ""),
                          *self.uitwerking(o, v)])

    # ---- de leraar verbetert ----

    @property
    def mag(self):
        return self.leraar and not self.resultaat.vrijgegeven and self.regel_nu.eerst != GOED

    @property
    def verbeterd(self):
        return self.regel_nu.nummer in self.resultaat.verbeterd

    def letters(self):
        return {{GOED: "g", HALF: "h", FOUT: "f", TERUG_NAAR_FOUT: "t"}[wat]: wat for wat in self.keuzes()}

    def keuzes(self):
        if not self.mag:
            return []
        hoe = self.regel_nu.hoe
        return [w for w in (GOED, HALF) if w != hoe] + [FOUT] * (hoe == SPELFOUT) + [TERUG_NAAR_FOUT] * bool(self.verbeterd)

    def letter_knoppen(self, _):
        tekst = {GOED: ("G", "alsnog goed"), HALF: ("H", "half goed"), FOUT: ("F", "toch fout"), TERUG_NAAR_FOUT: ("T", "terug zoals het was")}
        return [(*tekst[w], ord(tekst[w][0].lower())) for w in self.keuzes()]

    def vraag_titel(self, links, soort, nr, vrij, goed):
        titel, rechts = super().vraag_titel(links, soort, nr, vrij, goed)
        return f"Vraag {self.nummer} · {titel}" if self.leraar else titel, rechts
