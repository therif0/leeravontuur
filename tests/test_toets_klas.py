"""Een toets in een klas (E7, werk/toetsen.md): kern/toetsen/toetsmap.py en aanpassing.py, en de schermen.

"Klaar als": 3 computers, één map, één lijst (DeKlas.test_3_computers_een_map_een_lijst). Elke computer is hier een eigen databank."""

import curses
import json
import os
import random
import tempfile
import time
import unittest
from datetime import timedelta
from pathlib import Path
from unittest import mock

from leeravontuur.kern import klok, onboarding, wachtwoord
from leeravontuur.kern.opslag import Opslag
from leeravontuur.kern.toetsen import aanpassing as AP
from leeravontuur.kern.toetsen import afname as AF
from leeravontuur.kern.toetsen import deel as DL
from leeravontuur.kern.toetsen import matrijs as M
from leeravontuur.kern.toetsen import publicatie as PB
from leeravontuur.kern.toetsen import recept
from leeravontuur.kern.toetsen import resultaat as RS
from leeravontuur.kern.toetsen import toetsmap as TM
from leeravontuur.kern.toetsen import verslag as VS
from leeravontuur.terminal.app import App
from leeravontuur.terminal.nepscherm import NepScherm, ToetsenOp
from leeravontuur.terminal.scherm import ESC
from tests import test_toets_verslag as V
from tests.test_toets_afname import TAFELS
from tests.test_toets_bouwer import ENTER, typ

WW = "drie blauwe fietsen"
GEHASHT = wachtwoord.maak(WW, 1000)
LINKS = curses.KEY_LEFT


class Klas(V.Basis):
    def setUp(self):
        super().setUp()
        tijdelijk = tempfile.TemporaryDirectory()
        self.addCleanup(tijdelijk.cleanup)
        self.map = Path(tijdelijk.name) / "Toetsen 5B"
        self.map.mkdir()
        self.leraar = self.opslag
        TM.zet_map(self.leraar, self.map)

    def computer(self, *kinderen):
        """Nog een computer in de klas, met deze kinderen. Geeft (opslag, *kinderen)."""
        o = Opslag()
        self.addCleanup(o.sluit)
        onboarding.klaar(o)
        TM.zet_map(o, self.map)
        return (o, *(o.nieuw_kind(naam, "5") for naam in kinderen))

    def publiceer(self, *regels, limiet=None, **velden):
        p = super().publiceer(*regels, **velden)
        if limiet:
            PB.wis(self.leraar, p.id)
            p = PB.replace(p, toets=recept.Toets(M.replace(p.toets.matrijs, limiet=limiet), p.toets.stukken))
            PB.bewaar(self.leraar, p)
        return p

    def klastoets(self, *regels, **velden):
        p = self.publiceer(*regels, wachtwoord=GEHASHT, **velden)
        return TM.zet_klaar(self.leraar, p)

    def werkt(self, opslag, p, kind, **hoe):
        """Een kind opent de toets op zijn computer, maakt ze en het werk vertrekt."""
        zelf = TM.zoek(opslag, p.id)
        with mock.patch.object(self, "opslag", opslag):
            r = self.maak(zelf, kind, **hoe)
        TM.verstuur(opslag, r)
        return r

    def lijst(self, p):
        TM.haal_op(self.leraar)
        return RS.van_toets(self.leraar, p.toets)[0]

    def bestanden(self, einde="*"):
        return sorted(self.map.glob(f"*.{einde}"))


