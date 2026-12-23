"""Herhalen › Gemengd oefenen: vragen uit verschillende thema's door elkaar, zodat het kind niets vergeet.

De keuze en de vragen komen uit de kern (kern/reeks.py); de thema's zijn de domeinen van het leerplan
(curriculum.gemengd_themas), dus Taal komt er later vanzelf bij. Het kind kiest de thema's, of de ouder legde ze vast
(Ouder/leraar › Kinderen › kind › Gemengd oefenen: vast, of één keer).

Gemengd in het menu van een domein (T3, 0.57.0: Taal › Spelling › Gemengd): dezelfde reeks, met dat ene domein als
thema (Gemengd.domein)."""


from ...kern import reeks
from .. import curriculum as CU
from ..oefenaar import Oefenaar
from ..scherm import ENTER, ESC

TITEL = "Gemengd oefenen"


def themas(lijst=None):
    """(items voor de afvinklijst zonder uitleg, kopjes, {thema: label}, {thema: ids}) uit het leerplan, of uit deze lijst
    (zoals curriculum.gemengd_themas)."""
    lijst = CU.gemengd_themas() if lijst is None else lijst
    koppen, items, vorige = {}, [], None
    for i, (v, d, _) in enumerate(lijst):
        if v is not vorige and len(CU.VAKKEN) > 1:  # één vak: geen kopje nodig
            koppen[i] = v.label.upper()
        vorige = v
        items.append((d.id, d.label))
    return items, koppen, {d.id: d.label for _, d, _ in lijst}, {d.id: ids for _, d, ids in lijst}


def labels():
    """{bewaarde id: het label in het menu} (bv. "Tafels", "Maten"), voor de regel boven elke vraag."""
    uit = {}
    for _, d, _ in CU.gemengd_themas():
        for o in d.onderwerpen:
            for i in o.opslag:
                uit.setdefault(i, CU.GROEPEN.get(i, o.label))
    return uit


def namen_tekst(namen, gekozen):
    return ", ".join(namen[t] for t in gekozen if t in namen)  # komma's: een label heeft zelf al "en"


def ouder_keuze_af(app):
    """Een reeks Gemengd oefenen is af: "één keer" van de ouder vervalt."""
    na = reeks.na_reeks(app.inst)
    if na is not app.inst:
        app.inst = app.s.inst = na
        app.bewaar()


