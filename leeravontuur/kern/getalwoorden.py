"""Getallen in woorden (zoals de Taalunie: aaneen tot en met duizend, een spatie na duizend, miljoen en miljard los:
4 070 = vierduizend zeventig, 3 500 000 = drie miljoen vijfhonderdduizend) en Romeinse cijfers (C1, 0.47)."""

EENHEDEN = ["nul", "een", "twee", "drie", "vier", "vijf", "zes", "zeven", "acht", "negen", "tien", "elf", "twaalf",
            "dertien", "veertien", "vijftien", "zestien", "zeventien", "achttien", "negentien"]
TIENTALLEN = {2: "twintig", 3: "dertig", 4: "veertig", 5: "vijftig", 6: "zestig", 7: "zeventig", 8: "tachtig",
              9: "negentig"}


def _tot_100(n):
    if n < 20:
        return EENHEDEN[n]
    t, e = divmod(n, 10)
    if not e:
        return TIENTALLEN[t]
    een = EENHEDEN[e]
    return een + ("ën" if een.endswith("e") else "en") + TIENTALLEN[t]  # tweeëntwintig, eenentwintig


def _tot_1000(n):
    h, r = divmod(n, 100)
    voor = "" if not h else ("honderd" if h == 1 else EENHEDEN[h] + "honderd")
    return voor + (_tot_100(r) if r or not h else "")


def in_woorden(n):
    """Een natuurlijk getal (tot 999 999 999 999) in woorden."""
    n = int(n)
    if n < 0:
        return "min " + in_woorden(-n)
    if n == 0:
        return "nul"
    delen = []
    for macht, woord in ((10 ** 9, "miljard"), (10 ** 6, "miljoen")):
        q, n = divmod(n, macht)
        if q:
            delen.append(f"{'een' if q == 1 else in_woorden(q)} {woord}")
    q, n = divmod(n, 1000)
    if q:
        delen.append(("" if q == 1 else _tot_1000(q)) + "duizend")
    if n:
        delen.append(_tot_1000(n))
    return " ".join(delen)


ROMEINS = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
           (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]


def romeins(n):
    """1 tot 3 999 in Romeinse cijfers."""
    uit = ""
    for waarde, teken in ROMEINS:
        while n >= waarde:
            uit, n = uit + teken, n - waarde
    return uit
