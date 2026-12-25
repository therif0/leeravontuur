"""#180 Frans in het Frans (0.99.9): de opdracht in het Frans op Normaal en Moeilijk, de schakelaar F4 (of de knop
NL/FR) naar het Nederlands, het kaartje Les consignes. De keuzes van de ontwikkelaar: werk/afgewerkt/frans/in-het-frans.md."""

import curses
import random
import re
import unittest
from unittest import mock

from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
from leeravontuur.kern.frans import accenten as A
from leeravontuur.kern.frans import consignes as C
from leeravontuur.kern.frans import taalniveau as T
from leeravontuur.kern.frans import tijden as TI
from leeravontuur.kern.frans import werkwoorden as F
from leeravontuur.kern.onderwerp import ONDERWERPEN
from leeravontuur.terminal.scherm import TAAL

try:
    from .test_schermen import ESC, OK, Basis, naar
except ImportError:
    from test_schermen import ESC, OK, Basis, naar

FRANS = sorted(i for i in ONDERWERPEN if i.startswith("frans."))
LATER = set()   # nog zonder Franse vorm (fase 3: Cultuur, fase 4: Korte teksten): nu leeg
# Nederlandse woorden die in een Franse opdracht niet meer mogen staan (buiten ‘…’ en buiten de leerstof zelf)
NL = set("het een is van wat welk welke waar wie hoe typ kies zeg vul aan zet maak schrijf vervoeg betekent past "
         "hoort niet bij juiste zin woord stukken volgorde ontkennend vraag vraagwoord antwoord onderwerp lidwoord "
         "vorm tijd letters getal".split())


def vragen(o, jaren=("4", "5", "6"), aantal=15):
    for jaar in jaren:
        if o.aangeboden(jaar):
            for s in range(aantal):
                yield o.maak(jaar, rng=random.Random(s))


def zonder_leerstof(o, v):
    """De Franse vraag zonder wat Nederlands mag blijven: ‘…’ (een woord dat gevraagd wordt), de zin die vertaald
    wordt (Traduis en français: …), de zin vóór Comment dit-on (Woordenschat), haakjes op Normaal, het woord bij het gat (___ (neef))."""
    t = re.sub(r"‘[^’]*’", "", v.tekst)
    t = t.split("Traduis en français:")[0]
    if "Comment dit-on" in t:
        t = t[t.index("Comment dit-on"):]
    if v.taal == T.NORMAAL:
        t = re.sub(r"\([^)]*\)", "", t)
    t = re.sub(r"___ \([^)]*\)", "___", t)   # Woordenschat op Moeilijk: het woord dat gevraagd wordt (fase 5)
    return t


