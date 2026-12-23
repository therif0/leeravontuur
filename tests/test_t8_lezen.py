"""T8 (0.62.0): Begrijpend lezen: de leestekst (TB5) en de teksten van het 5de (kern/taal/lezen.py,
terminal/leestekst.py)."""

import curses
import os
import random
import re
import unittest
from datetime import datetime, timedelta
from unittest import mock

from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.kern import herhaling, klok
from leeravontuur.kern.modellen import LETTERS
from leeravontuur.kern.taal import lezen as LZ
from leeravontuur.terminal.oefenaar import Oefenaar
from leeravontuur.terminal.tekst import regels
from leeravontuur.terminal import leestekst as LT
try:
    from .test_schermen import ESC, OK, Basis, hm, naar
except ImportError:
    from test_schermen import ESC, OK, Basis, hm, naar

O = LZ.TEKSTEN_LEZEN
SOORTEN = set(LZ.TIPS) - {"waar"}
DOELEN = {"informeren", "instructie", "overtuigen", "genieten"}


class TestTeksten(unittest.TestCase):
    def test_twintig_teksten_van_het_5de_in_de_vier_leesdoelen(self):
        t5 = [t for t in LZ.teksten() if t["leerjaar"] == "5"]
        self.assertGreaterEqual(len(t5), 36)   # 1.5.0: minstens 30 (werk/taal/leesteksten.md) en 6 uit de heilige boeken
        self.assertEqual({t["doel"] for t in t5}, DOELEN)
        self.assertEqual(len({t["id"] for t in LZ.teksten()}), len(LZ.teksten()))

    def test_elke_vraag_is_volledig_en_eenduidig(self):
        for t in LZ.teksten():
            zinnen = [z for _, z in LZ.eenheden(t)]
            self.assertTrue(4 <= len(t["vragen"]) <= 8, t["id"])   # T9: verhalen tot 8 (literatuurvragen)
            alle = LZ.alle_vragen(t)   # de ids van reeks A en B zijn samen uniek (ze staan in de bewaarde sleutels)
            self.assertEqual(len({q["id"] for q in alle}), len(alle), t["id"])
            for q in alle:
                naam = f"{t['id']}/{q['id']}"
                self.assertIn(q["soort"], SOORTEN, naam)
                self.assertLessEqual(len(q["vraag"]), 108, naam)
                self.assertEqual(len(q["fout"]), 3, naam)
                self.assertNotIn(q["juist"], q["fout"], naam)
                self.assertTrue(set(q["fout"].values()) <= set(LZ.DENKFOUT_TEKST), naam)
                self.assertTrue(q.get("uitleg"), naam)
                for veld in ("bron", "licht"):
                    stukjes = q.get(veld) or []
                    for stuk in [stukjes] if isinstance(stukjes, str) else stukjes:  # elk staat in precies één zin
                        self.assertEqual(sum(stuk in z for z in zinnen), 1, f"{naam} {veld}")
                if q.get("waar"):
                    self.assertTrue(q.get("bron"), naam)
                if q["soort"] in ("verwijs", "signaal"):
                    self.assertTrue(q.get("licht"), naam)   # "in de gekleurde zin": er moet een zin oplichten

    def test_elke_tekst_van_het_5de_en_het_6de_heeft_een_tweede_reeks(self):
        for t in LZ.teksten():
            if t["leerjaar"] in "56":
                self.assertGreaterEqual(len(t["vragen_b"]), 5, t["id"])

    def test_de_denkfouten_zijn_kort_en_geregistreerd(self):
        from leeravontuur.kern import vaardigheden
        for code, tekst in LZ.DENKFOUT_TEKST.items():
            self.assertLessEqual(len(tekst), 112, code)
            self.assertIn(code, vaardigheden.DENKFOUTEN)

    def test_de_leerstof_is_smal(self):
        for regel, _ in LZ.SPIEKBRIEF:
            self.assertLessEqual(len(regel), 56, regel)
        for kop in LZ.KOP.values():
            self.assertIn((kop, "accent"), LZ.SPIEKBRIEF)


