"""Een toets die het programma zelf samenstelt (E9, werk/toetsen.md): kern/toetsen/automatisch.py en "Automatisch" in de bouwer."""

import random
import unittest
from collections import Counter
from datetime import timedelta

from leeravontuur.kern import klok, onboarding, reeks, wachtwoord
from leeravontuur.kern.herhaling import BEHEERST, BEZIG
from leeravontuur.kern.opslag import Opslag
from leeravontuur.kern.toetsen import automatisch as AU
from leeravontuur.kern.toetsen import deel
from leeravontuur.kern.toetsen import matrijs as M
from leeravontuur.kern.toetsen import ontwerp as OW
from leeravontuur.kern.toetsen import publicatie as PB
from leeravontuur.kern.toetsen import raming as R
from leeravontuur.terminal import curriculum as CU
from leeravontuur.terminal.app import App
from leeravontuur.terminal.nepscherm import NepScherm, ToetsenOp
from leeravontuur.terminal.scherm import ESC
from tests.test_toets_bouwer import ENTER, LINKS, VOLGENDE, typ

WISKUNDE = [r for _, rij in CU.toets_stof(CU.VAKKEN[0], "5") for _, r in rij]
LOS = [r for r in WISKUNDE if not M.is_maten(r)]
MATEN = [r for r in WISKUNDE if r.maat]
SLEUTEL = {"lengte": "km>m", "massa": "kg>g"}


class Basis(unittest.TestCase):
    def setUp(self):
        self.opslag = Opslag()
        self.addCleanup(self.opslag.sluit)

    def kind(self, naam="Mila", jaar="5"):
        return self.opslag.nieuw_kind(naam, jaar)

    def oefent(self, kind, regel, stand, dagen=None, n=12, ms=30_000):
        """n antwoorden, zodat het onderwerp deze stand heeft."""
        dagen = {reeks.FRIS: 40}.get(stand, 2) if dagen is None else dagen
        uur = klok.iso(klok.nu() - timedelta(days=dagen))
        s = self.opslag.start_sessie(kind.id, "reeks", regel.vaardigheid, "5")
        for i in range(n):
            sleutel = f"{regel.vaardigheid}:{SLEUTEL[regel.maat]}:{i}" if regel.maat else f"x:{i}"
            self.opslag.bewaar_antwoord(s, kind.id, regel.vaardigheid, "5", "reeks", sleutel, "?", "1", stand != BEZIG or i % 2, tijd_ms=ms, uur=uur)

    def kies(self, kinderen, soort="toets", minuten=30, stof=WISKUNDE, zaad=1):
        return AU.kies(self.opslag, kinderen, stof, soort, "5", minuten, zaad)