class TestKern(unittest.TestCase):
    def test_taal_per_niveau(self):
        self.assertEqual([T.taal_van(n) for n in (None, 0, 1, 2, 3)], ["nl", "nl", "normaal", "moeilijk", "moeilijk"])

    def test_elk_frans_onderwerp_heeft_een_franse_vorm(self):
        for oid in FRANS:
            if oid in LATER:
                continue
            with self.subTest(oid):
                v = next(vragen(ONDERWERPEN[oid]))
                self.assertIsNotNone(v.talen, oid)

    def test_makkelijk_blijft_zoals_het_was(self):
        for oid in FRANS:
            for v in vragen(ONDERWERPEN[oid], aantal=4):
                tekst = v.tekst
                T.pas_toe(v, 0)
                self.assertEqual(v.tekst, tekst, oid)
                self.assertFalse(T.kan_wisselen(v), oid)

    def test_op_moeilijk_geen_nederlandse_opdracht(self):
        """De regel van de ontwikkelaar (14/12): Moeilijk = 100 % Frans; alleen de leerstof zelf blijft (een woord of een
        zin die vertaald wordt). F4 toont het Nederlands."""
        for oid in FRANS:
            if oid in LATER:
                continue
            for v in vragen(ONDERWERPEN[oid], aantal=25):
                for niveau in (1, 2):
                    T.pas_toe(v, niveau)
                    woorden = set(re.findall(r"[a-zà-ÿœ']+", zonder_leerstof(ONDERWERPEN[oid], v).lower()))
                    self.assertFalse(woorden & NL, f"{oid} ({v.taal}): {v.tekst}")

    def test_wisselen_en_terug(self):
        for oid in FRANS:
            if oid in LATER:
                continue
            v = next(vragen(ONDERWERPEN[oid]))
            nl = v.tekst
            T.pas_toe(v, 2)
            frans = v.tekst
            self.assertTrue(T.in_het_frans(v), oid)
            self.assertTrue(T.wissel(v))
            self.assertEqual((v.tekst, v.taal), (nl, "nl"), oid)
            self.assertEqual(T.vaste_tekst(v), frans, oid)   # bewaard en in het rapport: de vraag op het niveau
            self.assertTrue(T.wissel(v))
            self.assertEqual(v.tekst, frans, oid)
            T.wissel(v)
            T.pas_toe(v, 2)   # een nieuwe beurt (Fouten opnieuw): weer in het Frans
            self.assertEqual(v.tekst, frans, oid)

    def test_welke_tijd_franse_keuzes_op_moeilijk(self):
        o = ONDERWERPEN["frans.werkwoorden.welke_tijd"]
        v = o.maak("6", rng=random.Random(1))
        T.pas_toe(v, 1)
        self.assertIn("nu (présent)", v.model.opties)   # Normaal: de keuzes met de Nederlandse naam
        T.pas_toe(v, 2)
        self.assertEqual(set(v.model.opties), {TI.TIJD_FR[t] for t in o.parameters("6")["tijden"]})
        juist = v.antwoord
        self.assertTrue(o.nakijken(v, o.lees_vraag(v, "abc"[v.model.opties.index(juist)])))
        fout = next(x for x in v.model.opties if x != juist)
        self.assertIsNotNone(o.diagnose(v, fout))   # de denkfout werkt ook met de Franse naam
        T.wissel(v)   # F4: dezelfde keuze in het Nederlands, nog altijd juist
        self.assertTrue(o.nakijken(v, o.lees_vraag(v, "abc"[v.model.opties.index(v.antwoord)])))

    def test_hints_in_het_frans(self):
        def tekst(oid, kaartje, niveau=2):
            o = ONDERWERPEN[oid]
            v = o.vraag(o.kaartje(kaartje), random.Random(0))
            return T.pas_toe(v, niveau).tekst
        self.assertIn("(à moi; le père)", tekst("frans.voornaamwoorden.bezittelijk", "mijn_pere"))
        self.assertIn("(le, la, l' ou les?)", tekst("frans.lidwoorden.lidwoord", "b_pere"))
        self.assertIn("(tu)", tekst("frans.voornaamwoorden.beklemtoond", "et_toi"))

    def test_stappen_in_het_frans(self):
        z = F.FrZin("nous", 3, "nous", "jouer", "au foot.")
        self.assertTrue(all(s.vraag_fr for s in F.stappen(z)))
        z = TI.TijdZin("je", 0, "je", "manger", "une pomme.", "c")
        self.assertTrue(all(s.vraag_fr for s in TI.stappen(z)))
        self.assertTrue(all(s.vraag_fr for s in TI.stappen(TI.TijdZin("je", 0, "je", "manger", "une pomme.", "f"))))

    def test_geen_de_voor_een_klinker(self):
        """Een Franse opdracht zegt "d'être", "du verbe ‘aimer’", nooit "de être" (de reviewer, 0.99.9)."""
        fout = re.compile(r"\bde [‘']?[aeiouéèêâîôû]", re.I)
        teksten = []
        for z in (F.FrZin("j'", 0, "j'", "aimer", "le chocolat."), F.FrZin("il", 2, "il", "être", "content.")):
            teksten += [s.vraag_fr for s in F.stappen(z)]
        for t in "pfc":
            teksten += [s.vraag_fr for s in TI.stappen(TI.TijdZin("il", 2, "il", "arriver", "à l'école.", t))]
        for oid in FRANS:
            for v in vragen(ONDERWERPEN[oid], aantal=5):
                for niveau in (1, 2):
                    teksten.append(T.pas_toe(v, niveau).tekst)
        self.assertEqual([t for t in teksten if fout.search(re.sub(r"\([^)]*\)|‘de [^’]*’", "", t))], [])

    def test_consignes(self):
        for i in C.OPDRACHTEN:
            self.assertTrue(C.fr(i, "x") and C.nl(i, "x"), i)
        brief = [t for t, _ in C.spiekbrief()]
        self.assertTrue(brief[0].startswith("LES CONSIGNES"))
        self.assertTrue(any("complète  =  vul aan" in t for t in brief))
        self.assertEqual(T.leerstof(ONDERWERPEN["wiskunde.hoofdrekenen.tafels"], [("x", "")]), [("x", "")])


# ---- fase 2 (0.99.10): de hulp in het Frans op Moeilijk ------------------------------------------------------------
# Nederlandse woorden in een hulpregel: dan moet er een Franse vorm zijn
NL_HULP = NL | set("dat die dan dus eerst altijd alleen nog ook maar wordt staat hoort zijn naar voor kijk "
                   "lees onthoud deelwoord werkwoord meervoud enkelvoud mannelijk vrouwelijk klinker gat stam uitgang "
                   "zonder achter op om als ze zij hij ik jij wij goed fout let hele zelfde andere groep "
                   "tegenwoordige toekomst verleden rijtje hoor zo nu want omdat krijgen komt geen".split())
# een regel die zelf de vertaling is (Woordenschat: le lit = het bed; Naar het NL: de vertaalde zin) blijft staan
VERTAALREGEL = re.compile(r" = |  —  ")


