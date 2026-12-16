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


if __name__ == "__main__":
    unittest.main()
