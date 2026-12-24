"""De leraar maakt een toets, in 6 stappen (werk/toetsen.md, "De leraar maakt een toets"): soort, stof, matrijs, nakijken, opties
en overzicht. Esc = een stap terug. Alles staat meteen in het ontwerp (kern/toetsen/ontwerp.py): wie het venster sluit, gaat later
verder waar hij was."""

import copy
import curses

from ...kern import klok, leerjaren
from ...kern.opslag import Opslag
from ...kern.toetsen import afdruk
from ...kern.toetsen import afname as AF
from ...kern.toetsen import automatisch as AU
from ...kern.toetsen import controles as C
from ...kern.toetsen import matrijs as M
from ...kern.toetsen import ontwerp as OW
from ...kern.toetsen import publicatie as PB
from ...kern.toetsen import raming as R
from ...kern.toetsen.recept import TeWeinigVragen
from .. import curriculum as CU
from .. import nakijkoefenaar as NO
from ..kladblad import kort
from ..scherm import ENTER, ENTER_TOETS, ESC, teken_van
from ..toetsoefenaar import ToetsOefenaar
from ..toezicht import Toezicht, uur
from .datumkeuze import kies_datum

HOOFD = "Toetsen"
VOLGORDE = {M.GEMENGD: "door elkaar", M.PER_ONDERWERP: "per onderwerp"}
STAPPEN = ("Soort", "Stof", "Vragen", "Nakijken", "Opties", "Overzicht")
MAX_TITEL = 40
UITLEG = {"overhoring": "zit de les van deze week erin? ± 10 vragen, zonder tijdslimiet",
          "toets": "een hoofdstuk afsluiten: 2 tot 5 onderwerpen, ± 30 minuten",
          "examen": "een heel vak, na een periode: ± 40 vragen in 2 delen"}
TEKEN = {C.GOED: ("✔", "goed"), C.LET_OP: ("!", "accent"), C.STOP: ("✘", "fout"), C.NIET: ("·", "dim")}
NAAM_B, KOLOM_B = 36, 12     # de matrijs: zo breed is de naam, en elke kolom
RAMING_B = 6
RIJ = 6                      # de eerste rij van de matrijs

VRIJGEVEN, METEEN = "het kind ziet het als jij het vrijgeeft", "het kind ziet het meteen na het inleveren"


def minuten(aantal):
    return f"{aantal} {'minuut' if aantal == 1 else 'minuten'}"


def hoeveel(aantal, een, meer):
    return f"{aantal} {een if aantal == 1 else meer}"