def hulpregels(o, v):
    """Alle hulp bij een vraag: tips, uitleg, de melding bij elk fout antwoord en (werkwoord) de stappen."""
    uit = [("tip", t) for t in o.tips(v)] + [("uitleg", t) for t in o.uitleg(v)]
    for f in list(getattr(v.model, "opties", []) or []) + ["xyz"]:
        try:
            d = o.diagnose(v, o.lees_vraag(v, f))
        except Exception:   # noqa: BLE001 — niet elk antwoord past bij elke soort vraag
            d = None
        if d:
            uit.append(("diagnose", d[1]))
    W = getattr(o, "machine", None)
    if W is not None and v.invoer == "werkwoord":
        for alle in (True, False):
            for st in W.stappen(v.model, alle):
                uit += [("stap", st.uitleg)] + [("stap", t) for t in st.tips]
                for a in list(range(len(st.opties))) + ["xyz", v.model.inf]:
                    d = W.diagnose_stap(v.model, st, a)
                    if d:
                        uit.append(("stap", d[1]))
    return [(k, t[0] if isinstance(t, tuple) else t) for k, t in uit]


class TestGesprek(unittest.TestCase):
    def test_de_spreker_in_het_frans_op_moeilijk(self):
        """Een gesprekje (Antwoorden, 6de): 'Jij: Je voudrais un pain' wordt op Moeilijk 'Toi: …'; F4 toont 'Jij:'."""
        o = ONDERWERPEN["frans.zinnen.antwoorden"]
        gezien = 0
        for k in o.kaartjes({"max_leerjaar": 9, "soorten": ["gesprek"]}):
            if not any(r.startswith("Jij:") for r in k.get("tekst", [])):
                continue
            gezien += 1
            v = T.pas_toe(o.vraag(k, random.Random(0)), 2)
            self.assertFalse(any("Jij" in r for r in v.model.boven), v.model.boven)
            self.assertTrue(any(r.startswith("Toi:") for r in v.model.boven))
            T.wissel(v)
            self.assertTrue(any(r.startswith("Jij:") for r in v.model.boven))
            T.pas_toe(v, 1)   # Normaal: zoals het was
            self.assertTrue(any(r.startswith("Jij:") for r in v.model.boven))
        self.assertGreater(gezien, 0)


class TestHulp(unittest.TestCase):
    def test_elke_hulpregel_met_nederlands_heeft_frans(self):
        mis = set()
        for oid in FRANS:
            if oid in LATER:
                continue
            o = ONDERWERPEN[oid]
            for v in vragen(o, aantal=10):
                for soort, t in hulpregels(o, v):
                    if not isinstance(t, str) or not t.strip() or T.frans_van(t):
                        continue
                    if soort == "uitleg" and VERTAALREGEL.search(t):
                        continue
                    if NL_HULP & set(re.findall(r"(?<![-\w])[a-zà-ÿœ]+(?!\w)", re.sub(r"‘[^’]*’", "", t.lower()))):
                        mis.add((oid, soort, t))
        self.assertFalse(sorted(mis)[:10], f"{len(mis)} hulpregels zonder Frans")

    def test_vaste_tips_en_meldingen_hebben_frans(self):
        import importlib
        mis = []
        for mod in ("cultuur", "getallen", "lezen", "lidwoorden", "tijden", "uit_het_hoofd", "voornaamwoorden", "werkwoorden",
                    "woordenschat", "zinnen"):
            m = importlib.import_module(f"leeravontuur.kern.frans.{mod}")
            for naam in ("TEKST", "TIPS"):
                d = getattr(m, naam, {})
                for x in (d.values() if isinstance(d, dict) else [d]):
                    mis += [t for t in (x if isinstance(x, (list, tuple)) else [x]) if not T.frans_van(t)]
        for oid in FRANS:
            if oid not in LATER:
                tips = getattr(ONDERWERPEN[oid], "TIPS", {})
                for x in (tips.values() if isinstance(tips, dict) else [tips]):
                    mis += [t for t in (x if isinstance(x, (list, tuple)) else [x]) if not T.frans_van(t)]
        self.assertEqual(mis, [])

    def test_toon_alleen_op_moeilijk_en_f4_terug(self):
        o = ONDERWERPEN["frans.werkwoorden.wie"]
        tip = o.tips(o.maak("5", rng=random.Random(4)))[0]
        fr = T.frans_van(tip)
        self.assertTrue(fr)
        for niveau, verwacht in ((0, tip), (1, tip), (2, fr), (3, fr)):
            v = T.pas_toe(o.maak("5", rng=random.Random(4)), niveau)
            self.assertEqual(T.toon(tip, v), verwacht, niveau)
        v = T.pas_toe(o.maak("5", rng=random.Random(4)), 2)
        T.wissel(v)   # F4: de hulp in het Nederlands
        self.assertEqual(T.toon(tip, v), tip)
        self.assertEqual(T.toon(["x", (tip, "accent")], v), ["x", (tip, "accent")])

    def test_kop_symbool_en_staart(self):
        f = T.frans_van
        self.assertEqual(f("Tip 2 van 3"), "Indice 2 sur 3")
        self.assertEqual(f("Tip 2 van 3  ●●○"), "Indice 2 sur 3  ●●○")
        self.assertEqual(f("Tip"), "Indice")
        tip = "De stam is het werkwoord zonder -er."
        self.assertEqual(f("Tip 1 van 2: " + tip), "Indice 1 sur 2: Le radical, c'est le verbe sans -er.")
        self.assertEqual(f("✘ " + tip), "✘ Le radical, c'est le verbe sans -er.")
        self.assertEqual(f("Nog niet." + C.NOG_EENS if hasattr(C, "NOG_EENS") else "Nog niet."), f("Nog niet.") and
                         f("Nog niet." + (C.NOG_EENS if hasattr(C, "NOG_EENS") else "")))
        self.assertIsNone(f("Een tekst die nergens staat."))

    def test_vertaling_weg_op_moeilijk(self):
        """Zo kan het op Moeilijk: de Nederlandse vertaling valt weg (F4 toont ze weer)."""
        regels = ["la fleur  (de bloem)", "La fleur est belle. = De bloem is mooi.", "(De bloem is mooi.)", "x"]
        t = [T.zonder_vertaling(r, ["De bloem is mooi."]) for r in regels]
        v = T.pas_toe(ONDERWERPEN["frans.werkwoorden.wie"].maak("5", rng=random.Random(4)), 2)
        self.assertEqual(T.toon(t, v), ["la fleur", "La fleur est belle.", "x"])
        T.wissel(v)
        self.assertEqual(T.toon(t, v), regels)

    def test_vervagen_in_het_frans(self):
        """Elk geheugensteuntje van Frans en elke melding bij het vervagen heeft een Franse vorm (Moeilijk; F4 toont het Nederlands)."""
        from leeravontuur.kern import vervagen as VV
        teksten = [VV.DICHTER, VV.TERUG, VV.LANG_GELEDEN, VV.NOG_LASTIG, VV.LEERSTOF_DICHT]
        met_les = [ONDERWERPEN[oid] for oid in FRANS if ONDERWERPEN[oid].steun]
        self.assertGreaterEqual(len(met_les), 16)
        self.assertEqual([t for t in teksten + [s for o in met_les for s in o.steun.values()] if not T.frans_van(t)], [])

    def test_franse_hulp_zonder_de_voor_een_klinker(self):
        from leeravontuur.kern.frans.hulp_fr import HULP_FR
        fout = [t for t in HULP_FR.values() if re.search(r"\bde [‘']?[aeiouéèêâîôûh]", re.sub(r"\([^)]*\)", "", t))
                and "de la" not in t]
        self.assertEqual(fout, [])