class Kern(Basis):
    def test_de_helft_bezig_een_kwart_fris_een_kwart_beheerst(self):
        mila, stand = self.kind(), {}
        for i, r in enumerate(LOS[:24]):
            stand[r.vaardigheid] = (BEZIG, reeks.FRIS, BEHEERST)[i % 3]
            self.oefent(mila, r, stand[r.vaardigheid])
        keuze = self.kies([mila], "examen", 50)
        self.assertEqual((keuze.geoefend, len(keuze.regels)), (True, 8))
        self.assertEqual(Counter(stand[r.vaardigheid] for r in keuze.regels), {BEZIG: 4, reeks.FRIS: 2, BEHEERST: 2})

    def test_alleen_wat_geoefend_en_geleerd_is(self):
        mila = self.kind()
        for r in LOS[:4]:
            self.oefent(mila, r, BEZIG)
        inst = self.opslag.instellingen_van(mila.id)
        inst.niet_geleerd = {LOS[0].menu: klok.dag()}
        self.opslag.bewaar_instellingen(mila.id, inst)
        mag = {r.vaardigheid for r in LOS[1:4] if r.menu != LOS[0].menu}
        self.assertEqual({r.vaardigheid for r in self.kies([mila], minuten=120).regels}, mag)

    def test_wat_lang_geleden_is_gaat_voor(self):
        """Fris houden begint bij het langst geleden, bezig bij het laatst geoefende."""
        mila = self.kind()
        for i, r in enumerate(LOS[:3]):
            self.oefent(mila, r, reeks.FRIS, dagen=20 + 10 * i)
        self.assertEqual([r.vaardigheid for r in self.kies([mila], minuten=5).regels], [LOS[2].vaardigheid])
        tom = self.kind("Tom")
        for i, r in enumerate(LOS[:3]):
            self.oefent(tom, r, BEZIG, dagen=1 + i)
        self.assertEqual([r.vaardigheid for r in self.kies([tom], minuten=5).regels], [LOS[0].vaardigheid])

    def test_een_klas_wat_3_op_de_4_oefenden(self):
        klas = [self.kind(n) for n in ("Mila", "Tom", "Aya", "Noah")]
        for k in klas[:3]:
            self.oefent(k, LOS[0], BEZIG)
        for k in klas[:2]:
            self.oefent(k, LOS[1], BEZIG)
        keuze = self.kies(klas)
        self.assertEqual((keuze.geoefend, [r.vaardigheid for r in keuze.regels]), (True, [LOS[0].vaardigheid]))

    def test_een_maat_heeft_haar_eigen_stand(self):
        mila = self.kind()
        lengte, massa = (next(r for r in MATEN if r.maat == m) for m in SLEUTEL)
        self.oefent(mila, lengte, BEHEERST)
        self.assertEqual((AU.stand_van(self.opslag, mila, lengte)[0], AU.stand_van(self.opslag, mila, massa)), (BEHEERST, None))
        self.assertEqual([r.maat for r in self.kies([mila]).regels], ["lengte"])
        self.assertEqual([OW.stand(self.opslag, [mila], r) for r in (lengte, massa)], [OW.KENT, OW.NIET_GEZIEN])

    def test_de_toets_past_in_de_tijd(self):
        """Elk vak, elke soort, elk leerjaar: nooit langer dan gevraagd, en elk onderwerp krijgt genoeg vragen."""
        for jaar in ("3", "4", "5", "6"):
            for vak in CU.VAKKEN:
                stof = [r for _, rij in CU.toets_stof(vak, jaar) for _, r in rij]
                for soort, minuten in AU.DUUR.items() if stof else ():
                    with self.subTest(jaar=jaar, vak=vak.id, soort=soort):
                        o = OW.nieuw(soort, jaar, titel="Proef")
                        self.assertFalse(o.kies_automatisch(self.opslag, [], stof, minuten))
                        o.reken_limiet()
                        self.assertLessEqual(o.limiet or R.minuten(o.raming()), minuten)
                        onderwerpen, vragen = AU.hoogstens(soort, minuten)
                        vol = o.aantal()[0] >= vragen - 2
                        self.assertTrue(vol or R.minuten(o.raming()) >= minuten * 0.6)
                        self.assertLessEqual(len(o.regels), onderwerpen)
                        self.assertLessEqual(o.aantal()[0], vragen + 1)
                        for r in o.regels:
                            self.assertTrue(M.is_tekst(r) or M.AANWIJZING_VANAF <= r.totaal <= M.OORDEEL_VANAF, M.naam(r))
                            self.assertIsNone(M.tekort(r, jaar))
                        o.stel_samen()
                        self.assertTrue(o.toets.vragen)

    def test_het_tempo_van_het_kind(self):
        """Wie trager werkt, krijgt minder vragen in dezelfde tijd."""
        vlug, traag = self.kind("Mila"), self.kind("Tom")
        for r in LOS[:8]:
            self.oefent(vlug, r, BEZIG, ms=20_000)
            self.oefent(traag, r, BEZIG, ms=180_000)
        aantal = [sum(r.totaal for r in self.kies([k], "examen", 40).regels) for k in (vlug, traag)]
        self.assertGreater(aantal[0], 2 * aantal[1])

    def test_hetzelfde_ontwerp_hetzelfde_voorstel(self):
        self.assertEqual(self.kies([], zaad=5), self.kies([], zaad=5))
        self.assertGreater(len({self.kies([], zaad=z).regels for z in range(8)}), 4)

    def test_niets_over_een_kind_in_de_deelcode(self):
        """Wat er gekozen is, is alles wat de toets zegt: geen naam en geen stand."""
        mila = self.kind("Alexandrine")
        for r in LOS[:6]:
            self.oefent(mila, r, BEZIG)
        o = OW.nieuw("toets", "5", titel="Proef", kinderen=(mila.id,))
        o.kies_automatisch(self.opslag, [mila], WISKUNDE, 30)
        o.stel_samen()
        terug = deel.van_bestand(deel.bestand(PB.Publicatie(o.af())))
        self.assertNotIn("Alexandrine", repr(terug))
        self.assertNotIn(mila.id, repr(terug))

    def test_een_aap(self):
        """Willekeurige kinderen, standen en minuten: altijd een toets die bestaat, en nooit iets wat niet mag."""
        rng = random.Random(9)
        for _ in range(12):
            kinderen = [self.kind(f"Kind {rng.random()}") for _ in range(rng.randint(1, 4))]
            for k in kinderen:
                for r in rng.sample(LOS, rng.randint(0, 9)):
                    self.oefent(k, r, rng.choice((BEZIG, reeks.FRIS, BEHEERST)), n=rng.choice((1, 12)))
                inst = self.opslag.instellingen_van(k.id)
                inst.niet_geleerd = {r.menu: klok.dag() for r in rng.sample(LOS, 5)}
                self.opslag.bewaar_instellingen(k.id, inst)
            keuze = self.kies(kinderen, rng.choice(list(M.SOORTEN)), rng.randint(AU.KORTST, AU.LANGST), zaad=rng.random())
            self.assertTrue(keuze.regels)
            if keuze.geoefend:
                standen = [[OW.stand(self.opslag, [k], r) for k in kinderen] for r in keuze.regels]
                self.assertFalse([s for s in standen if OW.NIET_GELEERD in s or s.count(OW.NIET_GEZIEN) > len(s) / 4])


