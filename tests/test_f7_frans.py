"""F7 · 0.72: Frans › Lezen en vertalen: korte Franse teksten op de leestekst (TB5), vertalen naar het Nederlands en
naar het Frans (kiezen en typen, met een lijst van juiste vormen), een woord raden (ook valse vrienden), de leerlijnen,
het menu en de schermen."""

import curses
import random
import re
import unittest
from unittest import mock

from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.kern import leerlijnen
from leeravontuur.kern.frans import lezen as FL
from leeravontuur.kern.kaartjes import juiste, opties, vorm
from leeravontuur.kern.modellen import LETTERS
from leeravontuur.kern.taal import lezen as LZ
from leeravontuur.kern.taal import spelling as SP
from leeravontuur.terminal import curriculum as CU

try:
    from .test_schermen import ESC, OK, Basis, naar
except ImportError:
    from test_schermen import ESC, OK, Basis, naar

O = FL.KORTE_TEKSTEN
KAARTJES = FL.ONDERWERPEN[1:]
JAREN = ("4", "5", "6", "m1")


def teksten():
    return LZ.laad(O.pad)


def kaartje(o, id_, seed=0):
    return o.vraag(o.kaartje(id_), random.Random(seed))


def check(o, v, antwoord):
    getal = o.lees_vraag(v, antwoord)
    d = o.diagnose(v, getal)
    return o.nakijken(v, getal), (d[0] if d else None)


class TestTeksten(unittest.TestCase):
    def test_vijftien_teksten_per_leerjaar(self):
        for jaar in ("4", "5", "6"):
            self.assertEqual(len([t for t in teksten() if t["leerjaar"] == jaar]), 15, jaar)
        self.assertEqual(len({t["id"] for t in teksten()}), len(teksten()))

    def test_elke_vraag_is_volledig_en_eenduidig(self):
        for t in teksten():
            zinnen = [z for _, z in LZ.eenheden(t)]
            self.assertTrue(4 <= len(t["vragen"]) <= 6, t["id"])
            for q in t["vragen"]:
                naam = f"{t['id']}/{q['id']}"
                self.assertIn(q["soort"], O.TIPS, naam)
                self.assertLessEqual(len(q["vraag"]), 80, naam)
                self.assertEqual(len(q["fout"]), 3, naam)
                self.assertNotIn(q["juist"], q["fout"], naam)
                self.assertTrue(set(q["fout"].values()) <= set(O.DENKFOUT_TEKST), naam)
                self.assertTrue(q.get("uitleg"), naam)
                for veld in ("bron", "licht"):
                    if q.get(veld):
                        self.assertEqual(sum(q[veld] in z for z in zinnen), 1, f"{naam} {veld}")
                if q.get("waar"):
                    self.assertTrue(q.get("bron"), naam)

    def test_het_juiste_antwoord_is_niet_te_raden(self):
        """Het juiste antwoord is niet vaker het langste dan toevallig (#242), ook niet in het Frans."""
        qs = [q for t in teksten() for q in t["vragen"]]
        self.assertLess(sum(len(q["juist"]) > max(map(len, q["fout"])) for q in qs), len(qs) * 0.35)
        fr = [(q["keuzes_fr"][q["juist"]], [q["keuzes_fr"][f] for f in q["fout"]]) for q in qs]
        self.assertLess(sum(len(j) > max(map(len, f)) for j, f in fr), len(qs) * 0.35)

    def test_kiezen_uit_drie_themas_en_een_weetje(self):
        self.assertTrue(all(t.get("thema") for t in teksten()))
        for jaar in ("4", "5", "6"):
            for seed in range(5):
                rij = O.keuze(jaar, {}, random.Random(seed))
                self.assertEqual(len({t["thema"] for t, _ in rij}), 3)
        maan = O.zoek_tekst("f6_lune")
        self.assertEqual(O.weetje(O.reeks_vragen("6", tekst=maan)), maan["weetje"])

    def test_een_reeks_is_een_tekst_van_het_juiste_leerjaar(self):
        for jaar, verwacht in (("4", {"4"}), ("5", {"5"}), ("6", {"6"}), ("m1", {"5", "6"})):
            for seed in range(6):
                vragen = O.reeks_vragen(jaar, rng=random.Random(seed))
                ids = {v.data["tekst"] for v in vragen}
                self.assertEqual(len(ids), 1)
                self.assertIn(O.zoek_tekst(ids.pop())["leerjaar"], verwacht)
                self.assertTrue(any(v.data.get("waar") for v in vragen), "na een letterlijke vraag: waar staat het?")

    def test_eigen_denkfouten_en_kop(self):
        self.assertEqual(O.ZIN_FOUT, ("fl_zelfde_woord", "fl_terugzoeken"))
        self.assertEqual(O.jaar_naam("4"), "begin Frans, 5de leerjaar")
        self.assertIn("LEZEN IN HET FRANS", [r for r, _ in O.SPIEKBRIEF])
        self.assertNotIn("bl_", "".join(O.DENKFOUT_TEKST))   # Taal blijft van Taal
        self.assertEqual(LZ.TEKSTEN_LEZEN.ZIN_FOUT, ("bl_zelfde_woord", "bl_terugzoeken"))


