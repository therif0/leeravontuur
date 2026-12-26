"""De schermafdrukken van de handleiding: per beeld welke toetsen het programma krijgt.

Elke functie krijgt een `Draai` (docs/tools/schermafdrukken.py) die al in het hoofdmenu staat (tenzij kind=False)
en roept d.foto(naam) op. Toetsen zijn tmux-namen ("Enter", "Escape", "Up", "Tab", "BSpace"), ("tekst", "…")
voor getypte tekst en ("klik", rij, kolom) voor een muisklik (vanaf 0).
"""

import re
import time

SCENARIOS = {}


def scenario(naam, **opties):
    def zet(f):
        SCENARIOS[naam] = (f, opties)
        return f
    return zet


def wiskunde(d, domein, onderwerp=None):
    """Hoofdmenu → Wiskunde → domein (→ het onderwerp op plaats `onderwerp`, gemarkeerd met ↓)."""
    d.toets("4")
    d.wacht("Welk onderwerp")
    d.toets(str(domein))
    d.wacht("wat wil je oefenen")
    if onderwerp is not None:
        d.toets(*["Down"] * (onderwerp - 1))


def oefen(d, domein, onderwerp, vorm=1, niveau=2):
    """… → onderwerp → vorm (1 vrij met V, 2 reeks met Enter) → niveau (1 makkelijk … 4 heel moeilijk)."""
    wiskunde(d, domein, onderwerp)
    d.toets("v" if vorm == 1 else "Enter")
    d.wacht("Hoe moeilijk")
    d.toets(str(niveau))
    time.sleep(0.3)


def scherm_tekst(d):
    from schermafdrukken import scherm
    return scherm()


def antwoord(d, tekst, tweede_kans=True):
    """Typ een antwoord en Enter. Was het fout, dan geeft de vaste werkwijze eerst een tweede kans: met
    tweede_kans=True typt het scenario hetzelfde antwoord nog eens, zodat het beeld nagekeken is (zoals vroeger)."""
    d.toets(("tekst", tekst), "Enter")
    if tweede_kans:
        time.sleep(0.4)
        if re.search(r"Nog niet juist|Probeer nog|tweede kans", scherm_tekst(d)):
            d.toets(("tekst", tekst), "Enter")


def _opnieuw(d, niveau=2):
    """Stoppen (bevestigen als de vraag nog open is) en opnieuw vrij oefenen op Normaal: een nieuwe vraag."""
    d.toets("Escape")
    if "Wil je stoppen" in scherm_tekst(d):
        d.toets("Left", "Enter")
    d.wacht("wat wil je oefenen")
    d.toets("v")
    d.wacht("Hoe moeilijk")
    d.toets(str(niveau))
    time.sleep(0.3)


OPNIEUW = [_opnieuw]  # een stap voor d.toets en d.zoek


# ---- basis -----------------------------------------------------------------------------------------------

@scenario("basis-start", kind=False, uur=12)
def _(d):
    d.foto("basis-start", "Het startscherm")
    d.toets("Enter")
    d.wacht("Wie ben jij?")
    d.foto("basis-kind-kiezen", "Wie ben jij?")


@scenario("basis-hoofdmenu")
def _(d):
    d.foto("basis-hoofdmenu", "Het hoofdmenu")


@scenario("basis-menus")
def _(d):
    d.toets("4")
    d.wacht("Welk onderwerp")
    d.foto("basis-domeinen", "Wiskunde: de domeinen")
    d.toets("2")
    d.wacht("wat wil je oefenen")
    d.toets("Down", "Down")
    d.foto("basis-onderwerpen", "Hoofdrekenen: de onderwerpen, onderaan de toetsen van het gemarkeerde onderwerp")
    d.toets("v")
    d.wacht("Hoe moeilijk")
    d.foto("basis-niveau", "Hoe moeilijk?")


TAFEL = r"\A(?:.*\n){6}│\s+\d+\s+[×:]\s+\d+\s+=\s"  # de vraag (7de regel) is een gewone tafel, zonder rest


def vraagregel(d):
    """De eerste regel van het vak Vraag (de 7de regel van het scherm), zonder de randen."""
    return scherm_tekst(d).split("\n")[6].split("│")[1]


def tafel(d):
    """Het antwoord op de rekenvraag die nu op het scherm staat (een tafel, met haakjes of rekenvolgorde), of "1"
    als het geen gewone rekenvraag is (bv. delen met rest): dan is het fout, wat de reeks toch nodig heeft."""
    from fractions import Fraction
    m = re.fullmatch(r"\s*([\d ()+−×:]+?)\s*=\s*", vraagregel(d))
    if not m:
        return "1"
    som = m.group(1).replace("×", "*").replace(":", "/").replace("−", "-")
    uit = eval(re.sub(r"(\d+)", r"Fraction(\1)", som), {"Fraction": Fraction})  # noqa: S307 (ons eigen scherm)
    return str(uit) if uit.denominator == 1 else "1"


@scenario("basis-oefenen")
def _(d):
    oefen(d, 2, 3)  # Tafels, vrij oefenen, Normaal
    d.wacht("Vrij oefenen")
    d.zoek(TAFEL, OPNIEUW)
    d.foto("basis-vraag", "Een vraag: links de vraag, het klad en de tip, onderaan de Leerstof, rechts het maatje")
    d.toets("F1")
    d.foto("basis-tip", "Een tip met F1")
    antwoord(d, tafel(d))
    d.foto("basis-juist", "Een juist antwoord")
    d.toets("Enter")
    d.zoek(TAFEL, OPNIEUW)
    antwoord(d, "1", tweede_kans=False)
    d.foto("basis-tweede-kans", "Fout: een tweede kans")
    antwoord(d, "1", tweede_kans=False)
    d.foto("basis-fout", "Weer fout: het juiste antwoord en de uitleg")


@scenario("basis-rustig")
def _(d):
    oefen(d, 2, 1)  # optellen en aftrekken: met een klad
    d.wacht("Vrij oefenen")
    d.zoek(r"\A(?:.*\n){6}│\s+\d+\s+\+\s+\d+\s+\+\s+\d+\s+=\s", OPNIEUW)
    d.toets("F3")
    d.foto("basis-rustig", "Rustig (F3): alleen de vraag en het klad")


@scenario("basis-reeks")
def _(d):
    oefen(d, 2, 3, vorm=2)
    d.wacht("van 10")
    d.foto("basis-reeks-vraag", "Een reeks van 10")
    for i in range(10):
        antwoord(d, "1" if i in (3, 7) else tafel(d))
        d.toets("Enter")
    d.wacht("F.*fouten opnieuw")
    d.foto("basis-reeks-rapport", "Het resultaat na een reeks")
    d.toets("f")
    d.foto("basis-fouten-opnieuw", "Fouten opnieuw")


# ---- eenheden --------------------------------------------------------------------------------------------

def eenheden(d, soort, tabel=False, niveau=2):
    """Wiskunde → Meten → soort (1 lengte, 2 massa, 3 inhoud, 4 oppervlakte, 5 volume) → V of H (de tabel-oefening)."""
    wiskunde(d, 6, soort)
    d.toets("h" if tabel else "v")
    d.wacht("Hoe moeilijk")
    d.toets(str(niveau))
    time.sleep(0.3)


@scenario("eenheden-menu")
def _(d):
    wiskunde(d, 6)
    d.foto("eenheden-menu", "Meten: wat wil je oefenen?")
    d.toets("Down", "Down", "Down", "Down", "Down", "Down", "v")
    d.wacht("Spatie")
    d.toets("Down", "Space", "Down", "Space")
    d.foto("eenheden-zelf", "Zelf eenheden kiezen")


@scenario("eenheden-vrij")
def _(d):
    eenheden(d, 1)
    d.wacht(r"\d (\w+) +=")
    d.foto("eenheden-vraag", "Een omzetting")
    m = re.search(r"([\d,]+) (\w+) += +(\w+)", scherm_tekst(d))
    from leeravontuur.kern.wiskunde import eenheden as E
    from decimal import Decimal
    getal, van, naar = Decimal(m.group(1).replace(",", ".")), m.group(2), m.group(3)
    juist = getal.scaleb(E.MACHT[van] - E.MACHT[naar])
    fout = juist.scaleb(1)  # één kolom te ver
    antwoord(d, f"{fout.normalize():f}".replace(".", ","))
    d.foto("eenheden-fout", "Een denkfout: een kolom te ver")