class TestReeks(unittest.TestCase):
    def test_een_reeks_is_een_tekst_met_waar_staat_het(self):
        vs = O.reeks_vragen("5", set(), random.Random(4))
        teksten = {v.data["tekst"] for v in vs}
        self.assertEqual(len(teksten), 1)
        t = LZ.tekst(teksten.pop())
        waar = [q for q in t["vragen"] if q.get("waar")]
        self.assertEqual(len(vs), len(t["vragen"]) + len(waar))
        for i, v in enumerate(vs):
            if v.invoer == "leestekst_zin":   # meteen na zijn vraag, die de zin nog niet toont
                self.assertEqual(vs[i - 1].data["vraag"], v.data["vraag"])
                self.assertTrue(vs[i - 1].data["waar_volgt"])
                self.assertIn(vs[i - 1].tekst, v.tekst)

    def test_eerst_een_tekst_die_je_nog_niet_las(self):
        gezien, volgorde = {}, []
        aantal = len([t for t in LZ.teksten() if t["leerjaar"] == "5"])
        for dag in range(aantal):
            vs = O.reeks_vragen("5", gezien, random.Random(dag))
            volgorde.append(vs[0].data["tekst"])
            gezien.update({v.sleutel: f"2026-10-{dag + 1:02d}" for v in vs})
        self.assertEqual(len(set(volgorde)), aantal)   # elke tekst één keer
        vs = O.reeks_vragen("5", gezien, random.Random(3))   # alles gelezen: wat het langst geleden is
        self.assertEqual(vs[0].data["tekst"], volgorde[0])

    def test_eerst_reeks_a_dan_b_dan_om_beurten(self):
        t, gezien, volgorde = LZ.tekst("l5_bever"), {}, []
        a = {q["id"] for q in t["vragen"]}
        for dag in range(4):
            vs = O.reeks_vragen("5", gezien, random.Random(dag), tekst=t)
            volgorde.append("A" if vs[0].data["vraag"] in a else "B")
            gezien.update({v.sleutel: f"2026-10-{dag + 1:02d}" for v in vs})
        self.assertEqual(volgorde, ["A", "B", "A", "B"])

    def test_de_keuze_zegt_waar_nog_nieuwe_vragen_bij_horen(self):
        """Nieuwe teksten eerst, dan wat nog een tweede reeks heeft, dan de rest."""
        gezien, standen = {}, []
        t5 = [t for t in LZ.teksten() if t["leerjaar"] == "5"]
        for reeks, stand in (("vragen", LZ.ANDERE), ("vragen_b", LZ.GELEZEN)):
            for i, t in enumerate(t5):
                gezien.update({f"{O.id}:lt/{t['id']}/{q['id']}": f"2026-1{len(standen)}-{i % 28 + 1:02d}" for q in t[reeks]})
            rij = O.keuze("5", gezien, random.Random(0))
            standen.append({st for _, st in rij})
            self.assertEqual(standen[-1], {stand})
            opties, info = O.keuze_tekst(rij)
            self.assertEqual(info, LZ.KEUZE_INFO[stand])
            self.assertTrue(all(LZ.STAND_TEKST[stand] in uitleg for _, uitleg in opties))
        self.assertIsNone(O.keuze_tekst(O.keuze("5", {}, random.Random(0)))[1])

    def test_elke_vraag_heeft_juist_een_juist_antwoord(self):
        for t in LZ.teksten():
            for q in LZ.alle_vragen(t):
                v = O.vraag(t, q, random.Random(1))
                self.assertEqual(v.model.opties.count(q["juist"]), 1)
                self.assertTrue(O.nakijken(v, O.lees_vraag(v, LETTERS[v.model.juist])))
                for f, code in q["fout"].items():
                    self.assertFalse(O.nakijken(v, f))
                    self.assertEqual(O.diagnose(v, f)[0], code)
                if q.get("bron"):
                    w = O.vraag(t, q, random.Random(1), waar=True)
                    self.assertTrue(O.nakijken(w, O.lees_vraag(w, f"zin {w.antwoord + 1}")))
                    self.assertEqual(w.verwacht, f"‘{LZ.eenheden(t)[w.antwoord][1]}’")

    def test_waar_staat_het_herkent_een_woord_uit_de_vraag(self):
        t = LZ.tekst("l5_bever")
        q = next(x for x in t["vragen"] if x["id"] == "staart")
        w = O.vraag(t, q, random.Random(0), waar=True)
        zinnen = [z for _, z in LZ.eenheden(t)]
        ander = zinnen.index("Met zijn platte staart erbij kan hij meer dan een meter lang worden.")
        self.assertEqual(O.diagnose(w, ander)[0], "bl_zelfde_woord")   # 'staart' staat erin, het antwoord niet
        self.assertEqual(O.diagnose(w, zinnen.index("Achter de dam stijgt het water."))[0], "bl_terugzoeken")

    def test_herhaling_maakt_dezelfde_vraag(self):
        for groep in ("lt/l5_tent/het", "lt/l5_tent/tent/waar"):
            v = O.maak_herhaling({"onderwerp": groep}, "5")
            self.assertEqual(v.data["onderwerp"], groep)
            self.assertFalse(v.data.get("waar_volgt"))   # alleen: de uitleg toont dan wel waar het staat
        v = O.maak_herhaling({"onderwerp": "lt/bestaat_niet/x"}, "5")   # oude of kapotte data: een gewone vraag
        self.assertTrue(v.sleutel.startswith(O.id))
        self.assertEqual(O.onderwerp_van_sleutel(v.sleutel), v.data["onderwerp"])

    def test_tips_en_de_alinea(self):
        t = LZ.tekst("l5_bever")
        q = next(x for x in t["vragen"] if x["id"] == "ingang")
        v = O.vraag(t, q, random.Random(0))
        self.assertEqual(O.alinea(v), 2)
        self.assertIn("alinea 2", O.tips(v)[1])
        q = next(x for x in t["vragen"] if x["id"] == "hoofd")
        self.assertNotIn("Het staat in alinea", O.tips(O.vraag(t, q, random.Random(0)))[1])

    def test_een_tabel_of_lijstje_is_geen_alinea(self):
        for t_id, woord in (("l5_sportdag", "de tabel"), ("l5_pannenkoeken", "het lijstje")):
            t = LZ.tekst(t_id)
            tips = [O.tips(O.vraag(t, q, random.Random(0)))[1] for q in t["vragen"]]
            self.assertTrue(any(woord in x for x in tips), (t_id, tips))
        t = LZ.tekst("l5_sportdag")   # alinea 1, de tabel, dan alinea 2: de bus
        q = next(x for x in t["vragen"] if x["id"] == "bus")
        self.assertIn("alinea 2", O.tips(O.vraag(t, q, random.Random(0)))[1])

    def test_de_uitleg_verklapt_de_zin_niet_als_waar_staat_het_volgt(self):
        vs = O.reeks_vragen("5", set(), random.Random(2))
        for v in vs:
            if v.data.get("waar_volgt"):
                self.assertNotIn("‘", " ".join(O.uitleg(v)))


