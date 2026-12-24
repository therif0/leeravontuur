"""Wat het kind na een vraag leest, moet waar zijn: elke som in de uitleg, de tips en de spiekbrief wordt nagerekend."""

import random
import re
import unittest
from decimal import Decimal as D
from fractions import Fraction

from leeravontuur.kern import blad as B
from leeravontuur.kern.onderwerp import Vraag
from leeravontuur.kern.toetsen import matrijs as M
from leeravontuur.kern.wiskunde.getallen import DEELBAARHEID
from leeravontuur.kern.wiskunde.hoofdrekenen import PLUSMIN
from leeravontuur.kern.wiskunde.verhoudingen import VERHOUDINGEN
from leeravontuur.terminal import curriculum as CU

ZAADJES = 30
GETAL = r"\d{1,3}(?: \d{3})+(?![\d/])(?:,\d+)?|\d+(?:,\d+)?(?:/\d+)?"
# een hele som "a × b + c = d": niets ervoor of erna dat er nog bij hoort (haakjes, een eenheid, "rest", een gemengd getal)
SOM = re.compile(rf"(?<![\w,.%/(] )(?<![\w,./)(−×:+*-])(?<![−×:+] )((?:{GETAL})(?: [+−×:] (?:{GETAL}))+) = ({GETAL})"
                 r"(?![\d,/]*\d)(?! ?(?:[+−×:%]|rest|en |[/,]\d|[A-Za-z(]))(?! \d)")
LANG = re.compile(r"\d,\d{7,}")   # 243,3333333…


def waarde(tekst):
    return Fraction(tekst.replace(" ", "").replace(",", ".")) if "/" not in tekst else Fraction(tekst)


def reken(som):
    delen = re.split(r" ([+−×:]) ", som)
    termen = [waarde(delen[0])]
    for teken, x in zip(delen[1::2], map(waarde, delen[2::2])):
        if teken == "×":
            termen[-1] *= x
        elif teken == ":":
            termen[-1] /= x
        else:
            termen.append(x if teken == "+" else -x)
    return sum(termen)


def regels_van(o, v):
    uit = []
    for wat in ("uitleg", "tip"):
        t = getattr(o, wat)(v) if hasattr(o, wat) else None
        uit += [t] if isinstance(t, str) else [str(x) for x in t or ()]
    return uit


class TestUitlegKlopt(unittest.TestCase):
    def test_elke_som(self):
        aantal = 0
        for r in dict.fromkeys(r for d in CU.domeinen() for _, b in CU.bladen(d) for r in b.regels):
            for jaar in B.JAREN:
                if not B._bestaat(r, jaar):
                    continue
                o = M.onderwerp(r, jaar)
                regels = {x[0] if isinstance(x, tuple) else str(x) for x in o.spiekbrief()}
                for niveau in M.niveaus(r, jaar):
                    for zaad in range(ZAADJES):
                        regels.update(regels_van(o, M.maak(r, jaar, niveau, zaad)))
                for regel in regels:
                    self.assertIsNone(LANG.search(regel), f"{M.naam(r)}: {regel}")
                    for m in SOM.finditer(regel):
                        aantal += 1
                        self.assertEqual(reken(m[1]), waarde(m[2]), f"{M.naam(r)}: {regel}")
        self.assertGreater(aantal, 1000)

    def test_deelbaar_met_rest(self):
        p = {"soorten": ["deelbaar"], "delers": [9], "max": 3000}
        zinnen = {DEELBAARHEID.uitleg(DEELBAARHEID.maak_met(p, random.Random(z)))[-1] for z in range(40)}
        self.assertTrue(any(" rest " in z and z.endswith("dus nee.") for z in zinnen), zinnen)
        self.assertTrue(any(z.endswith("zonder rest, dus ja.") for z in zinnen), zinnen)


class TestDeHint(unittest.TestCase):
    """Een hint na een fout zegt alleen wat waar is."""

    def test_compenseren(self):
        for tekst, op, goed, omgekeerd, toeval in (("47 + 99 =", "+", 146, 148, 144), ("147 − 99 =", "−", 48, 46, 50)):
            v = Vraag(PLUSMIN.id, "k", tekst, D(goed), data={"a": tekst.split()[0], "b": "99", "op": op, "strategie": "compenseren",
                                                             "rond": 100, "verschil": 1, "schaal": 1})
            self.assertEqual(PLUSMIN.diagnose(v, D(omgekeerd))[0], "compenseren_verkeerd")
            self.assertNotEqual((PLUSMIN.diagnose(v, D(toeval)) or ("",))[0], "compenseren_verkeerd")

    def test_regel_van_drie(self):
        gezien = set()
        for zaad in range(60):
            v = VERHOUDINGEN.maak_met({"soorten": ["regel_van_drie"]}, random.Random(zaad))
            a, b, x = v.data["a"], v.data["b"], D(v.data["x"])
            gezien.add(b > a)
            hint = VERHOUDINGEN.diagnose(v, x * a / b)[1]
            self.assertIn("groter worden" if v.antwoord > x else "kleiner worden", hint)
            if x + b - a == v.antwoord:   # 1 euro per stuk: dan is het juist
                continue
            erbij = VERHOUDINGEN.diagnose(v, x + b - a)[1]
            self.assertIn(f"Je telde {b - a} bij" if b > a else f"Je trok {a - b} af", erbij)
        self.assertEqual(gezien, {True, False})


if __name__ == "__main__":
    unittest.main()