class DeKlas(Klas):
    def test_3_computers_een_map_een_lijst(self):
        """De leraar zet een toets klaar, 2 kinderen maken ze elk op een andere computer, en hij ziet ze samen. Hij verbetert en geeft
        vrij; pas bij de volgende start telt de toets mee op de computer van het kind."""
        p = self.klastoets()
        a, aya = self.computer("Aya")
        b, tom = self.computer("Tom")
        self.werkt(a, p, aya, fout=(5,))
        self.werkt(b, p, tom, klaar=False)
        self.assertEqual([(r.kind.naam, r.ingeleverd) for r in self.lijst(p)], [("Aya", True), ("Tom", False)])
        self.werkt_verder(b, p, tom)
        van_aya, van_tom = self.lijst(p)
        self.assertEqual((van_aya.score, van_tom.score), ((14, 16), (16, 16)))
        van_aya.verbeter(5, RS.GOED, "het antwoord is ook juist")
        van_aya.geef_vrij()
        self.assertEqual(a.antwoorden(aya.id), [])
        self.lijst(p)                                     # de leraar kijkt nog eens: wat hij deed, vertrekt
        self.assertTrue(TM.werk_bij(a))
        (_, r), = RS.nieuw_voor(a, aya.id)
        self.assertEqual((r.score, r.regels[4].reden), ((16, 16), "het antwoord is ook juist"))
        self.assertEqual((len(a.antwoorden(aya.id)), {x["dag"] for x in a.antwoorden(aya.id)}), (10, {"2027-01-12"}))
        self.assertEqual((RS.nieuw_voor(b, tom.id), b.antwoorden(tom.id)), ([], []))

    def werkt_verder(self, opslag, p, kind):
        af = AF.Afname.laad(opslag, kind.id, p.toets)
        af.lever_in()
        TM.verstuur(opslag, RS.Resultaat(opslag, af))

    def test_kinderen_van_elders_staan_nergens_anders(self):
        p = self.klastoets()
        a, aya = self.computer("Aya")
        self.werkt(a, p, aya)
        r, = self.lijst(p)
        r.geef_vrij()
        self.assertEqual([k.naam for k in self.leraar.kinderen()], ["Mila"])
        self.assertTrue(self.leraar.van_elders(aya.id))
        self.leraar.verwijder_kind(aya.id)
        self.assertEqual((self.leraar.algemeen_met("gast:"), AF.van_toets(self.leraar, p.id)), ([], set()))

    def test_een_kind_op_de_computer_van_de_leraar(self):
        """Dan staat het echte werk hier: de map verandert er niets aan."""
        p = self.klastoets()
        self.werkt(self.leraar, p, self.mila, fout=(5,))
        r, = self.lijst(p)
        r.verbeter(5, RS.HALF, "x")
        r, = self.lijst(p)
        self.assertEqual(r.score, (15, 16))
        r.geef_vrij()
        self.assertEqual(len(self.leraar.antwoorden(self.mila.id)), 10)

    def test_een_nieuwe_poging(self):
        """Ook na het vrijgeven kan de leraar er nog een geven; het kind krijgt ze op zijn computer."""
        p = self.klastoets()
        a, aya = self.computer("Aya")
        self.werkt(a, p, aya, fout=(5,))
        self.lijst(p)[0].geef_vrij()
        self.lijst(p)
        TM.werk_bij(a)
        self.lijst(p)[0].mag_opnieuw("ziek geweest")
        self.lijst(p)
        TM.werk_bij(a)
        self.assertEqual(RS.laad(a, aya.id, p.toets).opnieuw, "ziek geweest")
        self.werkt(a, p, aya, poging=2)
        self.assertEqual([(r.afname.poging, r.score) for r in self.lijst(p)], [(1, (14, 16)), (2, (16, 16))])

    def test_meteen_het_resultaat(self):
        """Het kind zag zijn resultaat al: bij de leraar staat de toets ook als vrijgegeven."""
        p = self.klastoets(meteen=True)
        a, aya = self.computer("Aya")
        r = self.werkt(a, p, aya, klaar=False)
        r.afname.lever_in()
        r.geef_vrij()
        TM.verstuur(a, r)
        self.assertTrue(self.lijst(p)[0].vrijgegeven)

    def test_vanzelf_een_kopie(self):
        """Elke toets krijgt een kopie in de map, 1 keer. Een kind opent ze ook op een andere computer."""
        p = self.publiceer()
        TM.kopieer(self.leraar)
        pad, = self.bestanden()
        self.assertEqual(pad.name, f"{p.id}.kopie")
        self.assertNotIn(p.toets.matrijs.titel.encode(), pad.read_bytes())
        self.assertFalse(PB.laad(self.leraar, p.id).klas)
        o, = self.computer()
        daar = TM.zoek(o, p.id)
        self.assertEqual((daar.toets, daar.eigen, daar.wachtwoord), (p.toets, False, ""))
        TM.kopieer(o)                                     # een andere computer zet er niets bij
        pad.unlink()
        TM.kopieer(self.leraar)                           # zelf gewist: ze komt niet terug
        self.assertEqual(self.bestanden(), [])
        PB.verander(self.leraar, PB.laad(self.leraar, p.id), van="2027-01-12T09:00:00+01:00", tot="2027-01-12T10:00:00+01:00")
        TM.kopieer(self.leraar)                           # veranderd: een nieuwe kopie
        nieuw, = self.computer()
        self.assertEqual([k.van for k in TM.kopieen(nieuw)], ["2027-01-12T09:00:00+01:00"])

    def test_het_werk_op_een_kopie(self):
        """De leraar koos geen toetswachtwoord: het werk van een andere computer komt toch in zijn lijst, en zijn verbetering terug."""
        p = self.publiceer()
        TM.kopieer(self.leraar)
        a, aya = self.computer("Aya")
        self.werkt(a, p, aya, fout=(5,))
        r, = self.lijst(p)
        r.geef_vrij()
        self.lijst(p)
        self.assertTrue(TM.werk_bij(a))
        self.assertEqual(len(RS.nieuw_voor(a, aya.id)), 1)

    def test_een_gewiste_toets_opent_niemand(self):
        for p in (self.publiceer(), self.klastoets(M.Regel(TAFELS, ((1, 2),)))):
            TM.kopieer(self.leraar)
            TM.haal_weg(self.leraar, p)
            PB.wis(self.leraar, p.id)
            o, = self.computer()
            self.assertIsNone(TM.zoek(o, p.id))
            self.assertIn(p.id, [k.id for k in TM.kopieen(self.leraar)])
            PB.bewaar(self.leraar, next(k for k in TM.kopieen(self.leraar) if k.id == p.id))
            TM.kopieer(self.leraar)                       # teruggehaald: ze opent weer
            self.assertEqual(TM.zoek(o, p.id).id, p.id)

    def test_een_kopie_terughalen(self):
        """Een nieuwe computer: de toets komt terug zoals ze was, en bij een klastoets ook het werk van de kinderen."""
        p = self.klastoets(aanpassingen={"7": {"tijd": 30}})
        a, aya = self.computer("Aya")
        self.werkt(a, p, aya)
        TM.kopieer(self.leraar)
        self.assertEqual(TM.kopieen(self.leraar), [])
        nieuw, = self.computer()
        terug, = TM.kopieen(nieuw)
        echt = PB.laad(self.leraar, p.id)
        self.assertEqual(terug, PB.replace(echt, kopie=""))
        PB.bewaar(nieuw, terug)
        TM.haal_op(nieuw)
        self.assertEqual([r.kind.naam for r in RS.van_toets(nieuw, p.toets)[0]], ["Aya"])

    def test_kopieen_als_de_map_weg_is(self):
        p = self.publiceer()
        weg = self.map.with_name("weg")
        self.map.rename(weg)
        self.assertRaises(TM.MapWeg, TM.kopieer, self.leraar)
        self.assertRaises(TM.MapWeg, TM.kopieen, self.leraar)
        self.assertFalse(self.map.exists())               # nooit zelf een map maken waar de stick hoort
        weg.rename(self.map)
        TM.kopieer(self.leraar)
        self.assertEqual([x.stem for x in self.bestanden("kopie")], [p.id])
        (self.map / "ABCDE.kopie").write_bytes(self.bestanden("kopie")[0].read_bytes())     # een andere naam dan het ID
        (self.map / "FGHJK.kopie").write_bytes(b"onzin")
        o, = self.computer()
        self.assertEqual([k.id for k in TM.kopieen(o)], [p.id])

    def test_een_ander_uur_of_wachtwoord(self):
        """De computer van een kind neemt altijd wat er nu in de map staat, ook als het de toets al eens opende."""
        p = self.klastoets()
        a, _ = self.computer("Aya")
        self.assertEqual(TM.zoek(a, p.id).van, "")
        van, tot = DAG.isoformat(), (DAG + timedelta(minutes=15)).isoformat()
        TM.zet_klaar(self.leraar, PB.verander(self.leraar, p, van=van, tot=tot))
        q = TM.zoek(a, p.id)
        self.assertEqual((q.van, q.tot, q.klas, q.eigen, q.toets.id), (van, tot, True, False, p.id))
        TM.haal_weg(self.leraar, p)
        self.assertEqual(TM.zoek(a, p.id).van, van)
        self.assertIsNone(TM.zoek(self.computer()[0], p.id))

    def test_de_map_is_weg(self):
        """Niets gaat verloren: het werk vertrekt als de map er weer is."""
        p = self.klastoets()
        a, aya = self.computer("Aya")
        zelf, weg = TM.zoek(a, p.id), self.map.with_name("weg")
        self.map.rename(weg)
        r = self.werkt(a, zelf, aya)
        self.assertFalse(TM.verstuur(a, r))
        self.assertFalse(TM.werk_bij(a))
        self.assertRaises(TM.MapWeg, TM.haal_op, self.leraar)
        self.assertRaises(TM.MapWeg, TM.zet_klaar, self.leraar, p)
        weg.rename(self.map)
        self.assertTrue(TM.werk_bij(a))
        self.assertEqual(len(self.lijst(p)), 1)

    def test_een_trage_map_houdt_niets_tegen(self):
        with mock.patch.object(TM, "WACHT", 0.05), mock.patch.object(Path, "is_dir", lambda _: time.sleep(0.5)):
            begin = time.monotonic()
            self.assertRaises(TM.MapWeg, TM.probeer_map, self.map)
            self.assertLess(time.monotonic() - begin, 0.4)

    def test_dezelfde_bytes_op_windows(self):
        """Windows maakt van een nieuwe regel in een tekstbestand 2 tekens. In de map staan op elk systeem dezelfde bytes."""
        echt = Path.write_text
        with mock.patch.object(Path, "write_text", lambda pad, tekst, **hoe: echt(pad, tekst, **{"newline": "\r\n", **hoe})):
            p = self.klastoets()
        a, _ = self.computer("Aya")
        self.assertEqual(TM.zoek(a, p.id).toets, p.toets)
        self.assertNotIn(b"\r", (self.map / f"{p.id}.klas").read_bytes())

    def test_niemand_leest_het_zomaar(self):
        """Geen antwoord, vraag, naam of wachtwoord in gewone tekst; het wachtwoord staat er alleen gehasht in."""
        p = self.klastoets()
        a, kind = self.computer("Alexandrine")      # lang: een kort woord staat ooit toevallig in de onleesbare tekst
        self.werkt(a, p, kind)
        for pad in self.bestanden():
            tekst = pad.read_text(encoding="ascii")
            for geheim in ("Alexandrine", "drie blauwe", p.toets.vragen[0][1][1].tekst):
                self.assertNotIn(geheim, tekst + pad.name)
        klas = TM._ontcijfer(self.bestanden("klas")[0].read_bytes())
        self.assertNotIn(WW, json.dumps(klas))
        self.assertTrue(wachtwoord.controleer(WW, klas["wachtwoord"]))
        self.assertNotIn(GEHASHT, str(DL.van_code(DL.code(p))) + str(DL.van_bestand(DL.bestand(p))))

    def test_geen_reden_voor_een_aanpassing(self):
        """De map kent alleen de maatregel."""
        p = self.klastoets()
        TM.zet_klaar(self.leraar, PB.replace(p, aanpassingen={"12": {"tijd": 25}}))
        self.assertEqual(TM._ontcijfer(self.bestanden("klas")[0].read_bytes())["aanpassingen"], {"12": {"tijd": 25}})

    def test_vreemde_bestanden(self):
        """Een beschadigd of vervalst bestand telt niet mee en maakt niets stuk; de andere kinderen staan er gewoon."""
        p = self.klastoets()
        a, aya, tom = self.computer("Aya", "Tom")
        self.werkt(a, p, tom)
        self.werkt(a, p, aya)
        pad = next(q for q in self.bestanden("werk") if aya.id in q.name)
        heel = pad.read_bytes()
        d = TM._ontcijfer(heel)
        afname, eerste = json.loads(d["afname"]), json.loads(d["vragen"]["1"])

        def met(**anders):
            return (TM.KOP + DL.dicht({**d, **anders})).encode()
        vreemd = [b"", b"\xff\x00", heel[:-30], TM.KOP.encode() + b"!!", met(naam=""), met(naam=3), met(naam="A\x1b[2J"), met(leerjaar="9"),
                  met(id="AAAAA"), met(kind=tom.id), met(poging=2), met(vragen={}), met(vragen={**d["vragen"], "1": "{"}),
                  met(afname="[]"), met(afname=json.dumps({**afname, "delen": [[1]]})), met(afname=json.dumps({**afname, "gebeurd": [{"wat": "x"}]})),
                  met(afname=json.dumps({**afname, "gebeurd": [{"wat": "a\x1b", "uur": klok.iso()}]})),
                  met(vragen={**d["vragen"], "1": json.dumps({**eerste, "antwoord": {"gegeven": 5}})})]
        for i, ruw in enumerate(vreemd):
            with self.subTest(i):
                pad.write_bytes(ruw)
                self.assertEqual(TM.haal_op(self.leraar), 1)
                self.assertEqual([r.kind.naam for r in RS.van_toets(self.leraar, p.toets)[0]], ["Tom"])
        pad.write_bytes(heel)
        (self.map / f"{p.id}-kladje.werk").write_text("x")
        self.assertEqual(TM.haal_op(self.leraar), 1)
        self.assertEqual(len(RS.van_toets(self.leraar, p.toets)[0]), 2)

    def test_vreemd_antwoord_van_de_leraar(self):
        """Een beschadigd .terug-bestand verandert niets bij het kind."""
        p = self.klastoets()
        a, aya = self.computer("Aya")
        self.werkt(a, p, aya, fout=(5,))
        self.lijst(p)[0].geef_vrij()
        self.lijst(p)
        pad, = self.bestanden("terug")
        d = TM._ontcijfer(pad.read_bytes())
        for anders in ({"id": "AAAAA"}, {"verbeterd": {"99": {"hoe": "goed", "reden": "", "uur": ""}}}, {"verbeterd": {"5": {"hoe": "x", "reden": "", "uur": ""}}},
                       {"verbeterd": 3}, {"verbeterd": {"5": 3}}):
            pad.write_text(TM.KOP + DL.dicht({**d, **anders}))
            self.assertTrue(TM.werk_bij(a))
            self.assertFalse(RS.laad(a, aya.id, p.toets).vrijgegeven)

    def test_niets_verandert_als_er_niets_nieuws_is(self):
        """Een tweede keer versturen schrijft niets: 20 computers belasten de map niet."""
        p = self.klastoets()
        a, aya = self.computer("Aya")
        r = self.werkt(a, p, aya)
        with mock.patch.object(TM, "_schrijf", side_effect=AssertionError):
            self.assertTrue(TM.verstuur(a, r))
            self.assertTrue(TM.werk_bij(a))

    def test_een_volle_klas(self):
        """25 kinderen: ophalen gaat vlot, ook de eerste keer."""
        p = self.klastoets()
        a, *kinderen = self.computer(*(f"Kind {i:02}" for i in range(25)))
        for kind in kinderen:
            self.werkt(a, p, kind)
        begin = time.monotonic()
        self.assertEqual(len(self.lijst(p)), 25)
        self.assertLess(time.monotonic() - begin, 10)

    def test_de_map_van_ict(self):
        with mock.patch.dict(os.environ, LEERAVONTUUR_TOETSMAP=str(self.map)):
            self.assertEqual(TM.map_van(Opslag()), self.map)


