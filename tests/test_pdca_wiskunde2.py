"""PDCA module 2 (Wiskunde 2, 0.99.3): wat het nakijken van tijd, geld en snelheid, meetkunde, data en vraagstukken
vond en oploste."""

import random
from unittest import mock

from leeravontuur.kern.catalogus import ONDERWERPEN

try:
    from .test_schermen import ESC, F1, OK, Basis, naar, vaste_vraag
except ImportError:
    from test_schermen import ESC, F1, OK, Basis, naar, vaste_vraag

STOP = [ESC] * 7


def vraag(oid, jaar, zoek):
    """Een vaste vraag van dit onderwerp: de eerste (met zaad 0, 1, 2 …) met deze invoer of tekst."""
    o = ONDERWERPEN[oid]
    for i in range(400):
        v = o.maak(jaar, rng=random.Random(i))
        if zoek == v.invoer or zoek in v.tekst:
            return v
    raise AssertionError(f"geen vraag met {zoek!r}")


class TestDeHeleTip(Basis):
    """Een open tip (F1) staat altijd helemaal in het vak Tip, ook op 80×24 onder een hoog object of model. Eerst wijken
    de lege rijen en de hint (die staat ook onderaan), nooit de vraag zelf. Vroeger was de tip daar één rij: "Eerst de
    korte wijzer (het uur), dan de lange (tel per" (de klok), bij het Venndiagram, de grafieken en de schatkaart."""

    def tip_op_scherm(self, oid, menu, jaar, zoek, toetsen, einde):
        v = vraag(oid, jaar, zoek)
        o = self.opslag(("Test", jaar))
        with mock.patch.object(ONDERWERPEN[oid], "maak", vaste_vraag(ONDERWERPEN[oid], [v] * 5)):
            scherm, _ = self.speel([*naar(menu), *toetsen, *STOP], opslag=o)
        begin = ONDERWERPEN[oid].tip(v)[:30]
        met_tip = [b for b in scherm.beelden if begin in b]
        self.assertTrue(met_tip, f"de tip {begin!r} staat nergens")
        self.assertIn(einde, met_tip[-1])
        rijen = met_tip[-1].splitlines()
        self.assertTrue(any(v.tekst[:20] in r for r in rijen))  # de vraag staat er nog
        return met_tip[-1]

    def test_de_klok_zetten(self):
        self.tip_op_scherm("wiskunde.eenheden.klok", "wiskunde.tijd_geld_snelheid.klok", "6", "wijzers", [F1],
                           "5 minuten)")

    def test_venndiagram(self):
        beeld = self.tip_op_scherm("wiskunde.data.logica", "wiskunde.data.logica", "6", "Venn", [F1], "allebei")
        self.assertIn("d) buiten A en B", beeld)  # alle keuzes blijven staan

    def test_schatkaart_met_tweede_kans(self):
        beeld = self.tip_op_scherm("wiskunde.meetkunde.coordinaten", "wiskunde.meetkunde.schatkaart", "6",
                                   "Start bij S", [OK, F1], "omhoog of omlaag")
        self.assertRegex(beeld, r"Probeer nog +│[\s\S]*eens!")  # de melding van de tweede kans blijft
        self.assertIn("A  B  C", beeld)  # de hele kaart, met de letters onderaan


class TestDeHeleUitleg(Basis):
    """Na het nakijken staat de hele uitleg op het scherm, ook op 80×24 onder een hoog object. Bij "Zet de klok" stond
    er onder de klok een vak "Wat ging er mis?" met alleen "…"; nu staat de uitleg naast de klok (waar tijdens de vraag
    de hint stond), of schuift het object een lege rij op."""

    def test_de_klok_zetten_fout(self):
        v = vraag("wiskunde.eenheden.klok", "6", "wijzers")
        o = self.opslag(("Test", "6"))
        with mock.patch.object(ONDERWERPEN["wiskunde.eenheden.klok"], "maak", vaste_vraag(ONDERWERPEN["wiskunde.eenheden.klok"], [v] * 5)):
            scherm, _ = self.speel([*naar("wiskunde.tijd_geld_snelheid.klok"), OK, OK, *STOP], opslag=o)
        beeld = [b for b in scherm.beelden if "✘" in b][-1]
        self.assertIn("De korte wijzer staat bij", beeld)
        self.assertIn("De lange wijzer staat op", beeld)
        self.assertNotIn("│ …", beeld)

    def test_rekenen_met_de_klok_fout(self):
        """Naast een hoge klok met een klad-kolom staat de uitleg naast de klok, niet in een vak van één rij "…"."""
        v = vraag("wiskunde.eenheden.klok", "6", "vroeger?")
        o = self.opslag(("Test", "6"))
        with mock.patch.object(ONDERWERPEN["wiskunde.eenheden.klok"], "maak", vaste_vraag(ONDERWERPEN["wiskunde.eenheden.klok"], [v] * 5)):
            scherm, _ = self.speel([*naar("wiskunde.tijd_geld_snelheid.klok"), "1", OK, "1", OK, *STOP], opslag=o)
        beeld = [b for b in scherm.beelden if "✘" in b][-1]
        self.assertIn("┤ Zo kan het ├", beeld)
        self.assertNotIn("Wat ging er mis?", beeld)


