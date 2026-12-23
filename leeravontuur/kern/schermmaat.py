"""De grootte van het venster (werk/afgewerkt/schermgrootte.md): de kleinste en de beste maat, en wat het scherm Venster bij het
opstarten zegt als het venster kleiner is dan de beste maat. Teksten met een rol, geen kleur (de terminal tekent)."""

MINIMUM = (120, 30)  # kleiner kan niet: dan "Het venster is te klein" (vóór 1.4.3: 80×24)
BESTE = (120, 40)    # tot hier groeien de vakken mee (terminal/indeling.py); daarboven verandert er niets meer

# Per maat (breedte, hoogte) wat het kind dan krijgt (gemeten op alle schermtests, 8/12/2026).
MATEN = (
    (120, 30, ("Het minimum. Alles staat op het scherm.",)),
    (120, 40, ("Optimale grootte. Beste ervaring.",)),  # de tekst van de ontwikkelaar (8/12)
)

TITEL = "Venster"
UITLEG = "Sleep de rand van het venster groter, of zet het op volledig scherm."
LETTERS = "Past het nog niet? Maak de letters kleiner: Ctrl en -."
TE_KLEIN = "Het venster is te klein."
BEWAARD = "Alles is bewaard. Is het venster groot genoeg, dan gaat het vanzelf verder."
GOED = "✔ Zo is het goed!"
VERDER, TOCH_VERDER, STOPPEN = "verder", "toch verder", "stoppen"  # de knoppen


def past(maat, breedte, hoogte):
    """Is het venster minstens zo groot (beide richtingen)?"""
    return breedte >= maat[0] and hoogte >= maat[1]


def is_genoeg(breedte, hoogte):
    return past(MINIMUM, breedte, hoogte)


def te_vragen(breedte, hoogte):
    """De maat die het programma bij het opstarten aan de terminal vraagt: het minimum, en nooit kleiner dan nu. Niet
    de beste maat: op een kleine laptop valt de onderste rij dan van het scherm. None = het venster is groot genoeg."""
    if is_genoeg(breedte, hoogte):
        return None
    return max(breedte, MINIMUM[0]), max(hoogte, MINIMUM[1])


def te_klein(breedte, hoogte):
    """Wat er staat als het venster tijdens het werken te klein wordt: [(tekst, rol)]."""
    b, h = MINIMUM
    return [(TE_KLEIN, "bold"), (f"Maak het minstens {b} × {h} (nu {breedte} × {hoogte}).", ""),
            (UITLEG, ""), (LETTERS, ""), (BEWAARD, "dim")]


def is_beste(breedte, hoogte):
    return past(BESTE, breedte, hoogte)


def regels(breedte, hoogte):
    """Wat het scherm Venster toont: [(tekst, rol)], van boven naar onder (een lege regel = ("", ""))."""
    if is_beste(breedte, hoogte):
        uit = [(f"Je venster is nu {breedte} × {hoogte}.", "bold"), (GOED, "goed")]
    elif not is_genoeg(breedte, hoogte):
        b, h = MINIMUM
        uit = [(f"Je venster is nu {breedte} × {hoogte}.  Het moet minstens {b} × {h} zijn.", "bold"), (UITLEG, ""),
               (LETTERS, "")]
    else:
        b, h = BESTE
        uit = [(f"Je venster is nu {breedte} × {hoogte}.  Het best is {b} × {h}.", "bold"), (UITLEG, "")]
    uit.append(("", ""))
    for b, h, tekst in MATEN:
        ok = past((b, h), breedte, hoogte)
        voor = f"{'✔' if ok else '✘'} {b} × {h}".ljust(13)
        for i, stuk in enumerate(tekst):
            uit.append(((voor if i == 0 else " " * 13) + stuk, "goed" if ok else "dim"))
    return uit