class TestAanvullenEnGeheugen(unittest.TestCase):
    """1.17 (#168)."""

    def test_genoeg_vragen_per_leerjaar(self):
        for o in (FL.GEHEUGEN, FL.AANVULLEN):
            for jaar in ("5", "6"):
                self.assertGreaterEqual(len(o.kaartjes(o.parameters(jaar))), 60, (o.id, jaar))

    def test_zinnen_zo_lang_als_het_leerplan_zegt(self):
        for k in FL.GEHEUGEN.alle():
            n = len(k["juist"][0].replace("?", " ").split())
            self.assertTrue(2 <= n <= 5 if k["leerjaar"] == 5 else 4 <= n <= 7, k)

    def test_denkfouten_uit_het_geheugen(self):
        v = kaartje(FL.GEHEUGEN, "g5_15")   # Mes parents travaillent beaucoup.
        for antwoord, code in (("mes parents travaillent", "fl_geheugen_weg"),
                               ("mes parents travaille beaucoup", "fl_geheugen_woord"),
                               ("mes parents beaucoup travaillent", "fl_volgorde")):
            self.assertEqual(check(FL.GEHEUGEN, v, antwoord), (False, code))
        self.assertTrue(check(FL.GEHEUGEN, v, "mes parents travaillent beaucoup.")[0])

    def test_vier_gaten_per_bericht(self):
        """Elk gat is een vraag; de keuzes zijn de vier woorden, en geen enkel gat verklapt zijn woord."""
        for k in FL.AANVULLEN.alle():
            with self.subTest(k["id"]):
                tekst = "\n".join(k["tekst"])
                self.assertEqual([f"({i})___" in tekst for i in range(1, 6)], [True] * 4 + [False])
                self.assertEqual(len(k["fout"]), 3)
                self.assertNotRegex(tekst, rf"(?i)(?<!\w){re.escape(k['juist'])}(?!\w)")
                self.assertTrue(all(len(r) <= 60 for r in k["tekst"]))


