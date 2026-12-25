"""Ouder/leraar › Afdrukken (werk/afdrukken.md): een blad kiezen, instellen en openen in de browser. Alleen achter het wachtwoord, door
het antwoordblad. Wat er op het blad komt, beslist kern/blad.py; hoe het eruitziet, papier/pagina.py."""

from dataclasses import replace

from ...kern import blad as B
from ...kern import leerjaren, verfijnen
from ...kern import logo as LG
from ...kern.getal import met_eenheid
from ...kern.paden import documenten_map, documenten_mappen
from ...papier import openen, pagina
from .. import curriculum as CU
from .. import klembord
from ..scherm import ENTER, ESC
from .noodmap import Noodmap

TITEL = "Afdrukken"
STAND = {B.HEEL: "", B.DEEL: "zonder de vragen met een tekening", B.LATER: "nog niet op papier: dit zijn tekeningen",
         B.SCHERM: "alleen op het scherm"}
ANTWOORDBLAD = {B.STAPPEN: "met alle stappen", B.ANTWOORDEN: "alleen de antwoorden", B.GEEN: "geen"}
PER_BLADZIJDE = CU.MAX_PER_MENU - 2      # zoveel teksten of codes in een menu, met 1 vaste keuze en "Meer"


def _volgende(rij, nu):
    return rij[(rij.index(nu) + 1) % len(rij)]


def zoek_logo(app):
    """(het Logo of None, wat erover te zeggen is in regels)."""
    if app.demo:
        return None, []
    nieuw = LG.zet_klaar(documenten_map())
    logo, map_, fout = LG.kies(documenten_mappen())
    if fout:
        return None, [f"! Het logo staat er niet op. {fout}", f"  {map_}"]
    if logo:
        return logo, ["✔ Het logo van de school staat op elk blad. Het komt uit deze map:", f"  {map_}"]
    return None, ["Het logo van de school erbij? Zet het in deze map (de eisen staan erbij):", f"  {nieuw}"]