class TestRegels(unittest.TestCase):
    def test_de_tekst_breekt_af_en_houdt_de_zinnen(self):
        t = LZ.tekst("l5_sportdag")
        m = LZ.model_van(t)
        lijnen = LT.regels_van(m, 40)
        for stukken, _ in lijnen:
            self.assertLessEqual(sum(len(x) for x, _ in stukken), 40)
        alle = " ".join("".join(x for x, n in st) for st, _ in lijnen)
        for _, z in LZ.eenheden(t):
            self.assertIn(z.split()[0], alle)
        nummers = [n for st, _ in lijnen for _, n in st]
        self.assertEqual(sorted(set(nummers)), list(range(len(LZ.eenheden(t)))))
        self.assertIn(([], 1), lijnen)   # een lege regel tussen de alinea's


def vaste_reeks(t_id, vragen="vragen"):
    t = LZ.tekst(t_id)

    def reeks(self, leerjaar, gezien=None, rng=None, tekst=None):
        uit = []
        for q in t[vragen]:
            uit.append(self.vraag(t, q, random.Random(0), leerjaar="5"))
            if q.get("waar"):
                uit[-1].data["waar_volgt"] = True
                uit.append(self.vraag(t, q, random.Random(0), waar=True, leerjaar="5"))
        return uit
    return mock.patch.multiple(type(O), reeks_vragen=reeks, zelf_kiezen=False)   # deze tekst: niets te kiezen