class Scherm(Basis):
    def setUp(self):
        super().setUp()
        self.mila = self.kind()
        onboarding.klaar(self.opslag)
        self.opslag.zet_ouder_wachtwoord(wachtwoord.maak("geheim"))

    def speel(self, *toetsen):
        def oeps(e):
            raise e
        scherm = NepScherm([ord("2"), *typ("geheim"), ENTER, *toetsen])
        app = App(scherm, self.opslag)
        app.oeps = oeps
        try:
            app.start(toets="")
        except ToetsenOp:
            pass
        return scherm.beelden

    NIEUW = [ord("1"), ENTER, ENTER, ENTER, *typ("Proef"), ENTER]     # nieuwe toets, toets, Mila, 5de, titel
    AUTOMATISCH = ord(str(len(CU.VAKKEN) + 1))

    def test_van_vak_en_duur_tot_id(self):
        for r in LOS[:8]:
            self.oefent(self.mila, r, BEZIG)
        beelden = self.speel(*self.NIEUW, self.AUTOMATISCH, ENTER, ENTER, ENTER, *[VOLGENDE] * 40, ENTER, ENTER, LINKS, ENTER, ENTER)
        p, = PB.alle(self.opslag)
        self.assertLessEqual(p.toets.matrijs.limiet, AU.DUUR["toets"])
        self.assertLessEqual({r.vaardigheid for r in p.toets.matrijs.regels}, {r.vaardigheid for r in LOS[:8]})
        self.assertFalse(any("de onderwerpen komen uit" in b for b in beelden))

    def test_niets_geoefend_staat_er(self):
        beelden = self.speel(*self.NIEUW, self.AUTOMATISCH, ENTER, ENTER)
        self.assertTrue(any("Ze oefenden dit vak nog niet (genoeg): de onderwerpen komen uit" in b for b in beelden))

    def test_wat_er_al_stond_gaat_niet_zomaar_weg(self):
        """Eerst vragen; terug of nee verandert niets."""
        self.speel(*self.NIEUW, ord("1"), ord(" "), ENTER, self.AUTOMATISCH, ESC, self.AUTOMATISCH, ord("j"), ESC)
        o, = OW.alle(self.opslag)
        self.assertEqual([r.vaardigheid for r in o.regels], [WISKUNDE[0].vaardigheid])




if __name__ == "__main__":
    unittest.main()