DAG = V.DAG


class Gast(Klas):
    def test_dezelfde_gast(self):
        """Voornaam en klasnummer: wie terugkomt, is dezelfde. Nooit in een keuzelijst of als laatste kind."""
        o, aya = self.computer("Aya")
        tom = TM.gast(o, "Tom", "07", "5")
        self.assertEqual((tom.naam, TM.gast(o, " tom", "7", "5").id, AP.klasnummer(tom)), ("Tom (7)", tom.id, "7"))
        self.assertNotEqual(TM.gast(o, "Tom", "8", "5").id, tom.id)
        self.assertEqual(len(TM.gast(o, "x" * 40, "12", "5").naam), TM.NAAM)
        app = App(NepScherm([]), o)
        app.activeer(aya)
        app.activeer(tom)
        self.assertEqual((o.algemeen("laatste_kind"), [k.naam for k in o.kinderen()]), (aya.id, ["Aya"]))


class Aanpassingen(Klas):
    def test_de_limiet(self):
        for tijd, minuten in ((0, 35), (25, 44), (50, 53), (30, 46), (AP.ZONDER, None)):
            self.assertEqual(AP.Aanpassing(tijd).limiet(35), minuten)
        self.assertIsNone(AP.Aanpassing(25).limiet(None))

    def test_wat_niet_klopt_geldt_niet(self):
        for d in (None, 3, [], {"tijd": "25"}, {"tijd": True}, {"tijd": -5}, {"tijd": 999}, {"iets": 1}):
            self.assertFalse(AP.lees(d))
        self.assertEqual(AP.schoon({"12": {"tijd": 25, "reden": "x"}, "13": 3}), {"12": {"tijd": 25}, "13": {}})
        inst = self.opslag.instellingen_van(self.mila.id)
        inst.aanpassing = 3
        self.assertEqual(inst.gecontroleerd().aanpassing, {})

    def test_wat_voorgaat(self):
        """De toets gaat voor op het kind; een gast heeft alleen zijn klasnummer."""
        inst = self.opslag.instellingen_van(self.mila.id)
        inst.aanpassing = {"tijd": 25}
        p = self.publiceer()
        self.assertEqual(AP.voor(p, self.mila, inst).tijd, 25)
        self.assertEqual(AP.voor(PB.replace(p, aanpassingen={self.mila.id: {}}), self.mila, inst).tijd, 0)
        p = PB.verander(self.opslag, p, aanpassingen={"7": {"tijd": 50}})
        gast = TM.gast(self.opslag, "Tom", "7", "5")
        self.assertEqual(AP.voor(PB.laad(self.opslag, p.id), gast, self.opslag.instellingen_van(gast.id)).tijd, 50)

    def test_in_het_verslag_de_maatregel(self):
        af = AF.Afname.nieuw(self.opslag, self.mila.id, self.publiceer().toets, limiet=44, anders=AP.Aanpassing(25))
        r = RS.Resultaat(self.opslag, AF.Afname.laad(self.opslag, self.mila.id, af.toets))
        self.assertIn("Aanpassingen: 25 % meer tijd", [t for t, _ in VS.regels(r)])
        self.assertIn("aanpassing", VS.stand(r))
        self.assertNotIn("aanpassing", "\n".join(t for t, _ in VS.kind_regels(r)).lower())