class TestScherm(Basis):
    def speel_tekst(self, t_id, toetsen, vragen="vragen", **opties):
        with vaste_reeks(t_id, vragen):
            scherm, app = self.speel([*naar(O.id, "Enter", niveau=OK), *toetsen, ESC, ESC], **opties)
        for b in scherm.beelden:
            for regel in b.splitlines():
                self.assertLessEqual(len(regel), opties.get("breedte", 120), regel)
        return scherm, app.opslag.recente_antwoorden(app.kind.id, O.id, 20)

    def eerste(self, t_id):
        t = LZ.tekst(t_id)
        return O.vraag(t, t["vragen"][0], random.Random(0)), O.vraag(t, t["vragen"][0], random.Random(0), waar=True)

    def test_vraag_en_waar_staat_het_met_toetsen(self):
        v, w = self.eerste("l5_tent")   # Waar stond de tent? Daarna: waar staat het?
        zin = w.antwoord
        scherm, a = self.speel_tekst("l5_tent", [LETTERS[v.model.juist], OK, *[curses.KEY_DOWN] * zin, OK])
        self.assertTrue(self.ergens(scherm, "Kamperen in de tuin"))
        self.assertTrue(self.ergens(scherm, "Waar stond de tent?"))
        self.assertTrue(self.ergens(scherm, "Waar staat het antwoord?"))
        self.assertTrue(self.ergens(scherm, "Een tekst"))   # de broodkruimel: geen reeks van 10
        self.assertEqual([x["juist"] for x in a[:2]], [True, True], a)
        self.assertEqual(a[0]["gegeven"], f"zin {zin + 1}")

    def test_waar_staat_het_met_de_muis_en_een_tweede_kans(self):
        v, w = self.eerste("l5_tent")
        scherm, a = self.speel_tekst("l5_tent", [LETTERS[v.model.juist], OK, ("klik_op", ("zin", 0)),
                                                  ("klik_op", ("zin", w.antwoord))])
        self.assertTrue(self.ergens(scherm, LZ.DENKFOUT_TEKST["bl_terugzoeken"][:40]))
        self.assertTrue(a[0]["juist"], a)

    def test_een_foute_keuze_geeft_de_denkfout_en_de_tip_scrolt(self):
        t = LZ.tekst("l5_sleutel")
        v = O.vraag(t, t["vragen"][0], random.Random(0))
        fout = next(f for f, c in t["vragen"][0]["fout"].items() if c == "bl_eigen_kennis")
        scherm, a = self.speel_tekst("l5_sleutel", [curses.KEY_F1, curses.KEY_F1,
                                                     ("klik_op", ("optie", v.model.opties.index(fout)))])
        self.assertTrue(self.ergens(scherm, "Tip 2 van 2"))
        self.assertTrue(self.ergens(scherm, "alinea 2"))
        self.assertTrue(self.ergens(scherm, "Nog eens F1: de leerstof."))   # de hele tip past, ook op 80 × 24
        self.assertTrue(self.ergens(scherm, LZ.DENKFOUT_TEKST["bl_eigen_kennis"][:40]))
        self.assertFalse(a[0]["juist"], a)

    def test_naast_het_einde_van_een_zin_klikken_kiest_die_zin(self):
        """De klikzone van het laatste stuk van een regel loopt tot aan de rand van het vak (120 breed: kolom 96, de binnenkant van het vak)."""
        v, w = self.eerste("l5_tent")
        with vaste_reeks("l5_tent"):
            scherm, app = self.speel([*naar(O.id, "Enter", niveau=OK), LETTERS[v.model.juist], OK,
                                      ("klik_rand", ("zin", w.antwoord)), ESC, ESC])
        self.assertEqual(scherm.laatste_klik[1], 96)
        a = app.opslag.recente_antwoorden(app.kind.id, O.id, 2)
        self.assertTrue(a[0]["juist"], a)

    def test_bladeren_in_de_tekst(self):
        scherm, _ = self.speel_tekst("l5_bever", [curses.KEY_NPAGE, curses.KEY_NPAGE, ("wiel", 1), ("wiel", -1)])
        nrs = [re.search(r"pagina (\d) van (\d)", b).groups() for b in scherm.beelden if "pagina" in b]
        laatste = nrs[0][1]
        self.assertEqual(nrs[0], ("1", laatste))
        self.assertIn((laatste, laatste), nrs)
        self.assertTrue(self.ergens(scherm, "natuur rijker."))   # de laatste zin
        zien = [b for b in scherm.beelden if f"pagina {laatste} van {laatste}" in b][0]
        self.assertIn("◀ PgUp", zien)
        self.assertNotIn("PgDn ▶", zien)

    def test_dezelfde_paginas_op_elk_scherm(self):
        """"Het stond op pagina 2" klopt altijd: elke pagina begint op elke grootte met dezelfde regel."""
        begin = {}
        for h, b in ((30, 120), (40, 120)):
            scherm, _ = self.speel_tekst("l5_bever", [curses.KEY_NPAGE, curses.KEY_NPAGE], hoogte=h, breedte=b)
            for beeld in scherm.beelden:
                m = re.search(r"pagina (\d) van (\d)", beeld)
                if m:
                    regels = beeld.splitlines()
                    i = next(i for i, r in enumerate(regels) if "┤ De bever" in r or "bever" in r and "┤" in r)
                    eerste = next(r[2:78].strip(" │▸") for r in regels[i + 1:] if r[2:78].strip(" │▸"))
                    begin.setdefault(m.groups(), set()).add(eerste[:40])
        self.assertGreaterEqual(len(begin), 3)
        self.assertTrue(all(len(x) == 1 for x in begin.values()), begin)

    def test_tip_2_slaat_de_pagina_open_met_een_pijl(self):
        """De tweede tip: de pagina met de juiste alinea, met ▸ naast elke regel ervan."""
        t = LZ.tekst("l5_bever")
        v = O.vraag(t, t["vragen"][0], random.Random(0))
        scherm, _ = self.speel_tekst("l5_bever", [curses.KEY_END, curses.KEY_F1, curses.KEY_F1])
        lijnen, bladen = LT.paginas_van(v.model)
        nr = next(i for i, (van, tot) in enumerate(bladen) if any(a == O.alinea(v) - 1 and st for st, a in lijnen[van:tot]))
        beeld = next(b for b in reversed(scherm.beelden) if "Tip 2 van" in b)
        self.assertIn(f"pagina {nr + 1} van", beeld)
        hoog = sum(1 for st, a in lijnen if st and a == O.alinea(v) - 1)
        self.assertGreaterEqual(beeld.count("│▸"), hoog)

    def test_een_open_tip_staat_er_helemaal_op(self):
        """Een pagina past altijd helemaal, en toch wordt geen tip afgeknipt (120 × 30, elke vraag, tip 1 en 2)."""
        echt, kort = LT.LeestekstScherm.teken_tekstvak, []

        def tekstvak(scherm, obj, r, bezig, goed):
            lijnen, bladen = LT.paginas_van(obj.m)
            if r.h - 2 < min(LT.PAGINA_H, max(tot - van for van, tot in bladen)):
                kort.append(("tekst", obj.m.titel, r.h))
            return echt(scherm, obj, r, bezig, goed)

        def tipvak(scherm, r, titel, onder, tekst, rol):
            if len(regels(tekst, r.binnen.w)) > r.h - 2:
                kort.append(("tip", tekst))
        with mock.patch.object(LT.LeestekstScherm, "teken_tekstvak", tekstvak), \
                mock.patch.object(Oefenaar, "teken_tipvak", tipvak):
            for t, vragen in [(t, r) for t in LZ.teksten() for r in ("vragen", "vragen_b") if r in t]:
                toetsen = []
                for q in t[vragen]:
                    v = O.vraag(t, q, random.Random(0))
                    toetsen += [curses.KEY_F1, curses.KEY_F1, LETTERS[v.model.juist], OK]
                    if q.get("waar"):
                        w = O.vraag(t, q, random.Random(0), waar=True)
                        toetsen += [curses.KEY_F1, curses.KEY_F1, *[curses.KEY_DOWN] * w.antwoord, OK, OK]
                self.speel_tekst(t["id"], toetsen, vragen)
        self.assertEqual(kort, [])

    def test_elke_tekst_past_op_elke_grootte(self):
        """De hele tekst juist en fout doorlopen (vraag, waar staat het, uitleg) op 120×30 en 120×40: geen regel
        te breed of te hoog (speel_tekst kijkt de breedte na)."""
        for t, vragen in [(t, r) for t in LZ.teksten() for r in ("vragen", "vragen_b") if r in t]:
            toetsen, n = [], 0
            for q in t[vragen]:
                v = O.vraag(t, q, random.Random(0))
                toetsen += [LETTERS[(v.model.juist + 1) % len(v.model.opties)], OK]   # fout: de denkfout en de uitleg
                n += 1
                if q.get("waar"):
                    w = O.vraag(t, q, random.Random(0), waar=True)
                    toetsen += [*[curses.KEY_DOWN] * w.antwoord, OK, OK]   # juist, dan Enter = volgende vraag
                    n += 1
            for h, b in ((30, 120), (40, 120)) if vragen == "vragen" else ((30, 120),):   # reeks B: dezelfde tekst
                with self.subTest(tekst=t["id"], vragen=vragen, grootte=(h, b)):
                    scherm, a = self.speel_tekst(t["id"], toetsen, vragen, hoogte=h, breedte=b)
                    for beeld in scherm.beelden:
                        self.assertLessEqual(len(beeld.splitlines()), h)
                    self.assertTrue(self.ergens(scherm, t["titel"]))
                    self.assertTrue(self.ergens(scherm, f"Je score: {n - len(t[vragen])} / {n}"),
                                    "elke vraag beantwoord: de vragen fout, waar staat het juist")

    def test_na_de_reeks_de_echte_uitleg_en_de_zin(self):
        """Na de reeks volgt 'Waar staat het?' niet meer: het resultaat geeft de echte uitleg (geen 'volgende vraag'),
        en bij Fouten opnieuw licht de zin met het antwoord op."""
        t = LZ.tekst("l5_bever")
        v = O.vraag(t, t["vragen"][0], random.Random(0))
        w = O.vraag(t, t["vragen"][0], random.Random(0), waar=True)
        fout = LETTERS[(v.model.juist + 1) % 4]
        scherm, _ = self.speel_tekst("l5_bever", [fout, OK, *[curses.KEY_DOWN] * w.antwoord, OK, OK,
                                                   ESC, curses.KEY_LEFT, OK])   # dan stoppen
        resultaat = next(b for b in scherm.beelden if "Je score" in b)
        self.assertNotIn("volgende vraag", resultaat)
        self.assertIn(O.uitleg(v)[0][:30], resultaat)
        self.assertTrue(LT.LeestekstInvoer(v, O).toon_bron())   # zo stelt Fouten opnieuw de vraag opnieuw

    def test_in_het_resultaat_geen_vraagteken_achter_de_vraag(self):
        from leeravontuur.terminal.werkwijze import vraagtekst
        _, w = self.eerste("l5_tent")
        self.assertTrue(vraagtekst(w).endswith("?)"), vraagtekst(w))

    def test_de_cursor_volgt_het_bladeren(self):
        """Eerst bladeren (PgDn), dan ↓: de cursor begint bij de eerste zin van die pagina; de tekst springt niet
        terug naar pagina 1."""
        _, w = self.eerste("l5_sleutel")
        obj = LT.WaarInvoer(w, O)
        obj.zichtbaar = {7, 8, 9}
        obj.toets(curses.KEY_DOWN)
        self.assertEqual(obj.zin, 7)
        obj.zichtbaar, obj.zin = {7, 8, 9}, 0
        obj.toets(curses.KEY_UP)
        self.assertEqual(obj.zin, 9)
        scherm, _ = self.speel_tekst("l5_sleutel", [LETTERS[0], OK, curses.KEY_NPAGE, curses.KEY_NPAGE,
                                                     curses.KEY_DOWN])
        na = [b for b in scherm.beelden if "Waar staat het antwoord" in b and "│▸" in b]
        self.assertTrue(na and "pagina 3 van" in na[-1], "de cursor staat op de pagina die open ligt")

    @mock.patch.dict(os.environ, {"LEERAVONTUUR_DEBUG": "1"})   # een echte fout faalt de test (geen "Oei")
    def test_herhalen_toont_de_hele_tekst(self):
        """Een foute vraag van gisteren komt terug bij Herhalen, met de hele tekst (ook de stap Waar staat het?)."""
        o = self.opslag(("Test", "5"))
        kind = o.kinderen()[0]
        klok.zet(datetime.now().astimezone() - timedelta(days=1))
        herhaling.fout(o, kind.id, O.id, "lt/l5_tent/tent/waar", {"onderwerp": "lt/l5_tent/tent/waar"})
        klok.zet(None)
        scherm, _ = self.speel([OK, OK, hm("Herhalen"), "1", OK, OK, ESC, ESC, ESC], opslag=o)
        self.assertTrue(self.ergens(scherm, "Herhalen (1)"))
        self.assertTrue(self.ergens(scherm, "Kamperen in de tuin"))
        self.assertTrue(self.ergens(scherm, "Waar staat het antwoord?"))

    @mock.patch.dict(os.environ, {"LEERAVONTUUR_DEBUG": "1"})
    def test_na_de_tekst_fouten_opnieuw_en_gelijkaardig(self):
        """Na een gestopte tekst: F (de foute vragen opnieuw) en G (gelijkaardig) tonen weer de hele tekst."""
        t = LZ.tekst("l5_tent")
        v = O.vraag(t, t["vragen"][0], random.Random(0))
        fout = LETTERS[(v.model.juist + 1) % 4]
        for toets in ("f", "g"):
            with self.subTest(toets=toets), vaste_reeks("l5_tent"):
                scherm, _ = self.speel([*naar(O.id, "Enter", niveau=OK), fout, OK, ESC, toets, OK, OK, ESC,
                                        ESC, ESC, ESC])
                self.assertGreaterEqual(len([x for x in scherm.beelden if "Kamperen in de tuin" in x]), 2, toets)

    def test_in_het_menu_en_niet_in_gemengd(self):
        from leeravontuur.terminal import curriculum as C
        self.assertNotIn(O.id, [i for _, _, ids in C.gemengd_themas() for i in ids])
        scherm, _ = self.speel([*naar(O.id, "Enter", niveau=None), ESC, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "Teksten lezen"))


