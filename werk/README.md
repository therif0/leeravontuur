# Werkbestanden: eerst denken, dan bouwen

Afgesproken met de vader op 12/11/2026. Hier worden nieuwe functies en updates uitgedacht, **voordat** er code komt.

## Zo werken we
1. **Eén bestand per functie of update** (`werk/<onderwerp>.md`). Een nieuw idee = een nieuw bestand, of een stuk in
   een bestaand bestand.
2. **Sprints van overleg:** in het bestand staan de vragen, de keuzes van de vader en de fasen. We werken het samen
   uit, zo vaak als nodig. Claude schrijft kort: wat er gekozen moet worden, met een aanbeveling.
3. **"Actie"** van de vader = pas dan wordt er gebouwd, fase per fase, volgens wat in het bestand staat. Niets wordt
   gebouwd zonder dat woord.
4. **Na het bouwen** komt in het bestand wat er gebouwd is (versie, pull request) en wat anders werd dan afgesproken.
5. **Korte plannen.** Het bestand is het plan; Claude herhaalt het niet in lange plannen.

## Elk bestand heeft
- **Status** bovenaan: idee · in overleg · klaar voor actie · in aanbouw · gebouwd (versie) · geparkeerd (waarom, tot
  wanneer).
- **Hervatten** (zodra het in aanbouw is; de vader, 6/12): wie na een onderbreking verder werkt (ook Claude na een
  compact), leest eerst dit blok. Altijd dezelfde vier regels:
  ```
  ## Hervatten (na een compact: lees eerst dit)
  - **Nu:** de fase van nu (versie, branch) en wat erna komt.
  - **Wacht op de vader:** wat hij moet beslissen of testen (of "niets").
  - **Bewijs:** welke tests en metingen per fase (de commando's).
  - **Valkuilen:** wat al eens misliep of makkelijk vergeten wordt.
  ```
- **Waarom:** wat de vader of het kind zag, met een voorbeeld.
- **Gekozen:** wat de vader al besliste, met de datum.
- **Open vragen:** wat nog beslist moet worden (met de aanbeveling van Claude).
- **Fasen:** wat er per versie gebouwd wordt, pas als alles gekozen is.

## Wat hier niet komt
Code, tests en documenten voor het kind of de ouder (CHANGELOG, testlijst, handleiding): die komen pas bij het
bouwen, op hun gewone plaats.

## Overzicht
| Bestand | Status |
|---|---|
| [avatar-ouders.md](avatar-ouders.md) | idee, niet dringend (4/12: de ouder of leerkracht zet de winkel en de avatar uit of op momenten) |
| [breuken.md](breuken.md) | geparkeerd tot wiskunde v2 (wiskunde is bevroren) |
| [licentie.md](licentie.md) | in uitvoering (4/12: eigen licentie in 0.28.1; tijdslicenties en demo, uitgeschakeld) |
| [opruimen.md](opruimen.md) | gebouwd (16/11, drie pull requests) |
| [overzicht.md](overzicht.md) | idee (4/12: het leerplan Op.stap in 73 werkbestanden, wiskunde, taal en Frans; wacht op de keuzes van de vader) |
| [rekentaal.md](rekentaal.md) | idee, in overleg (3/12: een oefenbundel als voorbeeld; wacht op de keuzes van de vader) |
| [schermen.md](schermen.md) | gebouwd tot fase 8 (0.40.0: één codepad); open: een kader rond ouderdeel, winkel … |
| [oude-schermen-weg.md](oude-schermen-weg.md) | in aanbouw (6/12): de oude schermen weg, fasen A–D (D = 0.40.0) |
| [schermen-inventaris.md](schermen-inventaris.md) | inventaris, alle vragen beantwoord (22/11, fase 0 van schermen 1.0) |
| [werkwoord-scherm.md](werkwoord-scherm.md) | gebouwd (0.36.0: Werkwoordspelling in vakken, fase 6b van schermen 1.0; de 7 aanbevelingen, de vader 5/12) |
| [vaardigheidspunten.md](vaardigheidspunten.md) | idee (4/12: punten per vaardigheid zoals ELO, oefeningen passen zich aan; een grappige rang voor het kind, de echte punten voor de leerkracht) |