class TestKaartjes(unittest.TestCase):
    def test_elk_kaartje_is_volledig(self):
        for o in KAARTJES:
            ids = [k["id"] for k in o.alle()]
            self.assertEqual(len(ids), len(set(ids)), o.id)
            self.assertGreaterEqual(len(ids), 30, o.id)
            for k in o.alle():
                with self.subTest(o=o.id, k=k["id"]):
                    self.assertIn(k["leerjaar"], (4, 5, 6))
                    self.assertIn(k["soort"], o.TIPS)
                    self.assertLessEqual(len(o.tekst(k)), 108, o.tekst(k))
                    for c in k["fout"].values():
                        self.assertIn(c, o.DENKFOUT_TEKST)
                        self.assertIn(c, o.denkfouten)
                    if vorm(k) == "kies":
                        self.assertEqual(len(opties(k)), 4)
                        self.assertEqual(len({x.lower() for x in opties(k)}), 4)
                    else:
                        self.assertNotIn(k["fout"].keys() & set(juiste(k)), [True])
                        self.assertFalse(set(k["fout"]) & set(juiste(k)))

    def test_lengtes_volgens_op_stap(self):
        """FR→NL: 4–6 woorden in het 5de, 6–8 in het 6de (j'ai telt als één woord; een beetje speling)."""
        for k in FL.NAAR_NL.alle():
            n = len(k["zin"].split())
            grens = {4: (2, 6), 5: (4, 7), 6: (6, 9)}[k["leerjaar"]]
            self.assertTrue(grens[0] <= n <= grens[1], (k["id"], n))
        for k in FL.NAAR_FR.alle():
            self.assertLessEqual(len(k["nl"].split()), 9, k["id"])

    def test_het_woord_staat_in_de_zin(self):
        for k in FL.RADEN.alle():
            self.assertIn(k["woord"].split()[-1].split("'")[-1].lower(), k["zin"].lower(), k["id"])

    def test_elke_vraag_op_elk_niveau(self):
        for o in KAARTJES:
            for jaar in JAREN:
                p = o.parameters(o.jaar_voor(jaar))
                rng = random.Random(jaar)
                for _ in range(60):
                    v = o.maak_met(p, rng)
                    k = o.k(v)
                    self.assertLessEqual(k["leerjaar"], p["max_leerjaar"])
                    self.assertTrue(o.nakijken(v, o.lees_vraag(v, v.antwoord)), k["id"])
                    if v.invoer == "meerkeuze":
                        for x in v.model.opties:
                            if x != v.antwoord:
                                with self.subTest(o=o.id, k=k["id"], x=x):
                                    self.assertFalse(o.nakijken(v, x))
                                    self.assertTrue(o.diagnose(v, x))
                    o.uitleg(v), o.tips(v), o.kop_op_spiekbrief(v)

    def test_heel_moeilijk_naar_het_frans_is_typen(self):
        p = FL.NAAR_FR.parameters(FL.NAAR_FR.jaar_voor("m1"))
        rng = random.Random(1)
        self.assertEqual({FL.NAAR_FR.maak_met(p, rng).invoer for _ in range(40)}, {"frans"})
        p = FL.NAAR_FR.parameters(FL.NAAR_FR.jaar_voor("5"))
        self.assertEqual({FL.NAAR_FR.maak_met(p, rng).invoer for _ in range(40)}, {"meerkeuze"})

    def test_valse_vrienden_alleen_op_heel_moeilijk(self):
        for jaar in ("4", "5", "6"):
            self.assertNotIn("valse_vriend", FL.RADEN.parameters(FL.RADEN.jaar_voor(jaar))["soorten"])
        self.assertIn("valse_vriend", FL.RADEN.parameters(FL.RADEN.jaar_voor("m1"))["soorten"])

    def test_leerlijnen(self):
        for o in (O, *KAARTJES):
            ll = leerlijnen.laad(o.id)
            self.assertEqual(set(ll["leerlijn"]), set(JAREN), o.id)