class TestLangeTeksten(Basis):
    """1.10.0 (werk/taal/leesteksten.md, idee B): 5 à 6 pagina's, elke alinea een pagina, vragen door elkaar."""
    lang = [t for t in LZ.teksten() if t.get("paginas")]

    def test_drie_per_leerjaar_met_twee_reeksen(self):
        for jaar in "56":
            self.assertGreaterEqual(sum(t["leerjaar"] == jaar for t in self.lang), 3, jaar)
        for t in self.lang:
            self.assertGreaterEqual(len(t["vragen_b"]), 5, t["id"])

    def test_elke_alinea_is_een_pagina(self):
        """Zo loopt een zin nooit door op de volgende pagina, en klopt het aantal bij de keuze."""
        for t in LZ.teksten():
            lijnen, bladen = LT.paginas_van(LZ.model_van(t))
            if not t.get("paginas"):
                self.assertLess(len(bladen), 6, t["id"])   # een gewone tekst die even lang is, hoort het veld te hebben
                continue
            self.assertEqual(len(bladen), t["paginas"], t["id"])
            self.assertIn(t["paginas"], (5, 6), t["id"])
            for van, tot in bladen:
                self.assertEqual(len({a for st, a in lijnen[van:tot] if st}), 1, t["id"])
                self.assertGreaterEqual(tot - van, 4, t["id"])

    def test_de_vragen_gaan_door_elkaar_over_de_paginas(self):
        for t in self.lang:
            for reeks in ("vragen", "vragen_b"):
                waar = [LZ.eenheden(t)[LZ.zoek(t, q["bron"])[0]][0] for q in t[reeks]]
                self.assertGreaterEqual(len(set(waar)), 4, (t["id"], reeks))
                self.assertNotEqual(waar, sorted(waar), (t["id"], reeks))   # niet gewoon van voor naar achter

    def test_altijd_ook_een_gewone_tekst_te_kiezen(self):
        """Wie alle gewone teksten al las, krijgt niet alleen lange: de derde is de gewone van het langst geleden."""
        gewoon = [t["id"] for t in LZ.teksten() if t["leerjaar"] == "5" and not t.get("paginas")]
        gezien = {f"{O.id}:lt/{id_}/x": f"2026-10-{1 + i // 2:02d}" for i, id_ in enumerate(gewoon[1:])}
        gezien[f"{O.id}:lt/{gewoon[0]}/x"] = "2026-09-01"
        for zaad in range(10):
            rij = O.keuze("5", gezien, random.Random(zaad))
            self.assertEqual([bool(t.get("paginas")) for t, _ in rij], [True, True, False])
            self.assertEqual((rij[2][0]["id"], rij[2][1]), (gewoon[0], LZ.ANDERE))

    def test_de_keuze_zegt_dat_ze_lang_is(self):
        gewoon, lang = LZ.tekst("l5_mummies"), LZ.tekst("l5_kabels")
        opties, _ = O.keuze_tekst([(gewoon, LZ.NIEUW), (lang, LZ.NIEUW), (lang, LZ.ANDERE)])
        self.assertEqual([u for _, u in opties], ["oude volken", "techniek · lang, 6 pagina's",
                                                  "techniek · lang, 6 pagina's · las je al, nieuwe vragen"])