class Bouwer:
    def __init__(self, app, ontwerp):
        self.app, self.s, self.opslag, self.o = app, app.s, app.opslag, ontwerp
        self.eerste = OW.NAKIJKEN if ontwerp.variant_van else 0   # een variant B heeft de matrijs van de eerste toets
        self.ververs()

    def ververs(self):
        """Wat de controles over de gekozen kinderen moeten weten."""
        self.kinderen = [k for k in self.opslag.kinderen() if k.id in self.o.kinderen]
        self.weet = [C.kind_van(self.opslag, k, self.o.regels) for k in self.kinderen]

    @property
    def kr(self):
        return [HOOFD, self.o.titel or "Nieuwe toets", f"{self.o.stap + 1}. {STAPPEN[self.o.stap]}"]

    def open(self):
        """Tot de toets gepubliceerd is (de Publicatie), of tot de leraar weggaat (None)."""
        doen = (self.soort, self.stof, self.matrijs, self.nakijken, self.opties, self.overzicht)
        while True:
            uit = doen[self.o.stap]()
            if isinstance(uit, PB.Publicatie):
                return uit
            if self.o.stap + uit < self.eerste:
                return None
            self.o.stap += uit
            self.bewaar()

    def bewaar(self):
        if self.o.regels:
            self.o.bewaar(self.opslag)

    # ---- 1. soort, voor wie, leerjaar en titel ----

    def soort(self):
        o, s = self.o, self.s
        antwoord = {"soort": o.soort, "kinderen": o.kinderen, "leerjaar": o.leerjaar}
        vragen = [self.vraag_soort, self.vraag_kinderen, self.vraag_leerjaar, self.vraag_titel]
        if not self.opslag.kinderen():
            vragen.remove(self.vraag_kinderen)
        i = 0
        while i < len(vragen):
            if vragen[i](antwoord):
                i += 1
            elif i == 0:
                return -1
            else:
                i -= 1
        s.cursor(False)
        o.titel = antwoord["titel"]
        o.kies_soort(antwoord["soort"], antwoord["leerjaar"], antwoord["kinderen"])
        self.ververs()
        return 1

    def vraag_soort(self, a):
        soorten = list(M.SOORTEN.values())
        k = self.s.menu(self.kr, "Wat maak je?", [(x.naam, UITLEG[x.id]) for x in soorten],
                        start=[x.id for x in soorten].index(a["soort"]))
        if k is not None:
            a["soort"] = soorten[k].id
        return k is not None

    def vraag_kinderen(self, a):
        kinderen = self.opslag.kinderen()
        aan = a["kinderen"] or ([kinderen[0].id] if len(kinderen) == 1 else [])
        k = self.s.afvink(self.kr, "Voor wie? (dan zie je wat ze al oefenden; niemand aanvinken mag ook)",
                          [(x.id, x.naam, leerjaren.NAMEN[x.leerjaar]) for x in kinderen], aan, ok="verder", leeg=None)
        if k is None:
            return False
        if tuple(k) != tuple(a["kinderen"]) and k:   # het leerjaar van het eerste kind staat al klaar
            a["leerjaar"] = next(x.leerjaar for x in kinderen if x.id == k[0])
        a["kinderen"] = k
        return True

    def vraag_leerjaar(self, a):
        k = self.s.menu(self.kr, "Voor welk leerjaar?", [(leerjaren.NAMEN[j], "") for j in leerjaren.LEERJAREN],
                        start=leerjaren.LEERJAREN.index(a["leerjaar"]))
        if k is not None:
            a["leerjaar"] = leerjaren.LEERJAREN[k]
        return k is not None

    def vraag_titel(self, a):
        a["titel"] = titel_vragen(self.app, self.kr, self.o.titel)
        return a["titel"] is not None

    # ---- 2. de stof ----

    def stof(self):
        o, s = self.o, self.s
        vakken = [(v, stof) for v in CU.VAKKEN if (stof := CU.toets_stof(v, o.leerjaar))]
        while True:
            aantal = [sum(r.domein == d.id for r in o.regels for d, _ in stof) for _, stof in vakken]
            keuzes = [(v.label, hoeveel(n, "onderwerp", "onderwerpen") + " gekozen" if n else "") for (v, _), n in zip(vakken, aantal)]
            keuzes.append(("Automatisch", "jij kiest het vak en de duur, het programma de onderwerpen"))
            if o.regels:
                keuzes.append(("Verder", "hoeveel vragen per onderwerp?"))
            k = s.menu(self.kr, "Waarover gaat de toets?", keuzes, start=len(keuzes) - 1 if o.regels else 0, koppen={len(vakken): ""})
            if k is None:
                return -1
            if k > len(vakken) or k == len(vakken) and self.automatisch(vakken):
                return 1
            if k == len(vakken):
                continue
            self.kies_onderwerpen(*vakken[k])

    def automatisch(self, vakken):
        """Een vak en een duur, en het programma vult de matrijs in. True als het gelukt is."""
        o, s, kr = self.o, self.s, [*self.kr, "Automatisch"]
        if o.regels and not s.bevestig("Automatisch kiezen?", "De onderwerpen die er al staan, gaan weg.", "Kiezen", "Houden"):
            return False
        k = s.menu(kr, "Welk vak?", [(v.label, "") for v, _ in vakken])
        if k is None:
            return False
        t = s.invoer(kr, "Hoeveel minuten duurt de toets?", str(AU.DUUR[o.soort]), 3, cijfers=True, uitleg=[
            f"Van {AU.KORTST} tot {AU.LANGST}, met de tijdslimiet erbij."])
        if not t:
            return False
        geoefend = o.kies_automatisch(self.opslag, self.kinderen, [r for _, rij in vakken[k][1] for _, r in rij],
                                      min(AU.LANGST, max(AU.KORTST, int(t))))
        self.ververs()
        self.bewaar()
        if not geoefend:
            wie = "Je koos geen kinderen" if not self.kinderen else "Ze oefenden dit vak nog niet (genoeg)"
            zeg(self.app, kr, [f"{wie}: de onderwerpen komen uit de leerstof van het {leerjaren.NAMEN[o.leerjaar]}.", "",
                               "Kijk zelf na of alles al geleerd en geoefend is. Je kan alles nog veranderen."])
        return True

    def kies_onderwerpen(self, vak, stof):
        o = self.o
        items, koppen, regels = [], {}, {}
        for d, rij in stof:
            koppen[len(items)] = d.label.upper()
            for label, r in rij:
                regels[r.vaardigheid, r.maat] = r
                items.append(((r.vaardigheid, r.maat), label, OW.stand(self.opslag, self.kinderen, r)))
        k = self.s.afvink([*self.kr, vak.label], "Welke onderwerpen?", items, [(r.vaardigheid, r.maat) for r in o.regels], koppen, ok="klaar",
                          leeg=None, groep="heel domein")
        if k is None:
            return
        gekozen = [r for r in o.regels if (r.vaardigheid, r.maat) not in regels] + [regels[i] for i in k]
        o.kies_stof(gekozen)
        self.ververs()
        self.bewaar()

    # ---- 3. de matrijs ----

    def matrijs(self):
        o, s = self.o, self.s
        rij = kolom = top = 0
        melding = ""
        while True:
            if s.te_klein():
                continue
            kolommen = self.kolommen()
            o.reken_limiet(self.weet)
            s.cursor(False)
            s.nieuw(self.kr, [("↑↓←→", "kiezen", None), ("+", "meer", ord("+")), ("−", "minder", ord("-")),
                              ("Enter", "de vragen nakijken", ENTER_TOETS), ("Esc", "terug", ESC)])
            h, _ = s.maat()
            zicht = h - RIJ - 6
            top = max(0, min(max(top, rij - zicht + 1), rij, len(o.regels) - 1))
            s.put(2, 4, "Hoeveel vragen per onderwerp?", "bold")
            for j, (_, naam) in enumerate(kolommen):
                for y, woord in enumerate(reversed(naam.split())):    # "heel" boven "moeilijk"
                    s.put(RIJ - 1 - y, 4 + NAAM_B + j * KOLOM_B, woord.rjust(KOLOM_B - 2), "accent")
            rechts = 4 + NAAM_B + len(kolommen) * KOLOM_B
            s.put(RIJ - 1, rechts, "raming".rjust(RAMING_B), "dim")
            for y, i in enumerate(range(top, min(len(o.regels), top + zicht)), start=RIJ):
                r = o.regels[i]
                s.put(y, 4, kort(self.naam(r), NAAM_B - 1), "" if r.totaal else "dim")
                for j, (wat, _) in enumerate(kolommen):
                    x = 4 + NAAM_B + j * KOLOM_B
                    s.put(y, x, self.cel(r, wat).rjust(KOLOM_B - 2), "cursor" if (i, j) == (rij, kolom) else "")
                    s.zones.voeg(y, x, 1, KOLOM_B - 1, ("cel", i, j))
                s.put(y, rechts, f"{R.minuten(R.van_regel(r, o.leerjaar, self.weet))} min".rjust(RAMING_B), "dim")
            if top:
                s.in_de_rand("▲ meer", boven=True)
            if top + zicht < len(o.regels):
                s.in_de_rand("▼ meer")
            s.put(h - 5, 4, self.samen(), "bold")
            s.put(h - 4, 4, *self.zegt(o.regels[rij]))
            if melding:
                s.in_de_rand(melding, "accent", links=True)
            k = s.toets()
            melding = ""
            if isinstance(k, tuple) and k[0] == "cel":
                rij, kolom = k[1:]
            elif k in (curses.KEY_UP, ("scroll", -1)):
                rij = max(0, rij - 1)
            elif k in (curses.KEY_DOWN, ("scroll", 1)):
                rij = min(len(o.regels) - 1, rij + 1)
            elif k in (curses.KEY_LEFT, curses.KEY_RIGHT):
                kolom = max(0, min(len(kolommen) - 1, kolom + (1 if k == curses.KEY_RIGHT else -1)))
            elif k == ESC:
                return -1
            elif k in ENTER:
                if o.matrijs.regels:
                    return 1
                melding = "Er staat nog geen vraag in de toets."
            elif (teken := teken_van(k)) in ("+", "=", "-", "−"):
                melding = o.zet(rij, kolommen[kolom][0], 1 if teken in "+=" else -1)
                self.bewaar()

    def kolommen(self):
        """[(wat, kop)]: het aantal vragen, elk niveau dat er is, en de punten."""
        o = self.o
        kan = {n for r in o.regels for n in M.niveaus(r, o.leerjaar)}
        return [(OW.VRAGEN, "vragen"), *[(n, naam.lower()) for n, (naam, _) in enumerate(leerjaren.NIVEAUS) if n in kan],
                (OW.PUNTEN, "punten")]

    def naam(self, r):
        if not M.is_tekst(r):
            return M.naam(r)
        van, tot, _ = M.vragen_per_tekst(r, self.o.leerjaar, M.NORMAAL)
        return f"{M.naam(r)} ({van if van == tot else f'{van} tot {tot}'} vragen)"

    def cel(self, r, wat):
        if wat == OW.PUNTEN:
            return hoeveel(r.punten, "punt", "punten")
        if wat == OW.VRAGEN:
            return hoeveel(r.totaal, "tekst", "teksten") if M.is_tekst(r) else str(r.totaal)
        return str(dict(r.aantal).get(wat, 0)) if wat in M.niveaus(r, self.o.leerjaar) else "·"

    def samen(self):
        o = self.o
        vragen, punten = o.aantal()
        limiet = f"tijdslimiet {o.limiet} min" if o.limiet else "zonder tijdslimiet"
        return (f"Samen: {hoeveel(vragen, 'vraag', 'vragen')} · {hoeveel(punten, 'punt', 'punten')} · raming "
                f"{R.minuten(o.raming(self.weet))} min · {limiet}")

    def zegt(self, r):
        """Wat het resultaat van dit onderwerp (examen: van het hele domein) zal zeggen."""
        o = self.o
        wie = r.domein if o.soort == "examen" else M.naam(r)
        _, los, teksten = next((g for g in C.groepen(o.matrijs) if g[0] == wie), (wie, 0, ()))
        naam = CU.domein_naam(next(d for d in CU.domeinen() if d.id == wie)) if o.soort == "examen" and r.domein else wie
        zin = {M.GEEN: ("! {}: te weinig vragen om iets te weten (minstens 5).", "accent"),
               M.AANWIJZING: ("{}: het resultaat is een aanwijzing (een oordeel vanaf 10 vragen).", "dim"),
               M.OORDEEL: ("✔ {}: genoeg vragen voor een oordeel.", "dim")}[M.oordeel(los, teksten)]
        return zin[0].format(naam), zin[1]

    # ---- 4. nakijken ----

    def nakijken(self):
        o = self.o
        try:
            o.stel_samen(self.weet)
        except TeWeinigVragen as e:
            self.zeg([f"! {e}", "", "Kies er minder."])
            return -1
        melding, nr = "", min(o.nr, len(o.plaatsen) - 1)
        while True:
            wat, nr = NO.NakijkOefenaar(self.app, self.kr[:2], o.toets, o.standen, self.zag, haal_weg=not o.variant_van).toon(nr, melding)
            melding = ""
            if wat == NO.ANDERE:
                melding = "Dit is een andere." if o.andere(nr, self.weet) else "Er is geen andere."
                nr = o.nr if melding.startswith("Dit") else nr
            elif wat == NO.WEG:
                melding = "De vraag is weg." if o.haal_weg(nr) else "Dit is de laatste vraag."
                nr = min(nr, len(o.plaatsen) - 1)
                self.ververs()
            o.nr = nr
            if wat in (NO.KLAAR, NO.TERUG):
                o.reken_limiet(self.weet)
                return 1 if wat == NO.KLAAR else -1

    def zag(self, nr):
        self.o.nr = nr
        self.o.zag(nr)
        self.bewaar()

    # ---- 5. opties ----

    def opties(self):
        o = self.o
        while True:
            raming = R.minuten(o.raming(self.weet))
            keuzes, acties = [("Wanneer", venster(o.van, o.tot))], [self.kies_wanneer]
            if not o.variant_van:     # de tijdslimiet en de volgorde zijn die van de eerste toets
                keuzes += [("Tijdslimiet", (minuten(o.limiet) if o.limiet else "geen") + f" (raming: {minuten(raming)})"),
                           ("Volgorde", VOLGORDE[o.volgorde])]
                acties += [self.kies_limiet, self.kies_volgorde]
            keuzes.append(("Het resultaat", METEEN if o.meteen else VRIJGEVEN))
            acties.append(self.kies_meteen)
            k = self.s.menu(self.kr, "Nog iets instellen?", [*keuzes, ("Verder", "naar het overzicht")], start=len(keuzes),
                            koppen={len(keuzes): ""})
            if k is None:
                return -1
            if k == len(keuzes):
                return 1
            acties[k]()
            self.bewaar()

    def kies_wanneer(self):
        if (nieuw := kies_venster(self.app, self.kr, self.o.van, self.o.tot)) is not None:
            self.o.van, self.o.tot = nieuw

    def kies_volgorde(self):
        soorten = (M.GEMENGD, M.PER_ONDERWERP)
        k = self.s.menu(self.kr, "In welke volgorde staan de vragen? (op het scherm en op papier)", [
            ("Door elkaar", "de onderwerpen verspreid over de hele toets, in elk deel"),
            ("Per onderwerp", "de vragen van één onderwerp staan samen, de makkelijke eerst")],
            start=soorten.index(self.o.volgorde),
            info=["Een leestekst blijft altijd samen met zijn vragen. Elk kind krijgt op het scherm een eigen volgorde."])
        if k is not None:
            self.o.kies_volgorde(soorten[k])

    def kies_meteen(self):
        k = self.s.menu(self.kr, "Wanneer ziet het kind zijn resultaat?", [
            ("Als jij het vrijgeeft", "je kijkt eerst na, en kan een antwoord nog goed of half goed rekenen"),
            ("Meteen na het inleveren", "je kan dan niets meer verbeteren")], start=1 if self.o.meteen else 0)
        if k is not None:
            self.o.meteen = k == 1

    def kies_limiet(self):
        o = self.o
        t = self.s.invoer(self.kr, "Hoeveel minuten krijgt elk kind?", str(o.limiet or ""), 3, cijfers=True,
                          uitleg=["0 = zonder tijdslimiet. Leeg = het voorstel (de raming en een kwart erbij)."])
        if t is None:
            return
        o.eigen_limiet = bool(t)
        if t:
            o.limiet = min(600, int(t)) or None
        else:
            o.reken_limiet(self.weet)

    # ---- 6. het overzicht ----

    def overzicht(self):
        o, s = self.o, self.s
        while True:
            controles = o.controleer(self.opslag, self.weet)
            k = s.lijst_lezer(self.kr, self.regels(controles),
                              [("P", "proefrit", ord("p")), ("T", "terug", ord("t")), ("Enter", "publiceren", ENTER_TOETS)],
                              {**dict.fromkeys(ENTER, "publiceer"), **dict.fromkeys((ord("p"), ord("P")), "proef"),
                               **dict.fromkeys((ord("t"), ord("T"), ESC), "terug")})
            if k == "terug":
                return -1
            if k == "proef":
                proefrit(self.app, o.af(), R.minuten(o.raming(self.weet)))
                continue
            if any(c.staat == C.STOP for c in controles):
                titel = titel_vragen(self.app, self.kr, o.titel)
                if titel is not None:
                    o.titel = titel
                    self.bewaar()
                continue
            if s.bevestig("Deze toets publiceren?", ["Daarna verandert er niets meer aan de vragen.",
                                                     "Je kan altijd een kopie maken."], "Publiceren", "Nog niet"):
                return o.publiceer(self.opslag)

    def regels(self, controles):
        o = self.o
        n = len(o.plaatsen)
        punten = sum(o.af().punten())
        limiet = minuten(o.limiet) if o.limiet else "geen"
        uit = [(f"{'Titel':12}{o.titel}{' · B' if o.variant_van else ''}", "bold"),
               (f"{'Soort':12}{M.SOORTEN[o.soort].naam.lower()} · {leerjaren.NAMEN[o.leerjaar]} · {hoeveel(n, 'vraag', 'vragen')} · "
                f"{hoeveel(punten, 'punt', 'punten')}", ""),
               (f"{'Duur':12}raming {R.minuten(o.raming(self.weet))} min · tijdslimiet: {limiet}", ""),
               (f"{'Wanneer':12}{venster(o.van, o.tot)}", ""),
               *([(f"{'Volgorde':12}{VOLGORDE[o.volgorde]}", "")] if o.volgorde else []),
               (f"{'Resultaat':12}{METEEN if o.meteen else VRIJGEVEN}", ""), ("", ""),
               (f"{'Onderwerp':38}{'vragen':>8}   {'niveau':32}{'punten':>8}{'raming':>10}", "accent")]
        for i, r in enumerate(o.toets.matrijs.regels):
            stukken = [s for s in o.toets.stukken if s.regel == i]
            vragen = sum(len(s.vragen) for s in stukken)
            niveau = " · ".join(f"{k} {leerjaren.NIVEAUS[n][0].lower()}" for n, k in r.aantal if k)
            duur = R.minuten(R.van_regel(r, o.leerjaar, self.weet))
            uit.append((f"{kort(M.naam(r), 37):38}{vragen:>8}   {kort(niveau, 31):32}{vragen * r.punten:>8}{duur:>6} min", ""))
        uit.append(("", ""))
        for staat, tekst in C.verslag(controles):
            teken, rol = TEKEN[staat]
            uit.append((f"{teken} {tekst}", rol if staat != C.GOED else ""))
        return uit

    def zeg(self, regels):
        zeg(self.app, self.kr, regels)


