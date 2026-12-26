"""Het ouderdeel (achter een wachtwoord): rapporten, kalender, export, kinderen beheren."""

import curses
import textwrap
from datetime import date

from ... import MAILADRES, WEBADRES
from ... import NAAM as HOOFD
from ...kern import (feedback, foutlog, instellingen, klok, leerjaren, licentie, rapporten, reeks, regelmaat, stopslot,
                     wachtwoord, winkeltijd)
from ...kern import gebruikslog as GL
from ...kern import niet_geleerd as NG
from ...kern import onboarding as OB
from ...kern import voor_jou as VJ
from ...kern import voorstel as VS
from ...kern.frans import uit_het_hoofd as UH
from ...kern.getal import met_eenheid
from ...kern.instellingen import MAX_TITEL, STRAFFEN
from ...kern.paden import documenten_map
from ...kern.taal import zelf_schrijven as ZS
from ...kern.toetsen import aanpassing as AP
from ...papier import meldingpakje as MP
from ...papier import openen
from .. import curriculum
from ..scherm import ENTER, ENTER_TOETS, ESC, TerugNaar, Vergrendeld
from .afdrukken import Afdrukken
from .demo import NIETS_BEWAARD
from .datumkeuze import kies_datum
from .gemengd import namen_tekst
from .schrijven import tekst_regels
from .toetsklas import kies_aanpassing
from .toetsverslag import toetsen

KR = [HOOFD, "Ouder/leraar"]
SLOT_SECONDEN = 600
PIN_ITERATIES = 100_000  # een pincode van 4 cijfers is toch snel te raden; snel controleren is hier belangrijker
VERGETEN = f"Vergeten? Kijk op {WEBADRES} bij Hulp."



def gemengd_waarde(inst):
    """Wat er bij Kinderen › kind › Gemengd oefenen staat: wie de thema's kiest."""
    from .gemengd import themas
    stand, gekozen = reeks.ouder_keuze(inst)
    if stand == reeks.KIND:
        return "het kind kiest"
    namen = themas()[2]
    gekozen = [t for t in gekozen if t in namen]
    tekst = namen_tekst(namen, gekozen) if len(gekozen) <= 2 else f"{len(gekozen)} thema's"
    return f"{reeks.STANDEN[stand]}: {tekst}"


def volgende(keuzes, nu):
    """De keuze na deze (en na de laatste weer de eerste)."""
    rij = list(keuzes)
    return rij[(rij.index(nu) + 1) % len(rij)]


