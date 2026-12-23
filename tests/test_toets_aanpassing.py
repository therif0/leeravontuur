"""De aanpassingen van een kind bij een toets (E8, werk/toetsen.md): in delen, spelfout telt niet, meer lucht, en de vinkjes.

"Klaar als": elke maatregel staat in het verslag, nergens een diagnose (HetVerslag)."""

import re
import unittest
from pathlib import Path
from unittest import mock

from leeravontuur.kern.toetsen import aanpassing as AP
from leeravontuur.kern.toetsen import afname as AF
from leeravontuur.kern.toetsen import matrijs as M
from leeravontuur.kern.toetsen import recept
from leeravontuur.kern.toetsen import resultaat as RS
from leeravontuur.kern.toetsen import spelfout as SF
from leeravontuur.kern.toetsen import verslag as VS
from leeravontuur.kern.taal import lezen as LZ
from leeravontuur.terminal import leestekst as LT
from leeravontuur.terminal.scherm import ESC
from leeravontuur.terminal.schermen.toetsklas import MAATREGELEN
from tests import test_toets_verslag as V
from tests.test_toets_afname import TAFELS, toets_van
from tests.test_toets_bouwer import ENTER, VOLGENDE, typ

FRANS = "frans.woordenschat.familie"
ALLES = AP.Aanpassing(25, True, True, True, True, True)


class Basis(V.Schermen):
    """De schermhulp van het verslag, zonder zijn tests."""

    def krijgt(self, anders, kind=None):
        kind = kind or self.mila
        inst = self.opslag.instellingen_van(kind.id)
        inst.aanpassing = anders.data()
        self.opslag.bewaar_instellingen(kind.id, inst)

    def met_antwoorden(self, p, antwoorden, anders=AP.Aanpassing(spelfout=True), kind=None):
        """{vast nummer: wat het kind typte}; de rest is juist."""
        af = AF.Afname.nieuw(self.opslag, (kind or self.mila).id, p.toets, anders=anders)
        for plaats, nummer in enumerate(af.nummers):
            af.ga(plaats)
            af.vraag_getoond()
            tekst = antwoorden.get(nummer)
            af.antwoord(tekst or af.vraag(plaats)[1].verwacht, not tekst, None, None)
        af.lever_in()
        return RS.Resultaat(self.opslag, af)

    def bijna(self, p, nummer):
        """Het juiste antwoord met een letter te veel."""
        return dict(p.toets.vragen)[nummer][1].verwacht + "x"


for _naam in [n for n in dir(V.Schermen) if n.startswith("test_")]:
    setattr(Basis, _naam, None)


class DeMaatregelen(Basis):
    def test_bewaren_en_lezen(self):
        self.assertEqual(AP.lees(ALLES.data()), ALLES)
        self.assertEqual(AP.Aanpassing().data(), {})
        self.assertEqual(AP.lees({"delen": 1, "lucht": "ja", "spelfout": None}), AP.Aanpassing())

    def test_elke_maatregel_is_te_kiezen_en_heeft_een_tekst(self):
        self.assertEqual([m[0] for m in MAATREGELEN], list(AP.TEKSTEN))
        self.assertEqual(set(AP.TEKSTEN) | {"tijd"}, set(ALLES.data()))
        self.assertEqual(len(ALLES.teksten), 6)


class InDelen(Basis):
    def punten(self, toets, zaad="x"):
        per_deel = recept.volgorde(toets, zaad)
        return recept.rustpunten(toets, per_deel), [n for d in per_deel for n in d]

    def test_waar_een_pauze_komt(self):
        for n, verwacht in ((4, []), (6, [3]), (10, [5]), (20, [10]), (21, [7, 14])):
            self.assertEqual(self.punten(toets_van(M.Regel(TAFELS, ((1, n),))))[0], verwacht, n)

    def test_de_delen_van_een_examen(self):
        t = toets_van(M.Regel(TAFELS, ((1, 20),)))
        t = recept.Toets(M.replace(t.matrijs, delen=2), t.stukken)
        rust, _ = self.punten(t)
        self.assertEqual(rust, [len(recept.volgorde(t, "x")[0])])

    def test_een_tekst_blijft_heel(self):
        t = toets_van(M.Regel(TAFELS, ((1, 3),)), M.Regel("taal.lezen.teksten", ((1, 6),)))
        for zaad in range(10):
            rust, nummers = self.punten(t, str(zaad))
            for i in rust:
                self.assertIsNot(dict(t.vragen)[nummers[i - 1]][0], dict(t.vragen)[nummers[i]][0])

    def test_het_kind_rust_en_gaat_zelf_verder(self):
        """Na het deel zijn de vragen weg; Enter gaat verder, Esc niet. Terugbladeren geeft geen tweede pauze."""
        self.krijgt(AP.Aanpassing(delen=True))
        p = self.publiceer(M.Regel(TAFELS, ((1, 6),)))
        begin = [ord("1"), ENTER, *typ("geheim"), ENTER, *[k for _ in range(3) for k in (*typ("1"), ENTER)]]
        self.assertIn("Dit deel is klaar", self.speel([*begin, ESC], id_=p.id)[-1])
        self.opslag.verwijder_algemeen(f"{AF.AFNAME}:{self.mila.id}:{p.id}:1")
        beelden = self.speel([*begin, ENTER, *[V.curses.KEY_PPAGE] * 2, *[VOLGENDE] * 3], id_=p.id)
        self.assertEqual(sum("Dit deel is klaar" in b for b in beelden), 1)
        self.assertIn("vraag 5 van 6", beelden[-1])
        r = RS.laad(self.opslag, self.mila.id, p.toets)
        self.assertEqual([(s.wat, s.reden) for s in r.stops][0], (AF.PAUZE, "einde van een deel"))
        self.assertIn("in delen", "\n".join(t for t, _ in VS.regels(r)))

    def test_wie_dat_niet_heeft_merkt_niets(self):
        p = self.publiceer(M.Regel(TAFELS, ((1, 6),)))
        self.assertEqual(AF.Afname.nieuw(self.opslag, self.mila.id, p.toets, anders=AP.Aanpassing(25)).rust, [])