# ---- losse vragen, ook voor een toets die al gepubliceerd is --------------------------------------------------------

def zeg(app, kr, regels):
    app.s.lezer(kr, [(r, "bold" if not i else "") for i, r in enumerate(regels)], [("Enter", "ok", ("ok",))],
                {k: None for k in (*ENTER, ESC, ("ok",))})


def titel_vragen(app, kr, titel=""):
    """Een titel die hier nog niet bestaat, of None bij Esc."""
    al = {afdruk.nette_titel(p.toets.matrijs.titel).casefold() for p in PB.alle(app.opslag)}
    uitleg = ["Het kind ziet deze titel ook. Bijvoorbeeld: Breuken hoofdstuk 4"]
    while True:
        t = app.s.invoer(kr, "Hoe heet de toets?", titel, MAX_TITEL, vrij=True, uitleg=uitleg)
        if t is None:
            return None
        titel = afdruk.nette_titel(t)
        if not titel:
            uitleg = ["Typ eerst een titel."]
        elif titel.casefold() in al:
            uitleg = [f"Er is al een toets met de titel {titel}. Kies een andere titel."]
        else:
            return titel


def venster(van, tot):
    """Wanneer het kind mag starten, voor de leraar."""
    if not van:
        return "geen vast uur: de toets start met het wachtwoord"
    begin = PB.moment(van)
    return f"{klok.datum(begin)}, starten tussen {uur(begin)} en {uur(PB.moment(tot))}"


