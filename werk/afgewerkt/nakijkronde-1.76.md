# Nakijkronde na 1.76.0

**Status:** afgewerkt (1.76.1, 1.76.2 en 1.77.0, 26/12). Een buitenstaander las en testte 1.76.0; Claude deed de bevindingen na. 3 versies na elkaar, daarna de release.

## Hervatten (na een compact: lees eerst dit)
- **Nu:** alles is gebouwd.
- **Wacht op de ontwikkelaar:** de testlijst op een echte Windows-computer, en de release.
- **Bewijs:** per versie een test bij elke bevinding, de volledige suite, de PR-lus en de schermen bekeken.
- **Valkuilen:** de repo is openbaar: hier staat wat er gemaakt wordt, niet hoe iemand er misbruik van kan maken.

## Gekozen (26/12)
- De licentie: een regel bij *Wie ben jij?* vanaf 30 dagen vooraf, en 14 dagen uitstel na het einde.
- *Esc = later* bij de eerste start blijft; *Ouder/leraar* opent ze dan opnieuw.
- *Optellen en aftrekken* krijgt weer gehele getallen naast kommagetallen: 3de zoals nu; 4de 70 % gehele getallen, de rest met 1 of 2 cijfers na de komma; 5de 60 %
  gehele getallen tot 10 000, 3 cijfers na de komma alleen in makkelijke sommen; vanaf het 6de half om half. In de races gehele getallen en hoogstens 1 cijfer na de komma.
- Oude records van die races zijn makkelijker te verbeteren, en oude afdrukcodes met die sommen werken niet meer: dat mag, met een zin in de CHANGELOG. Een toets
  die al klaarstaat, houdt haar vragen.

## Fasen
- [x] **1.76.1 · de licentie en het wachtwoord:** een sleutel plakken uit een mail, een klok die verkeerd staat, de melding en het uitstel, de grens bij de eerste start,
  *Ouder/leraar* na *later*.
- [x] **1.76.2 · bewaren en de klok:** pakjes en toetsen met een klok die voorliep, een reeks met 2 vensters, een beschadigd bestand, fouten in het logboek, het wissen van
  het wachtwoord op Linux, en 2 gaten in de tests.
- [x] **1.77.0 · de oefeningen:** *Optellen en aftrekken*, de tip bij *Formules*, en de opmerkingen per oefening die kloppen.

## Opmerkingen die niet veranderd zijn
- *Cijferend vermenigvuldigen* is in het 6de niet makkelijker dan in het 5de: gemeten over 3000 vragen is er gemiddeld evenveel rekenwerk (5,1 en 5,2 tafels per som).
- *Slim splitsen* met een omweg (10 × 7 via 9 × 7): niet teruggevonden in 12 000 vragen.
- *Procent, breuk en kommagetal* tegen de klok: staat bij een onderwerp dat er pas vanaf het 5de is.
- De Speurneus: geen reden gevonden die niet klopt.
- Weinig verschillende vragen bij Frans in het 3de en 4de: een vraag voor de ontwikkelaar, als GitHub-issue.