def logo_fout(over_logo):
    """Wat er van over_logo ook bij het blad zelf moet staan: alleen als het logo niet kan."""
    return over_logo if over_logo and over_logo[0].startswith("!") else []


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
                   ("Een blad opnieuw", "alle bladen die je al maakte, of een code typen", self.opnieuw),
                   ("De noodmap", "bladen voor 5 dagen, voor als de computers uitvallen", lambda: Noodmap(self).open())]
        i = 0
        while True:
            k = self.s.menu(self.kr, "Wat wil je afdrukken?", [x[:2] for x in keuzes], start=i, koppen={0: "", len(vakken): "", 2 * len(vakken): ""},
                            info=["Het blad opent in de browser. Daar druk je het af of bewaar je het als pdf (A4).", *zoek_logo(self.app)[1]])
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
        keuze = B.Keuze(bronnen, leerjaar if leerjaar in kan else kan[0], aantal=B.GEWOON)
        aantallen = B.aantallen(keuze)
        sel, melding = None, info
        while True:
            fijn = B.fijn_niveau(keuze)
            verfijn = [("Verfijnen", verfijnen.in_woorden(*fijn, keuze.fijn) or "alles")] if fijn else []
            uitzicht = self.uitzicht(keuze.drillen)
            sel = 3 + len(verfijn) + len(uitzicht) if sel is None else sel
            k = self.ouder.lijst([*self.kr, bronnen[0].naam], B.M.opsomming(b.naam for b in bronnen), [
                ("Leerjaar", leerjaren.NAMEN[keuze.leerjaar]), ("Hoe moeilijk", leerjaren.NIVEAUS[keuze.niveau][0]),
                ("Aantal vragen", f"{keuze.aantal}{' korte sommen naast elkaar' if keuze.drillen else ''}"), *verfijn, *uitzicht,
                ("Maak het blad", "en open het in de browser")], sel, melding)
            if k is None:
                return
            sel, melding = k, info
            if k == 0:
                keuze = self.pas_aan(keuze, leerjaar=_volgende(kan, keuze.leerjaar))
            elif k == 1:
                keuze = self.pas_aan(keuze, niveau=(keuze.niveau + 1) % len(leerjaren.NIVEAUS))
            elif k == 2:
                keuze = replace(keuze, aantal=_volgende(aantallen, keuze.aantal))
            elif k == 3 and fijn:
                keuze = self.verfijn(keuze, fijn)
            elif k < 3 + len(verfijn) + len(uitzicht):
                self.wissel(k - 3 - len(verfijn), keuze.drillen)
            else:
                melding = self.maak(lambda: B.maak(replace(keuze, zaad=B.nieuw_zaad()))) or info

    def pas_aan(self, keuze, **anders):
        """Een ander leerjaar of niveau: wat daar niet bestaat, valt weg uit de verfijning."""
        nieuw = replace(keuze, **anders)
        van, naar = B.fijn_niveau(keuze), B.fijn_niveau(nieuw)
        return replace(nieuw, fijn=verfijnen.verhuis(keuze.fijn, van, naar) if van and naar else ())

    # ---- verfijnen (kern/verfijnen.py) ---------------------------------------------------------------------------

    def verfijn(self, keuze, waar):
        """Wat er precies op het blad komt. Geeft de Keuze met de verfijning; alles is al meteen gekozen, dus Esc bewaart ook."""
        kr, sel = [*self.kr, keuze.bronnen[0].naam, "Verfijnen"], 0
        alle, kan = verfijnen.keuzes(*waar), verfijnen.bestaan(*waar)
        lijnen = [i for i, k in enumerate(kan) if k]
        fijn = list(keuze.fijn or ((),) * len(alle))
        while True:
            items = [(alle[i].naam, verfijnen.keus_in_woorden(alle[i], fijn[i])) for i in lijnen]
            k = self.ouder.lijst(kr, "Wat komt er op het blad?", [*items, ("Klaar", "")], sel)
            if k is None or k == len(lijnen):
                return replace(keuze, fijn=tuple(fijn))
            sel, i = k, lijnen[k]
            fijn[i] = self.kies_optie(kr, alle[i], kan[i], fijn[i])

    def kies_optie(self, kr, keus, kan, nu):
        """De nieuwe nummers: aanvinken als er meer mag, een menu als het er veel zijn (teksten), anders gewoon de volgende."""
        if keus.meer:
            items = [(i, f"{keus.meer[0]} {keus.opties[i].naam}", "") for i in kan]
            uit = self.s.afvink([*kr, keus.naam], f"{keus.naam}? Niets aangevinkt = {keus.alles}.", items, nu, ok="klaar", leeg=None)
            return nu if uit is None else () if len(uit) == len(kan) else tuple(uit)
        if len(kan) > PER_BLADZIJDE:
            namen = [(keus.opties[i].naam, "") for i in kan]
            k = self.uit_veel([*kr, keus.naam], f"{keus.naam}?", (keus.alles[0].upper() + keus.alles[1:], ""), namen, kan.index(nu[0]) if nu else None)
            return nu if k is None else (kan[k],) if k >= 0 else ()
        return _volgende([(), *((i,) for i in kan)], nu)

    def uit_veel(self, kr, vraag, eerst, namen, nu=None):
        """Een lange lijst in stukken van PER_BLADZIJDE. eerst = de keuze die er altijd bovenaan staat. Geeft het nummer van de naam,
        -1 voor de eerste keuze, of None (Esc)."""
        deel, delen = (nu or 0) // PER_BLADZIJDE, max(1, -(-len(namen) // PER_BLADZIJDE))
        start = 0 if nu is None else 1 + nu % PER_BLADZIJDE
        while True:
            hier = namen[deel * PER_BLADZIJDE:][:PER_BLADZIJDE]
            meer = [("Meer", f"deel {deel + 1} van {delen}")] if delen > 1 else []
            k = self.s.menu(kr, vraag, [eerst, *hier, *meer], start=start)
            if k is None or k <= len(hier):
                return k if k is None else deel * PER_BLADZIJDE + k - 1 if k else -1
            deel, start = (deel + 1) % delen, 1

    def antwoorden(self, drillen):
        """Hoe het antwoordblad eruitziet: bij korte sommen nooit met stappen."""
        return B.ANTWOORDEN if drillen and self.antwoordblad == B.STAPPEN else self.antwoordblad

    def uitzicht(self, drillen=False):
        """De 3 keuzes die niets aan de vragen veranderen."""
        hoe = self.antwoorden(drillen)
        return [("Letters", "groot" if self.groot else "gewoon"),
                ("Voorbeeld", "bij elk onderwerp een uitgewerkte vraag" if self.voorbeeld else "geen"),
                ("Antwoordblad", ANTWOORDBLAD[hoe] + ("" if hoe == B.GEEN else ", op een aparte bladzijde"))]

    def wissel(self, k, drillen=False):
        if k == 0:
            self.groot = not self.groot
        elif k == 1:
            self.voorbeeld = not self.voorbeeld
        else:
            self.antwoordblad = _volgende([hoe for hoe in ANTWOORDBLAD if hoe != B.STAPPEN or not drillen], self.antwoorden(drillen))

    def opnieuw(self):
        kr = [*self.kr, "Een blad opnieuw"]
        gemaakt = B.gemaakt(self.o)
        if gemaakt:
            k = self.uit_veel(kr, "Welk blad?", ("Een andere code typen", "ook van een andere computer"),
                              [(code, f"{datum} · {wat}") for code, datum, wat in gemaakt])
            if k is None:
                return
            if k >= 0:
                self.met_code(kr, gemaakt[k][0])
                return
        code = self.s.invoer(kr, "De code van het blad:", max_lengte=24, vrij=True, uitleg=["Bijvoorbeeld 5H2E-3TWH-NRJ. De streepjes mag je weglaten."])
        if code:
            self.met_code(kr, code)

    def met_code(self, kr, code):
        try:
            blad = B.van_code(code, CU.bladbronnen())
        except B.BladFout as e:
            self.ouder.melding("Een blad opnieuw", [f"✘ {e}"])
            return
        sel = 3
        melding = f"{leerjaren.NAMEN[blad.keuze.leerjaar]} · {leerjaren.NIVEAUS[blad.keuze.niveau][0]} · {met_eenheid(blad.aantal, 'vragen')}"
        melding += f" · {blad.verfijning}" if blad.verfijning else ""
        while True:
            k = self.ouder.lijst(kr, blad.titel, [*self.uitzicht(blad.keuze.drillen), ("Maak het blad", "precies dezelfde vragen")], sel, melding)
            if k is None:
                return
            sel = k
            if k < 3:
                self.wissel(k, blad.keuze.drillen)
            elif self.maak(lambda: blad) is None:
                return

    # ---- maken en tonen ------------------------------------------------------------------------------------------

    def logo(self):
        return zoek_logo(self.app)

    logo_fout = staticmethod(logo_fout)

    def mag_niet(self):
        """Waarom hier nu niets gemaakt mag worden ("" = het scherm zei het al), of None als het mag."""
        if not self.ouder.mag_bewaren(TITEL):
            return ""
        return None if self.app.lic.geldig else "Om af te drukken is een geldige licentie nodig."      # de rapporten blijven wel open

    def maak(self, maak):
        """Maakt het blad, bewaart het en opent het. None als het er is, anders wat er scheelt."""
        if (fout := self.mag_niet()) is not None:
            return fout
        try:
            blad = maak()
        except B.BladFout as e:
            return str(e)
        logo, over_logo = zoek_logo(self.app)
        tekst = pagina.html(B.met_voorbeeld(blad) if self.voorbeeld else blad, self.antwoorden(blad.keuze.drillen), self.groot, logo)
        try:
            pad = openen.bewaar(documenten_map(), f"blad-{blad.code}", tekst)
        except OSError as e:
            return f"Het blad kan niet bewaard worden: {e.strerror or e}."
        B.onthoud(self.o, blad)
        self.toon(blad, pad, openen.toon(pad), logo_fout(over_logo))
        return None

    def toon(self, blad, pad, open_, fouten=()):
        regels = [("✔ Het blad opent in de browser. Druk het daar af (Ctrl+P), of bewaar het als pdf." if open_ else
                   "✔ Het blad is klaar. Open dit bestand in een browser om het af te drukken:", "goed"), ("", ""), (str(pad), "accent"), ("", ""),
                  (f"{blad.titel} · {leerjaren.NAMEN[blad.keuze.leerjaar]} · {met_eenheid(blad.aantal, 'vragen')}", ""),
                  *([(f"Verfijnd: {blad.verfijning}", "")] if blad.verfijning else []), (f"Code: {blad.code}", "accent"), ("", ""),
                  ("Met de code maak je later precies hetzelfde blad opnieuw. Ze staat ook in de lijst bij Een blad opnieuw.", "dim"),
                  ("Een blad mag je vrij kopiëren.", "dim")]
        if blad.aantal < blad.keuze.aantal:
            waar = "met deze keuzes" if blad.keuze.verfijnd else "hier"
            regels.insert(-4, (f"Er zijn {waar} maar {blad.aantal} verschillende vragen voor op papier.", "info"))
        regels[2:2] = [(r, "info") for r in fouten]
        knoppen = [("O", "nog eens openen", ("open",)), ("C", "code kopiëren", ("code",)), ("Enter", "klaar", ("ok",))]
        toetsen = {**{k: None for k in (*ENTER, ESC, ("ok",))}, **{k: "o" for k in (ord("o"), ord("O"), ("open",))},
                   **{k: "c" for k in (ord("c"), ord("C"), ("code",))}}
        melding = []
        while k := self.s.lijst_lezer([*self.kr, blad.titel], regels + melding, knoppen, toetsen, klik={f"Code: {blad.code}": ("code",)}):
            if k == "o":
                openen.toon(pad)
            else:
                melding = [("", ""), ("✔ De code staat op het klembord. Plak ze met Ctrl+V." if klembord.kopieer(blad.code) else
                                      "! Het klembord werkt niet op deze computer. De code staat wel in de lijst bij Een blad opnieuw.", "info")]
