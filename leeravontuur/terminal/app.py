"""De terminal-app: startscherm en hoofdmenu (de vakken komen uit het leerplan: terminal/curriculum)."""

import curses
import json
import os
import signal
import time
from contextlib import contextmanager
from dataclasses import replace
from datetime import timedelta

from .. import LICENTIE, MAILADRES, MAKER, MOTTO, ONDERTITEL, VERSIE, WEBADRES
from .. import NAAM as HOOFD
from ..kern import badges, dagboek, feedback, foutlog, herhaling, klok, leerjaren, licentie, reeks, regelmaat, schermmaat, stopslot
from ..kern import gebruikslog as GL
from ..kern import instaptoets as IT
from ..kern import niet_geleerd as NG
from ..kern import voor_jou as VJ
from ..kern import voorstel as VS
from ..kern.getal import met_eenheid
from ..kern.instellingen import Instellingen
from ..kern.frans import uit_het_hoofd as UH
from ..kern.sessie import Sessie
from ..kern.toetsen import toezicht
from .scherm import ENTER, ENTER_TOETS, ESC, NIETS, Scherm, TerugNaar, Vergrendeld
from ..kern.wiskunde import eenheden as E
from . import curriculum as CU
from . import avatar, navigatie, thema, titelbeeld, vak
from .oefenaar import Oefenaar, vorm_naam
from .schermen import eenheden as EH
from .schermen.demo import NIETS_BEWAARD, zonder_licentie
from .schermen.demo import begin as demo_begin
from .schermen.kinderen import kies_kind
from .schermen import instaptoets as IS
from .schermen.instaptoets import aanbieden as instap_aanbieden
from .schermen.onboarding import eerste_vragen, intussen_geleerd, vraag_geleerd, vraag_moeilijk
from .schermen import reeksen as RS
from .schermen.toetsverslag import nieuwe_resultaten
from .tekst import klein
from .venster import Klokvenster

# Ctrl-C (stoppen), Ctrl-\ (stoppen) en Ctrl-Z (stilzetten): niet zolang Stoppen op slot staat. Op Windows bestaat
# alleen SIGINT.
ONDERBREKERS = [getattr(signal, naam) for naam in ("SIGINT", "SIGQUIT", "SIGTSTP") if hasattr(signal, naam)]


@contextmanager
def zonder_onderbreken(aan=True):
    """Zolang aan: de toetsen die het programma onderbreken doen niets. Daarna weer zoals ervoor."""
    oud = {}
    if aan:
        for sig in ONDERBREKERS:
            try:
                oud[sig] = signal.signal(sig, signal.SIG_IGN)
            except (ValueError, OSError):  # niet in de hoofdthread, of niet toegelaten: dan gewoon zonder
                pass
    try:
        yield
    finally:
        for sig, handler in oud.items():
            try:
                signal.signal(sig, handler if handler is not None else signal.SIG_DFL)
            except (ValueError, OSError):
                pass


