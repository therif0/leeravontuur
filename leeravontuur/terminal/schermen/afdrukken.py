"""Ouder/leraar › Afdrukken (werk/afdrukken.md): een blad kiezen, instellen en openen in de browser. Alleen achter het wachtwoord, door
het antwoordblad. Wat er op het blad komt, beslist kern/blad.py; hoe het eruitziet, papier/pagina.py."""

from ...kern import blad as B
from ...kern import leerjaren
from ...kern.paden import documenten_map
from ...papier import openen, pagina
from .. import curriculum as CU
from ..scherm import ENTER, ESC

TITEL = "Afdrukken"
STAND = {B.HEEL: "", B.DEEL: "zonder de vragen met een tekening", B.LATER: "nog niet op papier: dit zijn tekeningen",
         B.SCHERM: "alleen op het scherm"}
ANTWOORDBLAD = {B.STAPPEN: "met alle stappen", B.ANTWOORDEN: "alleen de antwoorden", B.GEEN: "geen"}


class Afdrukken:
    def __init__(self, ouder, kr):
        self.ouder, self.app, self.s, self.o = ouder, ouder.app, ouder.s, ouder.o
        self.kr = [*kr, TITEL]
        self.antwoordblad, self.groot, self.voorbeeld = B.STAPPEN, False, False

    def open(self):
        vakken = CU.VAKKEN
        keuzes = [(v.label, "kies een domein, dan een onderwerp of gemengd", lambda v=v: self.vak(v)) for v in vakken]
        keuzes += [(f"{v.label}, gemengd", "alles door elkaar", lambda v=v: self.instellen(CU.gemengd_blad(v))) for v in vakken]
        keuzes += [("Wat een kind moeilijk vindt", "de onderwerpen waar het laatst het meest fout ging", self.moeilijk),
                   ("Een blad opnieuw", "met de code onderaan het blad", self.opnieuw)]
        i = 0
        while True:
            k = self.s.menu(self.kr, "Wat wil je afdrukken?", [x[:2] for x in keuzes], start=i, koppen={0: "", len(vakken): "", 2 * len(vakken): ""},
                            info=["Het blad opent in de browser. Daar druk je het af of bewaar je het als pdf (A4)."])
            if k is None:
                return
            i = k
            keuzes[k][2]()

    # ---- kiezen ----------------------------------------------------------------------------------------------

    def vak(self, vak):
        domeinen = [d for d in vak.domeinen if CU.bladen(d)]
        i = 0
        while True:
            k = self.s.menu([*self.kr, vak.label], "Welk domein?", [(d.label, "") for d in domeinen], start=i)
            if k is None:
                return
            i = k
            self.domein([*self.kr, vak.label], domeinen[k])

    def domein(self, kr, domein):
        bladen = [(label, bron, B.stand(bron)) for label, bron in CU.bladen(domein)]
        kan = [b for _, b, st in bladen if st in (B.HEEL, B.DEEL)]
        keuzes = [(label, STAND[st]) for label, _, st in bladen]
        if len(kan) > 1 and len(bladen) < CU.MAX_PER_MENU:
            keuzes.append((CU.GEMENGD, f"alles van {domein.label} door elkaar"))
        grijs = {i: f"{label}: {STAND[st]}." for i, (label, _, st) in enumerate(bladen) if st in (B.LATER, B.SCHERM)}
        if len(grijs) == len(keuzes):
            self.ouder.melding(domein.label, ["Dit domein kan alleen op het scherm."])
            return
        i = 0
        while True:
            k = self.s.menu([*kr, domein.label], "Welk onderwerp?", keuzes, start=i, grijs=grijs)
            if k is None:
                return
            i = k
            self.instellen(bladen[k][1] if k < len(bladen) else CU.gemengd_blad(domein))

    def moeilijk(self):
        kr = [*self.kr, "Moeilijk"]
        kind = self.ouder.kies_kind(kr, "Voor welk kind?")
        if kind is None:
            return
        lijst = B.moeilijk(self.o, kind, [b for d in CU.domeinen() for _, b in CU.bladen(d)])
        if not lijst:
            self.ouder.melding(TITEL, [f"{kind.naam} oefende nog niet genoeg, of het gaat overal goed.", "", "Kies zelf een onderwerp."])
            return
        self.instellen(*(b for b, _, _ in lijst), leerjaar=kind.leerjaar,
                       info="Laatst juist: " + " · ".join(f"{b.naam} {juist} van de {n}" for b, juist, n in lijst))

    # ---- het blad instellen ------------------------------------------------------------------------------------

    def instellen(self, *bronnen, leerjaar=None, info=""):
        kan = [j for j in leerjaren.LEERJAREN if any(j in B.leerjaren_van(b) for b in bronnen)]
        kinderen = self.o.kinderen()
        leerjaar = leerjaar or (kinderen[0].leerjaar if kinderen else "5")
        jaar, niveau, aantal = kan.index(leerjaar) if leerjaar in kan else 0, 1, B.AANTALLEN.index(B.GEWOON)
        sel, melding = 6, info
        while True:
            k = self.ouder.lijst([*self.kr, bronnen[0].naam], B.M.opsomming(b.naam for b in bronnen), [
                ("Leerjaar", leerjaren.NAMEN[kan[jaar]]), ("Hoe moeilijk", leerjaren.NIVEAUS[niveau][0]),
                ("Aantal vragen", str(B.AANTALLEN[aantal])), *self.uitzicht(), ("Maak het blad", "en open het in de browser")], sel, melding)
            if k is None:
                return
            sel, melding = k, info
            if k == 0:
                jaar = (jaar + 1) % len(kan)
            elif k == 1:
                niveau = (niveau + 1) % len(leerjaren.NIVEAUS)
            elif k == 2:
                aantal = (aantal + 1) % len(B.AANTALLEN)
            elif k < 6:
                self.wissel(k - 3)
            else:
                melding = self.maak(lambda: B.maak(B.Keuze(bronnen, kan[jaar], niveau, B.AANTALLEN[aantal], B.nieuw_zaad()))) or info

    def uitzicht(self):
        """De 3 keuzes die niets aan de vragen veranderen."""
        return [("Letters", "groot" if self.groot else "gewoon"),
                ("Voorbeeld", "bij elk onderwerp een uitgewerkte vraag" if self.voorbeeld else "geen"),
                ("Antwoordblad", ANTWOORDBLAD[self.antwoordblad] + ("" if self.antwoordblad == B.GEEN else ", op een aparte bladzijde"))]

    def wissel(self, k):
        if k == 0:
            self.groot = not self.groot
        elif k == 1:
            self.voorbeeld = not self.voorbeeld
        else:
            standen = list(ANTWOORDBLAD)
            self.antwoordblad = standen[(standen.index(self.antwoordblad) + 1) % len(standen)]

    def opnieuw(self):
        kr = [*self.kr, "Een blad opnieuw"]
        code = self.s.invoer(kr, "De code onderaan het blad:", max_lengte=24, vrij=True, uitleg=["Bijvoorbeeld 5H2E-3TWH-NRJ. De streepjes mag je weglaten."])
        if not code:
            return
        try:
            blad = B.van_code(code, CU.bladbronnen())
        except B.BladFout as e:
            self.ouder.melding("Een blad opnieuw", [f"✘ {e}"])
            return
        sel = 3
        melding = f"{leerjaren.NAMEN[blad.keuze.leerjaar]} · {leerjaren.NIVEAUS[blad.keuze.niveau][0]} · {blad.aantal} vragen"
        while True:
            k = self.ouder.lijst(kr, blad.titel, [*self.uitzicht(), ("Maak het blad", "precies dezelfde vragen")], sel, melding)
            if k is None:
                return
            sel = k
            if k < 3:
                self.wissel(k)
            elif self.maak(lambda: blad) is None:
                return

    # ---- maken en tonen ------------------------------------------------------------------------------------------

    def maak(self, maak):
        """Maakt het blad, bewaart het en opent het. None als het er is, anders wat er scheelt."""
        if not self.ouder.mag_bewaren(TITEL):
            return ""
        if not self.app.lic.geldig:      # zonder licentie blijven alleen de rapporten open
            return "Om af te drukken is een geldige licentie nodig."
        try:
            blad = maak()
        except B.BladFout as e:
            return str(e)
        tekst = pagina.html(B.met_voorbeeld(blad) if self.voorbeeld else blad, self.antwoordblad, self.groot)
        try:
            pad = openen.bewaar(documenten_map(), blad.code, tekst)
        except OSError as e:
            return f"Het blad kan niet bewaard worden: {e.strerror or e}."
        self.toon(blad, pad, openen.toon(pad))
        return None

    def toon(self, blad, pad, open_):
        regels = [("✔ Het blad opent in de browser. Druk het daar af (Ctrl+P), of bewaar het als pdf." if open_ else
                   "✔ Het blad is klaar. Open dit bestand in een browser om het af te drukken:", "goed"), ("", ""), (str(pad), "accent"), ("", ""),
                  (f"{blad.titel} · {leerjaren.NAMEN[blad.keuze.leerjaar]} · {blad.aantal} vragen", ""), (f"Code: {blad.code}", ""), ("", ""),
                  ("Met de code maak je later precies hetzelfde blad opnieuw, ook op een andere computer met deze versie.", "dim"),
                  ("Een blad mag je vrij kopiëren.", "dim")]
        if blad.aantal < blad.keuze.aantal:
            regels.insert(5, (f"Er zijn hier maar {blad.aantal} verschillende vragen voor op papier.", "info"))
        while self.s.lijst_lezer([*self.kr, blad.titel], regels, [("O", "nog eens openen", ("open",)), ("Enter", "klaar", ("ok",))],
                                 {**{k: None for k in (*ENTER, ESC, ("ok",))}, ord("o"): "o", ord("O"): "o", ("open",): "o"}) == "o":
            openen.toon(pad)