def kies_venster(app, kr, van, tot):
    """("", "") = geen vast uur, of (van, tot); None bij Esc."""
    s = app.s
    k = s.menu(kr, "Wanneer mogen de kinderen starten?", [
        ("Geen vast uur", "jij typt je wachtwoord als het zover is"),
        ("Een dag en een uur", "dan start elk kind zelf, zonder wachtwoord")], start=1 if van else 0)
    if not k:
        return k if k is None else ("", "")
    nu = klok.nu()
    dag = kies_datum(s, kr, "Welke dag?", nu.date(), PB.moment(van).date() if van else nu.date())
    if dag is None:
        return None
    if (eerste := _vraag_uur(app, kr, "Vanaf hoe laat?", PB.moment(van).strftime("%H.%M") if van else "09.00", "")) is None:
        return None
    na = f"{eerste[0]:02}.{min(59, eerste[1] + 15):02}"
    while True:
        laatste = _vraag_uur(app, kr, "Tot hoe laat mogen ze nog starten?", PB.moment(tot).strftime("%H.%M") if tot else na,
                             "Wie later komt, start met jouw wachtwoord. Wie op tijd start, krijgt zijn volle tijd.")
        if laatste is None:
            return None
        if laatste >= eerste:
            return OW.moment(dag, eerste), OW.moment(dag, laatste)
        zeg(app, kr, [f"! Dat is vroeger dan {eerste[0]}.{eerste[1]:02}.", "", "Kies een later uur."])
        tot = ""