class TestCultuur(unittest.TestCase):
    """Fase 3 (0.99.11): de 83 kaartjes van Cultuur in het Frans; Normaal: vraag en keuzes, Moeilijk: ook het weetje."""
    CULTUUR = ("frans.cultuur.waar", "frans.cultuur.belgie", "frans.cultuur.weetjes")

    def alle(self):
        for oid in self.CULTUUR:
            o = ONDERWERPEN[oid]
            for k in o.kaartjes({"max_leerjaar": 9, "soorten": [o.soort]}):
                yield o, k

    def test_elk_kaartje_heeft_de_franse_velden(self):
        n = 0
        for o, k in self.alle():
            n += 1
            with self.subTest(k["id"]):
                self.assertTrue(k.get("vraag_fr") and k.get("uitleg_fr"))
                opties = {k["juist"], *k["fout"]}
                self.assertLessEqual(set(k.get("keuzes_fr", {})), opties)   # alleen bestaande keuzes vertalen
                fr = [k.get("keuzes_fr", {}).get(x, x) for x in opties]
                self.assertEqual(len(set(fr)), len(fr))   # twee keuzes worden nooit dezelfde
        self.assertEqual(n, 205)

    def test_franse_keuzes_zonder_nederlands(self):
        """Een keuze in het Frans: zonder Nederlandse woorden (een stad die in de vraag in het Nederlands gevraagd
        wordt, zoals Antwerpen bij ‘Anvers’, blijft)."""
        nl = NL | set("of met alleen ongeveer op zee".split())   # niet: de, en (ook Frans)
        for o, k in self.alle():
            for x in [k["juist"], *k["fout"]]:
                fr = k.get("keuzes_fr", {}).get(x, x)
                self.assertFalse(set(re.findall(r"[a-zà-ÿœ']+", fr.lower())) & nl, (k["id"], fr))

    def test_niveaus_en_f4(self):
        o = ONDERWERPEN["frans.cultuur.waar"]
        v = o.vraag(o.kaartje("parijs"), random.Random(0))
        T.pas_toe(v, 0)
        self.assertIn("Parijs", v.model.opties)
        for niveau in (1, 2):
            T.pas_toe(v, niveau)
            self.assertEqual(v.tekst, "Quelle est la capitale de la France?")
            self.assertEqual((v.antwoord, "Bruxelles" in v.model.opties), ("Paris", True))
            self.assertTrue(o.nakijken(v, o.lees_vraag(v, "abcd"[v.model.opties.index("Paris")])))
        T.wissel(v)
        self.assertEqual((v.tekst, v.antwoord), ("Wat is de hoofdstad van Frankrijk?", "Parijs"))
        self.assertTrue(o.nakijken(v, o.lees_vraag(v, "abcd"[v.model.opties.index("Parijs")])))

    def test_normaal_soms_nederlandse_keuzes(self):
        o = ONDERWERPEN["frans.cultuur.belgie"]
        v = T.pas_toe(o.vraag(o.kaartje("praline"), random.Random(0)), 1)
        self.assertEqual(v.tekst, "En Belgique, qu'est-ce qu'une praline?")
        self.assertIn("een koekje", v.model.opties)
        T.pas_toe(v, 2)
        self.assertIn("un biscuit", v.model.opties)

    def test_denkfout_met_franse_keuze(self):
        o = ONDERWERPEN["frans.cultuur.belgie"]
        v = T.pas_toe(o.vraag(o.kaartje("drie_talen"), random.Random(0)), 2)
        code, tekst = o.diagnose(v, "néerlandais, français et flamand")
        self.assertEqual(code, "cu_vlaams")
        self.assertTrue(T.toon(tekst, v).startswith("Le flamand n'est pas"))
        T.wissel(v)
        self.assertEqual(o.diagnose(v, "Nederlands, Frans en Vlaams")[0], "cu_vlaams")

    def test_weetje_frans_op_moeilijk_nederlands_op_normaal(self):
        o = ONDERWERPEN["frans.cultuur.weetjes"]
        v = o.vraag(o.kaartje("atomium"), random.Random(0))
        k = o.kaartje("atomium")
        T.pas_toe(v, 1)
        self.assertEqual(T.toon(o.bij_juist(v, v.antwoord), v), [k["uitleg"]])
        T.pas_toe(v, 2)
        self.assertEqual(T.toon(o.bij_juist(v, v.antwoord), v), [k["uitleg_fr"]])
        self.assertEqual(T.toon(o.tips(v), v)[0], o.TIPS_FR[0])
        T.wissel(v)
        self.assertEqual(T.toon(o.uitleg(v), v), [k["uitleg"]])