class TestNakijken(unittest.TestCase):
    def test_typen_elke_juiste_vorm(self):
        v = kaartje(FL.NAAR_FR, "t_mange")
        for x in ("Hier, j'ai mangé de la soupe.", "hier j'ai mangé de la soupe", "J’ai mangé du potage hier"):
            self.assertTrue(check(FL.NAAR_FR, v, x)[0], x)
        self.assertEqual(check(FL.NAAR_FR, v, "Hier, j'ai mange de la soupe."), (False, "fr_accent"))
        self.assertEqual(check(FL.NAAR_FR, v, "Hier, je suis mangé de la soupe."), (False, "fr_pc_avoir_etre"))

    def test_de_komma_mag_weg_ook_bij_een_fout(self):
        v = kaartje(FL.NAAR_FR, "t_mange")
        self.assertEqual(check(FL.NAAR_FR, v, "hier je suis mangé de la soupe"), (False, "fr_pc_avoir_etre"))
        self.assertNotIn("Hier j'ai mangé de la soupe.", " ".join(FL.NAAR_FR.uitleg(v)))   # geen andere vorm

    def test_in_het_resultaat_geen_vraagteken_achter_een_zin(self):
        from leeravontuur.kern.frans import getallen as FG
        from leeravontuur.kern.reeks import vraagtekst
        self.assertEqual(vraagtekst(kaartje(FL.NAAR_FR, "t_beau")), "Typ in het Frans:   Het is mooi weer.")
        self.assertEqual(vraagtekst(kaartje(FL.NAAR_NL, "chat_noir")), "Wat betekent:   J'ai un chat noir.")
        p = FG.GETALLEN.parameters(FG.GETALLEN.jaar_voor("5"))   # de andere onderwerpen bewaren hun vraag zoals vroeger
        v = next(v for v in (FG.GETALLEN.maak_met(p, random.Random(i)) for i in range(50)) if v.tekst.endswith("."))
        self.assertTrue(vraagtekst(v).endswith(". ?"))

    def test_een_andere_juiste_volgorde_is_juist(self):
        v = kaartje(FL.NAAR_FR, "t_parce")
        self.assertTrue(check(FL.NAAR_FR, v, "Parce qu'il fait beau, je suis contente.")[0])
        v = kaartje(FL.NAAR_FR, "t_vais")
        self.assertTrue(check(FL.NAAR_FR, v, "J'irai à Bruxelles demain.")[0])
        self.assertNotEqual(check(FL.NAAR_FR, v, "Bruxelles à je vais demain.")[1], "fl_volgorde")   # geen omwisseling

    def test_de_hulp_verklapt_geen_kaartje(self):
        """De spiekbrief, de tips en de uitleg in het menu gebruiken andere voorbeelden dan de kaartjes."""
        from leeravontuur.terminal.curriculum import frans as CF
        for o in KAARTJES:
            hulp = " ".join([r for r, _ in o.spiekbrief()] + [t for ts in o.TIPS.values() for t in ts]
                            + [CF.UITLEG[o.id]]).lower()
            for k in o.alle():
                for j in juiste(k):
                    with self.subTest(o=o.id, k=k["id"]):
                        self.assertNotIn(j.lower().rstrip(".!?"), hulp)

    def test_oe_mag_voor_œ(self):
        v = kaartje(FL.NAAR_FR, "t_soeur")
        self.assertTrue(check(FL.NAAR_FR, v, "Ma soeur s'appelle Nora.")[0])
        self.assertEqual(check(FL.NAAR_FR, v, "Mon sœur s'appelle Nora."), (False, "fr_bez_geslacht"))

    def test_juiste_woorden_verkeerde_volgorde(self):
        v = kaartje(FL.NAAR_FR, "t_velo")
        self.assertEqual(check(FL.NAAR_FR, v, "Un bleu vélo."), (False, "fr_bn_plaats_na"))   # uit de lijst
        self.assertEqual(check(FL.NAAR_FR, v, "Vélo un bleu."), (False, "fl_volgorde"))      # niet in de lijst

    def test_ascii_modus_telt_de_accenten_niet(self):
        with mock.patch.object(SP, "ZONDER_TEKENS", True):
            v = kaartje(FL.NAAR_FR, "t_velo")
            self.assertTrue(check(FL.NAAR_FR, v, "Un velo bleu.")[0])

    def test_vertalen_en_raden_met_uitleg(self):
        v = kaartje(FL.NAAR_NL, "dix_ans")
        self.assertEqual(check(FL.NAAR_NL, v, "Ik heb tien jaren.")[1], "fl_woord_voor_woord")
        self.assertIn("J'ai dix ans.  =  Ik ben tien jaar.", FL.NAAR_NL.uitleg(v))
        v = kaartje(FL.RADEN, "pain")
        self.assertEqual(check(FL.RADEN, v, "de pijn")[1], "fl_valse_vriend")
        self.assertIn("Wat betekent ‘le pain’?", v.tekst)

    def test_geleende_denkfouten_zijn_dezelfde(self):
        from leeravontuur.kern.frans import lidwoorden as L, zinnen as Z
        self.assertEqual(FL.TEKST["fr_bn_plaats_na"], L.TEKST["fr_bn_plaats_na"])
        self.assertEqual(FL.TEKST["fr_pas_de"], Z.TEKST["fr_pas_de"])