class TestGeenDubbeleEenheid(Basis):
    """De stappen van een vraagstuk zeiden "dus 800 000 cm = 8 km km." en "0,5 kg kg van € 33,90": het getal in de
    tekst draagt zijn eenheid al. Geen tekst van Wiskunde (vraag, uitleg, stappen) zet een eenheid twee keer."""

    def test_nergens_twee_keer(self):
        import re
        dubbel = re.compile(r"(?<![\w])(km|m|cm|mm|kg|g|l|cl|ml|dl|€|u|min|s|m²|cm²|m³|dm³)\s+\1(?![\w²³])")
        for oid, o in ONDERWERPEN.items():
            if not oid.startswith("wiskunde."):
                continue
            for jaar in "3456":
                for i in range(60):
                    try:
                        v = o.maak(jaar, rng=random.Random(i))
                    except Exception:  # dit leerjaar biedt het onderwerp niet aan
                        break
                    opl = o.oplossing_of_niets(v)
                    teksten = [v.tekst, *map(str, o.uitleg(v))]
                    teksten += [str(st.waarom) for st in opl.stappen] if opl and opl.stappen else []
                    for tekst in teksten:
                        self.assertIsNone(dubbel.search(tekst), f"{oid} ({jaar}): {tekst}")

    def test_een_hoek_zonder_spatie(self):
        """"Het juiste antwoord is 180 °." werd "180°" (zoals 37 °C wél een spatie houdt)."""
        o = ONDERWERPEN["wiskunde.meetkunde.hoeken"]
        for i in range(200):
            v = o.maak("5", rng=random.Random(i))
            if v.eenheid == "°":
                self.assertRegex(v.verwacht, r"\d°$")
                return
        self.fail("geen hoek met een eenheid")

    def test_een_knikker_zit_in_de_zak(self):
        """"In een zak zitten 1 groene knikker" werd "In een zak zit 1 groene knikker"."""
        o = ONDERWERPEN["wiskunde.data.kans"]
        for jaar in "3456":
            for i in range(150):
                tekst = o.maak(jaar, rng=random.Random(i)).tekst
                self.assertNotRegex(tekst, r"zitten 1 \w+ knikker\.")
                self.assertNotRegex(tekst, r"zit \d+ .*knikkers")


class TestLeerstofFormules(Basis):
    def test_elke_formule_op_een_regel(self):
        """Op 80×24 brak "balk … kubus opp = 6 × z × z" af: de laatste z stond alleen op een nieuwe regel."""
        from test_schermen import naar_spiekbrief
        for nr in range(1, 6):
            scherm, _ = self.speel([*naar_spiekbrief("Meten", nr), ESC, ESC, ESC, ESC])
            beeld = next((b for b in scherm.beelden if "FORMULES" in b), None)
            if beeld:
                break
        else:
            self.fail("geen leerstof met formules bij Meten")
        regels = beeld.split("\n")
        for formule in ("opp = 2 × (l × b + l × h + b × h)", "opp = 6 × z × z", "volume = π × r × r × h"):
            self.assertTrue(any(formule in r for r in regels), formule)  # op één regel, niet afgebroken


class TestLangeRegelInEenSmalKlad(Basis):
    def test_een_tijdregel_past(self):
        """Op 80×24 is het klad van een vraagstuk smal: na 27 tekens kwam er niets meer bij, dus
        "16.25 u - 1 u 25 min = 15.00 u" werd "… = 15." en dan "Dit kan ik niet lezen"."""
        from leeravontuur.terminal.kladblad import Kladblad
        from leeravontuur.terminal.scherm import ENTER
        kb, regel = Kladblad(), "16.25 u - 1 u 25 min = 15.00 u"
        for ch in regel:
            kb.toets(ord(ch), ch, 33)
        kb.toets(ENTER[0], None, 33)
        self.assertEqual(kb.teksten, [regel])
        self.assertTrue(kb.gelezen[0].juist, kb.melding)
