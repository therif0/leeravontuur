# De kiesrij: kiezen uit een paar antwoorden

**Status:** afgewerkt: gebouwd in 1.76.0.

## Waarom
De ontwikkelaar (26/12): bij `<`, `=` en `>` moet het kind ook met de muis kunnen antwoorden, en die tekens zitten lastig op een Belgisch of Frans AZERTY-toetsenbord.

## Gekozen (de ontwikkelaar, 26/12)
- Een rij onder het antwoordvak, zoals de letters met een accent bij Frans: `Kies:  <  =  >`. Typen blijft gewoon werken.
- "Overal waar hij uit een paar antwoorden kiest": dus ook *ja* en *nee*, de soorten hoeken, en de letters bij Spelling (*ei of ij?*).

## Zo werkt het
- Een klik of ←→ zet het antwoord in het vak; pas **Enter** kijkt na. Bij `<` en bij *ja/nee* is er immers geen tweede kans.
- ≤ en ≥ staan er alleen waar ze mogen. De soorten hoeken zijn die van het leerjaar.
- De kern zegt welke antwoorden er zijn (`Onderwerp.kleine_keuze`, `Stap.keuzes`), `terminal/kiesrij.py` tekent ze.
- Het werkt ook in een toets. Op papier verandert er niets.

## Niet gedaan
- Geen cijfertoetsen (1, 2, 3) voor de rij: die vragen op AZERTY zelf Shift.
- Meerkeuzevragen en de stappen met keuzes waren al klikbaar.
