"""Kijk, Probeer en vervagen bij Bijzondere vormen (kern/kaart_les.py): scheidbare werkwoorden en het deelwoord vóór een naamwoord."""

from ..kaart_les import keuze, kop, woord

LESSEN = {
    "pv": ("Scheidbaar: nu", "ruimt … op"), "vt": ("Scheidbaar: vroeger", "ruimde … op"), "vd": ("Scheidbaar: voltooid deelwoord", "opgeruimd"),
    "te": ("Scheidbaar: met te", "op te ruimen"), "bijv": ("Vóór een naamwoord", "de gebakken taart"),
}
STEUN = {
    "pv": "Uit welke 2 stukken bestaat het werkwoord? Welk stuk staat al achteraan?",
    "vt": "Welk stuk staat al achteraan? Is het andere stuk zwak of sterk?",
    "vd": "Uit welke 2 stukken bestaat het werkwoord? Waar komt ge- dan?",
    "te": "Uit welke 2 stukken bestaat het werkwoord? Waar past te?",
    "bijv": "Hoe eindigt het voltooid deelwoord? En welk woordje staat ervoor?",
}
KORT = kop("Bijzondere vormen van het werkwoord",
           ("SCHEIDBARE WERKWOORDEN", "In de zin gaan ze open: het eerste stuk staat achteraan.", "Voltooid deelwoord: één woord, met ge- in het midden.", "Met te: drie woorden."),
           ("VÓÓR EEN NAAMWOORD", "Zeg eerst het voltooid deelwoord.", "Op -en: er verandert niets.", "Op -d of -t: er komt een e bij, zo kort als het kan.", "Na een, bij een het-woord: geen e."))
KLANK = ("de klank blijft dezelfde", "de klank verandert")
KLANK_WAAROM = ("Het is zwak: denk aan 't kofschip.", "Het is een sterk werkwoord: dat leer je uit het hoofd.")
EINDE = ("op -en", "op -d of -t")
WOORDJE = ("een, bij een het-woord", "iets anders")


def eerste_stuk(k):
    """Het stuk van een scheidbaar werkwoord dat los kan: opruimen → op."""
    if k["soort"] in ("pv", "vt"):
        return k["zin"].rstrip(".!?").split()[-1]
    if k["soort"] == "te":
        return k["juist"].split()[0]
    return next(fout for fout, code in k["fout"].items() if code == "sch_los").split()[0]


def stappen(k, soorten):
    soort = k["soort"]
    if soort == "bijv":
        return _voor_een_naamwoord(k)
    stuk = eerste_stuk(k)
    uit = [woord("het eerste stuk: ", stuk, f"{k['ww']} = {stuk} + {k['ww'][len(stuk):]}", f"Welk stuk van {k['ww']} kan los?")]
    if soort == "vt":
        sterk = int("ws_kofschip" not in k["fout"].values())
        uit.append(keuze("vroeger: ", KLANK, sterk, KLANK_WAAROM[sterk], f"Zeg {k['ww'][len(stuk):]} in de verleden tijd."))
    elif soort == "vd":
        uit.append(keuze("ge- staat ", ("vooraan", "tussen de twee stukken"), 1, "Het blijft één woord.", "Waar komt ge- bij een scheidbaar werkwoord?"))
    elif soort == "te":
        uit.append(keuze("te staat ", ("vooraan", "tussen de twee stukken"), 1, "Je schrijft drie woorden.", "Waar komt te bij een scheidbaar werkwoord?"))
    return uit


def _voor_een_naamwoord(k):
    vorm = k["juist"][0]
    if "bv_sterk" in k["fout"].values() or vorm.endswith("en"):
        return [keuze("het deelwoord eindigt ", EINDE, 0, "Dan verandert er niets.", f"Zeg eerst het voltooid deelwoord van {k['ww']}.")]
    zonder = int(vorm.endswith("e"))
    return [keuze("het deelwoord eindigt ", EINDE, 1, "Dan komt er meestal een e bij.", f"Zeg eerst het voltooid deelwoord van {k['ww']}."),
            keuze("ervoor staat ", WOORDJE, zonder, ("Dan komt er geen e bij.", "Dan komt er een e bij, zo kort als het kan.")[zonder], "Kijk naar het woordje ervoor, en naar het naamwoord: is het de of het?")]