class Ouderdeel:
    def __init__(self, app):
        self.app = app
        self.s = app.s
        self.o = app.opslag

    # ---- toegang ---------------------------------------------------------------

    def open(self):
        """Vraagt het wachtwoord en toont het ouderdeel. Komt terug als de ouder klaar is."""
        try:
            if not self.toegang():
                return
            self.s.slot = SLOT_SECONDEN
            try:
                self.menu()
            except Vergrendeld:
                self.s.slot = None
                self.melding("Ouder/leraar is vergrendeld",
                             ["Er werd 10 minuten niets gedaan, dus het deel ouder/leraar is gesloten."])
        except TerugNaar:
            pass
        finally:
            self.s.slot = None

    def toegang(self):
        opgeslagen = self.o.ouder_wachtwoord()
        if not self.o.leest:
            self.melding("Nu even niet", ["✘ De gegevens zijn nu niet te lezen. Misschien gebruikt een ander programma ze.",
                                          "Wacht even en probeer opnieuw."])
            return False
        if not opgeslagen and self.app.demo:   # niets te beschermen: meteen tonen wat de volwassene ziet
            return True
        if not opgeslagen and self.app.lic.geldig and OB.nodig(self.o):   # Esc = later: de volwassene stelt het hier alsnog in
            from .onboarding import eerste_start
            return eerste_start(self.app)
        if not opgeslagen:
            return self.nieuw_wachtwoord(eerste=True)
        for poging in range(3):
            vraag = "Wachtwoord ouder/leraar:" if poging == 0 else "Niet juist. Probeer nog eens:"
            ww = self.s.invoer(KR, vraag, verborgen=True, max_lengte=40, uitleg=["", VERGETEN])
            if ww is None:
                return False
            if wachtwoord.controleer(ww, opgeslagen):
                if wachtwoord.verouderd(opgeslagen):
                    self.o.zet_ouder_wachtwoord(wachtwoord.maak(ww))
                return True
        self.melding("Geen toegang", ["Drie keer een verkeerd wachtwoord.", "", VERGETEN])
        return False

    def nieuw_wachtwoord(self, eerste=False):
        uitleg = (["Hiermee open je ouder/leraar: rapporten, leerjaar, timer, pincodes …",
                   "Kies iets dat je kind niet kan raden."] if eerste else [])
        while True:
            ww = self.s.invoer(KR + ["Wachtwoord"], "Kies een wachtwoord voor ouder/leraar (minstens 4 tekens):",
                               verborgen=True, max_lengte=40, uitleg=uitleg)
            if ww is None:
                return False
            if len(ww) < 4:
                uitleg = ["Dat is te kort: minstens 4 tekens."]
                continue
            nog = self.s.invoer(KR + ["Wachtwoord"], "Typ hetzelfde wachtwoord nog eens:", verborgen=True,
                                max_lengte=40)
            if nog is None:
                return False
            if nog != ww:
                uitleg = ["De twee wachtwoorden waren niet gelijk. Probeer opnieuw."]
                continue
            self.o.zet_ouder_wachtwoord(wachtwoord.maak(ww))
            return True

    def wachtwoord_wijzigen(self):
        oud = self.s.invoer(KR + ["Wachtwoord"], "Huidig wachtwoord:", verborgen=True, max_lengte=40)
        if oud is None:
            return
        if not wachtwoord.controleer(oud, self.o.ouder_wachtwoord() or ""):
            self.melding("Wachtwoord", ["Dat was niet het huidige wachtwoord. Er is niets veranderd."])
            return
        if self.nieuw_wachtwoord():
            self.melding("Wachtwoord", ["✔ Het nieuwe wachtwoord is bewaard."])

    def wachtwoord_en_pin(self):
        kr = KR + ["Wachtwoord en pin"]
        while True:
            pin = bool(self.o.ouder_pin())
            keuzes = [("Wachtwoord wijzigen", "voor het deel ouder/leraar"),
                      ("Pin wijzigen" if pin else "Pin kiezen", "4 cijfers: opent het slot op Stoppen")]
            if pin:
                keuzes.append(("Pin weghalen", "zet ook elk slot op Stoppen af"))
            k = self.s.menu(kr, "Wachtwoord en pin", keuzes,
                            info=["Met de pin van ouder/leraar kan een kind stoppen als Stoppen op slot staat",
                                  "(Kinderen › een kind › Stoppen op slot)."])
            if k is None:
                return
            if k == 0:
                self.wachtwoord_wijzigen()
            elif k == 1:
                if self.nieuwe_ouderpin(kr):
                    self.melding("Pin ouder/leraar", ["✔ De nieuwe pin is bewaard."])
            else:
                stopslot.zet_alle_sloten_af(self.o)
                self.o.zet_ouder_pin(None)
                self.app.herlaad_kind()
                self.melding("Pin ouder/leraar", ["✔ De pin is weggehaald. Geen enkel kind staat nog op slot."])

    def nieuwe_ouderpin(self, kr):
        """De ouderpin kiezen (twee keer typen). True als ze bewaard is."""
        uitleg = ["Kies 4 cijfers die je kind niet kent."]
        while True:
            pin = self.s.invoer(kr + ["Pin ouder/leraar"], "Kies een pin voor ouder/leraar (4 cijfers):", verborgen=True, max_lengte=4,
                                cijfers=True, uitleg=uitleg)
            if pin is None:
                return False
            if len(pin) != 4:
                uitleg = ["De pin heeft precies 4 cijfers."]
                continue
            nog = self.s.invoer(kr + ["Pin ouder/leraar"], "Typ de pin nog eens:", verborgen=True, max_lengte=4,
                                cijfers=True)
            if nog is None:
                return False
            if nog != pin:
                uitleg = ["De twee pinnen waren niet gelijk. Probeer opnieuw."]
                continue
            stopslot.zet_pin(self.o, pin)
            return True

    # ---- hulpjes -----------------------------------------------------------------

    def melding(self, titel, regels):
        self.s.lijst_lezer(KR + [titel], [(r, "fout" if r.startswith("✘") else "goed" if r.startswith("✔") else "")
                                          for r in regels],
                           [("Enter", "ok", ("ok",))], {k: None for k in (*ENTER, ESC, ("ok",))})

    def kies_kind(self, kr, vraag, erbij=()):
        """Een kind uit de lijst, of None (Esc). erbij = nog keuzes onder de kinderen: dan komt hun nummer terug."""
        kinderen = self.o.kinderen()
        if not kinderen:
            self.melding("Kinderen", ["Er zijn nog geen kinderen. Een kind maakt zijn account bij de start aan."])
            return None
        k = self.s.menu(kr, vraag, [(k.naam, leerjaren.NAMEN[k.leerjaar]
                                     + (" · op slot" if stopslot.heeft_slot(self.o, k.id) else ""))
                                    for k in kinderen] + list(erbij))
        if k is None:
            return None
        return kinderen[k] if k < len(kinderen) else k - len(kinderen)

    def lijst(self, kr, titel, items, sel=0, melding=""):
        """Een lijst 'naam: waarde' om te wijzigen. Geeft de gekozen index of None (Esc)."""
        s = self.s
        knoppen = [("↑↓", "kiezen", None), ("Enter", "wijzigen", ENTER_TOETS), ("Esc", "terug", ESC)]
        while True:
            if s.te_klein():
                continue
            s.cursor(False)
            s.nieuw(kr, knoppen)
            h, w = s.maat()
            s.put(3, 4, titel, "bold")
            stap = 2 if 6 + 2 * len(items) <= h - 3 else 1  # veel items: dichter bij elkaar (alles in het kleinste venster)
            for i, (label, waarde) in enumerate(items):
                y = 5 + stap * i
                s.put(y, 6, f" {label:<28} ", "cursor" if i == sel else "")
                s.put(y, 37, waarde, "accent")
                s.zones.voeg(y, 4, 1, w - 6, ("kies", i))
            for j, regel in enumerate(textwrap.wrap(melding, w - 8)[:3]):  # een lange melding past op 3 regels
                s.put(6 + stap * len(items) + j, 4, regel, "info")
            k = s.toets()
            if isinstance(k, tuple):
                if k[0] == "kies":
                    return k[1]
                if k[0] == "scroll":
                    sel = (sel + k[1]) % len(items)
                continue
            if k in (curses.KEY_UP, ord("k")):
                sel = (sel - 1) % len(items)
            elif k in (curses.KEY_DOWN, ord("j"), 9):
                sel = (sel + 1) % len(items)
            elif k in ENTER or k == ord(" "):
                return sel
            elif k in (ESC, ord("q")):
                return None

    # ---- menu --------------------------------------------------------------------

    def mag_bewaren(self, titel):
        """Rapporten, kopieën en opmerkingen als bestand: in de demo niet, daar wordt niets bewaard."""
        if self.app.demo:
            self.melding(titel, [NIETS_BEWAARD, "", f"Met een licentie komt dit bestand in Documenten › {HOOFD}."])
        return not self.app.demo

    @staticmethod
    def fouten_info():
        n = foutlog.aantal()
        return [f"! {n} onverwachte {'fout' if n == 1 else 'fouten'} bewaard · bekijk ze met --fouten"] if n else []

    def menu(self):
        while True:
            self.app.ververs_licentie()
            lic = self.app.lic
            keuzes = [
                ("Rapporten", "per dag, week, maand · kalender · export", self.rapporten),
                ("Antwoorden", "elke vraag en wat je kind antwoordde", self.antwoorden),
                ("Kinderen", "naam, leerjaar, timer, pincode, slot, wissen", self.kinderen),
                ("Punten", "logboek bekijken, bonuspunten geven", self.punten),
                ("Wachtwoord en pin", "de pin opent Stoppen op slot", self.wachtwoord_en_pin),
                (f"Opmerkingen ({len(feedback.alle(self.o))})", "wat er met F12 gemeld werd",
                 self.opmerkingen),
                # achteraan (F8): de vertrouwde nummers 1–6 blijven dezelfde
                ("Eigen inhoud", "Frans: een tekst om van buiten te leren", self.eigen_inhoud),
                (f"Teksten ({ZS.nieuw(self.o, [k.id for k in self.o.kinderen()])} te lezen)",
                 "wat je kind zelf schreef (Taal › Begrijpend lezen › Zelf schrijven)", self.teksten),
                ("Afdrukken", "een reeks of een gemengde reeks op papier, met antwoordblad", Afdrukken(self, KR).open)]
            if licentie.actief() and not self.app.demo:  # de licenties staan aan (kern/licentie.py)
                keuzes.append(("Licentie", licentie.looptijd(lic), self.licentie))
            if len(keuzes) < curriculum.MAX_PER_MENU:    # is het menu vol, dan sluit Esc
                keuzes.append(("Sluiten", "", None))
            info = ["Het deel ouder/leraar sluit vanzelf na 10 minuten zonder toets."] + self.fouten_info()
            if self.app.demo:
                info.append(NIETS_BEWAARD)
            elif lic.bijna_op:
                info.append("! " + licentie.melding(lic))
            k = self.s.menu(KR, "Ouder/leraar", [(label, uitleg) for label, uitleg, _ in keuzes], info=info)
            if k is None or keuzes[k][2] is None:
                return
            keuzes[k][2]()

    # ---- licentie (kern/licentie.py) -------------------------------------------------

    def licentie(self):
        kr = KR + ["Licentie"]
        melding = ""
        while True:
            self.app.ververs_licentie()
            lic = self.app.lic
            regels = [(licentie.uitleg(lic), "goed" if lic.geldig else "accent"), ("", "")]
            if lic.geldig and lic.reden == "geldig":
                regels += [(f"Voor:       {lic.klant or '-'}", ""), (f"Looptijd:   {licentie.looptijd(lic)}", ""),
                           (f"Kinderen:   {lic.kinderen or 'geen grens'}", ""), (f"Nummer:     {lic.nummer or '-'}", "dim")]
            regels += [("", ""), ("Een licentiesleutel krijg je van Solve It Now. Ze begint met LA1-.", "dim"),
                       (f"De licentie is voor thuis. Voor een school of een bedrijf: mail naar {MAILADRES}.", "dim")]
            if melding:
                regels += [("", ""), (melding, "goed" if melding.startswith("✔") else "fout")]
            keuze = self.s.lijst_lezer(kr, regels, [("S", "sleutel invoeren", ("sleutel",)), ("Esc", "terug", ("terug",))],
                                       {ord("s"): "s", ord("S"): "s", ("sleutel",): "s", ESC: None, ("terug",): None})
            if keuze is None:
                return
            tekst = self.s.invoer(kr + ["Sleutel"], "Plak de licentiesleutel en druk Enter:", max_lengte=1000, volledig=licentie.volledig,
                                  breedte=70, vrij=True, uitleg=["Plak ze in één keer. Meer regels, of tekst errond, is geen probleem."])
            if not tekst:
                continue
            nieuw = licentie.bewaar(self.o, tekst)
            self.app.ververs_licentie()
            melding = ("✔ " if nieuw.geldig else "✘ ") + licentie.uitleg(nieuw)

    def opmerkingen(self):
        kr = KR + ["Opmerkingen"]
        melding = ""
        while True:
            lijst = feedback.alle(self.o)
            nieuw = feedback.te_versturen(lijst)
            regels = ([(melding, "goed" if melding.startswith("✔") else "info"), ("", "")] if melding else [])
            regels += [("Gemeld met F12, nieuwste eerst. Niets gaat vanzelf weg.", "dim"),
                       (f"Nog te versturen: {len(nieuw)} (V = versturen; je kijkt alles eerst na)."
                        if nieuw else "Alles is verstuurd of opzijgezet." if lijst else "", "dim"), ("", "")]
            if not lijst:
                regels.append(("Nog geen opmerkingen.", ""))
            for m in lijst:
                waar = m["context"].get("waar", "")
                vlag = "" if m.get("status", "nieuw") == "nieuw" else f" · {m['status']}"
                regels.append((f"{m['tijdstip'][8:10]}/{m['tijdstip'][5:7]} {m['tijdstip'][11:16]} · {m['naam']}"
                               + (f" · {waar}" if waar else "") + vlag, "accent"))
                soort = feedback.soort_label(m["context"].get("melding"))
                tekst = m["tekst"].split("\n")   # het schrijfvak van F12 heeft meer regels
                if soort and soort != m["tekst"]:
                    tekst[0] = f"{soort}: {tekst[0]}"
                regels += [(f"  {r}", "") for r in tekst]
                if m["context"].get("vraag"):
                    regels.append((f"  Bij de vraag: {m['context']['vraag']}", "dim"))
                if m["context"].get("melding") == feedback.FOUT:
                    regels += [(f"  Zo rekent het programma: {r}" if i == 0 else f"    {r}", "dim")
                               for i, r in enumerate(m["context"].get("stappen") or [])]
            knoppen = ([("V", "versturen", ("versturen",))] if nieuw else []) + [("Esc", "terug", ("terug",))]
            toetsen = {k: None for k in (*ENTER, ESC, ("terug",))}
            if nieuw:
                toetsen.update({ord("v"): "v", ord("V"): "v", ("versturen",): "v"})
            if self.s.lijst_lezer(kr, regels, knoppen, toetsen) != "v":
                return
            melding = self.versturen(kr, nieuw)

    def versturen(self, kr, nieuw):
        """De nieuwe opmerkingen in één pakje (papier/meldingpakje.py), om zelf te mailen. Geeft de melding voor het scherm."""
        kr = kr + ["Versturen"]
        k = self.s.menu(kr, f"{len(nieuw)} opmerking" + ("en" if len(nieuw) != 1 else "") + " versturen?",
                        [("Een pakje maken", f"een zip in Documenten/{HOOFD}, om te mailen"),
                         ("Opzijzetten", "niet versturen (ze blijven hier staan)")],
                        info=["Per opmerking: de tekst, de vraag en een afdruk van het scherm.",
                              "De namen van de kinderen gaan niet mee: er staat overal \"het kind\"."])
        if k is None:
            return ""
        if k == 1:
            feedback.markeer(self.o, nieuw, "niet")
            return "Opzijgezet: ze worden niet verstuurd."
        if not self.mag_bewaren("Versturen"):
            return ""
        namen = MP.namen_van(self.o, nieuw)
        try:
            pad = MP.bewaar(documenten_map(), nieuw, namen)
        except OSError:
            return "! Het pakje kan niet bewaard worden. Probeer het later opnieuw."
        feedback.markeer(self.o, nieuw, "verstuurd")
        self.toon_pakje(kr, pad, *feedback.mail(MP.zonder_namen(nieuw, namen)))
        return "✔ Het pakje is gemaakt."

    def toon_pakje(self, kr, pad, onderwerp, tekst):
        """Waar het pakje staat en hoe je het mailt. Een mailprogramma kan geen bijlage aannemen van een ander programma: de map en de mail
        gaan open, en het bestand slepen doet de ouder of leraar zelf."""
        link, _ = feedback.mailto(MAILADRES, onderwerp, f"Bijlage: {pad.name}\n\n{tekst}")
        mail_open = openen.link(link)
        map_open = openen.toon_in_map(pad)           # als laatste: zo staat de map vooraan
        stappen = [f"De map met {pad.name} gaat nu open." if map_open else "Open de map hierboven.",
                   f"Je mail gaat ook open. Lukt dat niet? Mail zelf naar {MAILADRES}." if mail_open else f"Maak een mail naar {MAILADRES}.",
                   f"Sleep {pad.name} in de mail.", "Kijk de mail na en druk op Verzenden."]
        self.s.lezer(kr, [("✔ Het pakje is klaar. Er is nog niets verstuurd.", "goed"), ("", ""), (str(pad), "accent"), ("", ""),
                          *((f"{i}. {r}", "") for i, r in enumerate(stappen, 1)), ("", ""),
                          ("Wil je eerst zien wat erin zit? Open de zip met een dubbelklik.", "dim")],
                     [("Enter", "klaar", ("ok",))], {x: None for x in (*ENTER, ESC, ("ok",))})

    # ---- rapporten -----------------------------------------------------------------

    def rapporten(self):
        kr = KR + ["Rapporten"]
        while True:
            kind = self.kies_kind(kr, "Van welk kind?", [("Toetsen", "per toets: wie is klaar, verbeteren, vrijgeven")])
            if kind is None:
                return
            if kind == 0:
                toetsen(self.app, kr + ["Toetsen"])
                continue
            while True:
                periode = self.kies_periode(kr + [kind.naam], kind)
                if periode is None:
                    break
                self.toon_rapport(kr + [kind.naam], kind, periode)

    def kies_periode(self, kr, kind):
        opties = rapporten.periodes()
        k = self.s.menu(kr, "Welke periode?", [(p.naam.capitalize(), p.tekst.split(" (")[0]) for p in opties]
                        + [("Zelf kiezen", "van … tot …")])
        if k is None:
            return None
        if k < len(opties):
            return opties[k]
        vandaag = klok.nu().date()
        kr = kr + ["Zelf kiezen"]
        geoefend = lambda jaar, maand: rapporten.kalender(self.o, kind.id, jaar, maand)  # noqa: E731
        van = kies_datum(self.s, kr, "Vanaf welke dag?", vandaag, geoefend=geoefend)
        if van is None:
            return None
        tot = kies_datum(self.s, kr, "Tot en met welke dag?", vandaag, begin=vandaag, geoefend=geoefend)
        if tot is None:
            return None
        van, tot = min(van, tot), max(van, tot)
        return rapporten.Periode(van, tot, "zelf gekozen")

    def toon_rapport(self, kr, kind, periode):
        r = rapporten.maak_rapport(self.o, kind, periode)
        knoppen = [("E", "exporteren", ("export",)), ("K", "kalender", ("kalender",)), ("G", "gebruik", ("gebruik",)),
                   ("Esc", "terug", ("terug",))]
        toetsen = {ord("e"): "export", ord("E"): "export", ("export",): "export",
                   ord("k"): "kalender", ord("K"): "kalender", ("kalender",): "kalender",
                   ord("g"): "gebruik", ord("G"): "gebruik", ("gebruik",): "gebruik",
                   ESC: None, ("terug",): None}
        while True:
            regels = (self.zegt_en_meet(kind) + VS.rapport_regels(*self.app.voorstellen(kind, self.o.instellingen_van(
                kind.id))) + rapporten.regels(r, curriculum.indeling()))  # eerst: zeggen en meten, de voorstellen
            keuze = self.s.lijst_lezer(kr + ["Rapport"], regels, knoppen, toetsen)
            if keuze is None:
                return
            if keuze == "export":
                self.exporteer(r)
            elif keuze == "kalender":
                self.kalender(kr, kind, periode.tot)
            elif keuze == "gebruik":
                self.gebruik(kr, kind)

    def gebruik(self, kr, kind):
        """Hoe vaak en hoelang dit kind het programma gebruikt en wat het opent (kern/gebruikslog.py). B = een kopie
        van het log in Documenten, om zelf te mailen; er wordt niets verstuurd."""
        knoppen = [("B", "bewaren om te mailen", ("bewaar",)), ("Esc", "terug", ("terug",))]
        toetsen = {ord("b"): True, ord("B"): True, ("bewaar",): True, ESC: None, ("terug",): None}
        while self.s.lijst_lezer(kr + ["Gebruik"], GL.regels(kind.id, kind.naam, curriculum.log_naam), knoppen, toetsen):
            if not self.mag_bewaren("Gebruik"):
                continue
            pad = GL.bewaar_kopie(documenten_map())
            if pad is None:
                self.melding("Gebruik", ["✘ Bewaren lukte niet, of er is nog niets gelogd."])
            else:
                self.melding("Gebruik", ["✔ Het gebruikslog is bewaard:", "", f"  {pad}", "",
                                         f"Delen? Mail dit bestand dan zelf naar {MAILADRES}.", "",
                                         "Erin staat voor alle kinderen op deze computer wanneer en hoelang",
                                         "ze bezig waren en wat ze openden. Geen namen, antwoorden of scores."])

    def zegt_en_meet(self, kind):
        """Wat het kind zegt (Wat vind je moeilijk?) naast wat het programma meet (kern/voor_jou.py), en wat het nog niet
        leerde in de klas, met de datum."""
        try:
            inst = self.o.instellingen_van(kind.id)
            return (VJ.rapport_regels(self.app.voor_jou(kind, inst), kind.naam)
                    + NG.rapport_regels(inst.niet_geleerd, kind.naam, curriculum.geleerd_namen()))
        except Exception as e:  # noqa: BLE001 (het rapport moet altijd openen)
            foutlog.schrijf("Rapporten: wat het kind zegt en wat het programma meet", e)
            return []

    def exporteer(self, r):
        if not self.mag_bewaren("Exporteren"):
            return
        try:
            csv_pad, txt_pad = rapporten.exporteer(r, documenten_map(), curriculum.indeling())
        except OSError as e:
            self.melding("Exporteren", [f"✘ Exporteren lukte niet: {e}"])
            return
        self.melding("Exporteren", ["✔ Het rapport is opgeslagen:", "", f"  {txt_pad}", f"  {csv_pad}", "",
                                    "Het CSV-bestand opent in Excel of LibreOffice Calc (alle antwoorden)."])

    def kalender(self, kr, kind, dag):
        s = self.s
        jaar, maand = dag.year, dag.month
        knoppen = [("←", "vorige maand", curses.KEY_LEFT), ("→", "volgende maand", curses.KEY_RIGHT),
                   ("Esc", "terug", ESC)]
        while True:
            if s.te_klein():
                continue
            dagen = rapporten.kalender(self.o, kind.id, jaar, maand)
            s.cursor(False)
            s.nieuw(kr + ["Kalender"], knoppen)
            x, y = 8, 3
            for i, (tekst, kleuren) in enumerate(rapporten.kalender_regels(jaar, maand, dagen)):
                s.put(y + i, x, tekst, "accent" if i == 0 else "dim" if i == 1 else "")
                for kol, breedte, rol in kleuren:
                    s.put(y + i, x + kol, tekst[kol:kol + breedte], rol)
            s.put(y + 10, x, "Gekleurde dagen: er werd geoefend.", "dim")
            for i, d in enumerate(sorted(dagen)[:8]):
                n, j = dagen[d]
                s.put(y + 11 + i, x + 2, f"{d:02d}/{maand:02d}: {met_eenheid(n, 'vragen')}, {round(100 * j / n)} % juist", "")
            k = s.toets()
            if k == ESC:
                return
            if k == curses.KEY_LEFT:
                jaar, maand = (jaar - 1, 12) if maand == 1 else (jaar, maand - 1)
            elif k == curses.KEY_RIGHT:
                jaar, maand = (jaar + 1, 1) if maand == 12 else (jaar, maand + 1)

    # ---- antwoorden (#24) ----------------------------------------------------------------

    def antwoorden(self):
        kr = KR + ["Antwoorden"]
        while True:
            kind = self.kies_kind(kr, "Van welk kind?")
            if kind is None:
                return
            self.antwoorden_van(kr + [kind.naam], kind)

    def antwoorden_van(self, kr, kind):
        """De laatste antwoorden (nieuwste eerst): ↑↓ kiezen, Enter = details, H = in de herhaalbak."""
        s = self.s
        knoppen = [("↑↓", "kiezen", None), ("Enter", "details", ENTER_TOETS), ("H", "in de herhaalbak", ord("h")),
                   ("Esc", "terug", ESC)]
        sel = top = 0
        melding = ""
        lijst = rapporten.antwoorden_lijst(self.o, kind.id)
        while True:
            if s.te_klein():
                continue
            s.cursor(False)
            s.nieuw(kr, knoppen)
            h, w = s.maat()
            s.put(3, 4, f"Laatste antwoorden van {kind.naam} (nieuwste eerst)", "bold")
            if not lijst:
                s.put(5, 4, "Nog geen antwoorden.", "dim")
            zicht = h - 9
            sel = max(0, min(sel, len(lijst) - 1))
            top = min(max(top, sel - zicht + 1), sel)
            for i, a in enumerate(lijst[top:top + zicht]):
                nr, y = top + i, 5 + i
                tekst = rapporten.antwoord_tekst(a, w - 23)
                s.put(y, 4, f" {a['wanneer']}  ", "cursor" if nr == sel else "dim")
                s.put(y, 18, "✔" if a["juist"] else "✘",
                      "cursor" if nr == sel else ("goed" if a["juist"] else "fout"))
                s.put(y, 19, f"  {tekst} ", "cursor" if nr == sel else "")
                s.zones.voeg(y, 4, 1, w - 6, ("kies", nr))
            if top + zicht < len(lijst):
                s.in_de_rand("▼ meer")
            s.put(h - 3, 4, melding, "goed" if melding.startswith("✔") else "info")
            k = s.toets()
            melding = ""
            if isinstance(k, tuple):
                if k[0] == "kies" and lijst:
                    sel = k[1]
                    self.antwoord_details(kr, kind, lijst[sel])
                elif k[0] == "scroll":
                    sel += k[1]
                continue
            if k == curses.KEY_UP:
                sel -= 1
            elif k == curses.KEY_DOWN:
                sel += 1
            elif k == curses.KEY_PPAGE:
                sel -= zicht
            elif k == curses.KEY_NPAGE:
                sel += zicht
            elif k in ENTER and lijst:
                self.antwoord_details(kr, kind, lijst[sel])
            elif k in (ord("h"), ord("H")) and lijst:
                melding = self.herhaal(kind, lijst[sel])
            elif k == ESC:
                return

    def herhaal(self, kind, a):
        """H: de vraag in de herhaalbak. Geeft de melding."""
        if rapporten.in_herhaalbak(self.o, kind.id, a["vaardigheid"], a["sleutel"]):
            return "Deze soort vraag staat al in de herhaalbak."
        if rapporten.zet_in_herhaalbak(self.o, kind.id, a["vaardigheid"], a["sleutel"]):
            return "✔ Deze vraag komt morgen terug bij Herhalen (met nieuwe getallen)."
        return "Deze vraag kan niet in de herhaalbak."

    def antwoord_details(self, kr, kind, a):
        toetsen = {ord("h"): "h", ord("H"): "h", ("h",): "h", ESC: None, ("terug",): None, **{k: None for k in ENTER}}
        melding = ""
        while True:
            regels = [(f"{a['naam']} · {leerjaren.NAMEN.get(a['leerjaar'], a['leerjaar'])} · {a['modus']}", "dim"),
                      ("", ""), (f"Vraag:     {a['vraag']}", "bold"),
                      (f"Antwoord:  {a['gegeven']}   " + ("✔ juist" if a["juist"] else
                                                        "✘" + (f"  (juist: {a['verwacht']})" if a["verwacht"] else "")),
                       "goed" if a["juist"] else "fout")]
            if a["denkfout"]:
                regels.append((f"Denkfout:  {a['denkfout']}", "accent"))
            regels.append((f"Tijd:      {a['tijd_s']} {'seconde' if a['tijd_s'] == 1 else 'seconden'}" +
                           (", met een tip" if a["hulp"] else ""), ""))
            if a["klad"]:
                regels += [("", ""), ("Klad:", "")] + [(f"  {r}", "") for r in a["klad"]]
            in_bak = rapporten.in_herhaalbak(self.o, kind.id, a["vaardigheid"], a["sleutel"])
            regels += [("", ""), (f"In de herhaalbak: {'ja' if in_bak else 'nee'}", "info")]
            if melding:
                regels.append((melding, "goed" if melding.startswith("✔") else "info"))
            keuze = self.s.lijst_lezer(kr + [a["wanneer"]], regels,
                                       [("H", "in de herhaalbak", ("h",)), ("Esc", "terug", ("terug",))], toetsen)
            if keuze is None:
                return
            melding = self.herhaal(kind, a)

    # ---- teksten (kern/taal/zelf_schrijven.py) -----------------------------------------

    def teksten(self):
        """De ingeleverde teksten van een kind (wat nog niet gelezen is, staat bovenaan), en Zelf schrijven aan of uit."""
        kr = KR + ["Teksten"]
        while True:
            kind = self.kies_kind(kr, "Van welk kind?", [("Voor alle kinderen", "Zelf schrijven aan of uit")])
            if kind is None:
                return
            if kind == 0:
                self.schrijven_voor_allen(kr + ["Voor alle kinderen"])
            else:
                self.teksten_van(kr + [kind.naam], kind)

    def teksten_van(self, kr, kind):
        sel = 0
        while True:
            lijst = ZS.ingeleverd(self.o, kind.id)
            aan = ZS.MENU_ID not in self.o.instellingen_van(kind.id).verborgen
            sel = self.s.menu(kr, "Welke tekst?" if lijst else f"{kind.naam} leverde nog geen tekst in.", [
                *((o["titel"], f"{ZS.woorden(t.tekst)} woorden · {'nieuw' if t.stand == ZS.INGELEVERD else '✔ gelezen'}")
                  for o, t in lijst),
                ("Zelf schrijven", "aan: het staat in Taal › Begrijpend lezen" if aan else "uit: je kind ziet het niet")],
                start=min(sel, len(lijst)), info=["Zet je Zelf schrijven uit, dan blijven de teksten hier staan."])
            if sel is None:
                return
            if sel < len(lijst):
                self.lees_tekst(kr, kind, *lijst[sel])
            else:
                self.zet_schrijven([kind], not aan)

    def zet_schrijven(self, kinderen, aan):
        for kind in kinderen:
            inst = self.o.instellingen_van(kind.id)
            inst.zet_zichtbaar(ZS.MENU_ID, aan)
            self.o.bewaar_instellingen(kind.id, inst)
        self.app.herlaad_kind()

    def schrijven_voor_allen(self, kr):
        k = self.s.menu(kr, "Zelf schrijven, voor alle kinderen samen:", [
            ("Aan", "het staat in Taal › Begrijpend lezen"), ("Uit", "geen kind ziet het nog")], info=[
                "Per kind aanpassen kan daarna nog.", "Komt er later een kind bij? Kies dit dan nog eens."])
        if k is not None:
            self.zet_schrijven(self.o.kinderen(), k == 0)
            self.melding("Teksten", [f"✔ Zelf schrijven staat {'aan' if k == 0 else 'uit'} voor alle kinderen."])

    def lees_tekst(self, kr, kind, opdracht, t):
        """Lezen, en met G iets erbij schrijven: het kind ziet het bij zijn tekst en krijgt (één keer) zijn punten."""
        kr = kr + [opdracht["titel"]]
        regels = [(f"Opdracht ({opdracht['soort']}): {opdracht['opdracht']}", "dim"), ("", "")]
        regels += tekst_regels(t.tekst) + [("", ""), ("ZELF NAGEKEKEN DOOR HET KIND", "accent")]
        regels += [(f"  {'✔' if v in t.gevinkt else '·'} {v}", "" if v in t.gevinkt else "dim") for v in ZS.vinkjes(opdracht)]
        if t.nota:
            regels += [("", ""), ("WAT JIJ ERBIJ SCHREEF", "accent")] + [(f"  {r}", "") for r in t.nota]
        toetsen = {ord("g"): "g", ord("G"): "g", ("gelezen",): "g", ESC: None, ("terug",): None}
        if self.s.lijst_lezer(kr, regels, [("G", "gelezen, iets erbij schrijven", ("gelezen",)), ("Esc", "terug", ("terug",))],
                              toetsen) is None:
            return
        nota = self.s.regels_invoer(kr, "Wat schrijf je erbij? (mag leeg blijven)", t.nota, max_regels=4, max_lengte=80, uitleg=[
            "Begin met iets wat goed is, en geef dan hoogstens één tip.",
            "" if t.beloond else f"{kind.naam} krijgt {ZS.BONUS_TEKST} punten voor deze tekst."])
        if nota is not None:
            ZS.lees_na(self.o, kind.id, t, nota)

    # ---- punten ----------------------------------------------------------------------

    def punten(self):
        kr = KR + ["Punten"]
        while True:
            kind = self.kies_kind(kr, "Van welk kind?")
            if kind is None:
                return
            while True:
                regels = [(f"{kind.naam} heeft {met_eenheid(self.o.punten_saldo(kind.id), 'punten')}.", "accent"), ("", ""),
                          ("LAATSTE WIJZIGINGEN", "accent")]
                regels += rapporten.punten_regels(self.o, kind.id, 30)  # met de vraag en het antwoord (#24)
                if len(regels) == 3:
                    regels.append(("  Nog geen punten.", "dim"))
                keuze = self.s.lijst_lezer(kr + [kind.naam], regels,
                                           [("B", "bonus geven", ("bonus",)), ("Esc", "terug", ("terug",))],
                                           {ord("b"): "bonus", ord("B"): "bonus", ("bonus",): "bonus",
                                            ESC: None, ("terug",): None})
                if keuze is None:
                    break
                aantal = self.s.invoer(kr + [kind.naam], "Hoeveel bonuspunten?", max_lengte=4, cijfers=True)
                if not aantal or not int(aantal):
                    continue
                reden = self.s.invoer(kr + [kind.naam], "Waarom? (bv. goed rapport)", max_lengte=40)
                if reden is None:
                    continue
                self.o.punten_bij(kind.id, int(aantal), "bonus van ouder/leraar" + (f": {reden}" if reden else ""))

    # ---- kinderen --------------------------------------------------------------------

    def eigen_inhoud(self):
        """Eigen inhoud (F8): de ouder zet een tekst klaar om van buiten te leren (Frans › Van buiten leren › Mijn
        eigen tekst). Bewaard in de instellingen van het kind (geen migratie). Later komt hier meer (plan.md G)."""
        kr = KR + ["Eigen inhoud"]
        kind = self.kies_kind(kr, "Voor welk kind zet je een tekst klaar?")
        if kind is None:
            return
        kr = kr + [kind.naam]
        inst = self.o.instellingen_van(kind.id)
        titel = self.s.invoer(kr, "De titel van de tekst om van buiten te leren:", inst.eigen_titel,
                              max_lengte=MAX_TITEL, vrij=True, uitleg=[
                                  f"{kind.naam} vindt hem in Frans › Van buiten leren › Mijn eigen tekst.",
                                  "Bv. ‘Mon école’ of de titel van het versje uit de les.",
                                  "Enter = verder naar de tekst."])
        if titel is None:
            return
        regels = self.s.regels_invoer(kr, f"De tekst (hoogstens {UH.MAX_REGELS} regels van {UH.MAX_LENGTE} tekens):",
                                      inst.eigen_tekst, UH.MAX_REGELS, UH.MAX_LENGTE, uitleg=[
                                          "Typ of plak de tekst; Enter = een nieuwe regel.",
                                          "Accenten mogen: é, è, ç, ê …",
                                          "Alles leegmaken en bewaren = de eigen tekst weghalen."])
        if regels is None:
            self.melding("Eigen inhoud", ["Er is niets veranderd."])
            return
        inst.eigen_titel, inst.eigen_tekst = titel, UH.schoon(regels)
        self.o.bewaar_instellingen(kind.id, inst)
        self.app.herlaad_kind()
        if UH.heeft_woorden(inst.eigen_tekst):
            self.melding("Eigen inhoud", [f"✔ Bewaard. {kind.naam} vindt de tekst in",
                                          "Frans › Van buiten leren › Mijn eigen tekst."])
        else:
            self.melding("Eigen inhoud", [f"✔ Er staat geen eigen tekst meer klaar voor {kind.naam}."])

    def kinderen(self):
        kr = KR + ["Kinderen"]
        while True:
            kind = self.kies_kind(kr, "Welk kind?", [("Voor een klas", "één keuze voor alle kinderen")])
            if kind is None:
                return
            if kind == 0:
                self.voor_een_klas(kr + ["Voor een klas"])
            else:
                self.kind_beheren(kr, kind)

    def voor_een_klas(self, kr):
        """Voor alle kinderen samen: de klasstand (kern/instellingen.zet_klas), en wat de klas nog niet of nu wel leerde."""
        k = self.s.menu(kr, "Voor alle kinderen samen:", [
            ("Klasstand aan", "avatar blijft, winkel en kast dicht, geen beweging"),
            ("Klasstand uit", "winkel altijd open, beweging terug"),
            ("Nog niet geleerd", "vink aan wat de klas nog niet zag: het programma vraagt het niet"),
            ("Nu wel geleerd", "vink aan wat de klas intussen zag: het doet weer mee")], info=[
                "De punten tellen altijd verder. Per kind aanpassen kan daarna nog.",
                "Komt er later een kind bij? Kies dit dan nog eens."])
        if k is None:
            return
        if k > 1:
            self.klas_geleerd(kr, nog_niet=k == 2)
            return
        kinderen = self.o.kinderen()
        for kind in kinderen:
            inst = self.o.instellingen_van(kind.id)
            instellingen.zet_klas(inst, k == 0)
            self.o.bewaar_instellingen(kind.id, inst)
        self.app.herlaad_kind()
        n = len(kinderen)
        self.melding("Voor een klas", [f"✔ Klasstand {'aan' if k == 0 else 'uit'} voor {n} {'kind' if n == 1 else 'kinderen'}."])

    def klas_geleerd(self, kr, nog_niet):
        """Wat de klas nog niet leerde (nog_niet) of nu wel, in één keer voor alle kinderen. Alleen wat aangevinkt is,
        verandert; de rest blijft per kind zoals het was."""
        titel = "Nog niet geleerd" if nog_niet else "Nu wel geleerd"
        kinderen = [(kind, self.o.instellingen_van(kind.id)) for kind in self.o.kinderen()]
        if nog_niet:
            k = self.s.menu(kr + [titel], "Welk vak?", [(v.label, "") for v in curriculum.VAKKEN])
            if k is None:
                return
            lijst = self.onderwerpen_van(curriculum.VAKKEN[k])
        else:
            lijst = [x for v in curriculum.VAKKEN for x in self.onderwerpen_van(v)
                     if any(x[1].id in inst.niet_geleerd for _, inst in kinderen)]
            if not lijst:
                self.melding(titel, ["Bij geen enkel kind staat iets als nog niet geleerd."])
                return
        vraag = "Wat heeft de klas nog niet geleerd?" if nog_niet else "Wat heeft de klas intussen geleerd?"
        aan = self.vink_onderwerpen(kr + [titel], vraag, lijst, [])
        if not aan:
            return
        for kind, inst in kinderen:
            inst.niet_geleerd = NG.zet(inst.niet_geleerd, erbij=aan) if nog_niet else NG.zet(inst.niet_geleerd, weg=aan)
            inst.niet_geleerd_klaar = inst.niet_geleerd_klaar or nog_niet
            self.o.bewaar_instellingen(kind.id, inst)
        self.app.herlaad_kind()
        n, m = len(aan), len(kinderen)
        self.melding(titel, [f"✔ {n} {'onderwerp' if n == 1 else 'onderwerpen'} aangepast voor {m} "
                             f"{'kind' if m == 1 else 'kinderen'}."])

    @staticmethod
    def onderwerpen_van(vak):
        """[(domein, onderwerp)] van een vak: wat een kind nog niet geleerd kan hebben (curriculum.te_leren)."""
        per_domein = dict(curriculum.te_leren())
        return [(d, o) for d in vak.domeinen for o in d.onderwerpen if o.id in per_domein.get(d.id, ())]

    def vink_onderwerpen(self, kr, vraag, lijst, aan):
        """Onderwerpen aanvinken, met een kopje per domein. Geeft de ids, of None bij Esc."""
        koppen = {i: curriculum.domein_naam(d).upper() for i, (d, _) in enumerate(lijst) if not i or lijst[i - 1][0] is not d}
        return self.s.afvink(kr, vraag, [(o.id, o.label, "") for _, o in lijst], aan, koppen, ok="bewaren", leeg=None)

    def kind_beheren(self, kr, kind):
        sel, melding = 0, ""
        while True:
            kind = self.o.kind(kind.id)
            if kind is None:
                return
            inst = self.o.instellingen_van(kind.id)
            heeft_pin = bool(self.o.pincode(kind.id))
            items = [("Naam", kind.naam),
                     ("Leerjaar en niveau", self.leerjaar_waarde(kind, inst)),
                     ("Weergave", "tekens, muis, avatar, klokvenster, timer …"),
                     ("Aanpassingen bij een toets", AP.lees(inst.aanpassing).tekst),
                     ("Pincode bij het starten", "ja" if heeft_pin else "nee"),
                     ("Stoppen op slot", "ja: start meteen bij dit kind" if stopslot.heeft_slot(self.o, kind.id)
                      else "nee"),
                     ("Gemengd oefenen", gemengd_waarde(inst)),
                     ("Dagdoel en winkel", self.dagdoel_waarde(inst)),
                     ("Gegevens exporteren", "alle antwoorden (CSV + JSON)"),
                     ("Alles van dit kind wissen", "")]
            if not melding and inst.moeilijk:  # de eerste start: wat het kind zelf moeilijk vindt
                labels = {d.id: curriculum.domein_naam(d) for d in curriculum.domeinen()}
                melding = f"{kind.naam} vindt moeilijk: " + ", ".join(labels.get(t, t) for t in inst.moeilijk)
            sel = self.lijst(kr + [kind.naam], f"Instellingen van {kind.naam}", items, sel, melding)
            melding = ""
            if sel is None:
                return
            if sel == 0:
                naam = self.s.invoer(kr + [kind.naam], "Nieuwe naam:", kind.naam)
                if naam and naam.lower() != kind.naam.lower() and \
                        naam.lower() in {k.naam.lower() for k in self.o.kinderen()}:
                    melding = f"Er is al een kind dat {naam} heet."
                elif naam:
                    inst.naam = naam
                    self.o.bewaar_instellingen(kind.id, inst)
            elif sel == 1:
                self.leerjaar_en_niveau(kr + [kind.naam], kind)
            elif sel == 2:
                self.weergave(kr + [kind.naam], kind)
            elif sel == 3:
                def bewaar(nieuw, inst=inst, kind=kind):
                    inst.aanpassing = nieuw.data()
                    self.o.bewaar_instellingen(kind.id, inst)
                kies_aanpassing(self.app, kr + [kind.naam, "Aanpassingen"], kind.naam, AP.lees(inst.aanpassing), bewaar)
            elif sel == 4:
                melding = self.pincode(kr + [kind.naam], kind, heeft_pin)
            elif sel == 5:
                melding = self.stoppen_op_slot(kr + [kind.naam], kind)
            elif sel == 6:
                melding = self.gemengd_oefenen(kr + [kind.naam], kind)
            elif sel == 7:
                self.dagdoel_en_winkel(kr + [kind.naam], kind)
            elif sel == 8:
                melding = self.exporteer_alles(kind)
            elif sel == 9:
                if self.wissen(kr + [kind.naam], kind):
                    return
            self.app.herlaad_kind()

    # ---- dagdoel en winkel (kern/regelmaat.py, 1.4.0) ------------------------------------------

    @staticmethod
    def dagdoel_waarde(inst):
        uit = f"{inst.dagdoel} minuten per dag" if inst.dagdoel else "geen dagdoel"
        winkel = {instellingen.WINKEL_NA_DOEL: " · winkel daarna open" if inst.dagdoel else "",
                  instellingen.WINKEL_DICHT: " · winkel dicht"}
        return uit + winkel.get(inst.winkel, "")

    def dagdoel_en_winkel(self, kr, kind):
        """Hoeveel minuten per dag, of de winkel daarop wacht, en wat er gebeurt bij een foute som in de winkel."""
        kr = kr + ["Dagdoel en winkel"]
        uitleg = [f"Dagdoel gehaald = {regelmaat.PUNTEN_DAG} punten, {regelmaat.DAGEN_PER_WEEK} dagen in een week = nog eens "
                  f"{regelmaat.PUNTEN_WEEK}. Wegblijven kost niets.",
                  "Enkel de tijd van de antwoorden telt, hoogstens 3 minuten per vraag.",
                  "De winkel en de kast samen, per dag. Een aankoop mag altijd af; de punten blijven staan.",
                  "Wat er gebeurt als je kind 2 keer een foute som maakt bij het kopen."]
        sel = 0
        while True:
            inst = self.o.instellingen_van(kind.id)
            items = [("Dagdoel", regelmaat.keuze_tekst(inst.dagdoel)),
                     ("De winkel", instellingen.WINKEL[inst.winkel]),
                     ("Tijd in de winkel en de kast", winkeltijd.keuze_tekst(inst.winkeltijd)),
                     ("Winkel: 2x een foute som", STRAFFEN[inst.winkel_straf])]
            sel = self.lijst(kr, f"Dagdoel en winkel van {kind.naam}", items, sel, uitleg[0 if sel is None else sel])
            if sel is None:
                return
            if sel == 0:
                k = self.s.menu(kr, "Hoeveel minuten per dag?", [(regelmaat.keuze_tekst(m), "") for m in regelmaat.KEUZES],
                                start=regelmaat.KEUZES.index(inst.dagdoel), info=[uitleg[1]])
                if k is not None:
                    regelmaat.zet_doel(inst, regelmaat.KEUZES[k])
            elif sel == 1:
                inst.winkel = volgende(instellingen.WINKEL, inst.winkel)
            elif sel == 2:
                k = self.s.menu(kr, "Hoelang mag je kind in de winkel en de kast blijven?",
                                [(winkeltijd.keuze_tekst(m), "") for m in winkeltijd.KEUZES],
                                start=winkeltijd.KEUZES.index(inst.winkeltijd), info=[uitleg[2]])
                if k is not None:
                    inst.winkeltijd = winkeltijd.KEUZES[k]
            else:
                inst.winkel_straf = volgende(STRAFFEN, inst.winkel_straf)
            self.o.bewaar_instellingen(kind.id, inst)

    # ---- leerjaar en niveau (stap 3, kern/voorstel.py) -----------------------------------------

    def leerjaar_waarde(self, kind, inst):
        """De waarde naast "Leerjaar en niveau": het leerjaar, een eigen leerjaar per vak, het aantal voorstellen."""
        uit = leerjaren.NAMEN[inst.leerjaar]
        if inst.leerjaar_vak:
            uit += " · eigen per vak"
        n = sum(map(len, self.app.voorstellen(kind, inst)))
        return uit + (f" · {n} voorstel" + ("len" if n != 1 else "") if n else "")

    def leerjaar_en_niveau(self, kr, kind):
        """Het leerjaar (voor alles en per vak), het niveau per domein, en de voorstellen van het programma: één
        keuze past een voorstel aan. Nooit vanzelf; het kind kiest het niveau nog altijd zelf bij "Hoe moeilijk?"."""
        kr = kr + ["Leerjaar en niveau"]
        sel, melding = 0, "Een voorstel komt uit de antwoorden van de laatste 60 dagen. Enter = aanpassen."
        while True:
            inst = self.o.instellingen_van(kind.id)
            niv, jr = self.app.voorstellen(kind, inst)
            voorstellen = (jr + niv)[:4]   # samen hoogstens 10 regels
            items = [("Leerjaar (alle vakken)", leerjaren.NAMEN[inst.leerjaar])]
            items += [(f"Leerjaar {v.label}", leerjaren.NAMEN[inst.leerjaar_vak[v.id]] if v.id in inst.leerjaar_vak
                       else "zoals hierboven") for v in curriculum.VAKKEN]
            items.append(("Niveau per domein", f"{len(inst.niveaus)} klaargezet" if inst.niveaus
                          else "overal Normaal"))
            items.append(("Nog niet geleerd in de klas", self.niet_geleerd_waarde(inst)))
            for v in voorstellen:
                if isinstance(v, VS.Jaar):
                    hoger = leerjaren.LEERJAREN.index(v.naar) > leerjaren.LEERJAREN.index(v.van)
                    items.append((f"→ {v.label}"[:28], f"naar {leerjaren.NAMEN[v.naar]} ({v.eens}/{v.domeinen} "
                                  + ("beheerst)" if hoger else "oefenen)")))
                else:
                    items.append((f"→ {v.label}"[:28], f"{leerjaren.NIVEAUS[v.van][0]} → "
                                  f"{leerjaren.NIVEAUS[v.naar][0]} ({round(v.deel * 100)} % van {v.aantal})"))
            sel = self.lijst(kr, f"Leerjaar en niveau van {kind.naam}", items, min(sel, len(items) - 1), melding)
            melding = ""
            if sel is None:
                return
            vakken = len(curriculum.VAKKEN)
            if sel == 0:
                k = self.s.menu(kr, f"In welk leerjaar zit {kind.naam}?",
                                [(leerjaren.NAMEN[j], "") for j in leerjaren.LEERJAREN],
                                start=leerjaren.LEERJAREN.index(inst.leerjaar),
                                info=["De niveaus schuiven mee: Makkelijk = een jaar lager, "
                                      "Heel moeilijk = twee jaar hoger."])
                if k is not None:
                    melding = self._zet_leerjaar(kind, leerjaren.LEERJAREN[k])
            elif sel <= vakken:
                melding = self.leerjaar_vak(kr, kind, curriculum.VAKKEN[sel - 1])
            elif sel == vakken + 1:
                melding = self.niveau_per_domein(kr, kind)
            elif sel == vakken + 2:
                melding = self.niet_geleerd(kr, kind)
            else:
                melding = self.pas_aan(kind, voorstellen[sel - vakken - 3])

    @staticmethod
    def niet_geleerd_waarde(inst, onderwerpen=None):
        """Hoeveel onderwerpen (van deze) het kind nog niet leerde."""
        n = sum(1 for o in inst.niet_geleerd if onderwerpen is None or o in onderwerpen)
        return f"{n} onderwerp" + ("en" if n != 1 else "") if n else "niets aangevinkt"

    def niet_geleerd(self, kr, kind):
        """Wat het kind nog niet leerde (kern/niet_geleerd.py), per onderwerp: het programma vraagt het dan niet."""
        kr = kr + ["Nog niet geleerd"]
        inst = self.o.instellingen_van(kind.id)
        per_vak = [(v, self.onderwerpen_van(v)) for v in curriculum.VAKKEN]
        k = self.s.menu(kr, "Welk vak?", [(v.label, self.niet_geleerd_waarde(inst, {o.id for _, o in lijst}))
                                          for v, lijst in per_vak],
                        info=[f"Wat {kind.naam} nog niet leerde, komt niet in Voor jou, Herhalen of de instaptoets.",
                              "Het menu blijft open."])
        if k is None:
            return ""
        vak, lijst = per_vak[k]
        aan = self.vink_onderwerpen(kr + [vak.label], f"{vak.label}: wat heeft {kind.naam} nog niet geleerd in de klas?",
                                    lijst, inst.niet_geleerd)
        if aan is None:
            return "Er is niets veranderd."
        inst.niet_geleerd = NG.zet(inst.niet_geleerd, aan, [o.id for _, o in lijst if o.id not in aan])
        inst.niet_geleerd_klaar = True   # ouder/leraar zei het al: het kind krijgt de vraag niet meer
        self.o.bewaar_instellingen(kind.id, inst)
        self.app.herlaad_kind()
        return f"✔ {vak.label}: {self.niet_geleerd_waarde(inst, {o.id for _, o in lijst})} nog niet geleerd."

    def leerjaar_vak(self, kr, kind, vak):
        inst = self.o.instellingen_van(kind.id)
        opties = [("Zoals het kind", leerjaren.NAMEN[inst.leerjaar])] + [(leerjaren.NAMEN[j], "")
                                                                          for j in leerjaren.LEERJAREN]
        nu = inst.leerjaar_vak.get(vak.id)
        k = self.s.menu(kr + [vak.label], f"Leerjaar voor {vak.label}?", opties,
                        start=leerjaren.LEERJAREN.index(nu) + 1 if nu else 0,
                        info=[f"Bv. een kind dat {vak.label} al vlot kan, oefent een jaar hoger."])
        if k is None:
            return ""
        return self._zet_jaar(kind, vak.id, vak.label, leerjaren.LEERJAREN[k - 1] if k else None)

    def _zet_leerjaar(self, kind, jaar):
        """Het leerjaar van het kind. De niveaus van de vakken die dat leerjaar volgen, gaan terug naar Normaal."""
        inst = self.o.instellingen_van(kind.id)
        if jaar == inst.leerjaar:
            return ""
        inst.leerjaar = jaar
        doms = {d.id for v, d, _ in curriculum.gemengd_themas() if v.id not in inst.leerjaar_vak}
        terug = [t for t in inst.niveaus if t in doms]
        for t in terug:
            del inst.niveaus[t]
        self.o.bewaar_instellingen(kind.id, inst)
        self.app.herlaad_kind()
        return (f"✔ {kind.naam}: {leerjaren.NAMEN[jaar]}."
                + (" De klaargezette niveaus staan weer op Normaal." if terug else ""))

    def _zet_jaar(self, kind, vak_id, label, jaar):
        """Een eigen leerjaar voor een vak (None = zoals het kind). De niveaus van dat vak gaan terug naar Normaal:
        ze waren gekozen tegenover het oude leerjaar."""
        inst = self.o.instellingen_van(kind.id)
        if jaar is None or jaar == inst.leerjaar:
            inst.leerjaar_vak.pop(vak_id, None)
        else:
            inst.leerjaar_vak[vak_id] = jaar
        doms = {d.id for v, d, _ in curriculum.gemengd_themas() if v.id == vak_id}
        terug = [t for t in inst.niveaus if t in doms]
        for t in terug:
            del inst.niveaus[t]
        self.o.bewaar_instellingen(kind.id, inst)
        self.app.herlaad_kind()
        return (f"✔ {label}: {leerjaren.NAMEN[inst.leerjaar_voor(vak_id)]}."
                + (" De niveaus van dit vak staan weer op Normaal." if terug else ""))

    def niveau_per_domein(self, kr, kind):
        """Eerst het vak, dan het domein, dan het niveau (elk menu hoogstens 10 keuzes)."""
        gt = curriculum.gemengd_themas()
        k = self.s.menu(kr + ["Niveau"], "Welk vak?", [(v.label, "") for v in curriculum.VAKKEN])
        if k is None:
            return ""
        vak = curriculum.VAKKEN[k]
        doms = [d for v, d, _ in gt if v is vak][:10]
        inst = self.o.instellingen_van(kind.id)
        k = self.s.menu(kr + ["Niveau", vak.label], "Welk domein?",
                        [(d.label, leerjaren.NIVEAUS[VS.niveau_van(inst.niveaus, d.id)][0]) for d in doms])
        if k is None:
            return ""
        d = doms[k]
        jaar = inst.leerjaar_voor(vak.id)
        k = self.s.menu(kr + ["Niveau", vak.label, d.label], f"Welk niveau voor {d.label}?",
                        [(n, leerjaren.NAMEN[leerjaren.leerjaar_voor_niveau(jaar, i)])
                         for i, (n, _) in enumerate(leerjaren.NIVEAUS)],
                        start=VS.niveau_van(inst.niveaus, d.id),
                        info=["Dit niveau staat klaar bij \"Hoe moeilijk?\"; het kind kan nog altijd zelf kiezen."])
        if k is None:
            return ""
        return self._zet_niveau(kind, d.id, d.label, k)

    def _zet_niveau(self, kind, thema, label, niveau):
        inst = self.o.instellingen_van(kind.id)
        if niveau == VS.NORMAAL:
            inst.niveaus.pop(thema, None)
        else:
            inst.niveaus[thema] = niveau
        self.o.bewaar_instellingen(kind.id, inst)
        self.app.herlaad_kind()
        return f"✔ {label}: {leerjaren.NIVEAUS[niveau][0]} staat klaar."

    def pas_aan(self, kind, v):
        """Een voorstel van het programma aanpassen (één keuze)."""
        if isinstance(v, VS.Jaar):
            return self._zet_jaar(kind, v.vak, v.label, v.naar)
        return self._zet_niveau(kind, v.thema, v.label, v.naar)

    def gemengd_oefenen(self, kr, kind):
        """Wie kiest de thema's van Gemengd oefenen: het kind, vast (de ouder), of één keer (de volgende reeks)."""
        from .gemengd import themas
        inst = self.o.instellingen_van(kind.id)
        stand, gekozen = reeks.ouder_keuze(inst)
        standen = list(reeks.STANDEN)
        k = self.s.menu(kr + ["Gemengd oefenen"], f"Wie kiest de thema's van Gemengd oefenen voor {kind.naam}?", [
            ("Het kind kiest", "standaard: het kind vinkt de thema's zelf aan"),
            ("Vast", "altijd de thema's die jij kiest"),
            ("Eén keer", "alleen de volgende reeks, daarna kiest het kind weer")], start=standen.index(stand))
        if k is None:
            return ""
        if standen[k] == reeks.KIND:
            inst.gemengd_ouder = {"stand": reeks.KIND, "themas": []}
            self.o.bewaar_instellingen(kind.id, inst)
            return f"{kind.naam} kiest de thema's zelf."
        items, koppen, namen, _ = themas()
        geen = NG.hele_domeinen(inst.niet_geleerd, curriculum.te_leren())
        lijst = [(t, label, "nog niet geleerd in de klas: komt pas later" if t in geen else "") for t, label in items]
        vink = self.s.afvink(kr + ["Gemengd oefenen"], f"Welke thema's oefent {kind.naam}?", lijst,
                             gekozen or [t for t, _ in items], koppen, ok="kiezen", leeg="Kies minstens één thema.")
        if vink is None:
            return "Er is niets veranderd."
        inst.gemengd_ouder = {"stand": standen[k], "themas": vink}
        self.o.bewaar_instellingen(kind.id, inst)
        wanneer = "Elke keer" if standen[k] == reeks.VAST else "De volgende keer"
        return f"{wanneer} oefent {kind.naam}: {namen_tekst(namen, vink)}."

    def weergave(self, kr, kind):
        """Hoe het programma eruitziet voor dit kind (vroeger Opties bij het kind). Elke keuze wordt meteen bewaard
        en geldt meteen als dit kind het actieve is; een startargument (--ascii …) gaat voor zolang het programma loopt."""
        kr = kr + ["Weergave"]
        sel = 0
        melding = "Een startargument (bv. --ascii) gaat voor zolang het programma loopt."
        while True:
            inst = self.o.instellingen_van(kind.id)
            items = [("Eenvoudige tekens", {None: "automatisch", True: "aan (ASCII)", False: "uit"}[inst.ascii]),
                     ("Muis", "aan" if inst.muis else "uit"),
                     ("Typrichting in tabellen", "→ naar rechts" if inst.typrichting == 1 else "← naar links"),
                     ("Avatar", "aan" if inst.avatar else "uit"),
                     ("Animaties", "aan" if inst.animaties else "uit"),
                     ("Klok in een eigen venster", "aan" if inst.klokvenster else "uit (de klok in de terminal)"),
                     ("Plaatswaarden bij cijferen", "aan (E T H … boven de kolommen)" if inst.plaatswaarden else
                      "uit (het kind zet ze aan met p)"),
                     ("Timer zichtbaar voor het kind", "ja" if inst.timer_zichtbaar else "nee (alleen in rapport)"),
                     ("Leerstof naast een vraag", "altijd helemaal open" if inst.leerstof_open else
                      "gaat stap voor stap dicht als het goed gaat"),
                     ("Dagboek", "aan (elke oefendag een bladzijde)" if inst.dagboek else "uit")]
            sel = self.lijst(kr, f"Weergave voor {kind.naam}", items, sel, melding)
            if sel is None:
                return
            if sel == 0:
                inst.ascii = {None: True, True: False, False: None}[inst.ascii]
            elif sel == 1:
                inst.muis = not inst.muis
            elif sel == 2:
                inst.typrichting = -inst.typrichting
            elif sel == 3:
                inst.avatar = not inst.avatar
            elif sel == 4:
                inst.animaties = not inst.animaties
            elif sel == 5:
                inst.klokvenster = not inst.klokvenster
            elif sel == 6:
                inst.plaatswaarden = not inst.plaatswaarden
            elif sel == 7:
                inst.timer_zichtbaar = not inst.timer_zichtbaar
            elif sel == 8:
                inst.leerstof_open = not inst.leerstof_open
            elif sel == 9:
                inst.dagboek = not inst.dagboek
            self.o.bewaar_instellingen(kind.id, inst)
            self.app.herlaad_kind()

    def pincode(self, kr, kind, heeft_pin):
        if heeft_pin:
            k = self.s.menu(kr, "Pincode", [("Nieuwe pincode", ""), ("Pincode weghalen", "")])
            if k is None:
                return ""
            if k == 1:
                self.o.zet_pincode(kind.id, None)
                return "De pincode is weggehaald."
        pin = self.s.invoer(kr, f"Nieuwe pincode voor {kind.naam} (4 cijfers):", verborgen=True, max_lengte=4,
                            cijfers=True)
        if pin is None:
            return ""
        if len(pin) != 4:
            return "Een pincode heeft precies 4 cijfers. Er is niets veranderd."
        nog = self.s.invoer(kr, "Typ de pincode nog eens:", verborgen=True, max_lengte=4, cijfers=True)
        if nog != pin:
            return "De twee pincodes waren niet gelijk. Er is niets veranderd."
        self.o.zet_pincode(kind.id, wachtwoord.maak(pin, PIN_ITERATIES))
        return f"{kind.naam} moet nu bij het starten de pincode typen."

    def stoppen_op_slot(self, kr, kind):
        """Aan of uit. Aanzetten zonder ouderpin vraagt eerst een ouderpin (zonder pin geldt geen slot)."""
        if stopslot.heeft_slot(self.o, kind.id):
            stopslot.zet_slot(self.o, kind.id, False)
            return f"Stoppen staat niet meer op slot. {kind.naam} kan weer gewoon stoppen."
        if not self.o.ouder_pin():
            self.melding("Pin ouder/leraar", ["Om Stoppen op slot te zetten, kies je eerst een pin voor ouder/leraar (4 cijfers).",
                                      "Daarmee kan je kind later stoppen."])
            if not self.nieuwe_ouderpin(kr):
                return "Er is niets veranderd: er is geen pin voor ouder/leraar."
        stopslot.zet_slot(self.o, kind.id, True)
        return f"Bij de volgende start opent {HOOFD} meteen bij {kind.naam}. Stoppen kan alleen met de pin van ouder/leraar."

    def exporteer_alles(self, kind):
        if not self.mag_bewaren("Exporteren"):
            return ""
        try:
            r = rapporten.maak_rapport(self.o, kind, rapporten.Periode(date(2000, 1, 1), klok.nu().date(), "alles"))
            csv_pad, _ = rapporten.exporteer(r, documenten_map(), curriculum.indeling())
            json_pad = rapporten.exporteer_alles(self.o, kind, documenten_map())
        except OSError as e:
            return f"Exporteren lukte niet: {e}"
        self.melding("Exporteren", ["✔ Alle gegevens zijn opgeslagen:", "", f"  {csv_pad}", f"  {json_pad}"])
        return ""

    def wissen(self, kr, kind):
        naam = self.s.invoer(kr, f"Typ '{kind.naam}' om ALLES van dit kind te wissen:", max_lengte=20,
                             uitleg=["Dit wist het account, de instellingen, alle antwoorden en opmerkingen, ook uit de reservekopieën.",
                                     "Dat kan niet ongedaan gemaakt worden. Exporteer eerst als je iets wil bewaren."])
        if naam != kind.naam:
            if naam is not None:
                self.melding("Wissen", ["De naam klopte niet. Er is niets gewist."])
            return False
        blijft = self.o.verwijder_kind(kind.id)
        if blijft is None:
            self.s.niet_bewaard(KR + ["Wissen"])
            return False
        regels = [f"✔ Alle gegevens van {kind.naam} zijn gewist."]
        if not foutlog.wis(kind.naam):
            blijft.append(foutlog.pad())
        if oud := instellingen.wis_oud(kind.naam):
            blijft.append(oud)
        if blijft:
            regels += ["", "✘ Alleen in deze bestanden kan nog iets staan. Je mag ze zelf wissen:", *(f"  {p}" for p in blijft)]
        if self.app.gebruik.kind == kind.id:
            self.app.gebruik.kind = None
        if not feedback.wis(kind.naam):
            regels += ["", "✘ Alleen zijn oude opmerkingen niet. Je mag dit bestand zelf wissen:", f"  {feedback.pad()}"]
        if not GL.wis(kind.id):
            regels += ["", "✘ Alleen in het gebruikslog lukte dat niet. Je mag dit bestand zelf wissen:", f"  {GL.pad()}"]
        self.melding("Wissen", regels)
        return True