class TestZelfKiezen(Basis):
    """1.3.1 (werk/taal/leesteksten.md): zelf een tekst kiezen, een weetje, en teksten waar je iets van leert."""

    def test_drie_nieuwe_teksten_met_elk_een_ander_thema(self):
        for zaad in range(20):
            rij = O.keuze("5", {}, random.Random(zaad))
            self.assertEqual(len({t["thema"] for t, _ in rij}), 3)
            self.assertFalse(any(al for _, al in rij))

    def test_een_nieuwe_tekst_gaat_voor_op_een_ander_thema(self):
        t5 = [t for t in LZ.teksten() if t["leerjaar"] == "5"]
        nieuw = {"l5_mummies", "l5_vikingen"}   # hetzelfde thema, en al de rest is gelezen
        gezien = {f"{O.id}:lt/{t['id']}/x": f"2026-11-{i + 1:02d}" for i, t in enumerate(t5) if t["id"] not in nieuw}
        rij = O.keuze("5", gezien, random.Random(1))
        self.assertEqual({t["id"] for t, al in rij if not al}, nieuw)
        self.assertEqual(rij[2][0]["id"], next(t["id"] for t in t5 if t["id"] not in nieuw))   # langst geleden
        self.assertTrue(rij[2][1])

    def test_elke_tekst_heeft_een_thema_en_een_weettekst_zijn_bronnen(self):
        for t in LZ.teksten():
            self.assertTrue(t.get("thema"), t["id"])
            self.assertLessEqual(len(t["titel"]) + len(t["thema"]), 56, t["id"])   # past met ' · las je al' op 80 breed
            if t.get("weetje"):
                self.assertGreaterEqual(len(t["bron_feiten"]), 2, t["id"])
        self.assertGreaterEqual(sum(bool(t.get("weetje")) for t in LZ.teksten()), 10)

    def test_de_heilige_boeken_krijgen_evenveel_verhalen(self):
        """1.4.1: evenveel verhalen per godsdienst, en de eerste alinea zegt uit welk boek het komt."""
        for jaar in ("4", "5", "6"):
            per_boek = {boek: [t for t in LZ.teksten() if t["leerjaar"] == jaar and t["thema"] == f"uit {boek}"]
                        for boek in ("de Koran", "het Nieuwe Testament", "de Thora")}
            self.assertEqual(len({len(ts) for ts in per_boek.values()}), 1, jaar)
            for boek, ts in per_boek.items():
                for t in ts:
                    self.assertIn(boek.split()[-1], " ".join(t["alineas"][0]), t["id"])

    def test_het_juiste_antwoord_is_niet_te_raden_aan_de_lengte(self):
        """Het langste (of kortste) antwoord is hoogstens in 40 % van de vragen juist (#242), ook per leerjaar."""
        for jaar in "456":
            self.kijk_lengte([q for t in LZ.teksten() if t["leerjaar"] == jaar for q in LZ.alle_vragen(t)])

    def kijk_lengte(self, vragen):
        for naam, telt in (("langst", lambda q: len(q["juist"]) > max(map(len, q["fout"]))),
                           ("kortst", lambda q: len(q["juist"]) < min(map(len, q["fout"])))):
            self.assertLessEqual(sum(map(telt, vragen)) / len(vragen), 0.4, naam)

    def lees(self, keuze):
        """Kies een tekst en antwoord overal juist. Geeft (scherm, de gelezen tekst)."""
        gelezen = []
        echt = type(O).reeks_vragen

        def spion(zelf, *a, **k):
            vs = echt(zelf, *a, **k)
            gelezen.append(vs)
            return vs
        t = LZ.tekst("l5_mummies")
        with mock.patch.object(type(O), "reeks_vragen", spion), \
                mock.patch.object(type(O), "keuze", lambda *a, **k: [(t, LZ.NIEUW), (LZ.tekst("l5_iss"), LZ.GELEZEN)]):
            scherm, app = self.speel([*naar(O.id, "Enter", niveau=OK), *keuze, ESC, ESC, ESC])
        return scherm, gelezen

    def test_kiezen_met_een_toets_en_een_klik(self):
        for keuze in (["1"], [("klik_op", ("kies", 0))], [OK]):
            scherm, gelezen = self.lees(keuze)
            self.assertTrue(self.ergens(scherm, "Welke tekst wil je lezen?"))
            self.assertTrue(self.ergens(scherm, "oude volken"))
            self.assertTrue(self.ergens(scherm, "las je al"))
            self.assertEqual(gelezen[0][0].data["tekst"], "l5_mummies")

    def test_verras_mij_en_esc(self):
        scherm, gelezen = self.lees(["3"])
        self.assertTrue(self.ergens(scherm, "Verras mij"))
        self.assertEqual(len(gelezen), 1)
        self.assertEqual(self.lees([ESC])[1], [])

    def test_wist_je_dat_na_de_hele_tekst_en_niet_na_stoppen(self):
        t = LZ.tekst("l5_mummies")
        toetsen = []
        for q in t["vragen"]:
            toetsen += [LETTERS[O.vraag(t, q, random.Random(0)).model.juist], OK]
            if q.get("waar"):
                toetsen += [*[curses.KEY_DOWN] * O.vraag(t, q, random.Random(0), waar=True).antwoord, OK, OK]
        for te_doen, verwacht in ((toetsen, True), ([*toetsen[:2], ESC, curses.KEY_LEFT, OK], False)):
            with vaste_reeks("l5_mummies"):
                scherm, _ = self.speel([*naar(O.id, "Enter", niveau=OK), *te_doen, ESC, ESC, ESC])
            self.assertTrue(self.ergens(scherm, "Je score"))
            self.assertEqual(bool(self.ergens(scherm, "Wist je dat?")), verwacht)


if __name__ == "__main__":
    unittest.main()