class Schermen(Klas):
    speel_op = None

    def speel(self, toetsen, id_="", opslag=None):
        self.scherm = NepScherm(toetsen)
        app = App(self.scherm, opslag or self.leraar)
        app.oeps = V.Schermen.fout.__get__(self)
        try:
            app.start(toets=id_)
        except ToetsenOp:
            pass
        return self.scherm.beelden

    LERAAR = [ord("2"), *typ("geheim"), ENTER]

    def test_van_begin_tot_einde(self):
        """De leraar zet een toets klaar met een toetswachtwoord. Een kind zonder account maakt ze op een andere computer. De leraar geeft
        vrij, en het kind ziet zijn resultaat."""
        p = self.publiceer(M.Regel(TAFELS, ((1, 2),)), limiet=20)
        beelden = self.speel([*self.LERAAR, ord("2"), ord("1"), ord("3"), *typ("kort"), ENTER, *typ("geheim"), ENTER, *typ(WW), ENTER, *typ(WW), ENTER])
        self.assertTrue(any("minstens 10 tekens" in b and "te kort" in b for b in beelden))
        self.assertIn("staat in de toetsmap", beelden[-1])
        o, = self.computer()
        kind = [*typ("Tom"), ENTER, *typ("7"), ENTER]
        beelden = self.speel([*kind, ENTER, *typ(WW), ENTER, *typ("1"), ENTER, *typ("1"), ENTER, ord("2"), ENTER], id_=p.id, opslag=o)
        self.assertIn("Je toets is ingeleverd", beelden[-1])
        self.assertNotIn("punten voor het inleveren", beelden[-1])
        beelden = self.speel([*self.LERAAR, ord("4"), ord("1"), ord("1"), ESC, ord("3"), LINKS, ENTER])
        self.assertTrue(any("Tom (7)" in b for b in beelden))
        beelden = self.speel(kind, id_=p.id, opslag=o)
        self.assertIn("op 2", beelden[-1])

    def test_het_wachtwoord_van_ouder_leraar_niet(self):
        self.leraar.zet_ouder_wachtwoord(wachtwoord.maak("lang genoeg 1"))
        self.publiceer()
        leraar = [ord("2"), *typ("lang genoeg 1"), ENTER, ord("2"), ord("1"), ord("3")]
        self.assertIn("Dat is je wachtwoord van ouder/leraar", self.speel([*leraar, *typ("lang genoeg 1"), ENTER])[-1])
        self.assertIn("niet gelijk", self.speel([*leraar, *typ(WW), ENTER, *typ(WW + "x"), ENTER])[-1])

    def test_de_toetsmap_kiezen(self):
        o, = self.computer()
        TM.zet_map(o, None)
        o.zet_ouder_wachtwoord(wachtwoord.maak("geheim"))
        beelden = self.speel([*self.LERAAR, ord("5"), *typ("/bestaat/niet"), ENTER, *[curses.KEY_BACKSPACE] * 40, *typ(f"'{self.map}'"), ENTER, ENTER], opslag=o)
        self.assertTrue(any("kan het programma niet schrijven" in b for b in beelden))
        self.assertEqual((TM.map_van(o), self.bestanden()), (self.map, []))
        self.speel([*self.LERAAR, ord("5"), ord("2")], opslag=o)
        self.assertIsNone(TM.map_van(o))

    def test_de_map_is_er_niet(self):
        """Het kind krijgt te horen dat er niets kwijt is, en de leraar dat zijn lijst oud is."""
        p = self.klastoets(M.Regel(TAFELS, ((1, 2),)))
        a, aya = self.computer("Aya")
        self.werkt(a, p, a.nieuw_kind("Jef", "5"))
        self.lijst(p)
        weg = self.map.with_name("weg")
        self.map.rename(weg)
        beelden = self.speel([ord("2"), ENTER, *typ(WW), ENTER, *typ("1"), ENTER, *typ("1"), ENTER, ord("2"), ENTER], id_=p.id, opslag=a)
        self.assertIn("Er is niets kwijt", beelden[-1])
        self.assertIn("De toetsmap is er nu niet", self.speel([*self.LERAAR, ord("4")])[-1])
        weg.rename(self.map)
        self.speel([], opslag=a)                   # een volgende start is genoeg
        self.assertEqual([r.kind.naam for r in self.lijst(p)], ["Aya", "Jef"])

    def test_aanpassingen_bij_de_toets(self):
        p = self.klastoets(limiet=20)
        self.speel([*self.LERAAR, ord("2"), ord("1"), ord("4"), ord("1"), ord("1"), ord("2"), ESC, ENTER, ord("2"), *typ("7"), ENTER, ord("1"), ord("5"),
                    *typ("30"), ENTER, ESC, ENTER])
        self.assertEqual(PB.laad(self.leraar, p.id).aanpassingen, {self.mila.id: {"tijd": 25}, "7": {"tijd": 30}})
        o, = self.computer()
        self.assertEqual(TM.zoek(o, p.id).aanpassingen["7"], {"tijd": 30})
        self.assertIn("26 minuten", self.speel([*typ("Tom"), ENTER, *typ("7"), ENTER], id_=p.id, opslag=o)[-1])

    def test_kopie_op_het_scherm(self):
        """De map kiezen zet de toetsen die er al waren er meteen in. Een gewiste toets komt terug via Toets openen."""
        p = self.publiceer()
        TM.zet_map(self.leraar, None)
        beelden = self.speel([*self.LERAAR, ord("5"), *typ(str(self.map)), ENTER])
        self.assertIn("komt vanzelf in de toetsmap", beelden[-1])
        self.assertEqual([x.stem for x in self.bestanden("kopie")], [p.id])
        beelden = self.speel([*self.LERAAR, ord("2"), ord("1"), ord("9"), LINKS])
        self.assertIn("Terughalen kan met Toets openen", beelden[-1])
        self.speel([*self.LERAAR, ord("2"), ord("1"), ord("9"), LINKS, ENTER])
        self.assertEqual(PB.alle(self.leraar), [])
        beelden = self.speel([*self.LERAAR, ord("3"), ord("3"), ord("1")])
        self.assertEqual([x.id for x in PB.alle(self.leraar)], [p.id])
        self.assertIn(f"ID {p.id}", beelden[-1])
        self.assertIn("staan al op deze computer", self.speel([*self.LERAAR, ord("3"), ord("3")])[-1])

    def test_een_kopie_start_met_een_wachtwoord(self):
        """Zonder toetswachtwoord: het wachtwoord van ouder/leraar op die computer. Is er daar geen, dan kiest een kind er zelf geen."""
        p = self.publiceer(M.Regel(TAFELS, ((1, 2),)))
        TM.kopieer(self.leraar)
        o, = self.computer()
        kind = [*typ("Tom"), ENTER, *typ("7"), ENTER, ENTER]
        self.assertIn("Deze toets kan hier nog niet starten", self.speel(kind, id_=p.id, opslag=o)[-1])
        self.assertIsNone(o.ouder_wachtwoord())
        o.zet_ouder_wachtwoord(wachtwoord.maak("van hier"))
        self.assertIn("Niet juist", self.speel([*kind, *typ("geheim"), ENTER], id_=p.id, opslag=o)[-1])
        self.assertIn("vraag 1 van 2", self.speel([*kind, *typ("van hier"), ENTER], id_=p.id, opslag=o)[-1].lower())

    def test_wissen_haalt_ze_uit_de_map(self):
        self.klastoets()
        self.speel([*self.LERAAR, ord("2"), ord("1"), ord("9"), LINKS, ENTER])
        self.assertEqual((self.bestanden("klas"), PB.alle(self.leraar)), ([], []))

    def test_aap(self):
        """Willekeurige toetsen bij de leraar, terwijl de map komt en gaat: nooit een fout, en het werk van een kind blijft."""
        p = self.klastoets()
        a, aya = self.computer("Aya")
        self.werkt(a, p, aya, fout=(5,))
        weg = self.map.with_name("weg")
        toetsen = [ENTER, ENTER, ESC, curses.KEY_DOWN, LINKS, *map(ord, "123456780vng")]
        for zaad in range(12 * V.KEER):
            with self.subTest(zaad=zaad):
                rng = random.Random(zaad)
                if zaad % 3 == 2 and self.map.is_dir():
                    self.map.rename(weg)
                self.speel([*self.LERAAR, *(rng.choice(toetsen) for _ in range(100))])
                if weg.is_dir():
                    weg.rename(self.map)
        self.assertEqual(RS.laad(a, aya.id, p.toets).afname.staat, AF.INGELEVERD)


if __name__ == "__main__":
    unittest.main()