class Spelfout(Basis):
    def vraag(self, juist, invoer="tekst"):
        return mock.Mock(invoer=invoer, verwacht=juist)

    def misschien(self, juist, typte, invoer="tekst", vaardigheid="taal.woordenschat.x", diagnose=None):
        return SF.misschien(self.vraag(juist, invoer), vaardigheid, {"gegeven": typte, "goed": False, "diagnose": diagnose})

    def test_bijna_juist(self):
        for juist, typte in (("scherp", "scherb"), ("scherp", "schrep"), ("vijf over tien", "vijv over tien"), ("madame", "madamme"), ("père", "pere"),
                             ("chien", "chein")):
            self.assertTrue(self.misschien(juist, typte), (juist, typte))

    def test_niet_bijna_juist(self):
        for juist, typte in (("scherp", "stomp"), ("père", "mère, "), ("le", "la"), ("12 cm", "13 cm"), ("vijf over tien", "tien over vijf"), ("chat", "chien")):
            self.assertFalse(self.misschien(juist, typte), (juist, typte))

    def test_waar_spelling_het_antwoord_is(self):
        for v in ("taal.spelling.meervoud", "taal.werkwoordspelling.tt", "frans.werkwoorden.er"):
            self.assertFalse(self.misschien("bomen", "boomen", vaardigheid=v))
        self.assertFalse(self.misschien("scherp", "scherb", diagnose="x"), "een herkende denkfout is geen spelfout")
        self.assertFalse(self.misschien("a) lessen", "b) lessen", invoer="meerkeuze"))

    def test_de_leraar_beslist(self):
        """Tot dan 0 punten en een ?. Zonder de maatregel is het gewoon fout."""
        p = self.publiceer(M.Regel(FRANS, ((1, 4),)))
        r = self.met_antwoorden(p, {1: self.bijna(p, 1), 2: "iets anders"})
        self.assertEqual([x.hoe for x in r.regels], [RS.SPELFOUT, RS.FOUT, RS.GOED, RS.GOED])
        self.assertEqual((r.score, r.na_te_kijken), ((2, 4), 1))
        self.assertIn("1 na te kijken", VS.stand(r))
        self.assertIn("beslis jij", "\n".join(t for t, _ in VS.regels(r)))
        r.verbeter(1, RS.GOED, "een spelfout")
        self.assertEqual((r.score, r.na_te_kijken), ((3, 4), 0))
        r.verbeter(1, RS.FOUT, "")
        self.assertEqual((r.score, r.na_te_kijken), ((2, 4), 0))
        gewoon = self.met_antwoorden(p, {1: self.bijna(p, 1)}, AP.Aanpassing(), self.opslag.nieuw_kind("Tom", "5"))
        self.assertEqual(gewoon.regels[0].hoe, RS.FOUT)

    def test_vrijgeven_zonder_beslissing(self):
        """Dan telt het als fout, en het scherm waarschuwt eerst."""
        p = self.publiceer(M.Regel(FRANS, ((1, 4),)))
        self.met_antwoorden(p, {1: self.bijna(p, 1)})
        beelden = self.speel([*self.NAAR, ord("1"), ord("3"), V.curses.KEY_LEFT, ENTER])
        self.assertTrue(any("1 antwoord is bijna juist en nog niet nagekeken" in b for b in beelden))
        r = RS.laad(self.opslag, self.mila.id, p.toets)
        self.assertEqual((r.regels[0].hoe, r.na_te_kijken), (RS.FOUT, 0))
        self.assertNotIn("spelfout", "\n".join(t for t, _ in VS.kind_regels(r)))

    def test_op_het_scherm(self):
        """G en F zijn genoeg: de reden is al bekend."""
        p = self.publiceer(M.Regel(FRANS, ((1, 4),)))
        self.met_antwoorden(p, {1: self.bijna(p, 1), 2: self.bijna(p, 2)})
        beelden = self.speel([*self.NAAR, ord("1"), ord("1"), ord("1"), ENTER, ord("g"), VOLGENDE, ord("f"), ord("t"), ord("f")])
        self.assertTrue(any("[F] toch fout" in b for b in beelden))
        r = RS.laad(self.opslag, self.mila.id, p.toets)
        self.assertEqual([(n, v["hoe"], v["reden"]) for n, v in r.verbeterd.items()], [(1, RS.GOED, "een spelfout"), (2, RS.FOUT, "")])

    def test_meteen_wacht_op_de_leraar(self):
        """Een toets met het resultaat meteen: is iets bijna juist, dan kijkt eerst de leraar."""
        self.krijgt(AP.Aanpassing(spelfout=True))
        p = self.publiceer(M.Regel(FRANS, ((1, 1),)), meteen=True)
        for typte, vrij in ((self.bijna(p, 1), False), ("iets anders", True)):
            self.opslag.verwijder_algemeen(f"{AF.AFNAME}:{self.mila.id}:{p.id}:1")
            self.speel([ord("1"), ENTER, *typ("geheim"), ENTER, *typ(typte), ENTER, ord("2")], id_=p.id)
            r = RS.laad(self.opslag, self.mila.id, p.toets)
            self.assertEqual((r.ingeleverd, bool(r.na_te_kijken), bool(r.vrijgegeven)), (True, not vrij, vrij))


