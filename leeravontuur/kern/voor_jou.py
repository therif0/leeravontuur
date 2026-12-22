"""Voor jou: wat het kind zegt (Wat vind je moeilijk?) naast wat het programma meet (werk/afgewerkt/verkoopklaar.md, stap 1).

Per domein (een thema van Gemengd oefenen) telt het programma de antwoorden van de laatste DAGEN dagen. Te weinig
antwoorden = nog niet bekend. Daaruit komen:
- de **voorstellen** voor het kind (▶ Verder, een regel onder het hoofdmenu): eerst wat het meet als *oefenen*, dan wat
  het kind moeilijk vindt en nog niet beheerst, dan *bijna*. Nooit het woord "zwak" voor het kind;
- de **vergelijking** voor ouder/leraar (in het rapport): per domein wat het kind zegt en wat het programma meet, met
  een korte duiding.

De kern kent het leerplan niet: wie dit aanroept, geeft de thema's mee als [(thema-id, label, onderwerp-ids)].
"""

from dataclasses import dataclass

DAGEN = 60          # zo ver kijkt de meting terug
MIN_ANTWOORDEN = 8  # minder antwoorden in een domein = nog niet bekend
BEHEERST = 0.85
BIJNA = 0.60
MAX_VOORSTELLEN = 3

ONBEKEND, OEFENEN, STAAT_BIJNA, STAAT_BEHEERST = "nog niet bekend", "oefenen", "bijna", "beheerst"


@dataclass(frozen=True)
class Domein:
    id: str
    label: str
    zegt_moeilijk: bool
    aantal: int
    juist: int
    instap: str = ""   # de staat uit de instaptoets (kern/instaptoets.py), zolang er te weinig antwoorden zijn

    @property
    def deel(self):
        return self.juist / self.aantal if self.aantal else 0.0

    @property
    def staat(self):
        if self.aantal < MIN_ANTWOORDEN:
            return self.instap or ONBEKEND
        if self.deel >= BEHEERST:
            return STAAT_BEHEERST
        return STAAT_BIJNA if self.deel >= BIJNA else OEFENEN

    @property
    def duiding(self):
        """Een korte duiding voor ouder/leraar (zeggen tegenover meten), of ""."""
        s = self.staat
        if self.zegt_moeilijk and s == STAAT_BEHEERST:
            return "kan meer dan het denkt (vertrouwen)"
        if self.zegt_moeilijk and s in (OEFENEN, STAAT_BIJNA):
            return "klopt: hier helpt oefenen"
        if not self.zegt_moeilijk and s == OEFENEN:
            return "zegt niets, maar loopt vast (blinde vlek)"
        if self.zegt_moeilijk and s == ONBEKEND:
            return "nog te weinig geoefend om te meten"
        return ""


def domeinen(themas, telling, moeilijk, instap=None):
    """themas = [(id, label, onderwerp-ids)], telling = {onderwerp-id: (aantal, juist)}, moeilijk = de thema-ids die
    het kind aanvinkte, instap = Instellingen.instap. Geeft een Domein per thema, in de volgorde van het leerplan."""
    gezegd = set(moeilijk or [])
    instap = instap or {}
    uit = []
    for tid, label, ids in themas:
        n = j = 0
        for oid in ids:
            a, b = telling.get(oid, (0, 0))
            n, j = n + a, j + b
        st = (instap.get(tid) or {}).get("staat", "") if isinstance(instap.get(tid), dict) else ""
        uit.append(Domein(tid, label, tid in gezegd, n, j, st if st in (OEFENEN, STAAT_BIJNA, STAAT_BEHEERST) else ""))
    return uit


def voorstellen(lijst, aantal=MAX_VOORSTELLEN):
    """De domeinen om voor te stellen aan het kind, het belangrijkste eerst."""
    def rang(d):
        s = d.staat
        if s == OEFENEN:
            return 0
        if d.zegt_moeilijk and s != STAAT_BEHEERST:
            return 1
        if s == STAAT_BIJNA:
            return 2
        return None
    gerangschikt = sorted((d for d in lijst if rang(d) is not None), key=lambda d: (rang(d), d.deel))
    return gerangschikt[:aantal]


def regel_voor_kind(lijst):
    """De regel onder het hoofdmenu, of "" als er niets voor te stellen is."""
    v = voorstellen(lijst)
    return ("Voor jou: " + ", ".join(d.label for d in v)) if v else ""


def rapport_regels(lijst, naam):
    """Het stuk "zeggen en meten" voor het rapport van ouder/leraar: [(tekst, rol)]. Alleen de domeinen die het kind
    moeilijk vindt of waar het programma iets meet."""
    rijen = [d for d in lijst if d.zegt_moeilijk or d.staat != ONBEKEND]
    uit = [(f"WAT {naam.upper()} ZEGT EN WAT HET PROGRAMMA MEET (laatste {DAGEN} dagen)", "accent")]
    if not rijen:
        return uit + [("  Nog niets: het kind vinkte niets aan en oefende nog te weinig om te meten.", "dim"),
                      ("", "")]
    for d in rijen:
        zegt = "zegt: moeilijk" if d.zegt_moeilijk else "zegt: –"
        if d.staat == ONBEKEND:
            meet = d.staat
        elif d.aantal < MIN_ANTWOORDEN:
            meet = f"{d.staat} (instaptoets)"
        else:
            meet = f"{d.staat} ({round(d.deel * 100)} % van {d.aantal})"
        uit.append((f"  {d.label:<25} {zegt:<14} meet: {meet}", ""))
        if d.duiding:
            uit.append((f"  {'':<25} → {d.duiding}", "dim"))
    return uit + [("", "")]
