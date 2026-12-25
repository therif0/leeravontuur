"""Zevenmijl: Jij en de leerstof, zonder afleiding. Elke oefening een stap verder in je leeravontuur. Een leerprogramma van Solve It Now."""

# De naam die iedereen ziet. Mappen, bestanden en code heten nog zoals vroeger (docs/architectuur.md, "De oude naam").
NAAM = "Zevenmijl"
NAAM_TOETSEN = NAAM + " Toetsen"
OUDE_NAAM = "Leeravontuur"
VERSIE = "1.57.1"
MAKER = "Solve It Now"
MOTTO = "Jij en de leerstof, zonder afleiding."
ONDERTITEL = "Elke oefening een stap verder in je leeravontuur."
LICENTIE = "alle rechten voorbehouden"

# De website. Zolang WEB_AAN uit staat, ziet niemand het adres: gebruik altijd webadres(), nooit WEBADRES zelf.
# Het e-mailadres komt hier pas bij als de mailbox bestaat; opmerkingen gaan naar feedback.ADRES.
WEB_AAN = False
WEBADRES = "zevenmijl.be"


def webadres(voor=""):
    """Het webadres met `voor` ervoor (" · "), of "" zolang het uit staat."""
    return voor + WEBADRES if WEB_AAN else ""
