# De spin als een spinnetje (#295)

**Status:** afgewerkt: gebouwd in 1.37.0 (23/12/2026), volgens de opdracht van de ontwikkelaar van 23/12 (met een voorbeeld van de code en 2 beelden).

## Wat het is
*Vul de spin aan* bij Getallenkennis en Plaatswaarde was een tabel met 4 rijen. Nu staat het getal in het lijf van een spin, en elke poot is een zin met het vakje
op de plaats van de `…`. Alleen het scherm veranderde (`terminal/spin.py`): de vraag, het antwoord, het nakijken en wat bewaard wordt, bleven zoals ze waren.

## Keuzes van de ontwikkelaar
- Het lijf is altijd 11 breed en 6 hoog; de hele spin is 7 rijen hoog.
- De ogen (2 × 2 pixels, een blauwe pupil) kijken naar het vakje waar het kind typt. Dat blijft altijd, ook zonder animaties.
- Knipperen: elke 12 seconden, 0,2 seconden lang. Niet met *Animaties* uit, niet in een toets, niet na het nakijken.
- De pijltjes gaan naar het vakje in die richting, `Tab` gaat de 4 vakjes af.
- Geen mond, geen geluid, geen andere gezichten.

## Wat anders werd dan de opdracht
- **8 cijfers in plaats van 7:** ongeveer 1 op de 100 spinnen heeft een antwoord van 8 cijfers. Het vakje blijft 9 breed.
- **Lange zinnen:** de langste omschrijving is 29 tekens, niet 27. Bij 2 op de 100 spinnen schuift het lijf net genoeg op, anders viel de zin links uit het vak.
- **De leraar kijkt een toets na:** naast de uitwerking is het vak te smal voor de meeste spinnen. Daar blijft het de tabel.
- **Geen functie `maak`, maar een keuze in de klasse zelf:** een functie viel weg uit de test die nakijkt of elk invoer-object in zijn vak past.
- Het getal in het lijf komt uit de gegevens van de vraag, niet uit haar tekst.