class TestKorteTeksten(unittest.TestCase):
    """Fase 4 (0.99.13): de vragen van Korte teksten in het Frans; Normaal: de vraag, Moeilijk: ook de keuzes en
    de uitleg; Waar staat het? in het Frans."""
    o = ONDERWERPEN["frans.lezen.teksten"]

    def test_elke_vraag_heeft_de_franse_velden(self):
        from leeravontuur.kern.taal.lezen import laad
        n = 0
        for t in laad(self.o.pad):
            for q in t["vragen"]:
                n += 1
                with self.subTest(f"{t['id']}/{q['id']}"):
                    self.assertTrue(q.get("vraag_fr") and q.get("uitleg_fr"))
                    self.assertEqual(set(q["keuzes_fr"]), {q["juist"], *q["fout"]})
                    self.assertEqual(len(set(q["keuzes_fr"].values())), len(q["keuzes_fr"]))
                    nl = NL | set("of met alleen op zijn haar".split())
                    for fr in q["keuzes_fr"].values():
                        self.assertFalse(set(re.findall(r"[a-zà-ÿœ']+", fr.lower())) & nl, fr)
        self.assertGreaterEqual(n, 180)

    def test_niveaus_waar_staat_het_en_f4(self):
        vragen_ = self.o.reeks_vragen("5", rng=random.Random(3), tekst=self.o.zoek_tekst("f5_journee"))
        v, waar = vragen_[0], vragen_[1]
        T.pas_toe(v, 1)
        self.assertEqual(v.tekst, "Comment est-ce que l'enfant va à l'école?")
        self.assertIn("met de fiets", v.model.opties)   # Normaal: de keuzes in het Nederlands
        T.pas_toe(v, 2)
        self.assertEqual(v.antwoord, "à vélo")
        self.assertIn("en bus", v.model.opties)
        self.assertTrue(self.o.nakijken(v, self.o.lees_vraag(v, "abcd"[v.model.opties.index("à vélo")])))
        self.assertEqual(self.o.diagnose(v, "en bus")[0], "fl_eigen_kennis")
        T.wissel(v)
        self.assertEqual(v.antwoord, "met de fiets")
        self.assertEqual(self.o.diagnose(v, "met de bus")[0], "fl_eigen_kennis")
        T.pas_toe(waar, 2)
        self.assertTrue(waar.tekst.startswith("Où est la réponse? Choisis la phrase."))
        self.assertEqual(T.toon(self.o.uitleg(waar), waar), ["Le texte dit: ‘Je vais à l'école à vélo.’"])
        self.assertEqual(T.toon(self.o.tips(waar), waar)[1], "C'est dans le paragraphe 1. Relis bien ce paragraphe.")

    def test_normaal_hulp_nederlands(self):
        v = T.pas_toe(self.o.reeks_vragen("5", rng=random.Random(3), tekst=self.o.zoek_tekst("f5_journee"))[1], 1)
        self.assertEqual(T.toon(self.o.tips(v), v), self.o.tips(v))


