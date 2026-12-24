"""In een oefening: "Dit leerde ik nog niet" (F5 of de knop), en het vangnet na de eerste fouten (1.25.0,
kern/niet_geleerd.py). De vraag telt dan niet mee: geen fout en geen punten. Het onderwerp komt bij wat het kind nog niet
leerde, en het kind kiest: de leerstof lezen (en proberen op Makkelijk), of iets anders.

In een reeks met meer onderwerpen (Gemengd oefenen, de herhaalvragen) gaat de reeks verder zonder dat onderwerp."""

from ..kern import catalogus, leerjaren, reeks
from ..kern import niet_geleerd as NG
from ..kern.wiskunde import eenheden as E
from .scherm import NIET_GELEERD, TerugNaar

KNOP = ("F5", "nog niet geleerd", NIET_GELEERD)


class NogNiet:
    """Het stuk van de Oefenaar over "nog niet geleerd"."""

    nog_niet = None    # het onderwerp (van het menu) dat het kind net aanduidde
    uitleg_na = False  # ... en of het de leerstof wil

    def kan_nog_niet(self):
        """Het onderwerp van de vraag van nu, als het kind kan zeggen dat het dit nog niet leerde. Niet zonder hulp (de
        instaptoets, een examen) en niet als het al genoteerd is."""
        if not self.hulp.herhaalbak or self.vraag_nu is None:
            return None
        x = self.app.onderwerp_van(self.onderwerp_nu, self.vraag_nu)
        return x if x and x.id not in self.app.inst.niet_geleerd else None

    def met_nog_niet(self, knoppen):
        """De knop staat achteraan: in een smal venster valt ze weg, en niet Esc (de toets werkt dan nog)."""
        return [*knoppen, KNOP] if self.kan_nog_niet() else knoppen

    def alleen_dit(self, x, modus):
        """Gaat deze hele oefening over dit ene onderwerp? (Anders: Gemengd, herhaalvragen, of de fouten daarvan.)"""
        vorige = self.app.laatste_oefening()
        if modus == "herhaalbak" or not isinstance(vorige, dict):
            return False
        return vorige.get("onderwerp") == "eenheden" and x.id.startswith("wiskunde.meten.") or \
            vorige.get("vaardigheid") in x.opslag

    def zeg_nog_niet(self, kr, modus):
        """Het kind drukte F5: wat nu? False = toch niet (Esc), dan verandert er niets."""
        x = self.kan_nog_niet()
        if x is None:
            return False
        alleen = self.alleen_dit(x, modus)
        info = ["Dit telt niet als fout. We vragen het niet meer tot je het geleerd hebt."]
        if alleen and self.lopend and self.lopend.open and self.lopend.pot:
            info.append(f"{'Het punt in de pot is' if self.lopend.pot == 1 else f'De {self.lopend.pot} punten in de pot zijn'} van jou.")
        k = self.s.menu(kr + ["Nog niet geleerd"], f"{x.label}: dit leerde je nog niet in de klas. Wat wil je doen?", [
            ("Leg het me uit", "lees de leerstof, " + ("en probeer het op Makkelijk" if alleen else "daarna gaat je reeks verder")),
            ("Iets anders oefenen", "terug naar het menu" if alleen else "je reeks gaat verder zonder deze vragen")], info=info)
        if k is None:
            return False
        self.app.bewaar_velden(niet_geleerd=NG.zet(self.app.inst.niet_geleerd, [x.id]))
        self.nog_niet, self.uitleg_na = x, k == 0
        return True

    def vangnet(self, kr, modus, o, v, goed):
        """Na een fout antwoord: waren dit de eerste vragen van een nieuw onderwerp, en allemaal fout? Dan vraagt het
        programma het één keer zelf. True = het kind leerde het nog niet."""
        if goed or modus == "herhaalbak" or not self.kan_nog_niet():
            return False
        rij = self.app.opslag.recente_antwoorden(self.app.kind.id, reeks.vaardigheid_van(o, v), NG.VANGNET + 1, ("instap",))
        if not NG.is_nieuw_en_fout(rij):
            return False
        k = self.s.menu(kr + ["Nog niet geleerd"], f"{self.kan_nog_niet().label}: heb je dit al geleerd in de klas?",
                        [("Ja, ik oefen verder", "fouten maken mag"), ("Nee, nog niet", "dan vragen we het nog niet")],
                        info=[f"De eerste {NG.VANGNET} vragen waren moeilijk. Dat is niet erg."])
        return k == 1 and self.zeg_nog_niet(kr, modus)

    def zonder_onderwerp(self, vragen, nr):
        """De nummers van de vragen die blijven: wat al gesteld is, en wat over iets anders gaat. Een reeks die haar vragen pas
        later maakt (Maten), gaat over één onderwerp."""
        later = [i for i in range(nr, len(vragen)) if self.app.onderwerp_van(*vragen[i]) is not self.nog_niet] \
            if isinstance(vragen, list) else []
        return list(range(nr)) + later

    def na_nog_niet(self, kr):
        """De oefening over dit onderwerp stopte: eerst de leerstof en een reeks op Makkelijk (als het kind dat koos), dan het
        menu van het domein."""
        x, self.nog_niet = self.nog_niet, None
        domein = self.app.kruimel_van(x.opslag[0])[1].label
        if self.uitleg_na:
            if x.les:   # Kijk en Probeer
                x.leerstof(self.app, kr + ["Leerstof"])
            else:       # het blad van de vraag zelf, bij haar kopje (Maten gemengd: ook Meten in het echt, #302)
                self.spiekbrief(kr + ["Leerstof"], self.onderwerp_nu, self.vraag_nu, weg=True)
            oefening = self.makkelijk(x, domein)
            self.app.onthoud_oefening(oefening)
            self.app._vorige_voorstel(oefening)[1]()
        raise TerugNaar(kr.index(domein) if domein in kr else 0)

    def makkelijk(self, x, domein):
        """De oefening op Makkelijk, zoals ▶ Verder ze onthoudt."""
        vorm = "reeks" if "reeks" in x.modi else "vrij"
        if x.opslag[0] == E.OMZETTEN.id:
            maat = x.id.rsplit(".", 1)[-1]
            eenheden, soort = E.keuze(maat if maat in E.EENHEDEN else "alles")   # geen soort: Maten gemengd (Meten in het echt)
            return {"onderwerp": "eenheden", "vorm": vorm, "eenheden": eenheden, "niveau": 0, "soort": soort}
        o = catalogus.ONDERWERPEN[x.opslag[0]]
        eigen = self.app.leerjaar_voor(o.id)
        niveau = leerjaren.dichtste_niveau([o.aangeboden(leerjaren.leerjaar_voor_niveau(eigen, i))
                                            for i in range(len(leerjaren.NIVEAUS))], 0)
        return {"onderwerp": "oefenaar", "vaardigheid": o.id, "vorm": vorm, "niveau": niveau, "domein": domein}
