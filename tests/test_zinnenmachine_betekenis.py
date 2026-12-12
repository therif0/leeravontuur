"""0.61.1 (#150): de zinnenmachine maakt geen zinnen met een vreemde betekenis (kern/taal/zinnenmachine.py)."""

import random
import unittest

from leeravontuur.kern.taal import zinnenmachine as M

KINDEREN = {" ".join(w.tekst for w in M.groep(o["tekst"])).lower() for o in M.lijst()["onderwerpen"]["mens"]
            if o.get("kind")}


def zinnen(n=300):
    for zb in M.ZINSBOUW:
        rng = random.Random(zb)
        for _ in range(n):
            yield M.maak(zb, rng)


class TestBetekenis(unittest.TestCase):
    def test_geen_zijn_of_haar_zonder_verwijzing(self):
        """'Noor koopt zijn vriend een boek': zijn/haar verwijst nergens naar (of naar de verkeerde)."""
        for z in zinnen():
            self.assertFalse(any(w.soort == "vnw" and w.tekst.lower() in ("zijn", "haar") for w in z.woorden), z.tekst)

    def test_na_school_alleen_bij_een_kind(self):
        for z in zinnen():
            if "na school" in z.tekst.lower():
                o = z.deel("o").tekst(z).lower()
                self.assertIn(o, KINDEREN, z.tekst)

    def test_de_plaats_past_bij_het_werkwoord(self):
        for z in zinnen():
            t = z.tekst.lower()
            if "in de tuin" in t or "in het park" in t:
                self.assertNotIn(z.data["ww"], ("bakken", "kopen", "verkopen", "sturen", "vertrekken"), z.tekst)
            if "in de keuken" in t:
                self.assertIn(z.data["ww"], ("bakken", "eten", "lezen", "helpen"), z.tekst)
            if "in de winkel" in t:
                self.assertIn(z.data["ww"], ("kopen", "verkopen", "zoeken", "vinden", "helpen"), z.tekst)

    def test_geen_vreemde_dingen(self):
        for z in zinnen():
            t = z.tekst.lower()
            for vreemd in ("schoen", "geheimen", "de klas"):
                self.assertNotIn(vreemd, t, z.tekst)

    def test_een_dier_eet_geen_soep(self):
        """'Eten de vogels een soep?': een dier als onderwerp krijgt geen lijdend voorwerp bij eten."""
        dieren = {" ".join(w.tekst for w in M.groep(o["tekst"])).lower() for o in M.lijst()["onderwerpen"]["dier"]}
        for z in zinnen():
            if z.data["ww"] == "eten" and any(d.split()[-1] in z.tekst.lower().split() for d in dieren):
                self.assertNotIn("lv", z.data["zinsbouw"].split("_"), z.tekst)
        rng = random.Random(3)
        for _ in range(300):  # ook de samengestelde zinnen (Soorten zinnen, Zinsdelen op Moeilijk)
            for zb in M.SAMENGESTELD:
                z = M.maak_samengesteld(zb, rng)
                woorden = z.tekst.lower().replace(".", "").split()
                for i, w in enumerate(woorden[:-1]):
                    if w in ("eet", "eten", "at", "aten") and woorden[i + 1] not in ("en", "omdat", "want", "maar"):
                        o_eerder = " ".join(woorden[:i])
                        self.assertFalse(any(d in o_eerder for d in dieren), z.tekst)


if __name__ == "__main__":
    unittest.main()