def vul_tabel(d, soort):
    """Leest de tabelvraag van het scherm en vult de tabel juist in: cijfers, komma en antwoord."""
    from decimal import Decimal
    from leeravontuur.kern.getal import fmt
    from leeravontuur.kern.wiskunde import eenheden as E
    m = re.search(r"([\d,]+) (\S+) += +\? +(\S+)", scherm_tekst(d))
    getal, van, naar = Decimal(m.group(1).replace(",", ".")), m.group(2), m.group(3)
    v = E.Omzetting(soort, van, naar, getal)
    machten = [k for _, k, _ in E.TABELLEN[soort]]
    verw = E.verwachte_cijfers(v)
    eerste = machten.index(max(verw))
    d.toets(*["Tab"] * eerste)
    for k in sorted(verw, reverse=True):
        d.toets(("tekst", str(verw[k])))
    plek = min(eerste + len(verw), len(machten) - 1)  # de cursor staat nu na het laatste cijfer
    komma = E.kolom(soort, naar)
    d.toets(*(["Left"] * (plek - komma) if plek > komma else ["Tab"] * (komma - plek)))
    d.toets(",", "Down", ("tekst", fmt(v.antwoord)))


@scenario("eenheden-tabel")
def _(d):
    eenheden(d, 1, tabel=True)
    d.wacht("typrichting")
    d.foto("eenheden-tabel", "De tabel-oefening")
    vul_tabel(d, "lengte")
    d.foto("eenheden-tabel-bezig", "De tabel ingevuld, met de komma en het antwoord")
    d.toets("Enter")
    d.foto("eenheden-tabel-juist", "Nagekeken")


@scenario("eenheden-oppervlakte")
def _(d):
    eenheden(d, 4, tabel=True)
    d.wacht("typrichting")
    vul_tabel(d, "oppervlakte")
    d.toets("Enter")
    d.foto("eenheden-oppervlakte", "De tabel voor oppervlakte: 2 vakjes per eenheid")


@scenario("eenheden-volume")
def _(d):
    eenheden(d, 5, tabel=True, niveau=3)
    d.wacht("typrichting")
    d.foto("eenheden-volume", "De tabel voor volume")


@scenario("eenheden-leerstof")
def _(d):
    wiskunde(d, 6, 1)
    d.toets("s")
    d.wacht("Leerstof")
    d.foto("eenheden-leerstof", "De leerstof van Lengte (S in het menu)")


# ---- hoofdrekenen ----------------------------------------------------------------------------------------

def volgende(d, fout="1"):
    """Een (fout) antwoord geven en naar de volgende vraag."""
    antwoord(d, fout)
    d.toets("Enter")


@scenario("hoofdrekenen")
def _(d):
    oefen(d, 2, 1)
    d.wacht("Vrij oefenen")
    d.foto("hoofdrekenen-plusmin", "Optellen en aftrekken")
    antwoord(d, "1")
    d.foto("hoofdrekenen-plusmin-uitleg", "De uitleg met een strategie")