class TestScherm(Basis):
    def speel_tekst(self, t_id, toetsen, **opties):
        t = O.zoek_tekst(t_id)

        def reeks(self_, leerjaar, vermijd=(), rng=None):
            uit = []
            for q in t["vragen"]:
                uit.append(self_.vraag(t, q, random.Random(0), leerjaar="5"))
                if q.get("waar"):
                    uit[-1].data["waar_volgt"] = True
                    uit.append(self_.vraag(t, q, random.Random(0), waar=True, leerjaar="5"))
            return uit
        with mock.patch.multiple(type(O), reeks_vragen=reeks, zelf_kiezen=False):   # deze tekst: niets te kiezen
            scherm, app = self.speel([*naar(O.id, "Enter", niveau=OK), *toetsen, ESC, ESC], **opties)
        for b in scherm.beelden:
            for regel in b.splitlines():
                self.assertLessEqual(len(regel), opties.get("breedte", 120), regel)
        return scherm, app.opslag.recente_antwoorden(app.kind.id, O.id, 20)

    def test_tekst_met_waar_staat_het_en_een_tweede_kans(self):
        t = O.zoek_tekst("f5_mer")
        q = next(q for q in t["vragen"] if q.get("waar"))
        i = t["vragen"].index(q)
        v, w = O.vraag(t, q, random.Random(0)), O.vraag(t, q, random.Random(0), waar=True)
        toetsen = []
        for q2 in t["vragen"][:i]:   # de vragen ervoor juist
            v2 = O.vraag(t, q2, random.Random(0))
            toetsen += [LETTERS[v2.model.juist], OK]
            if q2.get("waar"):
                toetsen += [*[curses.KEY_DOWN] * O.vraag(t, q2, random.Random(0), waar=True).antwoord, OK, OK]
        fout = (w.antwoord + 1) % 3   # op de eerste pagina; de juiste zin staat op de tweede
        scherm, a = self.speel_tekst("f5_mer", [*toetsen, LETTERS[v.model.juist], OK, ("klik_op", ("zin", fout)),
                                                 ("klik_op", ("blad", "tekst", 1)), ("klik_op", ("zin", w.antwoord))])
        self.assertTrue(self.ergens(scherm, "Une carte de la mer"))
        self.assertTrue(self.ergens(scherm, "Où est la réponse?"))  # Normaal: de opdracht in het Frans (#180)
        self.assertTrue(self.ergens(scherm, "Chère mamie,"))
        self.assertTrue(a[0]["juist"], a)

    def test_een_tekst_kiezen_en_daarna_een_weetje(self):
        rij = [(O.zoek_tekst(i), 0) for i in ("f5_tour", "f5_eau", "f5_ours")]
        t = rij[1][0]
        toetsen = []
        with mock.patch.object(type(O), "keuze", return_value=rij), mock.patch("random.shuffle"):
            for v in O.reeks_vragen("5", tekst=t, rng=random.Random(0)):
                toetsen += [curses.KEY_DOWN] * v.antwoord + [OK, OK] if v.data.get("waar") else ["a", OK]
            scherm, _ = self.speel([*naar(O.id, "Enter", niveau=OK), curses.KEY_DOWN, OK, *toetsen, *[OK] * 4, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "Welke tekst wil je lezen?"))
        self.assertTrue(self.ergens(scherm, "Le voyage de l'eau"))
        self.assertTrue(self.ergens(scherm, "Wist je dat?"))

    def test_foute_keuze_geeft_de_franse_denkfout(self):
        t = O.zoek_tekst("f4_chat")
        q = t["vragen"][0]
        v = O.vraag(t, q, random.Random(0))
        fout, c = next(iter(q["fout"].items()))
        scherm, a = self.speel_tekst("f4_chat", [("klik_op", ("optie", v.model.opties.index(fout)))])
        self.assertTrue(self.ergens(scherm, O.DENKFOUT_TEKST[c][:40]))
        self.assertFalse(a[0]["juist"], a)

    def test_elke_tekst_past_op_elke_grootte(self):
        for t in teksten():
            toetsen, n = [], 0
            for q in t["vragen"]:
                v = O.vraag(t, q, random.Random(0))
                toetsen += [LETTERS[(v.model.juist + 1) % len(v.model.opties)], OK]
                n += 1
                if q.get("waar"):
                    w = O.vraag(t, q, random.Random(0), waar=True)
                    toetsen += [*[curses.KEY_DOWN] * w.antwoord, OK, OK]
                    n += 1
            for h, b in ((30, 120), (40, 120)):
                with self.subTest(tekst=t["id"], grootte=(h, b)):
                    scherm, a = self.speel_tekst(t["id"], toetsen, hoogte=h, breedte=b)
                    for beeld in scherm.beelden:
                        self.assertLessEqual(len(beeld.splitlines()), h)
                    self.assertTrue(self.ergens(scherm, t["titel"]))
                    self.assertTrue(self.ergens(scherm, f"Je score: {n - len(t['vragen'])} / {n}"))

    def test_typen_met_accent(self):
        scherm, a = self.speel_vast(FL.NAAR_FR, lambda: kaartje(FL.NAAR_FR, "t_velo"), [*"Un ve'lo bleu", OK])
        self.assertTrue(self.ergens(scherm, "Traduis en français:   Een blauwe fiets."))
        self.assertTrue(self.ergens(scherm, "Un vélo bleu"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_uit_het_geheugen_verdwijnt_de_zin(self):
        """De zin staat er tot de eerste letter, en bij de tweede kans opnieuw; na het nakijken staat hij er ook."""
        def maak():
            return kaartje(FL.GEHEUGEN, "g5_01")   # Le chat dort.
        for toetsen, zichtbaar in (([], True), (["l"], False), (["l", curses.KEY_BACKSPACE], False), ([*"le chat", OK], True),
                                   ([*"le chat", OK, "l"], False), ([*"le chat dort", OK], True)):
            with self.subTest(toetsen):
                scherm, _ = self.speel_vast(FL.GEHEUGEN, maak, toetsen)
                beeld = [b for b in scherm.beelden if "╭─┤ Vraag 1 " in b][-1]
                self.assertEqual("Le chat dort." in beeld, zichtbaar, beeld)
        _, a = self.speel_vast(FL.GEHEUGEN, maak, [*"le chat dort", OK])
        self.assertTrue(a and a[0]["juist"], a)

    def test_een_lange_zin_past_in_het_vak(self):
        zin = "Je suis contente parce qu'il fait beau."
        scherm, a = self.speel_vast(FL.NAAR_FR, lambda: kaartje(FL.NAAR_FR, "t_parce"), [*zin, OK])
        self.assertTrue(a and a[0]["juist"], a)
        self.assertEqual(a[0]["gegeven"], zin)
        zin = "Où est-ce que tu habites?"   # een andere juiste vorm, langer dan de eerste (Où habites-tu?)
        scherm, a = self.speel_vast(FL.NAAR_FR, lambda: kaartje(FL.NAAR_FR, "t_ou"), [*zin, OK])
        self.assertTrue(a and a[0]["juist"], a)

    def test_de_leerstof_verklapt_niets_tijdens_de_vraag(self):
        for o in KAARTJES:
            self.assertFalse(o.leerstof_tijdens_vraag, o.id)
        scherm, _ = self.speel_vast(FL.NAAR_FR, lambda: kaartje(FL.NAAR_FR, "t_beau"), [])
        self.assertFalse(self.ergens(scherm, "Il fait beau."))

    def test_kiezen_met_de_muis(self):
        v = kaartje(FL.RADEN, "girafe")
        scherm, a = self.speel_vast(FL.RADEN, lambda: kaartje(FL.RADEN, "girafe"),
                                    [("klik_op", ("optie", v.model.juist))])
        self.assertTrue(self.ergens(scherm, "Que veut dire ‘la girafe’?"))
        self.assertTrue(a and a[0]["juist"], a)

    def test_past_op_elke_grootte(self):
        for o in KAARTJES:
            k = max(o.alle(), key=lambda k: len(o.tekst(k)) + max(len(x) for x in [*juiste(k), *k["fout"]]))
            for h, b in ((30, 120), (40, 120)):
                with self.subTest(o=o.id, grootte=(h, b)):
                    scherm, _ = self.speel_vast(o, lambda: o.vraag(k, random.Random(0)), [OK], hoogte=h, breedte=b)
                    for beeld in scherm.beelden:
                        self.assertLessEqual(len(beeld.splitlines()), h)
                        for regel in beeld.splitlines():
                            self.assertLessEqual(len(regel), b, regel)

    def test_in_het_menu(self):
        frans = next(v for v in CU.VAKKEN if v.id == "frans")
        dom = next(d for d in frans.domeinen if d.id == "frans.lezen")
        self.assertEqual([o.id for o in dom.onderwerpen],
                         ["frans.lezen.teksten", "frans.lezen.naar_nl", "frans.lezen.naar_fr", "frans.lezen.raden",
                          "frans.lezen.geheugen", "frans.lezen.aanvullen", "frans.lezen.gemengd"])
        self.assertNotIn(O.id, [i for _, _, ids in CU.gemengd_themas() for i in ids])
        scherm, _ = self.speel([*naar(O.id, "Enter", niveau=None), ESC, ESC, ESC])
        self.assertTrue(self.ergens(scherm, "Korte teksten"))


if __name__ == "__main__":
    unittest.main()