class Gemengd:
    def __init__(self, app, kruimel):
        self.app = app
        self.s = app.s
        self.kruimel = list(kruimel)  # tot en met "Gemengd oefenen"

    def geoefend(self, ids):
        return any(reeks.bestaat(i) and reeks.stand(self.app.opslag, self.app.kind.id, i) for i in ids)

    def kies(self, items, koppen, ids, gekozen):
        """De afvinklijst voor het kind. Geeft de gekozen thema's (en bewaart ze), of None bij Esc."""
        lijst = [(t, label, "" if self.geoefend(ids[t]) else "nog niet geoefend") for t, label in items]
        k = self.s.afvink(self.kruimel, "Welke thema's oefen je door elkaar?", lijst, gekozen, koppen,
                          leeg="Kies minstens één thema.")
        if k is not None:
            alle = [t for t, _ in items]
            self.app.inst.gemengd_themas = None if k == alle else k
            self.app.bewaar()
        return k

    def ouder_koos(self, namen, gekozen):
        """De ouder legde de thema's vast: tonen, Enter = starten. False bij Esc."""
        regels = [(f"Vandaag oefen je: {namen_tekst(namen, gekozen)}.", "bold"), ("", ""),
                  ("Je ouder of leraar koos deze thema's.", "info"),
                  (f"Je krijgt {reeks.GEMENGD_AANTAL} vragen door elkaar.", "dim")]
        toetsen = {**{k: True for k in ENTER}, ("ok",): True, ESC: False, ("terug",): False}
        return self.s.lezer(self.kruimel, regels, [("Enter", "starten", ("ok",)), ("Esc", "terug", ("terug",))],
                            toetsen)

    def open(self):
        items, koppen, namen, ids = themas(self.app.geleerd())
        if not items:
            self.niets("Je vinkte alles aan als nog niet geleerd.", "Kijk bij Voor jou › Wat heb je nog niet geleerd?")
            return
        alle = [t for t, _ in items]
        zelfde = None  # na "nog een reeks": dezelfde thema's, zonder opnieuw te kiezen
        while True:
            gekozen, mag_kiezen = reeks.themas_voor_reeks(self.app.inst, alle)
            if zelfde and mag_kiezen:
                gekozen = zelfde
            elif mag_kiezen:
                gekozen = self.kies(items, koppen, ids, gekozen)
                if gekozen is None:
                    return
            elif not self.ouder_koos(namen, gekozen):
                return
            uit = self.speel({t: ids[t] for t in gekozen}, namen, TITEL, {"onderwerp": "gemengd"},
                             "In deze thema's heb je nog niets geoefend.", "Oefen eerst in het menu van het vak")
            if uit is None:
                if not mag_kiezen:
                    return
                zelfde = None
                continue
            af, nog = uit
            if af:
                ouder_keuze_af(self.app)
            if not nog:
                return
            zelfde = gekozen

    def speel(self, themas_, namen, titel, onthoud, leeg, eerst, aantal=reeks.GEMENGD_AANTAL):
        """Eén reeks uit deze thema's. (af, nog een reeks?), of None als er nog niets geoefend werd (met een melding)."""
        plan = reeks.gemengd_plan(self.app.opslag, self.app.kind.id, themas_, self.app.inst.leerjaar, titel, aantal,
                                  jaar_van=self.app.leerjaar_voor)
        if plan is None:
            self.niets(leeg, f"{eerst}; daarna komt het hier terug.")
            return None
        self.app.onthoud_oefening(onthoud)
        self.app.oefening_af(False)
        af, nog = Oefenaar(self.app, self.kruimel, [], titel).speel_plan(self.kruimel, plan, namen, labels())
        return af, nog

    def niets(self, waarom, wat_nu):
        self.s.lezer(self.kruimel, [(waarom, "bold"), ("", ""), (wat_nu, "")],
                     [("Enter", "ok", ("ok",))], {k: None for k in (*ENTER, ESC, ("ok",))})

    def domein(self, domein_id, menu=None):
        """Gemengd in het menu van een domein (Taal › Spelling › Gemengd): de onderwerpen van dat domein door elkaar,
        zonder thema's te kiezen. Alleen wat al geoefend werd, zoals bij Gemengd oefenen."""
        d = next(d for _, d, _ in CU.gemengd_themas() if d.id == domein_id)
        ids = next((ids for _, dd, ids in self.app.geleerd() if dd is d), ())   # () = nog niets van geleerd
        titel = f"{d.label} gemengd"
        while True:
            onthoud = {"onderwerp": "gemengd", "domein": d.id, **({"menu": menu} if menu else {})}
            uit = self.speel({d.id: ids}, {d.id: d.label}, titel, onthoud,
                             f"In {d.label} heb je nog niets geoefend.", "Oefen eerst een onderwerp hierboven",
                             reeks.DOMEIN_AANTAL)
            if uit is None or not uit[1]:
                return

    def vak(self, vak_id):
        """Door elkaar › Heel Frans (F8): alle domeinen van een vak door elkaar, zonder thema's te kiezen. Alleen
        wat al geoefend werd, zoals bij Gemengd oefenen."""
        lijst = [(d, ids) for v, d, ids in self.app.geleerd() if v.id == vak_id]
        vak_ = next(v for v in CU.VAKKEN if v.id == vak_id)
        titel = f"Heel {vak_.label} door elkaar"
        while True:
            uit = self.speel({d.id: ids for d, ids in lijst}, {d.id: d.label for d, _ in lijst}, titel,
                             {"onderwerp": "gemengd", "vak": vak_id},
                             f"In {vak_.label} heb je nog niets geoefend.", "Oefen eerst een onderwerp")
            if uit is None or not uit[1]:
                return