@scenario("hoofdrekenen-splitsen")
def _(d):
    oefen(d, 2, 5)
    d.wacht("Vrij oefenen")
    vraag = r"\A(?:.*\n){6}│\s+(\d+)\s+:\s+(\d+)\s+="  # de vraagregel, niet het voorbeeld in de leerstof
    for _ in range(40):
        d.zoek(vraag, OPNIEUW)
        m = re.search(vraag, scherm_tekst(d))
        a, f = int(m.group(1)), int(m.group(2))
        q = a // f
        if q > 10 and q % 10:  # een quotiënt dat mooi in tientallen en eenheden splitst
            break
        d.toets(*OPNIEUW)
    deel1, deel2 = f * (q // 10) * 10, f * (q % 10)
    d.toets(("tekst", f"{a} = {deel1} + {deel2}"), "Enter", ("tekst", f"{deel1} : {f} = {q // 10 * 10}"), "Enter",
            ("tekst", f"{deel2} : {f} = {q % 10}"), "Enter")
    d.foto("hoofdrekenen-splitsen", "Splitsen in het klad: bij delen staat het klad meteen open")


@scenario("werkwijze")
def _(d):
    """Schakelen in het klad: a + b + c, eerst de twee getallen die samen rond zijn (74 + 26 = 100, 100 + 59)."""
    from itertools import permutations
    oefen(d, 2, 1)  # optellen en aftrekken
    d.wacht("Vrij oefenen")
    vraag = r"\A(?:.*\n){6}│\s+(\d+)\s+\+\s+(\d+)\s+\+\s+(\d+)\s+=\s"
    d.zoek(vraag, OPNIEUW)
    getallen = [int(x) for x in re.search(vraag, scherm_tekst(d)).groups()]
    x, y, z = next((p for p in permutations(getallen) if (p[0] + p[1]) % 10 == 0), getallen)
    d.toets("Tab", ("tekst", f"{x} + {y} = {x + y}"), "Enter", ("tekst", f"{x + y} + {z} = {x + y + z}"), "Enter")
    d.foto("werkwijze-klad", "Rekenen in het klad: Tab, een rekenregel, Enter (✔ of ✘)")
    d.toets("Tab")
    antwoord(d, str(x + y + z + 10), tweede_kans=False)
    antwoord(d, str(x + y + z + 10), tweede_kans=False)
    d.foto("werkwijze-zo-kan-het", "Weer fout: het antwoord en 'Zo kan het:' in klad-regels")


@scenario("hoofdrekenen-maal10")
def _(d):
    oefen(d, 2, 4)
    d.wacht("Vrij oefenen")
    antwoord(d, "1")
    d.foto("hoofdrekenen-maal10", "× en : met 10, 100, 1000")


@scenario("hoofdrekenen-dubbel")
def _(d):
    oefen(d, 2, 2)
    d.wacht("Vrij oefenen")
    d.foto("hoofdrekenen-dubbel", "Verdubbelen en halveren")


# ---- getallen --------------------------------------------------------------------------------------------

@scenario("getallen-plaatswaarde")
def _(d):
    oefen(d, 1, 1)
    d.wacht("Vrij oefenen")
    antwoord(d, "1")
    d.foto("getallen-plaatswaarde", "Plaatswaarde")


@scenario("getallen-getallenkennis")
def _(d):
    oefen(d, 1, 2)
    d.wacht("Vrij oefenen")
    d.zoek("minder dan|meer dan|keer", OPNIEUW)
    d.foto("getallen-getallenkennis", "Getallenkennis: een getallenrelatie")


@scenario("getallen-spin")
def _(d):
    oefen(d, 1, 2)
    d.wacht("Vrij oefenen")
    d.zoek("Vul de spin aan", OPNIEUW)
    d.toets("Right")
    d.foto("getallen-spin", "De spin: elke poot zegt het getal op een andere manier")


@scenario("getallen-afronden")
def _(d):
    oefen(d, 1, 4)
    d.wacht("Rond")
    d.foto("getallen-afronden", "Afronden")


@scenario("getallen-deelbaarheid")
def _(d):
    oefen(d, 1, 5)
    d.wacht("Vrij oefenen")
    d.zoek("deelbaar door", OPNIEUW)
    antwoord(d, "nee")
    d.foto("getallen-deelbaarheid", "Deelbaarheid")


@scenario("getallen-lijn")
def _(d):
    oefen(d, 1, 3)
    d.wacht("Vrij oefenen")
    d.zoek("Duid", OPNIEUW)
    d.foto("getallen-lijn-aanduiden", "Aanduiden op de getallenlijn")


@scenario("getallen-lijn-zoom")
def _(d):
    from decimal import Decimal
    oefen(d, 1, 3)
    d.wacht("Vrij oefenen")
    for _ in range(40):  # een getal dat tussen twee streepjes ligt
        d.zoek("Duid", OPNIEUW)
        t = scherm_tekst(d)
        x = Decimal(re.search(r"Duid (-?[\d,]+) aan", t).group(1).replace(",", "."))
        regels = t.split("\n")
        lijn = next(i for i, r in enumerate(regels) if r.count("┼") > 3)
        getallen = [Decimal(g.replace(",", ".")) for g in re.findall(r"-?\d+(?:,\d+)?", regels[lijn + 1])]
        van, tot, n = getallen[0], getallen[-1], regels[lijn].count("┼") - 1
        stap = (tot - van) / n
        if (x - van) % stap:
            break
        d.toets(*OPNIEUW)
    d.toets(*["Right"] * int((x - van) / stap), "+")
    d.foto("getallen-lijn-zoom", "Ingezoomd op de getallenlijn")


@scenario("getallen-lijn-aflezen")
def _(d):
    oefen(d, 1, 3, niveau=3)
    d.wacht("Vrij oefenen")
    d.zoek("Welk getal staat bij de pijl|°C", [lambda d: _opnieuw(d, niveau=3)])
    antwoord(d, "1")
    d.foto("getallen-lijn-aflezen", "Aflezen op de getallenlijn of de thermometer")


# ---- cijferen --------------------------------------------------------------------------------------------

def rooster_getallen(d):
    """De getallen in het rooster (cijfers met een spatie ertussen), van boven naar onder."""
    uit = []
    for regel in scherm_tekst(d).split("\n")[8:20]:
        stuk = regel[8:44]
        if re.fullmatch(r"[\s+−×]*[\d ,]+", stuk) and re.search(r"\d", stuk):
            uit.append(stuk.replace("+", "").replace("−", "").replace("×", "").replace(" ", ""))
    return uit


@scenario("cijferen-optellen")
def _(d):
    oefen(d, 3, 1)
    d.wacht("rechts naar links")
    d.foto("cijferen-optellen", "Cijferend optellen in het rooster")
    getallen = rooster_getallen(d)
    som = str(sum(int(g.replace(",", "")) for g in getallen[:2]))
    d.toets(("tekst", som[-1]))
    d.toets("F1")
    d.foto("cijferen-optellen-hulp", "Hulp bij een vakje met F1")


@scenario("cijferen-vermenigvuldigen")
def _(d):
    oefen(d, 3, 3)
    d.wacht("rechts naar links")
    d.foto("cijferen-vermenigvuldigen", "Cijferend vermenigvuldigen")


@scenario("cijferen-staart")
def _(d):
    oefen(d, 3, 4)
    d.wacht("Stap 1")
    d.foto("cijferen-staart", "De staartdeling: stap 1")
    from decimal import Decimal
    from leeravontuur.kern.wiskunde.cijferen import staart_stappen
    m = re.search(r"\A(?:.*\n){6}│\s+([\d,]+)\s+:\s+(\d+)\s+=", scherm_tekst(d))
    _, stappen, _, _ = staart_stappen(Decimal(m.group(1).replace(",", ".")), int(m.group(2)), 0)
    for stap in stappen[:3]:  # deel, maal, min: op de plaats van de cursor, telkens met Enter
        d.toets(("tekst", str(stap.antwoord)), "Enter")
    d.foto("cijferen-staart-bezig", "De staartdeling groeit mee")


# ---- breuken ---------------------------------------------------------------------------------------------

@scenario("breuken-arceren")
def _(d):
    oefen(d, 4, 1)
    d.wacht("Vrij oefenen")
    d.zoek("Arceer", OPNIEUW)
    m = re.search(r"Arceer (\d+)/(\d+)", scherm_tekst(d))
    t = int(m.group(1))
    d.foto("breuken-arceren", "Arceren op de breukbalk")
    for i in range(t):
        d.toets("Space", "Right")
    d.foto("breuken-arceren-bezig", "Stukken gearceerd")
    d.toets("Enter")
    d.foto("breuken-arceren-juist", "Nagekeken")


def breuken_vraag(d):
    """De gestapelde breuken van de vraag (teller boven, noemer onder de breukstreep) en het teken ertussen."""
    regels = scherm_tekst(d).split("\n")
    boven, streep, onder = (r.split("│")[1] if r.count("│") >= 2 else "" for r in regels[6:9])
    breuken = list(zip(map(int, re.findall(r"\d+", boven)), map(int, re.findall(r"\d+", onder))))
    tekens = re.findall(r"[+−×:]", streep)
    return breuken, tekens


@scenario("breuken-zien")
def _(d):
    oefen(d, 4, 2)
    d.wacht("Vrij oefenen")
    d.zoek("Kijk naar de muur", OPNIEUW)
    d.foto("breuken-muur", "De breukenmuur: welke breuk is even lang?")
    d.zoek("tot alle stukken even groot", OPNIEUW)
    d.toets("Up")
    d.foto("breuken-snijden", "Balken snijden tot alle stukken even groot zijn")


@scenario("breuken-vereenvoudigen")
def _(d):
    oefen(d, 4, 4)
    d.wacht("Vrij oefenen")
    d.zoek(r"Vereenvoudig ─", OPNIEUW)
    (t, n), = breuken_vraag(d)[0]
    import math
    g = 2 if (t % 2 == 0 and n % 2 == 0 and math.gcd(t, n) > 2) else math.gcd(t, n)
    antwoord(d, f"{t // g}/{n // g}")  # (soms) maar half vereenvoudigd
    d.foto("breuken-vereenvoudigen", "Vereenvoudigen")


@scenario("breuken-vergelijken")
def _(d):
    oefen(d, 4, 3)
    d.wacht("Vrij oefenen")
    d.foto("breuken-vergelijken", "Breuken vergelijken")
    antwoord(d, ">")
    d.foto("breuken-vergelijken-uitleg", "Vergelijken: nagekeken")


@scenario("breuken-optellen")
def _(d):
    oefen(d, 4, 6)
    d.wacht("Vrij oefenen")
    for _ in range(40):
        breuken, tekens = breuken_vraag(d)
        if tekens == ["+"] and len(breuken) == 2 and breuken[0][1] != breuken[1][1]:  # verschillende noemers
            break
        d.toets(*OPNIEUW)
    (a, b), (c, e) = breuken
    d.foto("breuken-optellen", "Breuken optellen")
    antwoord(d, f"{a + c}/{b + e}")  # de klassieke fout: tellers en noemers opgeteld
    d.foto("breuken-optellen-fout", "Tellers én noemers opgeteld: de balken tonen waarom")


@scenario("breuken-van")
def _(d):
    oefen(d, 4, 5)
    d.wacht("Vrij oefenen")
    d.zoek(r"\d+/\d+ van \d+", OPNIEUW)
    d.foto("breuken-van", "Een breuk van een getal")
    antwoord(d, "1")
    d.foto("breuken-van-uitleg", "Een breuk van een getal: de groepjes")


@scenario("breuken-kommagetal")
def _(d):
    oefen(d, 4, 7)
    d.wacht("Vrij oefenen")
    antwoord(d, "1")
    d.foto("breuken-kommagetal", "Breuk en kommagetal")


# ---- procenten -------------------------------------------------------------------------------------------

@scenario("procenten-veld")
def _(d):
    oefen(d, 5, 1)
    d.wacht("Vrij oefenen")
    d.zoek(r"Kleur \d+ %", OPNIEUW)
    pct = int(re.search(r"Kleur (\d+) %", scherm_tekst(d)).group(1))
    d.foto("procenten-veld", "Kleuren in het honderdveld")
    for _ in range(pct // 10):
        d.toets("r", "Down")
    for _ in range(pct % 10):
        d.toets("Space", "Right")
    d.foto("procenten-veld-bezig", "Hele rijen met r, losse vakjes met spatie")
    d.toets("Enter")
    d.foto("procenten-veld-juist", "Nagekeken")


@scenario("procenten-omzetten")
def _(d):
    oefen(d, 5, 2)
    d.wacht("Vrij oefenen")
    antwoord(d, "1")
    d.foto("procenten-omzetten", "Procent, breuk en kommagetal")


@scenario("procenten-van")
def _(d):
    oefen(d, 5, 3)
    d.wacht("Vrij oefenen")
    d.zoek(r"\d+ % van \d+\s+=", OPNIEUW)
    pct = re.search(r"(\d+) % van", scherm_tekst(d)).group(1)
    d.foto("procenten-van", "Procent van een getal, met de procentstrook")
    antwoord(d, pct)  # het percentage als antwoord
    d.foto("procenten-van-fout", "Het percentage als antwoord gegeven")


@scenario("procenten-korting")
def _(d):
    oefen(d, 5, 4, niveau=3)
    d.wacht("Vrij oefenen")
    antwoord(d, "1")
    d.foto("procenten-korting", "Korting en btw")


# ---- tijd, geld en snelheid ------------------------------------------------------------------------------

@scenario("tijd-gemengd")
def _(d):
    oefen(d, 7, 2)
    d.wacht("Vrij oefenen")
    d.zoek(r"\b[12][0-5]\d min\s+=\s+\? u \? min", OPNIEUW, keer=250)  # 105 … 255: met 100 rekenen geeft een denkfout
    d.foto("tijd-gemengd", "Minuten omzetten in uren en minuten")
    minuten = int(re.search(r"(\d+) min\s+=\s+\? u", scherm_tekst(d)).group(1))
    u, m = divmod(minuten, 100)  # de klassieke fout: rekenen met 100
    antwoord(d, f"{u} u {m} min" if m < 60 else "1 u")
    d.foto("tijd-gemengd-fout", "Gerekend met 100 in plaats van 60")


@scenario("tijd-eindtijd")
def _(d):
    oefen(d, 7, 2)
    d.wacht("Vrij oefenen")
    d.zoek("Je vertrekt om", OPNIEUW)
    d.foto("tijd-eindtijd", "Hoe laat kom je aan?")
    antwoord(d, "12:00")
    d.foto("tijd-eindtijd-uitleg", "Aankomstuur: nagekeken")


@scenario("klok-lezen")
def _(d):
    oefen(d, 7, 1)
    d.wacht("Vrij oefenen")
    d.zoek("Hoe laat is het op de klok", OPNIEUW)
    d.foto("klok-lezen", "De wijzerklok lezen")


@scenario("klok-zetten")
def _(d):
    oefen(d, 7, 1)
    d.wacht("Vrij oefenen")
    d.zoek("Zet de klok op", OPNIEUW)
    d.toets("+", "Up", "Up", "Right")
    d.foto("klok-zetten", "De wijzers zetten: de uurwijzer draait mee")


@scenario("klok-woorden-fout")
def _(d):
    from leeravontuur.kern.wiskunde.klok import lees_woorden
    from leeravontuur.kern.wiskunde.grootheden import klok_tekst
    oefen(d, 7, 1)
    d.wacht("Vrij oefenen")
    d.zoek(r"Hoe schrijf je '[a-z ]*half [a-z]+' in cijfers", OPNIEUW, keer=80)
    woorden = re.search(r"Hoe schrijf je '([a-z ]+)' in cijfers", scherm_tekst(d)).group(1)
    antwoord(d, klok_tekst(lees_woorden(woorden) + 60).replace(" u", ""))
    d.foto("klok-woorden-fout", "Half vier gelezen als half vijf: uitleg over 'half'")


@scenario("klokvenster")
def _(d):
    """Het klokvenster (tkinter) kan tmux niet fotograferen: het beeld komt uit dezelfde vormen (venster/klokbeeld.py)."""
    from schermafdrukken import BEELDEN
    from leeravontuur.venster.klokbeeld import naar_svg, vormen
    beelden = {
        "klokvenster-lezen": (vormen(3 * 60 + 25), "Hoe laat is het op de klok?", []),
        "klokvenster-zetten": (vormen(9 * 60 + 35, juist=7 * 60 + 40, uitslag="fout"),
                               "Zet de klok op tien over half acht.",
                               [("✘ De groene wijzers tonen hoe het moest.", "fout")]),
    }
    for naam, (lijst, vraag, onder) in beelden.items():
        svg = naar_svg(lijst, boven=[(vraag, "cijfer")], onder=onder, titel=naam)
        (BEELDEN / f"{naam}.svg").write_text(svg, encoding="utf-8")
        print("  ", naam)


@scenario("klok-ascii", argumenten=["--ascii"])
def _(d):
    oefen(d, 7, 1)
    d.wacht("Vrij oefenen")
    d.zoek("Hoe laat is het op de klok", OPNIEUW)
    d.foto("klok-ascii", "De wijzerklok in ASCII: # is de uurwijzer, * de minutenwijzer")


@scenario("tijd-geld")
def _(d):
    oefen(d, 7, 3)
    d.wacht("Vrij oefenen")
    d.zoek("terug", OPNIEUW)
    d.foto("tijd-geld", "Wisselgeld")
    antwoord(d, "1")
    d.foto("tijd-geld-uitleg", "Wisselgeld: de uitleg")


@scenario("tijd-snelheid")
def _(d):
    oefen(d, 7, 4, niveau=3)
    d.wacht("Vrij oefenen")
    antwoord(d, "1")
    d.foto("tijd-snelheid", "Snelheid")


# ---- meetkunde -------------------------------------------------------------------------------------------

@scenario("meetkunde-rooster")
def _(d):
    oefen(d, 6, 8)
    d.wacht("Vrij oefenen")
    d.zoek("omtrek", OPNIEUW)
    d.foto("meetkunde-omtrek", "De omtrek op het cm²-rooster")
    antwoord(d, "1")
    d.foto("meetkunde-omtrek-uitleg", "Na het nakijken: de omtrek aangeduid")


@scenario("meetkunde-driehoek")
def _(d):
    oefen(d, 6, 8)
    d.wacht("Vrij oefenen")
    d.zoek("half vakje", OPNIEUW)
    d.foto("meetkunde-driehoek", "Een driehoek met halve vakjes")


@scenario("meetkunde-formules")
def _(d):
    oefen(d, 6, 9, niveau=3)
    d.wacht("Vrij oefenen")
    d.zoek("cirkel", [lambda d: _opnieuw(d, niveau=3)])
    antwoord(d, "1")
    d.foto("meetkunde-formules", "Formules: de cirkel")


@scenario("meetkunde-hoek")
def _(d):
    oefen(d, 8, 2)
    d.wacht("Vrij oefenen")
    d.zoek("Wat voor hoek is dit", OPNIEUW)
    d.foto("meetkunde-hoek", "Wat voor hoek is dit?")
    antwoord(d, "recht")
    d.foto("meetkunde-hoek-uitleg", "Een hoek: nagekeken")


@scenario("meetkunde-schatkaart")
def _(d):
    oefen(d, 8, 1)
    d.wacht("Vrij oefenen")
    d.zoek("Waar ligt de schat", OPNIEUW)
    d.foto("meetkunde-schatkaart", "Waar ligt de schat?")


@scenario("meetkunde-kruisje")
def _(d):
    oefen(d, 8, 1)
    d.wacht("Vrij oefenen")
    d.zoek("Zet een kruisje", OPNIEUW)
    d.toets("Left", "Left", "Up")
    d.foto("meetkunde-kruisje", "Een kruisje zetten met de pijltjes of een klik")


@scenario("meetkunde-assen")
def _(d):
    oefen(d, 8, 1, niveau=4)
    d.wacht("Vrij oefenen")
    d.zoek(r"het punt \(", [lambda d: _opnieuw(d, niveau=4)])
    d.toets("Right", "Down", "Down")
    d.foto("meetkunde-assen", "Het assenstelsel (1ste middelbaar)")


@scenario("meetkunde-schaal")
def _(d):
    oefen(d, 8, 3, niveau=3)
    d.wacht("Vrij oefenen")
    antwoord(d, "1")
    d.foto("meetkunde-schaal", "Schaal")


@scenario("meetkunde-spiegelen")
def _(d):
    oefen(d, 8, 4)
    d.wacht("Vrij oefenen")
    d.foto("meetkunde-spiegelen", "Spiegelen: kleur de vakjes aan de andere kant van de spiegelas")


@scenario("meetkunde-figuren")
def _(d):
    oefen(d, 8, 5)
    d.wacht("Vrij oefenen")
    d.foto("meetkunde-figuren", "Figuren: vlakke figuren en ruimtefiguren herkennen")
    antwoord(d, "1")
    d.foto("meetkunde-figuren-uitleg", "Figuren: nagekeken")


@scenario("meetkunde-spiekbrief")
def _(d):
    wiskunde(d, 6, 9)
    d.toets("s")
    d.wacht("Wat wil je bekijken")
    d.toets("Up", "Enter")                  # Alles op 1 blad: het laatste van de lijst
    d.foto("meetkunde-spiekbrief", "De leerstof van Formules (S in het menu)")


# ---- vraagstukken -----------------------------------------------------------------------------------------

def verhaal(d):
    """De tekst in het kader 'Het verhaal' als één regel."""
    regels = scherm_tekst(d).split("\n")[4:]  # zonder de titel en het vak Reeks
    binnen = [r.strip()[1:].split("│")[0].strip() for r in regels if r.strip().startswith("│")]  # zonder het Maatje
    if any(r.startswith("Gegeven:") for r in binnen):  # alleen het verhaal, niet de stappen eronder
        binnen = binnen[:next(i for i, r in enumerate(binnen) if r.startswith("Gegeven:"))]
    return " ".join(r for r in binnen if r)


def getal(t):
    return float(t.replace(",", "."))


def bedrag(x):
    return f"{x:.2f}".replace(".", ",")


def wisselgeld_vraag(d):
    """Vrij oefenen op Normaal tot er een wisselgeld-vraagstuk zonder overbodig gegeven staat: (a, p, b)."""
    oefen(d, 0, 1)
    for _ in range(300):
        time.sleep(0.15)
        t = verhaal(d)
        m = re.search(r"koopt (\d+) .* € ([\d,]+)\. \w+ betaalt met € (\d+)\. Hoeveel", t)
        if m and len(re.findall(r"\d+(?:,\d+)?", t)) == 3:
            return int(m.group(1)), getal(m.group(2)), int(m.group(3))
        d.toets(*OPNIEUW)
    raise RuntimeError("geen wisselgeld-vraagstuk gevonden")


@scenario("vraagstukken-stappen")
def _(d):
    a, p, b = wisselgeld_vraag(d)
    d.foto("vraagstukken-start", "Een vraagstuk in 4 stappen")
    d.toets("Space", "Right", "Space", "Right", "Space", "Down")
    for _ in range(3):
        if "◂ het wisselgeld ▸" in scherm_tekst(d):
            break
        d.toets("Right")
    d.toets("Space")
    d.foto("vraagstukken-lezen", "Stap 1: de gegevens aangeduid en gekozen wat er gevraagd wordt")
    d.toets("Tab", ("tekst", "x-"), "Enter")
    k = a * p
    d.toets(("tekst", f"{a} x {bedrag(p)} = {bedrag(k)}"), "Enter")
    d.toets(("tekst", f"{b} - {bedrag(k)} = {bedrag((b - k) * 10)}"), "Enter")
    d.foto("vraagstukken-klad", "Stap 2 en 3: het plan en het klad (elke regel wordt nagekeken)")
    d.toets("F1", "F1", "F1")
    d.foto("vraagstukken-tips", "Drie keer F1: de sleutelwoorden licht op en de tip zegt welke bewerkingen")
    for _ in range(1 + len(f"{b} - {bedrag(k)} = {bedrag((b - k) * 10)}")):  # de foute regel terughalen en wissen
        d.toets("BSpace")
    d.toets(("tekst", f"{b} - {bedrag(k)} = {bedrag(b - k)}"), "Enter", "Enter")
    antwoord(d, bedrag(b - k))
    d.foto("vraagstukken-uitwerking", "Nagekeken: de uitgewerkte oplossing (Gegeven, Gevraagd, Oplossing, Antwoord)")


@scenario("vraagstukken-tweede-kans")
def _(d):
    a, p, b = wisselgeld_vraag(d)
    d.toets("a")
    antwoord(d, bedrag(a * p))
    d.foto("vraagstukken-tweede-kans", "Meteen geantwoord, maar het is een tussenuitkomst: een hulpje en klad maken")


@scenario("vraagstukken-tegels")
def _(d):
    oefen(d, 0, 1)
    for _ in range(300):
        time.sleep(0.15)
        t = verhaal(d)
        m = re.search(r"(\d+) m lang en (\d+) m breed\. Voor 1 m² heb je (\d+)", t)  # ("is …" of "van …")
        if m:
            break
        d.toets(*OPNIEUW)
    else:
        raise RuntimeError("geen tegels-vraagstuk gevonden")
    l, b, n = (int(x) for x in m.groups())
    d.toets("a")
    antwoord(d, str(2 * (l + b) * n))
    d.foto("vraagstukken-tegels", "Met de omtrek gerekend in plaats van de oppervlakte: een hulpje")


@scenario("vraagstukken-tijd")
def _(d):
    from leeravontuur.kern.wiskunde.grootheden import duur_tekst, klok_tekst, lees_duur, lees_klok
    oefen(d, 0, 1)
    for _ in range(300):
        time.sleep(0.15)
        t = verhaal(d)
        tijden = re.findall(r"\b\d{1,2}\.\d{2} u", t)
        duren = re.findall(r"(?<![\d.])(\d+ u \d+ min|\d+ min)", t)
        if "Hoe laat" in t and len(tijden) == 1 and len(duren) == 1 and lees_klok(tijden[0]) % 60:
            break
        d.toets(*OPNIEUW)
    else:
        raise RuntimeError("geen vraagstuk met een aankomstuur gevonden")
    b, du = lees_klok(tijden[0]), int(lees_duur(duren[0]))
    terug = re.search(r"Hoe laat (begint|vertrek|moet)", t) is not None  # terugtellen
    op, teken = (-1, "-") if terug else (1, "+")
    u, m = divmod(int(b), 60)
    honderd = u * 100 + m + op * du  # alsof een uur 100 minuten heeft
    d.toets("Tab", ("tekst", teken), "Enter")
    d.toets(("tekst", f"{u}.{m:02d} {teken} {du} = {honderd // 100}.{honderd % 100:02d}"), "Enter")
    d.foto("vraagstukken-tijd-fout", "Gerekend alsof een uur 100 minuten heeft: de hint in het klad")
    d.toets(("tekst", f"{klok_tekst(b)} {teken} {duur_tekst(du)} = {klok_tekst(b + op * du)}"), "Enter")
    d.foto("vraagstukken-tijd", "Kloktijden in het klad: een tijdstip ± een tijdsduur = een tijdstip")


@scenario("vraagstukken-speurneus")
def _(d):
    oefen(d, 0, 2)
    for _ in range(80):
        time.sleep(0.15)
        if re.search(r"\d\. .* = ", scherm_tekst(d)) and "Alles is juist" in scherm_tekst(d):
            break
        d.toets(*OPNIEUW)
    d.toets("Down")
    d.foto("vraagstukken-speurneus", "De Speurneus: in welke regel zit de fout?")


@scenario("vraagstukken-kan")
def _(d):
    oefen(d, 0, 3)
    for _ in range(80):
        time.sleep(0.15)
        if "Kan dat kloppen" in scherm_tekst(d):
            break
        d.toets(*OPNIEUW)
    d.foto("vraagstukken-kan", "Kan dat kloppen? Je hoeft het niet uit te rekenen")


@scenario("vraagstukken-verhoudingen")
def _(d):
    oefen(d, 0, 4)
    d.wacht("Vrij oefenen")
    d.foto("vraagstukken-verhoudingen", "Verhoudingen: een verhoudingstabel")
    antwoord(d, "1")
    d.foto("vraagstukken-verhoudingen-uitleg", "Verhoudingen: nagekeken")


@scenario("vraagstukken-spiekbrief")
def _(d):
    wiskunde(d, 0, 1)
    d.toets("s")
    d.wacht("Leerstof")
    d.foto("vraagstukken-spiekbrief", "De leerstof van Vraagstukken oplossen (S in het menu)")


# ---- data, kans en logica ------------------------------------------------------------------------------

@scenario("data-grafieken")
def _(d):
    oefen(d, 9, 1)
    d.wacht("Vrij oefenen")
    d.foto("data-grafieken", "Tabellen en grafieken: aflezen")
    antwoord(d, "1")
    d.foto("data-grafieken-uitleg", "Tabellen en grafieken: nagekeken")


@scenario("data-kans")
def _(d):
    oefen(d, 9, 2)
    d.wacht("Vrij oefenen")
    d.foto("data-kans", "Kans: zeker, mogelijk of onmogelijk, en hoe groot")


@scenario("data-logica")
def _(d):
    oefen(d, 9, 3)
    d.wacht("Vrij oefenen")
    d.zoek("Venn", OPNIEUW, keer=60)
    d.foto("data-logica", "Sorteren en logica: het Venndiagram")


# ---- deel 2: de rest van het programma -------------------------------------------------------------------

def tafel_antwoord(d):
    m = re.search(r"(\d+) ([×:+−]) (\d+) =", scherm_tekst(d))
    a, op, b = int(m.group(1)), m.group(2), int(m.group(3))
    return str({"×": a * b, ":": a // b if b else 0, "+": a + b, "−": a - b}[op])


@scenario("snelrekenen")
def _(d):
    wiskunde(d, 2, 3)   # Hoofdrekenen › Tafels (gemarkeerd): onderaan [T] 60 s en [Z] 20 sommen
    d.foto("snelrekenen-menu", "Snelrekenen bij de onderwerpen van Hoofdrekenen")
    d.toets("z")
    d.wacht("Som 1 van 20")
    for i in range(20):
        if i == 6:
            d.foto("snelrekenen-bezig", "20 sommen: de klok loopt mee")
        antwoord(d, tafel_antwoord(d) if i != 4 else "1", tweede_kans=False)
    time.sleep(0.5)
    d.foto("snelrekenen-klaar", "Het resultaat met je record")


@scenario("herhalen")
def _(d):
    d.toets("3")
    d.wacht("Wat wil je herhalen")
    d.foto("herhalen-start", "Herhalen: wat wil je herhalen?")
    d.toets("1")
    d.wacht("van 10")
    d.foto("herhalen-vraag", "Een herhaalvraag")


@scenario("herhalen-gemengd")
def _(d):
    d.toets("3")
    d.wacht("Wat wil je herhalen")
    d.toets("2")
    d.wacht("Welke thema")
    d.foto("herhalen-gemengd", "Gemengd oefenen: de thema's kiezen")


@scenario("avatar")
def _(d):
    d.toets("8")
    d.wacht("koop iets nieuws")
    d.foto("avatar-hub", "Mijn avatar")
    d.toets("w")
    d.wacht("Wat wil je bekijken")
    d.foto("avatar-winkel", "De winkel")
    d.toets("6")
    time.sleep(0.4)
    d.foto("avatar-hoeden", "De hoeden in de winkel")
    d.toets("Down", "Enter")
    time.sleep(0.4)
    d.foto("avatar-kopen", "Bij elke aankoop een rekenvraag")
    m = re.search(r"Je hebt (\d+) punten. Dit kost (\d+) punten", scherm_tekst(d))
    antwoord(d, str(int(m.group(1)) - int(m.group(2))))
    time.sleep(0.4)
    d.foto("avatar-gekocht", "Gekocht!")


@scenario("avatar-kast")
def _(d):
    d.toets("8")
    d.wacht("koop iets nieuws")
    d.toets("k")
    d.wacht("Kies wat je aantrekt")
    d.toets("Down", "Down", "Down", "Down", "Down", "Left")
    d.foto("avatar-kast", "De kast: kies wat je aantrekt")
    d.toets("c")
    time.sleep(0.4)
    d.foto("avatar-combinaties", "Combinaties")


@scenario("spiekbrieven")
def _(d):
    d.toets("7")
    d.wacht("Welk vak")
    d.toets("3")
    d.wacht("Welke leerstof")
    d.foto("spiekbrieven", "Leerstof: de spiekbrieven van Frans")


@scenario("voor-jou")
def _(d):
    d.toets("2")
    d.wacht("Wat past er bij jou")
    d.foto("voor-jou", "Voor jou: wat het programma voorstelt")


def ouderdeel(d, keuze=None):
    """Titelscherm → Wie ben jij? → Ouders → het wachtwoord ('ouder') → het ouderdeel (→ keuze)."""
    d.toets("Enter")
    d.wacht("Wie ben jij?")
    d.toets("3")
    d.wacht("Wachtwoord ouder/leraar")
    if keuze is None:
        return
    d.toets(("tekst", "ouder"), "Enter")
    d.wacht("Rapporten")
    d.toets(str(keuze))


@scenario("ouder-menu", kind=False)
def _(d):
    ouderdeel(d)
    d.foto("ouder-wachtwoord", "Het ouderwachtwoord")
    d.toets(("tekst", "ouder"), "Enter")
    d.wacht("Rapporten")
    d.foto("ouder-menu", "Het ouderdeel")


@scenario("ouder-rapport", kind=False)
def _(d):
    ouderdeel(d, 1)
    d.wacht("Van welk kind")
    d.toets("1")
    d.wacht("Welke periode")
    d.foto("ouder-periode", "Welke periode?")
    d.toets("4")
    time.sleep(0.5)
    d.foto("ouder-rapport", "Een rapport")
    d.toets(*["Down"] * 12)
    d.foto("ouder-rapport-onderwerpen", "Het rapport per onderwerp")
    d.toets("k")
    time.sleep(0.4)
    d.foto("ouder-kalender", "De kalender")
    d.toets("Escape", "e")
    time.sleep(0.4)
    d.foto("ouder-export", "Een rapport exporteren")


@scenario("ouder-antwoorden", kind=False)
def _(d):
    ouderdeel(d, 2)
    d.wacht("Van welk kind")
    d.toets("1")
    d.wacht("Laatste antwoorden")
    d.foto("ouder-antwoorden", "De laatste antwoorden")


@scenario("ouder-kinderen", kind=False)
def _(d):
    ouderdeel(d, 3)
    d.wacht("Welk kind")
    d.toets("1")
    d.wacht("Instellingen van")
    d.foto("ouder-kind", "De instellingen van een kind")


@scenario("schrijven")
def _(d):
    d.toets("5")
    d.wacht("Welk onderwerp")
    d.toets("6", "4")
    d.wacht("Wat ga je schrijven")
    d.toets("1")
    d.wacht("Jouw tekst")
    d.toets(("tekst", "Het was al donker toen de poort dichtviel. Ik riep nog, maar niemand hoorde mij."), "Enter", "Enter",
            ("tekst", "\"Is daar iemand?\" vroeg ik. Mijn stem klonk raar in de lege gang."))
    time.sleep(0.4)
    d.foto("schrijven-blad", "Zelf schrijven: het blad")


@scenario("ouder-tekst", kind=False)
def _(d):
    ouderdeel(d, 8)
    d.wacht("Van welk kind")
    d.toets("1")
    d.wacht("Welke tekst")
    d.foto("ouder-teksten", "De teksten van een kind, en Zelf schrijven aan of uit")
    d.toets("1")
    d.wacht("ZELF NAGEKEKEN")
    d.foto("ouder-tekst", "Een tekst van het kind lezen")


@scenario("opties", kind=False)
def _(d):
    ouderdeel(d, 3)
    d.wacht("Welk kind")
    d.toets("1")
    d.wacht("Instellingen van")
    d.toets("Down", "Down", "Enter")
    d.wacht("Weergave voor")
    d.foto("opties", "Weergave")


@scenario("ouder-punten", kind=False)
def _(d):
    ouderdeel(d, 4)
    d.wacht("Van welk kind")
    d.toets("1")
    time.sleep(0.4)
    d.foto("ouder-punten", "Het puntenlogboek")


@scenario("ouder-opmerkingen", kind=False)
def _(d):
    ouderdeel(d, 6)
    time.sleep(0.4)
    d.foto("ouder-opmerkingen", "Opmerkingen uit 'Zeg het ons'")


@scenario("ouder-gebruik", kind=False)
def _(d):
    ouderdeel(d, 1)
    d.wacht("Van welk kind")
    d.toets("1")
    d.wacht("Welke periode")
    d.toets("4")
    time.sleep(0.5)
    d.toets("g")
    d.wacht("GEBRUIK VAN")
    d.foto("ouder-gebruik", "Gebruik: hoe vaak, hoelang en welke onderwerpen")


@scenario("ouder-leerjaar", kind=False)
def _(d):
    ouderdeel(d, 3)
    d.wacht("Welk kind")
    d.toets("1")
    d.wacht("Instellingen van")
    d.toets("Down", "Enter")
    d.wacht("Leerjaar en niveau van")
    d.foto("ouder-leerjaar", "Leerjaar en niveau, met de voorstellen van het programma")


@scenario("welkom", kind=False, leeg=True)
def _(d):
    """De eerste start, met een lege gegevensmap."""
    d.toets("Enter")
    from leeravontuur import NAAM
    d.wacht(f"Welkom bij {NAAM}")
    d.foto("welkom", "De eerste start")
    d.toets("Enter")
    d.wacht("Wie stelt")
    d.toets("1")
    d.wacht("Kies een wachtwoord")
    d.toets(("tekst", "ouder"), "Enter", ("tekst", "ouder"), "Enter")
    d.wacht("Hoe heet het kind")
    d.toets(("tekst", "Mila"), "Enter")
    d.wacht("In welk leerjaar")
    d.toets("3")
    d.wacht("Wie oefent")
    d.toets("2")
    d.wacht("is ingesteld")
    d.toets("Enter")
    d.wacht("Wie ben jij")
    d.toets("1")
    d.wacht("nog niet geleerd in de klas")
    d.toets("Down", "Down", "Down", "Space")
    d.foto("welkom-geleerd", "Wat heb je nog niet geleerd?")
    d.toets("Enter")
    d.wacht("wat vind je nog moeilijk")
    d.toets("Down", "Down", "Space")
    d.foto("welkom-moeilijk", "Wat vind je moeilijk?")
    d.toets("Enter", "Enter")
    d.wacht("korte instaptoets")
    d.foto("welkom-instaptoets", "De instaptoets: vrijwillig")


@scenario("oefenen-nog-niet")
def _(d):
    wiskunde(d, 2, 3)   # Hoofdrekenen › Tafels
    d.toets("v")
    d.wacht("Hoe moeilijk")
    d.toets("2")
    d.wacht("nog niet geleerd")
    d.toets("F5")
    d.wacht("Wat wil je doen")
    d.foto("oefenen-nog-niet", "F5: dit leerde ik nog niet")


@scenario("melden")
def _(d):
    wiskunde(d, 2, 3)   # Hoofdrekenen › Tafels
    d.toets("v")
    d.wacht("Hoe moeilijk")
    d.toets("2")
    d.zoek(r"Typ het getal", OPNIEUW)
    d.toets("F12")
    d.wacht("Wat wil je zeggen")
    d.foto("melden", "F12, overal: wat wil je zeggen?")
    d.toets("Escape")
    d.wacht("Typ het getal")
    time.sleep(0.3)
    d.toets(("tekst", "999"), "Enter")
    d.wacht("Probeer nog eens")
    d.toets(("tekst", "999"), "Enter")   # twee keer fout: nagekeken
    d.wacht("Het juiste antwoord is")
    d.toets("F12")
    d.wacht("Wat wil je zeggen")
    d.toets("4")
    d.wacht("Zo komt het programma")
    d.foto("melden-stappen", "Er klopt iets niet: hoe het programma rekent")
    d.toets("Enter")
    d.wacht("Wil je er iets bij schrijven")
    d.toets(("tekst", "Ik snap de tweede stap niet."), "Enter", ("tekst", "Waarom doe je maal 9?"))
    d.foto("melden-tekst", "Er iets bij schrijven, als je wil")


def thema_beeld(d, naam, titel):
    oefen(d, 4, 1)   # Breuken › Herkennen: de breukbalk
    d.wacht("Vrij oefenen")
    d.zoek("Arceer", OPNIEUW)
    t = int(re.search(r"Arceer (\d+)/", scherm_tekst(d)).group(1))
    for _ in range(t + 1):
        d.toets("Space", "Right")
    d.toets("Enter")
    d.foto(naam, titel)


@scenario("start-standaard")
def _(d):
    thema_beeld(d, "start-standaard", "Het standaardthema")


@scenario("start-kleurenblind", argumenten=["--kleurenblind"])
def _(d):
    thema_beeld(d, "start-kleurenblind", "--kleurenblind")


@scenario("start-blauw-geel", argumenten=["--kleurenblind", "blauw-geel"])
def _(d):
    thema_beeld(d, "start-blauw-geel", "--kleurenblind blauw-geel")


@scenario("start-contrast", argumenten=["--contrast"])
def _(d):
    thema_beeld(d, "start-contrast", "--contrast")


@scenario("start-geen-kleur", argumenten=["--geen-kleur"])
def _(d):
    thema_beeld(d, "start-geen-kleur", "--geen-kleur")


@scenario("start-ascii", argumenten=["--ascii"])
def _(d):
    thema_beeld(d, "start-ascii", "--ascii")


@scenario("start-ouder", argumenten=["--ouder"], kind=False)
def _(d):
    d.toets("Enter")
    d.wacht("Wachtwoord ouder/leraar")
    d.foto("start-ouder", "--ouder: meteen naar het ouderdeel")


# ---- Taal (PDCA 3) -----------------------------------------------------------------------------------------

def taal(d, domein, onderwerp, niveau=2, vorm="v"):
    """Hoofdmenu → Taal → domein → onderwerp (plaats in het menu) → vrij oefenen ("v"; Teksten lezen heeft alleen
    een reeks: "Enter") → niveau."""
    d.toets("5")
    d.wacht("Welk onderwerp")
    d.toets(str(domein))
    d.wacht("wat wil je oefenen")
    d.toets(*["Down"] * (onderwerp - 1))
    d.toets(vorm)
    d.wacht("Hoe moeilijk")
    d.toets(str(niveau))
    time.sleep(0.3)


@scenario("taal-zinsdelen")
def _(d):
    taal(d, 1, 1)
    d.wacht("Zoek de persoonsvorm")
    d.foto("taal-zinsdelen", "Zinsdelen: stap voor stap, eerst de pv")
    for _ in range(40):  # een zin die niet met de pv begint: het eerste woord kiezen geeft de denkfout
        d.toets("Enter")
        time.sleep(0.3)
        if "staat niet altijd vooraan" in scherm_tekst(d):
            break
        d.toets(*OPNIEUW)
    d.foto("taal-zinsdelen-denkfout", "Zinsdelen: het eerste woord gekozen, de denkfout en een tweede kans")


@scenario("taal-soorten-zinnen")
def _(d):
    taal(d, 1, 2)
    d.wacht("Vrij oefenen")
    d.foto("taal-soorten-zinnen", "Soorten zinnen")


@scenario("taal-zin-bouwen")
def _(d):
    taal(d, 1, 3)
    d.wacht("Vrij oefenen")
    d.zoek("Bouw de zin", OPNIEUW)
    d.toets("Space", "Down", "Space")   # al 2 stukken in de rij
    d.foto("taal-zin-bouwen", "Zin bouwen: de stukken in de juiste volgorde")


@scenario("taal-werkwoordspelling")
def _(d):
    taal(d, 2, 1)
    d.wacht("Stap 1 van")
    d.toets("F1")
    d.foto("taal-werkwoordspelling", "Tegenwoordige tijd: stap voor stap, met een tip")


@scenario("taal-alle-tijden")
def _(d):
    taal(d, 2, 6)
    d.wacht("Vrij oefenen")
    d.zoek("Welke tijd", OPNIEUW)
    d.foto("taal-alle-tijden", "Alle tijden: welke tijd is het?")


@scenario("taal-woordsoorten")
def _(d):
    taal(d, 3, 1)
    d.wacht("Stap 1 van")
    d.foto("taal-woordsoorten", "Woordsoorten aanduiden")


@scenario("taal-spelling")
def _(d):
    taal(d, 4, 1)
    d.wacht("Vrij oefenen")
    d.zoek("Welk woord is fout geschreven", OPNIEUW)
    d.foto("taal-spelling-foutenjager", "Spelling: de foutenjager")
    d.toets("Escape", "Left", "Enter")
    d.wacht("wat wil je oefenen")
    d.toets("Escape")
    d.wacht("Welk onderwerp")
    d.toets("Escape")
    d.wacht("Wat wil je doen")
    taal(d, 4, 7)
    d.wacht("Vrij oefenen")
    d.zoek("hoofdletter", OPNIEUW)
    d.foto("taal-hoofdletters", "Hoofdletters en leestekens: de woorden aanduiden")


@scenario("taal-woordenschat")
def _(d):
    taal(d, 5, 1)
    d.wacht("Vrij oefenen")
    d.foto("taal-synoniemen", "Synoniemen en tegenstellingen")
    d.toets("Escape", "Left", "Enter")
    d.wacht("wat wil je oefenen")
    d.toets("Enter")  # een reeks: daar blijft de uitleg staan tot Enter (vrij oefenen gaat vanzelf verder)
    d.wacht("Hoe moeilijk")
    d.toets("2")
    d.wacht("vraag 1 van 10")
    for _ in range(9):  # een keuzevraag fout (c), zodat de uitleg te zien is
        if re.search(r"[▸>] a\)", scherm_tekst(d)):
            d.toets("c")  # de letter typen = kiezen
            try:
                d.wacht("Wat ging er mis", max_s=2.5)
                break
            except RuntimeError:  # c was juist: de volgende vraag
                continue
        d.toets(("tekst", "x"), "Enter", ("tekst", "x"), "Enter")  # een typvraag: fout, dan verder
        d.wacht("Wat ging er mis")
        d.toets("Enter")
        time.sleep(0.4)
    d.foto("taal-synoniemen-uitleg", "Een keuzevraag fout: meteen het juiste antwoord en de uitleg")


@scenario("taal-woordenboek")
def _(d):
    taal(d, 5, 5)
    d.wacht("Vrij oefenen")
    d.zoek("tussen welke", OPNIEUW)
    d.foto("taal-woordenboek", "Alfabet en woordenboek")


@scenario("taal-lezen")
def _(d):
    taal(d, 6, 1, vorm="Enter")
    d.wacht("Welke tekst wil je lezen")
    d.toets("1")
    d.wacht("vraag 1 van")
    d.foto("taal-lezen", "Teksten lezen: de tekst bovenaan, de vraag eronder")


@scenario("taal-tekst-ordenen")
def _(d):
    taal(d, 6, 3)
    d.wacht("Vrij oefenen")
    d.zoek("volgorde", OPNIEUW)
    d.foto("taal-tekst-ordenen", "Tekst ordenen: de zinnen in de juiste volgorde")


# ---- Frans (PDCA 4) ----------------------------------------------------------------------------------------

def frans(d, domein, onderwerp, niveau=2, vorm="v"):
    """Hoofdmenu → Frans → domein → onderwerp (plaats in het menu) → vrij oefenen ("v") of een reeks ("Enter") →
    niveau (2 = Normaal = 5de leerjaar voor het voorbeeldkind)."""
    d.toets("6")
    d.wacht("Welk onderwerp")
    d.toets(str(domein))
    d.wacht("wat wil je oefenen")
    d.toets(*["Down"] * (onderwerp - 1))
    d.toets(vorm)
    d.wacht("Hoe moeilijk")
    d.toets(str(niveau))
    time.sleep(0.3)


def terug_naar_hoofdmenu(d):
    d.toets("Escape")
    if "Wil je stoppen" in scherm_tekst(d):
        d.toets("Left", "Enter")
    d.wacht("wat wil je oefenen")
    d.toets("Escape")
    d.wacht("Welk onderwerp")
    d.toets("Escape")
    d.wacht("Wat wil je doen")


def _met_accent():
    """Nederlands woord (zoals in de vraag) → het Franse woord, alleen voor woorden met een accent."""
    import json
    from leeravontuur.kern.frans import accenten as A
    from schermafdrukken import WORTEL
    lijst = json.loads((WORTEL / "leeravontuur" / "inhoud" / "frans" / "woorden.json").read_text(encoding="utf-8"))
    return {w["nl"][0]: w["fr"] for w in lijst["woorden"] if A.zonder_accent(w["fr"]) != w["fr"]}


@scenario("frans-woordenschat")
def _(d):
    frans(d, 1, 1)
    d.wacht("Vrij oefenen")
    d.zoek("Typ le, la, l' of les", OPNIEUW)
    d.foto("frans-woordenschat", "Schrijven en typen: hoe zeg je het in het Frans? Met de letters om op te klikken")
    woorden = _met_accent()
    from leeravontuur.kern.frans import accenten as A
    for _ in range(60):  # een woord met een accent: zonder accent typen geeft "Bijna!"
        m = re.search(r"(?:Hoe zeg je|Comment dit-on) ‘([^’]+)’", scherm_tekst(d).replace("\n", " "))
        if m and "Typ le, la" in scherm_tekst(d) and m.group(1) in woorden:
            d.toets(("tekst", A.zonder_accent(woorden[m.group(1)])), "Enter")
            d.wacht("Bijna")
            break
        d.toets(*OPNIEUW)
    else:
        raise RuntimeError("geen woord met een accent gevonden")
    d.foto("frans-bijna", "Een vergeten accent: Bijna!, en een tweede kans")


@scenario("frans-getallen")
def _(d):
    frans(d, 1, 9)
    d.wacht("Vrij oefenen")
    d.zoek(r"‘(septante|nonante)[^’]*’", OPNIEUW)
    d.foto("frans-getallen", "De getallen: septante en nonante, zoals in België")


@scenario("frans-lidwoord")
def _(d):
    frans(d, 2, 1)
    d.wacht("Vrij oefenen")
    d.foto("frans-lidwoord", "Le, la, un, une: het juiste lidwoord kiezen")


@scenario("frans-werkwoorden")
def _(d):
    frans(d, 3, 2)
    d.wacht("Qui fait|Wie doet het")   # de opdracht staat in het Frans
    d.foto("frans-werkwoorden", "Werkwoorden op -er: stap voor stap, eerst wie doet het?")
    terug_naar_hoofdmenu(d)
    frans(d, 3, 5)
    d.wacht("Vervoeg")
    d.foto("frans-tabel", "Vervoegen in een tabel")


@scenario("frans-voornaamwoorden")
def _(d):
    frans(d, 4, 3)
    d.wacht("Vrij oefenen")
    d.foto("frans-voornaamwoorden", "Mon, ma, mes: het bezittelijk voornaamwoord kiezen")


@scenario("frans-zin-bouwen")
def _(d):
    frans(d, 5, 1)
    d.wacht("Vrij oefenen")
    d.toets("Space", "Down", "Space")   # al 2 stukken in de rij
    d.foto("frans-zin-bouwen", "Zinnen maken: de stukken in de juiste volgorde")


@scenario("frans-lezen")
def _(d):
    frans(d, 6, 1, vorm="Enter")
    d.wacht("Welke tekst")
    d.toets("1")
    d.wacht("vraag 1 van")
    d.foto("frans-lezen", "Korte teksten: de Franse tekst bovenaan, de vraag in het Nederlands")


@scenario("frans-cultuur")
def _(d):
    frans(d, 7, 2, vorm="Enter")  # een reeks: daar blijft het weetje staan tot Enter
    d.wacht("vraag 1 van 10")
    d.toets("a")
    time.sleep(1.0)
    d.foto("frans-cultuur", "België: na het antwoord het weetje")


@scenario("frans-van-buiten")
def _(d):
    frans(d, 8, 1, vorm="Enter")  # Van buiten leren heeft alleen een reeks
    d.wacht("Écris le mot|Typ het woord")
    d.foto("frans-van-buiten", "Je me présente: de tekst met gaten, één gat is aan de beurt")


@scenario("avatar-badges")
def _(d):
    d.toets("b")
    d.wacht("Een badge verlies je nooit")
    d.foto("avatar-badges", "Mijn badges")


@scenario("dagboek")
def _(d):
    d.toets("d")
    d.wacht("Waar ga je nu naartoe")
    d.foto("dagboek-kiezen", "Kiezen waar je naartoe gaat")
    d.toets("1")
    d.wacht("lees de nieuwe bladzijde")
    d.toets("Enter")
    d.wacht("dag 4")
    d.toets("k")
    d.wacht("Wie steekt elke avond de lamp aan")
    d.foto("dagboek-kaart", "De kaart van het eiland na 4 bladzijden")
    d.toets("Up", "Up", "Up", "Right", "Right", "Right", "Enter")
    d.wacht("dag 1")
    d.foto("dagboek-bladzijde", "De eerste bladzijde van het dagboek")


@scenario("avatar-huisdier")
def _(d):
    for soort in ("9", "0"):    # een achtergrond en een huisdier: telkens het eerste, en meteen aantrekken
        d.toets("9")
        d.wacht("Wat wil je bekijken")
        d.toets(soort)
        d.wacht("Kies iets om het te passen")
        d.toets("Enter")
        d.wacht("Hoeveel punten heb je over")
        tekst = " ".join(scherm_tekst(d).split())
        prijs, saldo = (int(re.search(p, tekst).group(1)) for p in (r"kost(?: normaal)? (\d+)", r"Je hebt (\d+) punten"))
        korting = re.search(r"(\d+) % korting", tekst)
        if korting:
            prijs -= prijs * int(korting.group(1)) // 100
        antwoord(d, str(saldo - prijs))
        d.wacht("Meteen aantrekken")
        d.toets("1", "Escape", "Escape")
        d.wacht("Wat wil je doen")
    d.toets("8")
    d.wacht("koop iets nieuws")
    d.foto("avatar-huisdier", "Een avatar met een achtergrond en een huisdier")