class TestWoordenschatGat(unittest.TestCase):
    """Fase 5 (0.99.14): Woordenschat op Moeilijk = de Franse zin met een gat, het Nederlandse woord als aanwijzing
    (de ontwikkelaar, 16/12) en 4 Franse keuzes die in de zin passen."""

    def setUp(self):
        from leeravontuur.kern.frans import woordenschat as W
        self.W = W
        self.ons = [o for k, o in ONDERWERPEN.items() if k.startswith("frans.woordenschat.") and hasattr(o, "gat")]

    def gaten(self, zaden=(0, 1)):
        for o in self.ons:
            for w in self.W.woorden(o.thema):
                for vorm in self.W.KIES:
                    for z in zaden:
                        v = o.vraag(w, vorm, random.Random(z), 6)
                        yield o, w, v, v.talen.get(T.MOEILIJK, {})

    def test_de_meeste_woorden_een_gat_met_vier_franse_keuzes(self):
        """± 4 op 5: niet bij een woord dat in de zin anders staat, of als het thema te weinig woorden heeft die
        passen (dan de gewone vraag, zoals op Normaal)."""
        met = zonder = 0
        for o, w, v, m in self.gaten():
            if self.W.GAT not in m.get("tekst", ""):
                zonder += 1
                continue
            met += 1
            self.assertIn(f"{self.W.GAT} (", m["tekst"])
            self.assertTrue(m["tekst"].endswith(C.fr("vul_zin_aan")), m["tekst"])
            self.assertEqual(m["antwoord"], w["fz"])
            self.assertEqual(len(set(m["opties"])), 4, m)
            self.assertIn(m["antwoord"], m["opties"])
            self.assertEqual(m["verwacht_tekst"][3:], m["antwoord"])
            for keuze in m["opties"]:   # geen lege keuze
                self.assertTrue(keuze.strip())
        self.assertGreater(met, 0.75 * (met + zonder))

    def test_de_keuzes_passen_in_de_zin(self):
        """Blijft het lidwoord in de zin (Mon ___), dan hebben alle keuzes hetzelfde lidwoord en geslacht."""
        W = self.W
        per_vorm = {}
        for x in W.lijst()["woorden"]:
            per_vorm.setdefault(W.zonder_lidwoord(x["fr"]), []).append(x)
        for o, w, v, m in self.gaten(zaden=(0,)):
            if W.GAT not in m.get("tekst", "") or not W.is_zn(w) or w["fz"] == w["fr"]:
                continue
            for keuze in m["opties"]:
                xs = per_vorm.get(keuze) or per_vorm.get(keuze[:1].lower() + keuze[1:]) or []
                self.assertTrue(any(W.lidw(x) == W.lidw(w) and x["g"] == w["g"] for x in xs), (m["tekst"], keuze))

    def test_elk_woord_zonder_lidwoord_heeft_een_woordsoort(self):
        """`ws` in de woordenlijst: zonder woordsoort zou 'madame' een keuze zijn bij 'Le garçon est ___'."""
        soorten = {"bn", "ww", "groet", "aanspreking", "dag", "maand", "bw_tijd", "uur", "vz", "weer", "richting",
                   "uitdrukking", "getal", "hoeveel", "woordje", "ontkenning", "bw_plaats"}
        for x in self.W.lijst()["woorden"]:
            if self.W.is_zn(x):
                self.assertNotIn("ws", x, x["id"])
            else:
                self.assertIn(x.get("ws"), soorten, x["id"])

    def test_de_keuzes_zijn_van_dezelfde_soort(self):
        """Een kleur bij een kleur, een maand bij een maand, een zn bij een zn: nooit een keuze die al door haar
        soort wegvalt (Papa est ___ (boos): en colère, drôle, vieux, gentil)."""
        W = self.W
        for o, w, v, m in self.gaten(zaden=(0, 1)):
            if W.GAT not in m.get("tekst", ""):
                continue
            ids = [x["id"] for x in W.lijst()["woorden"]
                   if A.normaal(o.gat_vorm(x, o.gat_plan(w))) in {A.normaal(k) for k in m["opties"]}
                   and x["thema"] == w["thema"]]
            soorten = {(W.is_zn(x), W.soort_woord(x)) for x in W.lijst()["woorden"] if x["id"] in ids}
            self.assertEqual(len(soorten), 1, (m["tekst"], m["opties"], soorten))

    def test_een_werkwoord_heeft_de_grondvorm_als_aanwijzing(self):
        o = ONDERWERPEN["frans.woordenschat.school"]
        w = next(x for x in self.W.woorden(o.thema) if x["id"] == "lire")
        v = o.vraag(w, "lees_kies", random.Random(0), 6)
        self.assertTrue(v.talen[T.MOEILIJK]["tekst"].startswith("J'aime ___ (lezen)."))

    def test_een_woord_in_een_andere_vorm_houdt_zijn_vraag(self):
        for o, w, v, m in self.gaten(zaden=(0,)):
            anders = self.W.zonder_lidwoord(w["fr"]).lower() != w["fz"].lower() and w["fr"] != w["fz"]
            if anders:
                self.assertNotIn(self.W.GAT, m.get("tekst", ""), w["fz"])

    def test_normaal_en_typen_zonder_gat(self):
        o = self.ons[0]
        for w in self.W.woorden(o.thema)[:20]:
            for vorm in (*self.W.KIES, "lees_typ", "schrijf_typ"):
                v = o.vraag(w, vorm, random.Random(0), 6)
                self.assertNotIn(self.W.GAT, v.talen[T.NORMAAL].get("tekst", ""))
                if vorm not in self.W.KIES:
                    self.assertNotIn(self.W.GAT, v.talen[T.MOEILIJK].get("tekst", ""))

    def test_nakijken_denkfout_tip_en_f4(self):
        for o, w, v, m in self.gaten(zaden=(0,)):
            if self.W.GAT in m.get("tekst", ""):
                break
        T.pas_toe(v, 2)
        self.assertTrue(o.nakijken(v, v.antwoord))
        fout = next(k for k in v.model.opties if k != v.antwoord)
        self.assertFalse(o.nakijken(v, fout))
        code, tekst = o.diagnose(v, fout)
        self.assertEqual(code, "fr_verwisseld")
        self.assertIn(fout, tekst)
        self.assertEqual(T.frans_van(tekst), f"‘{fout}’ ne va pas ici. Relis la phrase.")
        self.assertEqual(o.tips(v), self.W.TIPS["gat"])
        for tip in self.W.TIPS["gat"]:
            self.assertNotEqual(T.frans_van(tip), tip)
        self.assertTrue(T.wissel(v))   # F4: de gewone vraag in het Nederlands
        self.assertNotIn(self.W.GAT, v.tekst)
        self.assertNotIn(v.antwoord, ("",))