def _vraag_uur(app, kr, vraag, start, uitleg):
    hulp = [uitleg] if uitleg else []
    while True:
        t = app.s.invoer(kr, vraag, start, 5, vrij=True, uitleg=hulp)
        if t is None:
            return None
        if (gelezen := OW.uur(t)) is not None:
            return gelezen
        hulp, start = ["Typ een uur, zoals 9.00 of 13.30."], t


# ---- de proefrit ------------------------------------------------------------------------------------------------------

def proefrit(app, toets, raming):
    """Precies wat het kind ziet, met de tijd en het inleveren, maar niets wordt bewaard."""
    proef = copy.copy(app)
    proef.opslag = Opslag()
    try:
        proef.kind = proef.opslag.nieuw_kind("Proefrit", toets.matrijs.leerjaar)
        af = AF.Afname.nieuw(proef.opslag, proef.kind.id, toets, ToetsOefenaar.keuzes(app.inst), limiet=toets.matrijs.limiet)
        kr = [HOOFD, "Proefrit"]
        klaar = ToetsOefenaar(proef, af, Toezicht(proef, kr, app.opslag.ouder_wachtwoord() or "")).maak()
        juist = sum(bool(st.antwoord and st.antwoord["goed"]) for st in af.staten.values())
        zeg(app, kr, ["De proefrit is klaar. Er is niets bewaard." if klaar else "De proefrit is gestopt. Er is niets bewaard.", "",
                      f"Ingevuld: {af.aantal - len(af.leeg())} van de {af.aantal} vragen, waarvan {juist} juist.",
                      f"Jij werkte {minuten(max(1, round(af.gebruikt / 60)))}. De raming voor een kind is {minuten(raming)}.", "",
                      "Een volwassene is sneller: de raming verandert er niet door."])
    finally:
        proef.opslag.sluit()
