"""De grootte van het venster (werk/afgewerkt/schermgrootte.md): de kleinste en de beste maat, en wat het scherm Venster bij het
opstarten zegt als het venster kleiner is dan de beste maat. Teksten met een rol, geen kleur (de terminal tekent)."""

MINIMUM = (80, 24)   # kleiner kan niet: dan "Het venster is te klein"
BESTE = (120, 40)    # tot hier groeien de vakken mee (terminal/indeling.py); daarboven verandert er niets meer

# Per maat (breedte, hoogte) wat het kind dan krijgt (gemeten op alle schermtests, 8/12/2026).
MATEN = (
    (80, 24, ("het kleinste: lange zinnen vallen soms weg,", "het klad staat onder de vraag")),
    (100, 30, ("beter: alleen bij Vraagstukken valt soms nog tekst weg",)),
    (120, 30, ("het klad staat altijd naast de vraag",)),
    (120, 40, ("Optimale grootte. Beste ervaring.",)),  # de tekst van de ontwikkelaar (8/12)
)

TITEL = "Venster"
UITLEG = "Sleep de rand van het venster groter, of zet het op volledig scherm."
GOED = "✔ Zo is het goed!"
VERDER, TOCH_VERDER, STOPPEN = "verder", "toch verder", "stoppen"  # de knoppen


def past(maat, breedte, hoogte):
    """Is het venster minstens zo groot (beide richtingen)?"""
    return breedte >= maat[0] and hoogte >= maat[1]


def is_beste(breedte, hoogte):
    return past(BESTE, breedte, hoogte)


def regels(breedte, hoogte):
    """Wat het scherm Venster toont: [(tekst, rol)], van boven naar onder (een lege regel = ("", ""))."""
    if is_beste(breedte, hoogte):
        uit = [(f"Je venster is nu {breedte} × {hoogte}.", "bold"), (GOED, "goed")]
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