class App:
    def __init__(self, win, opslag, voorrang=None, kleuren=True, demo=False):
        """voorrang = instellingen uit de argumenten bij het starten (bv. {"thema": "contrast"}). demo = alles open, maar niets
        bewaard (kern/demo.py: opslag zit dan in het geheugen)."""
        self.opslag, self.demo = opslag, demo
        self.voorrang = dict(voorrang or {})
        self.kind = None
        laatste = opslag.kind(opslag.algemeen("laatste_kind") or "")
        self.basis = opslag.instellingen_van(laatste.id) if laatste else Instellingen()
        self.inst = replace(self.basis, **self.voorrang)
        self.s = Scherm(win, self.inst, kleuren)
        self.s.melder = self.melden  # F12 overal
        self.s.opslag = opslag
        self.gebruik = GL.Log()  # het gebruikslog (kern/gebruikslog.py): lokaal, zonder namen of scores
        self.s.bij_toets = self.gebruik.bezig
        self.zet_klokvenster()
        self.ververs_licentie()

    # ---- de licentie (kern/licentie.py; uitgeschakeld = alles open) ----------------

    def ververs_licentie(self):
        self.lic = licentie.status(self.opslag)

    def aan_de_beurt(self):
        """De herhaalvragen van vandaag."""
        return herhaling.aan_de_beurt(self.opslag, self.kind.id, self.niet_geleerd())

    def toets_dicht(self):
        """De menu-ids van de onderwerpen in een toets die nog niet af is: dicht, net als Leerstof (kern/toetsen/toezicht.py)."""
        if not self.kind:
            return set()
        return {o.id for v, menu in toezicht.onderbroken(self.opslag, self.kind.id)
                for o in ([CU.zoek(menu)] if menu and CU.zoek(menu) else CU.van_opslag(v))}

    def dichte_vaardigheden(self):
        return {i for menu in self.toets_dicht() for i in CU.zoek(menu).opslag}

    def nog_een_toets(self, kr):
        self.s.lezer(kr, [("Je toets is nog niet klaar.", "bold"), ("Vraag je ouder of leraar om verder te doen.", "")],
                     [("Enter", "terug", ("ok",))], {k: None for k in (*ENTER, ESC, ("ok",))})

    def leerstof(self):
        kr = [HOOFD, "Leerstof"]
        self.nog_een_toets(kr) if self.toets_dicht() else navigatie.spiekbrieven(self, kr)

    def niet_geleerd(self):
        """De bewaarde ids die het programma niet vraagt: wat het kind nog niet leerde in de klas (kern/niet_geleerd.py), en wat in
        een toets zit die nog niet af is."""
        niet = {**self.inst.niet_geleerd, **dict.fromkeys(self.toets_dicht(), "")}
        return NG.bewaarde_ids(niet, [(o.id, o.opslag) for o in CU.onderwerpen()]) if niet else set()

    def geleerd(self):
        """De thema's van het leerplan (curriculum.gemengd_themas) zonder wat het kind nog niet leerde."""
        return NG.zonder(CU.gemengd_themas(), self.niet_geleerd())

    def bewaar_velden(self, **velden):
        """Deze instellingen van het kind veranderen en bewaren."""
        self.inst = self.s.inst = replace(self.inst, **velden)
        self.bewaar()

    # ---- het actieve kind ------------------------------------------------------

    def activeer(self, kind):
        self.kind = kind
        self.basis = self.opslag.instellingen_van(kind.id)
        self.inst = replace(self.basis, **self.voorrang)
        self.s.inst = self.inst
        self.s.pas_toe()
        self.zet_klokvenster()
        UH.zet_eigen(self.inst.eigen_titel, self.inst.eigen_tekst)   # Frans › Van buiten leren › Mijn eigen tekst
        if not self.opslag.is_gast(kind.id):
            self.opslag.zet_algemeen("laatste_kind", kind.id)
        self.ververs_status()

    def zet_klokvenster(self, aan=None):
        """Het klokvenster (terminal/venster.py) volgens de instelling: aan, of uit (en het proces stoppen).
        Niet met LEERAVONTUUR_KLOKVENSTER=0 (bv. de schermafdrukken); bij de tests (NepScherm) zet de test het zelf."""
        if getattr(self.s.win, "nep", False) and aan is None:
            return
        if aan is None:
            aan = self.inst.klokvenster and os.environ.get("LEERAVONTUUR_KLOKVENSTER", "1") != "0"
        if aan and self.s.klokvenster is None:
            try:
                plek = json.loads(self.opslag.algemeen("klokvenster_plek") or "null")
            except ValueError:
                plek = None
            self.s.klokvenster = Klokvenster(plek, lambda p: self.opslag.zet_algemeen("klokvenster_plek", json.dumps(p)))
        elif not aan and self.s.klokvenster is not None:
            self.s.klokvenster.stop()
            self.s.klokvenster = None

    def herlaad_kind(self):
        """Na wijzigingen in het ouderdeel: het actieve kind opnieuw laden (of loslaten als het gewist is)."""
        if self.kind is None:
            return
        kind = self.opslag.kind(self.kind.id)
        if kind is None:
            self.kind = None
            self.s.status = self.s.status_kort = ""
        else:
            self.activeer(kind)

    def vandaag(self):
        """(aantal, juist) van vandaag voor het actieve kind."""
        return self.opslag.telling(self.kind.id, klok.dag()) if self.kind else (0, 0)

    def ververs_status(self):
        n, j = self.vandaag()
        self.s.status = f"Vandaag: {j}/{n} juist" if n else ""
        self.s.status_kort = f"{j}/{n} juist" if n else ""

    def bewaar(self):
        """Bewaart de instellingen van het kind. Wat enkel via een startargument geldt, wordt niet bewaard."""
        if not self.kind:
            return
        te_bewaren = replace(self.inst)
        for veld, waarde in list(self.voorrang.items()):
            if getattr(self.inst, veld) == waarde:
                setattr(te_bewaren, veld, getattr(self.basis, veld))
            else:
                del self.voorrang[veld]  # zelf aangepast (bv. Schermkleuren): vanaf nu gewoon bewaren
        self.opslag.bewaar_instellingen(self.kind.id, te_bewaren)
        self.basis = te_bewaren
        self.kind = self.opslag.kind(self.kind.id) or self.kind

    def avatar_config(self):
        from ..kern import avatar as A
        return A.geldig(self.opslag.avatar(self.kind.id) if self.kind else None)

    def onthoud_oefening(self, data):
        """Voor 'Verder waar je was'."""
        self.opslag.zet_algemeen(f"laatste_oefening:{self.kind.id}", json.dumps(data, ensure_ascii=False))

    def oefening_af(self, af=True):
        """De vorige oefening (voor Verder) is af (een reeks tot het resultaat) of nog bezig/vrij oefenen."""
        data = self.laatste_oefening()
        if isinstance(data, dict) and bool(data.get("af")) != af:
            data["af"] = af
            self.onthoud_oefening(data)

    def laatste_oefening(self):
        try:
            return json.loads(self.opslag.algemeen(f"laatste_oefening:{self.kind.id}") or "null")
        except ValueError:
            return None

    def sessie(self, modus, vaardigheid, leerjaar, punten=True, pot=None):
        return Sessie(self.opslag, self.kind.id, modus, vaardigheid, leerjaar, na_antwoord=self.ververs_status,
                      eigen_leerjaar=self.leerjaar_voor(vaardigheid), punten=punten, pot=pot)

    # ---- schermen ------------------------------------------------------------

    def start(self, ouder=False, toets=None):
        """Speelt tot het programma sluit. toets = de deur naar de toetsen in plaats van het oefenen ("" of een ID). Geeft True als er zonder licentie voor de demo gekozen werd: wie dit aanroept, begint
        dan opnieuw met een lege opslag in het geheugen (__main__.speel)."""
        if not self.demo and not self.lic.geldig:
            self.venster_maat()
            if zonder_licentie(self):
                return True
        # Stoppen op slot (de ouder koos het kind al): meteen naar dat kind, zonder titelscherm of "Wie ben jij?"
        vast = None if ouder or toets is not None else stopslot.vergrendeld_kind(self.opslag)
        if vast is None:
            self.venster_maat()
        if vast is None and toets is None:
            self.startscherm()
        if self.opslag.probleem:  # bv. een teruggezette reservekopie: meteen zeggen, niet pas in het hoofdmenu
            self.voor_het_menu(lambda app: app.s.lezer(
                [HOOFD, "Let op"], [("! " + self.opslag.probleem, "accent")],
                [("Enter", "verder", ("ok",))], {k: None for k in (*ENTER, ESC, ("ok",))}))
        if self.demo:
            self.voor_het_menu(demo_begin)
        if toets is not None:
            from .schermen.toetsdeur import open_deur
            self.voor_het_menu(lambda app: open_deur(app, toets))
            return False
        if ouder:
            from .schermen.ouder import Ouderdeel
            Ouderdeel(self).open()
            return False
        while True:  # titelscherm → Wie ben jij? → hoofdmenu; Stoppen = terug naar het titelscherm
            kind, vast = vast or kies_kind(self), None
            if kind is not None:
                self.activeer(kind)
                try:
                    self.log_kind()
                    self.voor_het_menu(eerste_vragen)  # één keer: "Wat heb je nog niet geleerd?" en "Wat vind je moeilijk?"
                    self.voor_het_menu(intussen_geleerd)  # om de 4 weken: wat het nog niet leerde
                    self.voor_het_menu(nieuwe_resultaten)  # een toets die de leraar vrijgaf
                    self.voor_het_menu(instap_aanbieden)  # daarna één keer de instaptoets (vrijwillig)
                    with zonder_onderbreken(stopslot.heeft_slot(self.opslag, kind.id)):
                        self.hoofdmenu()
                finally:
                    self.gebruik.einde()
            self.startscherm()  # Esc op het titelscherm sluit het programma

    def log_kind(self):
        """Het gebruikslog begint een sessie voor dit kind."""
        self.gebruik.begin(self.kind.id)

    def gelogd(self, id_, actie):
        """actie, maar eerst het geopende onderwerp in het gebruikslog (▶ Verder gaat niet langs navigatie.start)."""
        def doe():
            self.gebruik.onderwerp(id_)
            return actie()
        return doe

    def voor_het_menu(self, stap):
        """Een scherm vóór het hoofdmenu (stap(app)), met hetzelfde vangnet als het hoofdmenu: een klik op de
        broodkruimel gaat gewoon verder naar het menu, en een fout sluit het programma niet af."""
        try:
            stap(self)
        except TerugNaar:
            pass
        except (SystemExit, KeyboardInterrupt, Vergrendeld):
            raise
        except Exception as e:  # vangnet
            self.oeps(e)

    def venster_maat(self):
        """Het scherm Venster (werk/afgewerkt/schermgrootte.md): alleen bij het opstarten en alleen onder de beste maat. Toont de
        grootte van nu (live, terwijl het kind de rand sleept) en wat elke maat betekent; Enter = verder. Onder de
        kleinste maat kan je niet verder: zodra het venster groot genoeg is, gaat het vanzelf."""
        s = self.s
        if getattr(s.win, "nep", False) and not getattr(s.win, "schermmaat", False):
            return  # de schermtests spelen op de kleinste maat en zien dit scherm niet
        h, w = s.maat()
        if schermmaat.is_beste(w, h):
            return
        begon_te_klein = not schermmaat.is_genoeg(w, h)
        while True:
            s.cursor(False)
            h, w = s.maat()
            genoeg = schermmaat.is_genoeg(w, h)
            if begon_te_klein and genoeg:
                return
            goed = schermmaat.is_beste(w, h)
            s.nieuw([HOOFD, schermmaat.TITEL],
                    [*([("Enter", schermmaat.VERDER if goed else schermmaat.TOCH_VERDER, ENTER_TOETS)] if genoeg else []),
                     ("Esc", schermmaat.STOPPEN, ESC)], kader=False)
            regels = schermmaat.regels(w, h)
            breedte = max(len(tekst) for tekst, _ in regels)
            x, y = max(0, (w - breedte) // 2), max(1, (h - len(regels)) // 2 - 1)
            for i, (tekst, rol) in enumerate(regels):
                s.put(y + i, x, tekst, rol)
            k = s.toets()
            if k in ENTER and genoeg:
                return
            if k == ESC:
                raise SystemExit
            # een andere grootte (KEY_RESIZE) of een andere toets: opnieuw tekenen

    def startscherm(self):
        """Het titelscherm (terminal/titelbeeld.py): een landschap dat de klok volgt. Bij het openen komen de 7 mijlstenen er één voor één
        bij, en bij het vertrekken stapt de laars er in één keer over. Een toets slaat het eerste over; zonder Animaties
        (en in de schermtests) staat alles meteen stil op zijn plaats."""
        s, eerste = self.s, True
        while True:
            if s.te_klein():
                continue
            s.cursor(False)
            h, w = s.maat()
            kleur = avatar.kan_pixels(s) and thema.landschap_mogelijk()
            opties = dict(b=w, h=h - 1, m=titelbeeld.moment(klok.nu().hour), kleur=kleur, teksten=(MOTTO, ONDERTITEL, "rekenen · taal · Frans"),
                          klein=f"versie {VERSIE} · {MAKER} · {LICENTIE} · {WEBADRES}", vraag="Druk op een toets om te beginnen",
                          demo="Demo: alles is open, er wordt niets bewaard" if self.demo else "")
            beweegt = self.inst.animaties and not getattr(s.win, "nep", False)

            def toon(**stand):
                s.nieuw([HOOFD], [("Enter", "starten", ENTER_TOETS), ("Esc", "stoppen", ESC)], kader=False)
                if not kleur:
                    s.put(0, 0, " " * w)
                titelbeeld.teken(s, titelbeeld.beeld(**opties, **stand), kleur)
                s.meld_niet_bewaard()     # de titelbalk is weg, deze waarschuwing niet
                s.zones.voeg(1, 0, h - 2, w, ENTER_TOETS)
            k = NIETS
            for stenen in range(7 if beweegt and eerste else 0):
                toon(stenen=stenen)
                k = s.toets(120)
                if k != NIETS:
                    break
            eerste = False
            if k == NIETS:
                toon()
                k = s.toets()
            if k == curses.KEY_RESIZE:
                continue
            if k == ESC:
                raise SystemExit
            for stap in range(1, titelbeeld.VERTREK if beweegt else 1):
                toon(stap=stap)
                s.toets(80 if stap < titelbeeld.VERTREK - 1 else 250)   # wie nog eens drukt, kiest zo niet meteen iets op het volgende scherm
            return

    def hoofdmenu(self):
        while True:
            if self.kind is None:  # bv. gewist in het ouderdeel
                kind = kies_kind(self)
                if kind is None:
                    return
                self.activeer(kind)
                self.log_kind()
            try:
                naam = self.inst.naam
                info = []
                regelmaat.begin(self.opslag, self.kind.id, self.inst)
                from ..kern import winkel as W
                for item in W.lever_pakjes(self.opslag, self.kind.id):
                    info.append(f"Je pakje is aangekomen: {item.naam}! Kijk in je kast.")
                info += badges.melding(self.nieuwe_badges())
                if self.demo:
                    info.append(NIETS_BEWAARD)
                if self.opslag.probleem:
                    info.append(self.opslag.probleem)
                self.badge_balk = badges.balk(self.badges())
                te_herhalen = len(self.aan_de_beurt())
                # in groepen, zoals in een spel (de ontwikkelaar, 0.23): kopjes OEFENEN, VAKKEN en JIJ
                keuzes = [("▶ Verder", self.voorstel()[0], lambda: self.voorstel()[1]()),
                          ("★ Voor jou", self.voor_jou_uitleg(), self.voor_jou_menu),
                          (f"Herhalen ({te_herhalen})", "herhaalvragen en gemengd oefenen", self.herhalen)]
                koppen = {0: "OEFENEN", len(keuzes): "VAKKEN"}
                keuzes += [(v.label, v.uitleg, lambda v=v: navigatie.vak(self, v, [HOOFD])) for v in CU.VAKKEN]
                grijs = {len(keuzes) + i: f"{label} komt binnenkort." for i, (label, _) in enumerate(CU.BINNENKORT)}
                keuzes += [(label, uitleg, None) for label, uitleg in CU.BINNENKORT]
                keuzes.append(("Leerstof", "uitleg om terug te kijken",
                               self.leerstof))
                koppen[len(keuzes)] = "JIJ"
                keuzes += [("Mijn avatar", "kast, badges en schermkleuren", self.mijn_avatar),
                           ("Winkel", self.winkel_uitleg(), self.winkel)]
                koppen[len(keuzes)] = ""
                keuzes.append(("Stoppen", "terug naar het beginscherm", None))
                k = self.s.menu([HOOFD], f"Hallo{' ' + naam if naam else ''}! Wat wil je doen?",
                                [(label, uitleg) for label, uitleg, _ in keuzes], info=info,
                                onder="F12 (of Fn + F12) = zeg het ons, overal: leuk, moeilijk of kapot?",
                                extra=self.teken_hoofdmenu,
                                uitleg_tot=self.avatar_links(), koppen=koppen, grijs=grijs, esc="stoppen",
                                letters={"b": "badges", **({"d": "dagboek"} if self.inst.dagboek else {})})
                if k == "b":
                    self.mijn_badges([HOOFD, "Badges"])
                    continue
                if k == "d":
                    self.mijn_dagboek([HOOFD])
                    continue
                if k is None or keuzes[k][2] is None:  # Esc of Stoppen: naar het titelscherm
                    if stopslot.heeft_slot(self.opslag, self.kind.id) and not self.slotscherm():
                        continue  # op slot: terug naar het hoofdmenu
                    return
                keuzes[k][2]()
            except TerugNaar:
                continue
            except (SystemExit, KeyboardInterrupt, Vergrendeld):
                raise
            except Exception as e:  # vangnet: een fout in een scherm sluit het programma niet af
                self.oeps(e)

    def slotscherm(self):
        """Stoppen staat op slot: True als de ouder de ouderpin typt (Esc of 3 keer fout = False)."""
        vraag = "Stoppen staat op slot. Vraag je ouder of leraar."
        for _ in range(3):
            pin = self.s.invoer([HOOFD, "Stoppen"], vraag, verborgen=True, max_lengte=4, cijfers=True,
                                uitleg=["De pin van ouder/leraar (4 cijfers)."])
            if pin is None:
                return False
            if stopslot.pin_ok(self.opslag, pin):
                return True
            vraag = "Dat is niet de pin van ouder/leraar. Probeer nog eens:"
        return False

    def oeps(self, fout):
        """Een onverwachte fout: bewaren in fouten.log, het kind geruststellen en terug naar het menu.
        Drie fouten binnen een minuut: dan toch stoppen (geen eindeloze lus)."""
        if os.environ.get("LEERAVONTUUR_DEBUG"):
            raise fout
        nu = time.monotonic()
        self._fouten = [t for t in getattr(self, "_fouten", []) if nu - t < 60] + [nu]
        foutlog.schrijf(" › ".join(self.s.kruimel), fout)
        if len(self._fouten) >= 3:
            raise fout
        try:
            self.s.cursor(False)
            self.s.lezer([HOOFD, "Oeps"], [
                ("! Oei, er ging iets mis.", "accent"), ("", ""),
                (("" if self.demo or self.opslag.iets_kwijt else "Je punten en antwoorden zijn bewaard. ") + "Je gaat terug naar het menu.", ""), ("", ""),
                (f"Voor ouder/leraar: mail dit bestand naar {MAILADRES}", "dim"),
                (f"  {foutlog.pad()}", "dim"),
                ("  (of start met --fouten om ze te bekijken).", "dim")],
                [("Enter", "naar het menu", ("ok",))], {k: None for k in (*ENTER, ESC, ("ok",))})
        except Exception:
            pass

    def melden(self, regels, kruimel, beeld=()):
        """F12, overal: een opmerking met wat er op het scherm stond en (in een oefening) de vraag. Ze komt bij
        ouder/leraar (Opmerkingen); er wordt niets verstuurd. Esc = niets bewaren, terug naar waar je was."""
        try:
            extra = self.s.melden_extra() if self.s.melden_extra else {}
        except Exception as e:  # noqa: BLE001 (melden moet altijd kunnen)
            foutlog.schrijf("Melden", e)
            extra = {}
        kr = [*(kruimel or [HOOFD]), "Melden"]
        k = self.s.menu(kr, "Wat wil je zeggen?", [(naam, uitleg) for _, naam, uitleg in feedback.SOORTEN],
                        info=["Ouder/leraar leest het. Waar je was en wat er op het scherm stond, gaat mee."])
        if k is None:
            return
        soort, naam, _ = feedback.SOORTEN[k]
        extra["melding"] = soort
        uitleg = ["F2 = bewaren (leeg mag ook). Enter = een nieuwe regel. Esc = toch niet."]
        if self.s.in_toets:   # geen oplossing, ook geen belofte
            extra.pop("stappen", None)
        if soort == feedback.FOUT and extra.get("stappen"):
            if extra.get("nagekeken"):
                self.toon_stappen(kr, extra)
            else:  # de stappen verklappen het antwoord: pas na het nakijken
                uitleg += ["", "Druk na je antwoord weer op F12: dan zie je hoe het programma rekent."]
        ctx = feedback.context(kruimel, regels, extra, self.s.maat(), beeld)
        tekst = self.s.regels_invoer(kr, f"{naam} Wil je er iets bij schrijven?" if naam.endswith("!") else
                              f"{naam}. Wil je er iets bij schrijven?", max_regels=feedback.TEKSTREGELS,
                              max_lengte=feedback.TEKSTBREEDTE, uitleg=uitleg)
        if tekst is None:
            return
        kind = None if self.s.slot else self.kind  # in het deel ouder/leraar schrijft ouder/leraar
        gelukt = feedback.bewaar_melding(self.opslag, "\n".join(tekst), ctx, kind_id=kind.id if kind else None,
                                         naam=self.inst.naam if kind else "ouder/leraar",
                                         bron="kind" if kind else "ouder")
        regels_ = ([("✔ Bedankt! Je melding is bewaard.", "goed")] if gelukt else
                   [("! Bewaren lukte niet, sorry. Zeg het aan je ouder of leraar.", "accent")])
        self.s.lezer(kr, regels_, [("Enter", "terug naar waar je was", ("ok",))],
                     {k: None for k in (*ENTER, ESC, ("ok",))})

    def toon_stappen(self, kr, extra):
        """F12 › Er klopt iets niet, na het nakijken: hoe het programma aan zijn antwoord komt."""
        regels = [("Zo komt het programma aan zijn antwoord:", "bold"), ("", ""), (f"  {extra.get('vraag', '')}", "accent"),
                  ("", "")]
        regels += [(f"  {r}", "") for r in extra["stappen"]]
        regels += [("", ""), ("Klopt er een stap niet? Schrijf hierna welke.", "info")]
        self.s.lezer(kr + ["Zo rekent het programma"], regels, [("Enter", "verder", ("ok",))],
                     {k: None for k in (*ENTER, ESC, ("ok",))})

    def avatar_links(self):
        """De kolom waar de avatar en de badges in het hoofdmenu beginnen: de uitleg stopt ervoor."""
        from . import avatar as AV
        return self.s.maat()[1] - AV.BREEDTE - 5

    def teken_hoofdmenu(self):
        """Onder "Hallo" de week (kern/regelmaat.py), rechts de avatar en de punten."""
        w = regelmaat.week(self.opslag, self.kind.id, self.inst)
        if w:
            x = 4
            for tekst, rol in regelmaat.regel(w):
                self.s.put(4, x, tekst, rol)
                x += len(tekst)
        y = self.teken_badges_menu(self.teken_avatar_menu(5 if w else 4))
        if self.inst.dagboek:
            self.teken_rechts(y + 1, dagboek.Dagboek(self.opslag, self.kind.id).balk(), ord("d"))

    def teken_avatar_menu(self, y):
        """Rechts in het hoofdmenu: de avatar en de punten. Met de week erboven een rij lager (een hoed is tot boven).
        Geeft de rij eronder."""
        if not self.inst.avatar:
            return y
        from . import avatar as AV
        x = self.avatar_links() + 1
        AV.teken(self.s, y, x, self.avatar_config(), "blij")
        self.s.put(y + AV.HOOGTE + 1, x, f"★ {met_eenheid(self.opslag.punten_saldo(self.kind.id), 'punten')}", "accent")
        return y + AV.HOOGTE + 3

    def teken_badges_menu(self, y):
        """De trofeeënbalk onder de avatar (kern/badges.py). Een klik erop doet hetzelfde als B."""
        return self.teken_rechts(y, self.badge_balk, ord("b"))

    def teken_rechts(self, y, regels, toets):
        """Regels in de rechterkolom van het hoofdmenu; een klik erop doet hetzelfde als de toets. Geeft de rij eronder."""
        x = self.avatar_links() + 1
        for i, (tekst, rol) in enumerate(regels):
            self.s.put(y + i, x, tekst, rol)
        self.s.zones.voeg(y, x, len(regels), self.s.maat()[1] - x, toets)
        return y + len(regels)

    # ---- badges (kern/badges.py, 1.6.0) --------------------------------------------------------

    def badges(self):
        return badges.standen(self.opslag, self.kind.id, self.inst, self.voor_jou())

    def nieuwe_badges(self):
        """Wat het kind net verdiende (bewaard, dus elke badge komt hier één keer uit)."""
        return badges.verdien(self.opslag, self.kind.id, self.inst, self.voor_jou())

    def mijn_badges(self, kr):
        self.s.lezer(kr, badges.scherm(self.badges()), [("Enter", "terug", ("ok",))],
                     {k: None for k in (*ENTER, ESC, ("ok",))})

    def mijn_dagboek(self, kr):
        """Het dagboek (kern/dagboek.py), vanuit het hoofdmenu of het resultaat van een reeks."""
        from .schermen.dagboek import DagboekSchermen
        DagboekSchermen(self, kr).open()

    def mijn_avatar(self):
        from .schermen.winkel import AvatarSchermen
        AvatarSchermen(self).hub()

    def winkel_uitleg(self):
        dicht = regelmaat.winkel_dicht(self.opslag, self.kind.id, self.inst)
        return dicht[0] if dicht else "iets kopen met je punten"

    def winkel(self):
        from .schermen.winkel import AvatarSchermen
        AvatarSchermen(self).winkel([HOOFD, "Winkel"])

    def voorstel(self):
        """(uitleg, actie) voor 'Verder': een reeks die nog niet af is, anders de vorige oefening. Was die af en staan er herhaalvragen klaar, dan vraagt
        Verder eerst of het kind wil herhalen (Verder gekozen). Geen vorige oefening: herhalen, anders kiezen."""
        if wacht := RS.voorstel(self):  # een reeks die nog niet af is (1.3.0)
            return wacht
        n = len(self.aan_de_beurt())
        try:
            vorige = self._vorige_voorstel()
        except (KeyError, IndexError, TypeError, ValueError, AttributeError, StopIteration):  # oude of vreemde gegevens
            vorige = None
        if vorige is None:
            return (f"eerst je {n} herhaalvragen", self.herhaalvragen) if n else self.kiezen()
        uitleg, actie = vorige
        if n and self.laatste_oefening().get("af"):
            return uitleg, lambda: self.herhalen_of_verder(actie, n)
        return uitleg, actie

    # ---- Voor jou: de voorstellen (1.2.0) ------------------------------------------------------

    def voor_jou_tips(self):
        """[(label, uitleg, actie)]: de korte check, de domeinen om te oefenen (kern/voor_jou.py) en de uitdaging."""
        uit = []
        if ch := self.check():
            uit.append(("Korte check", "hoe ver sta je nu?", lambda: IS.check(self, *ch)))
        for d in VJ.voorstellen(self.voor_jou(themas=self.geleerd())):
            vak, dom = next((v, dd) for v, dd, _ in CU.gemengd_themas() if dd.id == d.id)
            uit.append((d.label, "dit vond je moeilijk" if d.zegt_moeilijk else "even oefenen",
                        lambda vak=vak, dom=dom: navigatie.domein(self, dom, [HOOFD, vak.label, dom.label])))
        if u := self.uitdaging():
            uit.append((f"Uitdaging: {u[1].label}", f"je bent sterk in {CU.domein_naam(u[0])}",
                        lambda: self.open_uitdaging(u)))
        return uit

    def voor_jou_keuzes(self):
        """De tips, en daaronder wat het kind zelf kan zeggen of tonen (ook als het dat bij de start oversloeg)."""
        uit = self.voor_jou_tips()
        if not self.inst.instap:
            uit.append(("Instaptoets", "zo weten we waar je kan beginnen", lambda: IS.kies_vak(self)))
        uit.append(("Wat vind je moeilijk?", "vink aan, dan helpen we", lambda: vraag_moeilijk(
            self, (HOOFD, "Voor jou"))))
        uit.append(("Wat heb je nog niet geleerd?", "dan vragen we dat nog niet", lambda: vraag_geleerd(
            self, (HOOFD, "Voor jou"))))
        return uit

    def voor_jou_uitleg(self):
        """Wat er naast ★ Voor jou staat."""
        namen = [("korte check" if label == "Korte check" else klein(label) if label.startswith("Uitdaging") else label)
                 for label, _, _ in self.voor_jou_tips()]
        return ", ".join(namen) or "tips die bij jou passen"

    def voor_jou_menu(self):
        """★ Voor jou: kiezen uit de voorstellen."""
        kr = [HOOFD, "Voor jou"]
        while True:
            keuzes = self.voor_jou_keuzes()
            k = self.s.menu(kr, "Wat past er bij jou?", [(label, uitleg) for label, uitleg, _ in keuzes],
                            info=["Dit stelt het programma voor. Jij kiest."])
            if k is None:
                return
            try:
                keuzes[k][2]()
            except TerugNaar as t:
                if t.niveau < 1:
                    raise

    # ---- de korte check en de uitdaging (werk/afgewerkt/verkoopklaar.md, stap 3) ----------------------------

    def check(self):
        """(vak-id, [thema-ids]) als het tijd is voor een korte check (kern/instaptoets.py), anders None. Nooit een
        fout."""
        try:
            vakken = [(v.id, [(d.id, ids) for vv, d, ids in self.geleerd()
                              if vv is v]) for v in CU.VAKKEN]

            def telling(dag):
                uit = {}
                for (vid, _), (n, _) in self.opslag.telling_per_leerjaar(self.kind.id, dag).items():
                    uit[vid] = uit.get(vid, 0) + n
                return uit
            return IT.check(vakken, self.inst.instap, telling, self.inst.check_later)
        except Exception as e:  # noqa: BLE001 (een voorstel mag het menu nooit breken)
            foutlog.schrijf("korte check", e)
            return None

    def uitdaging(self):
        """(het beheerste domein, het onderwerp van de uitdaging, de toets) voor het eerste domein dat het kind op Heel
        moeilijk beheerst, of None. Nooit een fout."""
        try:
            sinds = klok.dag(klok.nu() - timedelta(days=VS.DAGEN))
            gt = CU.gemengd_themas()
            sterk = VS.beheerst_heel_moeilijk([(d.id, d.label, ids) for _, d, ids in gt],
                                              self.opslag.telling_per_leerjaar(self.kind.id, sinds),
                                              {d.id: self.inst.leerjaar_voor(v.id) for v, d, _ in gt})
            for _, d, _ in gt:
                if d.id in sterk and d.id in CU.UITDAGING:
                    id_, modus = CU.UITDAGING[d.id]
                    o = CU.zoek(id_)
                    # snelrekenen blijft een uitdaging; een reeks niet meer als het kind dat domein ook al beheerst
                    if (modus != "reeks" or CU.domein_van(o).id not in sterk) and \
                            id_ not in self.inst.niet_geleerd and id_ not in self.toets_dicht():
                        return d, o, "Enter" if modus == "reeks" else CU.TOETS[modus]
        except Exception as e:  # noqa: BLE001 (een voorstel mag het menu nooit breken)
            foutlog.schrijf("uitdaging", e)
            pass
        return None

    def open_uitdaging(self, u):
        _, o, toets = u
        d = CU.domein_van(o)
        vroeger = self.vandaag()[0]
        try:
            navigatie.start(self, o, toets, [HOOFD, CU.vak_van(d).label, d.label, o.label])
        finally:
            if self.vandaag()[0] - vroeger >= badges.MIN_UITDAGING:
                badges.tel(self.opslag, self.kind.id, badges.UITDAGING)

    def herhalen_of_verder(self, verder, n):
        """De vorige oefening is af: eerst herhalen voorstellen, maar Verder staat gekozen (0.23)."""
        if self.s.bevestig("Je vorige oefening is af. Goed zo!",
                           f"Je hebt {n} {'herhaalvraag' if n == 1 else 'herhaalvragen'} klaarstaan.",
                           ja="Eerst herhalen", nee="Verder"):
            self.herhaalvragen()
        else:
            verder()

    def kiezen(self):
        """Geen vorige oefening: Voor jou als er iets voor te stellen is, anders het eerste vak openen."""
        if self.voor_jou_tips():
            return "begin met wat bij jou past", self.voor_jou_menu
        return "kies iets om te leren", lambda: navigatie.vak(self, CU.VAKKEN[0], [HOOFD])

    def voor_jou(self, kind=None, inst=None, themas=None):
        """Per domein wat het kind zegt en wat het programma meet (kern/voor_jou.py). themas = alleen deze (zoals
        curriculum.gemengd_themas). Nooit een fout: [] bij een probleem."""
        kind, inst = kind or self.kind, inst or self.inst
        if kind is None:
            return []
        try:
            sinds = klok.dag(klok.nu() - timedelta(days=VJ.DAGEN))
            themas = [(d.id, CU.domein_naam(d), list(ids)) for _, d, ids in (CU.gemengd_themas() if themas is None else themas)]
            return VJ.domeinen(themas, self.opslag.telling_per_vaardigheid(kind.id, sinds), inst.moeilijk,
                               inst.instap)
        except Exception as e:  # noqa: BLE001 (een voorstel mag het menu nooit breken)
            foutlog.schrijf("Voor jou", e)
            return []

    def vak_van_id(self, opslag_id):
        """Het vak (id) van een bewaarde id, via het leerplan; "" als het leerplan ze niet kent."""
        try:
            return CU.vak_van(CU.domein_van(CU.van_opslag(opslag_id)[0])).id
        except (IndexError, StopIteration):
            return ""

    def leerjaar_voor(self, opslag_id, inst=None):
        """Het leerjaar van het kind voor het vak van deze oefening (Instellingen.leerjaar_vak, stap 3)."""
        return (inst or self.inst).leerjaar_voor(self.vak_van_id(opslag_id))

    def niveau_voor(self, opslag_id):
        """Het niveau dat ouder/leraar koos voor het domein van deze oefening, of None (dan Normaal)."""
        try:
            d = CU.domein_van(CU.van_opslag(opslag_id)[0])
        except (IndexError, StopIteration):
            return None
        return VS.niveau_van(self.inst.niveaus, d.id) if d.id in self.inst.niveaus else None

    def voorstellen(self, kind, inst):
        """(niveaus, jaren): de voorstellen van stap 3 voor ouder/leraar (kern/voorstel.py). Nooit een fout."""
        try:
            sinds = klok.dag(klok.nu() - timedelta(days=VS.DAGEN))
            gt = CU.gemengd_themas()
            themas = [(d.id, CU.domein_naam(d), list(ids)) for _, d, ids in gt]
            jaar_van = {d.id: inst.leerjaar_voor(v.id) for v, d, _ in gt}
            telling = self.opslag.telling_per_leerjaar(kind.id, sinds)
            niv = VS.niveaus(themas, telling, jaar_van, inst.niveaus)
            vakken = [(v.id, v.label, [d.id for vv, d, _ in gt if vv is v]) for v in CU.VAKKEN]
            jr = VS.jaren(vakken, themas, telling, {v.id: inst.leerjaar_voor(v.id) for v in CU.VAKKEN})
            return niv, jr
        except Exception as e:  # noqa: BLE001 (een voorstel mag het deel ouder/leraar nooit breken)
            foutlog.schrijf("voorstellen voor ouder/leraar", e)
            return [], []

    def kruimel_van(self, opslag_id):
        """Hoofdmenu › Vak › Domein › Onderwerp van een bewaarde id (via het leerplan), en het domein."""
        o = CU.van_opslag(opslag_id)[0]
        d = CU.domein_van(o)
        return [HOOFD, CU.vak_van(d).label, d.label, o.label], d

    def onderwerp_van(self, o, v):
        """Het onderwerp in het menu waar deze vraag bij hoort (nog_niet.py), of None. De maten delen één bewaarde id: daar
        zegt de eenheid welk onderwerp het is. Liter hoort bij Inhoud en bij Volume: dan telt wat het kind opende."""
        kandidaten = CU.van_opslag(reeks.vaardigheid_van(o, v))
        if len(kandidaten) > 1:
            om, open_id = E.omzetting(v), self.log_id(self.laatste_oefening() or {})
            ids = [f"wiskunde.meten.{s}" for s, lijst in E.EENHEDEN.items() if om.van in lijst and om.naar in lijst]
            kandidaten = sorted((x for x in kandidaten if x.id in ids), key=lambda x: x.id != open_id)
        return kandidaten[0] if kandidaten else None

    def _vorige_voorstel(self, vorige=None):
        """De vorige oefening (ook een die nog door een oudere versie bewaard is: het leerplan vindt ze via opslag), of deze."""
        vorige = vorige or self.laatste_oefening()
        if not isinstance(vorige, dict) or self.log_id(vorige) in self.toets_dicht():
            return None
        if vorige.get("onderwerp") == "oefenaar" and not 0 <= vorige["niveau"] < len(leerjaren.NIVEAUS):
            return None
        if vorige.get("onderwerp") == "oefenaar":
            from ..kern import catalogus
            o = catalogus.ONDERWERPEN.get(vorige["vaardigheid"])
            if o:
                vorm = vorm_naam(o, vorige["vorm"]).lower()
                kr, d = self.kruimel_van(o.id)
                return (f"{klein(o.naam)} · {vorm}",
                        self.gelogd(CU.van_opslag(o.id)[0].id, lambda: Oefenaar(self, kr, [o], d.label).start(
                            o, vorige["vorm"], vorige["niveau"])))
        if vorige.get("onderwerp") == "gemengd":
            from ..kern.reeks import DOMEIN_AANTAL, GEMENGD_AANTAL
            from .schermen.gemengd import Gemengd
            d = next((d for d in CU.domeinen() if d.id == vorige.get("domein")), None)
            if d:  # Gemengd in het menu van een domein (Taal › Spelling › Gemengd), of elders (Door elkaar › Alle woorden)
                menu = vorige.get("menu")
                o = CU.zoek(menu or f"{d.id}.gemengd")
                waar = CU.domein_van(o) if o else d
                kr = [HOOFD, CU.vak_van(waar).label, waar.label] + ([o.label] if o else [])
                eigen = menu and o and o.label != CU.GEMENGD  # Alle woorden; niet bij "Gemengd"
                naam = klein(o.label) if eigen else f"{klein(d.label)} gemengd"
                return (f"{naam} · {DOMEIN_AANTAL} vragen",
                        self.gelogd(o.id if o else "gemengd", lambda: Gemengd(self, kr).domein(d.id, menu)))
            vak_ = next((v for v in CU.VAKKEN if v.id == vorige.get("vak")), None)
            if vak_:  # Door elkaar › Heel Frans (F8)
                o = CU.zoek(f"{vak_.id}.door_elkaar.alles")
                d = CU.domein_van(o) if o else None
                kr = [HOOFD, vak_.label] + ([d.label, o.label] if o else [])
                return (f"heel {vak_.label.lower()} door elkaar · {GEMENGD_AANTAL} vragen",
                        self.gelogd(o.id if o else "gemengd", lambda: Gemengd(self, kr).vak(vak_.id)))
            return f"gemengd oefenen · {GEMENGD_AANTAL} vragen", self.gemengd
        if vorige.get("onderwerp") == "eenheden":
            vorm = {"vrij": "vrij oefenen", "reeks": "reeks van 10", "tabel": "tabel-oefening"}[vorige["vorm"]]
            kr = self.kruimel_van(E.OMZETTEN.id)[0][:-1]
            return (f"eenheden · {vorm} · {vorige['soort'].lower()}",
                    self.gelogd(EH.menu_id(vorige), lambda: EH.maten_oefenaar(self, kr).hervat(vorige)))
        return None

    def log_id(self, vorige):
        """Het menu-id van een onthouden oefening, voor het gebruikslog. Nooit een fout."""
        try:
            if vorige.get("onderwerp") == "eenheden":
                return EH.menu_id(vorige)
            if vorige.get("onderwerp") == "oefenaar":
                return CU.van_opslag(vorige["vaardigheid"])[0].id
        except (IndexError, KeyError, StopIteration, TypeError):
            pass
        return vorige.get("menu") or "gemengd"

    def herhalen(self):
        """Herhalen (0.24): de herhaalvragen, of Gemengd oefenen (zodat het kind niets vergeet)."""
        kr = [HOOFD, "Herhalen"]
        while True:
            n = len(self.aan_de_beurt())
            k = self.s.menu(kr, "Wat wil je herhalen?", [
                (f"Mijn herhaalvragen ({n})", "wat je moeilijk vond" if n else "vandaag niets"),
                ("Gemengd oefenen", "door elkaar, zodat je niets vergeet")])
            if k is None:
                return
            if k == 0:
                self.herhaalvragen()
            else:
                self.gemengd()

    def gemengd(self):
        from .schermen.gemengd import TITEL, Gemengd
        self.gebruik.onderwerp("gemengd")
        Gemengd(self, [HOOFD, "Herhalen", TITEL]).open()

    def herhaalvragen(self):
        kr = [HOOFD, "Herhalen", "Mijn herhaalvragen"]
        wacht = next((st for st in RS.open_van(self) if st.modus == "herhaalbak"), None)
        if wacht:  # eerst de herhaalreeks die nog niet af is (het zijn dezelfde vragen)
            RS.open_weer(self, wacht)
            return
        self.gebruik.onderwerp("herhalen")
        items = self.aan_de_beurt()[:10]
        if not items:
            self.s.lezer(kr, [("Vandaag is er niets te herhalen. Goed zo!", "goed"), ("", ""),
                              ("Vragen die je fout had, komen hier de volgende dagen terug, met nieuwe getallen.",
                               ""), ("Na 3 keer juist zijn ze beheerst.", "dim")],
                         [("Enter", "ok", ("ok",))], {k: None for k in (*ENTER, ESC, ("ok",))})
            return
        from ..kern import catalogus
        eenheden = [i for i in items if i["vaardigheid"] == "wiskunde.eenheden.omzetten"]
        andere = [i for i in items if i["vaardigheid"] in catalogus.ONDERWERPEN]
        res, gestopt, wacht = [], False, None
        if eenheden:
            scherm = EH.maten_oefenaar(self, kr)
            r, gestopt = EH.herhalen(scherm, kr, eenheden)
            res, wacht = res + r, scherm.wacht_regel(gestopt)
        if andere and not gestopt:
            namen = {i: f"{d} · {o}" for i, (_, d, o) in CU.indeling().items()}
            scherm = Oefenaar(self, kr, [], "Herhalen")
            r, gestopt = scherm.herhalen(kr, andere, catalogus.ONDERWERPEN, namen=namen)
            res, wacht = res + r, scherm.wacht_regel(gestopt)
        self.herhaal_resultaat(eenheden + andere, res, wacht)

    def herhaal_resultaat(self, items, res, wacht=None):
        """Na het herhalen: hoeveel juist, en wanneer elke vraag terugkomt. wacht = de regel van een reeks die nog niet
        af is."""
        kr = [HOOFD, "Herhalen", "Mijn herhaalvragen"]
        if not res:
            return
        na = {i["onderwerp"]: i for i in self.opslag.herhaalbak(self.kind.id)}
        beheerst = later = morgen = 0
        for item, r in zip(items, res):
            if item is None or item["onderwerp"] not in na:
                beheerst += 1
            elif r["goed"]:
                later += 1
            else:
                morgen += 1
        goed = sum(r["goed"] for r in res)
        regels = [(f"Je herhaalde {len(res)} {'vraag' if len(res) == 1 else 'vragen'}: {goed} juist.",
                   "goed" if goed == len(res) else "accent"), ("", "")]
        if beheerst:
            regels.append((f"✔ {beheerst} {'onderwerp is' if beheerst == 1 else 'onderwerpen zijn'} nu beheerst "
                           f"en {'verdwijnt' if beheerst == 1 else 'verdwijnen'} uit de herhaalbak.", "goed"))
        if later:
            regels.append((f"{later} {'vraag komt' if later == 1 else 'vragen komen'} over een paar dagen nog eens "
                           "terug (om te zien of het blijft zitten).", "info"))
        if morgen:
            regels.append((f"✘ {morgen} {'vraag komt' if morgen == 1 else 'vragen komen'} morgen terug.", "fout"))
        if wacht:
            regels += [("", ""), wacht]
        self.s.lezer(kr + ["Klaar"], regels, [("Enter", "ok", ("ok",))], {k: None for k in (*ENTER, ESC, ("ok",))})
