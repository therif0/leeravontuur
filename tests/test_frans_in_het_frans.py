"""#180 Frans in het Frans (0.99.9): de opdracht in het Frans op Normaal en Moeilijk, de schakelaar F4 (of de knop
NL/FR) naar het Nederlands, het kaartje Les consignes. De keuzes van de vader: werk/frans/in-het-frans.md."""

import curses
import random
import re
import unittest
from unittest import mock

from leeravontuur.kern import catalogus  # noqa: F401 (registreert alles)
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
# nog zonder Franse vorm: Cultuur (fase 3) en Korte teksten (fase 4) — deze lijst wordt kleiner tot ze leeg is
LATER = {"frans.cultuur.belgie", "frans.cultuur.waar", "frans.cultuur.weetjes", "frans.lezen.teksten"}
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
    wordt (Traduis en français: …), de zin vóór Comment dit-on (Woordenschat), haakjes op Normaal."""
    t = re.sub(r"‘[^’]*’", "", v.tekst)
    t = t.split("Traduis en français:")[0]
    if "Comment dit-on" in t:
        t = t[t.index("Comment dit-on"):]
    if v.taal == T.NORMAAL:
        t = re.sub(r"\([^)]*\)", "", t)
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
        """De regel van de vader (14/12): Moeilijk = 100 % Frans; alleen de leerstof zelf blijft (een woord of een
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
        self.assertEqual([t for t in teksten if fout.search(re.sub(r"\([^)]*\)", "", t))], [])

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
        for mod in ("getallen", "lezen", "lidwoorden", "tijden", "uit_het_hoofd", "voornaamwoorden", "werkwoorden",
                    "woordenschat", "zinnen"):
            m = importlib.import_module(f"leeravontuur.kern.frans.{mod}")
            for naam in ("TEKST", "TIPS"):
                d = getattr(m, naam, {})
                for x in (d.values() if isinstance(d, dict) else [d]):
                    mis += [t for t in (x if isinstance(x, (list, tuple)) else [x]) if not T.frans_van(t)]
        for oid in FRANS:
            if oid not in LATER:
                for x in getattr(ONDERWERPEN[oid], "TIPS", {}).values():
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

    def test_franse_hulp_zonder_de_voor_een_klinker(self):
        from leeravontuur.kern.frans.hulp_fr import HULP_FR
        fout = [t for t in HULP_FR.values() if re.search(r"\bde [‘']?[aeiouéèêâîôûh]", re.sub(r"\([^)]*\)", "", t))
                and "de la" not in t]
        self.assertEqual(fout, [])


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


if __name__ == "__main__":
    unittest.main()