class MeerLucht(Basis):
    def test_elke_zin_apart(self):
        """Geen zin verdwijnt, tussen 2 zinnen staat altijd een lege regel, en elke pagina past."""
        for t in LZ.teksten()[::4]:
            self.controleer(LZ.model_van(t))

    def controleer(self, model):
        lijnen, bladen = LT.paginas_van(model, True)
        gewoon, _ = LT.paginas_van(model)

        def woorden(ls):
            return " ".join("".join(t for t, _ in st).strip() for st, _ in ls if st).split()
        self.assertEqual(woorden(lijnen), woorden(gewoon))
        for van, tot in bladen:
            self.assertLessEqual(tot - van, LT.PAGINA_H)
        lijsten = {a for a, (lijst, _) in enumerate(model.alineas) if lijst}
        for stukken, a in lijnen:
            if a not in lijsten:
                self.assertLessEqual(len({n for _, n in stukken}), 1)

    def test_in_de_toets(self):
        """Het kind met de maatregel ziet ze, een ander niet; de vragen zijn dezelfde."""
        t = toets_van(M.Regel("taal.lezen.teksten", ((1, 6),)))
        for _, (_, v) in t.vragen:
            self.controleer(v.model)
        p = V.PB.Publicatie(t, gemaakt=V.klok.iso())
        V.PB.bewaar(self.opslag, p)
        tom = self.opslag.nieuw_kind("Tom", "5")
        self.krijgt(AP.Aanpassing(lucht=True))
        for toets, kind, luchtig in (("1", self.mila, True), ("2", tom, False)):
            beeld = self.speel([ord(toets), ENTER, *typ("geheim"), ENTER], id_=p.id)[-1]
            model = AF.Afname.laad(self.opslag, kind.id, t).vraag(0)[1].model
            self.assertTrue(self.toont(beeld, model, luchtig))

    @staticmethod
    def toont(beeld, model, luchtig):
        """Staat er precies één pagina van deze tekst op het scherm?"""
        rijen = [r.strip("│").strip(f" {LT.KANT}") for r in beeld.split("\n") if r.startswith("│")]
        lijnen, bladen = LT.paginas_van(model, luchtig)
        paginas = [["".join(t for t, _ in st).strip() for st, _ in lijnen[van:tot]] for van, tot in bladen]
        return any(rijen[i:i + len(q)] == q for q in paginas for i in range(len(rijen)))


class HetVerslag(Basis):
    def test_elke_maatregel_en_nooit_waarom(self):
        p = self.publiceer()
        r = self.met_antwoorden(p, {}, ALLES)
        tekst = "\n".join(t for t, _ in VS.regels(r))
        for maatregel in ALLES.teksten:
            self.assertIn(maatregel, tekst)
        self.assertNotIn("aanpassing", "\n".join(t for t, _ in VS.kind_regels(r)).lower())

    def test_nergens_een_diagnose(self):
        """Het programma toont en bewaart nergens zo een woord."""
        woorden = re.compile(r"dyslex|dyscalc|adhd|autis|stoornis", re.I)
        for pad in [*Path("leeravontuur").rglob("*.py"), *Path("inhoud").rglob("*.json")]:
            self.assertIsNone(woorden.search(pad.read_text(encoding="utf-8")), pad)


if __name__ == "__main__":
    unittest.main()
