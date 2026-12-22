"""De regel Reeks boven een oefening (de bolletjes, de stand en de pot), als stukken met
rollen (gouden regels 1 en 2: de kern rekent, het scherm tekent alleen). Zonder curses.

Een regel is een lijst stukken (tekst, rol); `tekst(regel)` plakt ze aan elkaar.
"""

JUIST, FOUT, NU, LATER = ("✔", "goed"), ("✘", "fout"), ("◉", "accent"), ("○", "dim")


def tekst(regel):
    return "".join(t for t, _ in regel)


def bolletjes(goed, nr, totaal):
    """Een teken per vraag van de reeks: ✔ ✘ voor de beantwoorde (goed = lijst van True/False, ook de vraag die net
    nagekeken is), ◉ de vraag van nu, ○ wat nog komt."""
    uit = []
    for i in range(totaal):
        if i < len(goed):
            uit.append(JUIST if goed[i] else FOUT)
        else:
            uit.append(NU if i == nr else LATER)
    return uit


def reeks_regel(goed, nr, totaal, punten=None, op_rij=0, vrij=None, breed=None):
    """De regel Reeks: de bolletjes en "vraag 3 van 10 · juist 1 van 2 · in de pot 5 · 3 op rij". vrij = (juist, gedaan)
    bij vrij oefenen (geen bolletjes; daar komen de punten meteen: "punten +5"); punten = None als de reeks geen punten geeft (een examen). breed = zoveel tekens
    is er plaats: past het niet, dan valt eerst "vraag 3 van 10" weg (dat staat ook in de rand van Vraag), dan "juist"
    (de bolletjes tonen het) en dan "op rij"; de punten blijven altijd staan (0.37.1)."""
    if vrij is not None:
        regel, delen = [], [("juist", f"juist {vrij[0]} van {vrij[1]}")]
    else:
        regel = bolletjes(goed, nr, totaal) + [("   ", "")]
        delen = [("vraag", f"vraag {nr + 1} van {totaal}")] + ([("juist", f"juist {sum(goed)} van {len(goed)}")]
                                                              if goed else [])
    if punten is not None:
        delen.append(("punten", f"punten +{punten}" if vrij is not None else f"in de pot {punten}"))
    if op_rij >= 2:
        delen.append(("op_rij", f"{op_rij} op rij"))
    lengte = sum(len(t) for t, _ in regel)
    for weg in ("vraag", "juist", "op_rij"):
        if breed is None or lengte + len("  ·  ".join(t for _, t in delen)) <= breed:
            break
        if regel or weg != "juist":  # vrij oefenen: geen bolletjes, dus "juist" blijft
            delen = [d for d in delen if d[0] != weg]
    return regel + [("  ·  ".join(t for _, t in delen), "dim")]