class TestScherm(Basis):
    def speel_vast(self, o, maak, toetsen, niveau=(OK,)):
        with mock.patch.object(type(o), "maak_met", side_effect=lambda p, rng, data=None: maak()):
            scherm, app = self.speel([*naar(o.id, "Enter", niveau=None), *niveau, *toetsen, ESC, ESC, ESC])
        return scherm, app.opslag.recente_antwoorden(app.kind.id, o.id, 5)

    def wie(self):
        """Een vaste vraag van Wie doet het? (vóór het patchen gemaakt: de kopie komt telkens terug)."""
        v = ONDERWERPEN["frans.werkwoorden.wie"].maak("5", rng=random.Random(4))
        return lambda: v

    def test_normaal_frans_met_knop_nl(self):
        o = ONDERWERPEN["frans.werkwoorden.wie"]
        scherm, _ = self.speel_vast(o, self.wie(), [])
        self.assertTrue(self.ergens(scherm, "Choisis le bon sujet."))
        self.assertTrue(self.ergens(scherm, "[F4] NL"))
        self.assertFalse(self.ergens(scherm, "Welk onderwerp past?"))

    def test_f4_en_klik_wisselen(self):
        o = ONDERWERPEN["frans.werkwoorden.wie"]
        maak = self.wie()
        v = maak()
        scherm, a = self.speel_vast(o, maak, [TAAL, ("klik_op", TAAL), TAAL, "abcd"[v.model.juist]])
        beelden = scherm.beelden
        nl = [i for i, b in enumerate(beelden) if "Welk onderwerp past?" in b]
        self.assertTrue(nl)   # F4: in het Nederlands, met de knop terug naar het Frans
        self.assertIn("[F4] FR", beelden[nl[0]])
        fr = [i for i, b in enumerate(beelden) if "Choisis le bon sujet." in b and i > nl[0]]
        self.assertTrue(fr)   # de klik op de knop: terug in het Frans
        self.assertTrue(a and a[0]["juist"], a)
        self.assertTrue(a[0]["vraag"].startswith("Choisis le bon sujet."))   # bewaard: de vraag op het niveau

    def test_makkelijk_nederlands_zonder_knop(self):
        o = ONDERWERPEN["frans.werkwoorden.wie"]
        scherm, _ = self.speel_vast(o, self.wie(), [], niveau=(curses.KEY_UP, OK))
        self.assertTrue(self.ergens(scherm, "Welk onderwerp past?"))
        self.assertFalse(self.ergens(scherm, "[F4]"))

    def test_stap_voor_stap_moeilijk_en_f4(self):
        z = F.FrZin("nous", 3, "nous", "jouer", "au foot.")
        maak = lambda: F.ER.stel(z, F.ER.parameters("6"), random.Random(0), "typ")  # noqa: E731
        scherm, _ = self.speel_vast(F.ER, maak, [TAAL], niveau=(curses.KEY_DOWN, OK))
        self.assertTrue(self.ergens(scherm, "Étape 1 sur"))
        self.assertTrue(self.ergens(scherm, "Qui fait l'action?"))
        self.assertTrue(self.ergens(scherm, "radical"))         # de namen van de stappen ook in het Frans
        self.assertTrue(self.ergens(scherm, "Wie doet het?"))   # na F4

    def test_etre_of_avoir_de_nederlandse_zin_niet_op_moeilijk(self):
        """De vertaling onder 'Nous ___ en classe. (être ou avoir?)': op Normaal wel, op Moeilijk pas na F4 (ze verraadt
        het antwoord: 'Wij zijn …' → être)."""
        o = F.ETRE_AVOIR
        v = next(v for z in range(50) for v in [o.maak("6", rng=random.Random(z))]
                 if getattr(v.model, "kies_ww", False) and v.model.nl)
        nl = v.model.onder[:20]
        scherm, _ = self.speel_vast(o, lambda: v, [], niveau=(curses.KEY_DOWN, OK))
        self.assertTrue(self.ergens(scherm, "être ou avoir?"))
        self.assertFalse(self.ergens(scherm, nl))
        scherm, _ = self.speel_vast(o, lambda: v, [TAAL], niveau=(curses.KEY_DOWN, OK))
        self.assertTrue(self.ergens(scherm, nl))   # F4: de Nederlandse zin
        scherm, _ = self.speel_vast(o, lambda: v, [])
        self.assertTrue(self.ergens(scherm, nl))   # Normaal: de zin blijft

    def test_leerstof_met_les_consignes(self):
        o = ONDERWERPEN["frans.werkwoorden.wie"]
        scherm, _ = self.speel_vast(o, self.wie(), [curses.KEY_F1] * 3 + [curses.KEY_NPAGE] * 8)
        self.assertTrue(self.ergens(scherm, "LES CONSIGNES"))

    def test_moeilijk_tip_en_fout_in_het_frans_f4_nederlands(self):
        o = ONDERWERPEN["frans.werkwoorden.wie"]
        maak = self.wie()
        v = maak()
        tip = o.tips(v)[0]
        fout = "abcd"[(v.model.juist + 1) % len(v.model.opties)]
        scherm, _ = self.speel_vast(o, maak, [curses.KEY_F1], niveau=(curses.KEY_DOWN, OK))
        self.assertTrue(self.ergens(scherm, T.frans_van(tip)[:30]))
        scherm, _ = self.speel_vast(o, maak, [curses.KEY_F1, TAAL], niveau=(curses.KEY_DOWN, OK))
        self.assertTrue(self.ergens(scherm, tip[:30]))   # F4: de tip in het Nederlands
        d = o.diagnose(v, o.lees_vraag(v, fout))[1]   # Moeilijk: geen tweede kans, meteen de uitleg
        scherm, _ = self.speel_vast(o, maak, [fout], niveau=(curses.KEY_DOWN, OK))
        self.assertTrue(self.ergens(scherm, T.frans_van(d)[:25]))
        self.assertFalse(self.ergens(scherm, d[:25]))               # ook niet in het resultaat van de reeks
        self.assertTrue(self.ergens(scherm, "✘ Pas juste. La bonne réponse:"))   # de kop en het vak ook
        self.assertTrue(self.ergens(scherm, "Où est l'erreur?"))
        scherm, _ = self.speel_vast(o, maak, [fout, TAAL], niveau=(curses.KEY_DOWN, OK))
        self.assertTrue(self.ergens(scherm, d[:25]))                # F4 na het nakijken: in het Nederlands

    def test_normaal_hulp_blijft_nederlands(self):
        o = ONDERWERPEN["frans.werkwoorden.wie"]
        maak = self.wie()
        tip = o.tips(maak())[0]
        scherm, _ = self.speel_vast(o, maak, [curses.KEY_F1])
        self.assertTrue(self.ergens(scherm, tip[:30]))
        self.assertFalse(self.ergens(scherm, T.frans_van(tip)[:30]))

    def test_werkwoordmachine_moeilijk_melding_in_het_frans(self):
        z = F.FrZin("nous", 3, "nous", "jouer", "au foot.")
        maak = lambda: F.ER.stel(z, F.ER.parameters("6"), random.Random(0), "typ")  # noqa: E731
        fout = str((F.PERSONEN.index(next(p for p in F.PERSONEN if "nous" in p.split(", "))) + 1) % len(F.PERSONEN) + 1)
        scherm, _ = self.speel_vast(F.ER, maak, [fout, curses.KEY_F1], niveau=(curses.KEY_DOWN, OK))
        self.assertTrue(self.ergens(scherm, "✘ " + T.frans_van(F.TEKST["fr_ww_wie"])[:25]))
        self.assertTrue(self.ergens(scherm, "Indice 1 sur"))

    def test_woordenschat_moeilijk_zin_met_gat(self):
        from leeravontuur.kern.frans import woordenschat as W
        o = ONDERWERPEN["frans.woordenschat.familie"]
        w = next(x for x in W.woorden(o.thema) if x["fz"] == "cousin")
        maak = lambda: o.vraag(w, "schrijf_kies", random.Random(0), 6)  # noqa: E731
        v = T.pas_toe(maak(), 2)
        juist, fout = v.model.juist, (v.model.juist + 1) % 4
        scherm, a = self.speel_vast(o, maak, ["abcd"[juist]], niveau=(curses.KEY_DOWN, OK))
        self.assertTrue(self.ergens(scherm, "Mon ___ (neef) a douze ans. Complète la phrase."))
        self.assertTrue(a[0]["juist"], a)
        scherm, a = self.speel_vast(o, maak, ["abcd"[fout]], niveau=(curses.KEY_DOWN, OK))
        self.assertTrue(self.ergens(scherm, f"‘{v.model.opties[fout]}’ ne va pas ici."))
        self.assertFalse(a[0]["juist"], a)
        scherm, _ = self.speel_vast(o, maak, [TAAL], niveau=(curses.KEY_DOWN, OK))
        self.assertTrue(self.ergens(scherm, "Hoe zeg je ‘de neef’ in het Frans?"))


if __name__ == "__main__":
    unittest.main()
