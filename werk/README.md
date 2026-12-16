# Werkbestanden: eerst denken, dan bouwen

Afgesproken met de vader op 12/11/2026. Hier worden nieuwe functies en updates uitgedacht, **voordat** er code komt.

## Zo werken we
1. **Eén bestand per functie of update** (`werk/<onderwerp>.md`; wat bij één vak hoort in `werk/wiskunde/`,
   `werk/taal/` of `werk/frans/`, zonder het vak in de naam; de vader, 8/12). Een nieuw idee = een nieuw bestand,
   of een stuk in een bestaand bestand.
2. **Sprints van overleg:** in het bestand staan de vragen, de keuzes van de vader en de fasen. We werken het samen
   uit, zo vaak als nodig. Claude schrijft kort: wat er gekozen moet worden, met een aanbeveling.
3. **"Actie"** van de vader = pas dan wordt er gebouwd, fase per fase, volgens wat in het bestand staat. Niets wordt
   gebouwd zonder dat woord.
4. **Na het bouwen** komt in het bestand wat er gebouwd is (versie, pull request) en wat anders werd dan afgesproken.
5. **Korte plannen.** Het bestand is het plan; Claude herhaalt het niet in lange plannen.

## Elk bestand heeft
- **Status** bovenaan: idee · in overleg · klaar voor actie · in aanbouw · gebouwd (versie) · geparkeerd (waarom, tot
  wanneer).
- **Afgewerkt** (de vader, 7/12): een bestand met status gebouwd en niets meer open, gaat naar `werk/afgewerkt/`.
  Zo staat in `werk/` alleen wat nog moet. Links ernaar worden mee aangepast.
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
| [wiskunde/](wiskunde/README.md) | **in aanbouw (8/12, "actie"): de kaart** van alle wiskunde-hiaten L3–L6 tegen de schooldemo (15/2/2027): 8 bouwstenen, 9 clusters, de vragen per cluster; met de bronbestanden die nog een open stuk hebben (de andere staan in `afgewerkt/`) |
| [taal/](taal/README.md) | afgewerkt (T1–T11, 0.55.0–0.65.0): heel Taal L3–L6; de kaart en de bronbestanden per domein |
| [frans/](frans/README.md) | afgewerkt (F1–F9 en 0.99.0, 0.66.0–0.99.0): heel Frans L5–L6; daarna #180: [in-het-frans](frans/in-het-frans.md) (gebouwd, 0.99.9–0.99.14) |
| [autonoom.md](autonoom.md) | in aanbouw (12/12): het zelfstandige plan (Taal, Frans, PDCA) terwijl de vader weg is |
| [pdca.md](pdca.md) | **in aanbouw (15/12): de PDCA naar 1.0.0**, module per module nagekeken en beschreven (het handleidingproject) |
| [windows-scholen.md](windows-scholen.md) | in overleg (15/12): Windows voor scholen: grootte bij de start, installatieprogramma, Intune, de code afschermen, ondertekenen; eerst de test van de vader |
| [windows-uitgave.md](windows-uitgave.md) | afgewerkt (0.75.0, PR #174): Windows-zip met PyInstaller vanaf 0.75.0; oudere tags zijn niet geschikt voor de klok in een gebouwde `.exe` |
| [hervatten.md](hervatten.md) | idee (15/12, voor 1.1): na een onverwacht einde meteen verder in de reeks, waar het kind was |
| [avatar-ouders.md](avatar-ouders.md) | idee, niet dringend (4/12: de ouder of leerkracht zet de winkel en de avatar uit of op momenten) |
| [avatar-aanpassen.md](avatar-aanpassen.md) | afgewerkt (Fasen A–C, 0.73.0–0.74.0, PR #171 en #172): combineerbare versieringen en zeldzame cosmetica; Fase D staat geparkeerd |
| [issues.md](issues.md) | in aanbouw (7/12): de open GitHub-issues oplossen; alleen #95 blijft (wacht op de schets) |
| [licentie.md](licentie.md) | in uitvoering (4/12: eigen licentie in 0.28.1; tijdslicenties en demo, uitgeschakeld) |
| [overzicht.md](overzicht.md) | idee (4/12: het leerplan Op.stap in 73 werkbestanden, wiskunde, taal en Frans; wacht op de keuzes van de vader) |
| [structuur.md](structuur.md) | gebouwd (23/11), bijgewerkt voor 0.43.3 en 0.45.1 (8/12): de kaart van de code in `leeravontuur structuur/`; wacht op het nakijken door de vader |
| [vaardigheidspunten.md](vaardigheidspunten.md) | idee (4/12: punten per vaardigheid zoals ELO, oefeningen passen zich aan; een grappige rang voor het kind, de echte punten voor de leerkracht) |

## Afgewerkt (`werk/afgewerkt/`)
| Bestand | Gebouwd |
|---|---|
| [opruimen.md](afgewerkt/opruimen.md) | 16/11: drie pull requests, een audit van main |
| [schermen.md](afgewerkt/schermen.md) | 0.27.0–0.40.0: schermen 1.0, elke oefening in vakken (het kader rond de andere schermen: therif0/leeravontuur#95) |
| [schermen-inventaris.md](afgewerkt/schermen-inventaris.md) | 22/11: de inventaris (fase 0) van schermen 1.0 |
| [vraagstukken-scherm.md](afgewerkt/vraagstukken-scherm.md) | 0.33.0–0.34.0: Vraagstukken in vakken (fase 5 van schermen 1.0) |
| [werkwoord-scherm.md](afgewerkt/werkwoord-scherm.md) | 0.36.0: Werkwoordspelling in vakken (fase 6b van schermen 1.0) |
| [oude-schermen-weg.md](afgewerkt/oude-schermen-weg.md) | 0.38.0–0.40.0: de oude schermen weg, één Oefenaar |
| 30 bronbestanden van Wiskunde (bv. [hoeken.md](afgewerkt/hoeken.md)) | 0.46.0–0.52.0: gebouwd volgens de kaart [wiskunde/README.md](wiskunde/README.md); de 14 met een open stuk blijven in `wiskunde/` |
| [staartdeling.md](afgewerkt/staartdeling.md) | 0.42.0–0.43.0: de staartdeling per niveau (#17): Normaal in de deling, Moeilijk op papier |
| [consistentie.md](afgewerkt/consistentie.md) | 0.43.1–0.43.3: één codepad, één stijl (de audit, E1–E3) |
| [schermgrootte.md](afgewerkt/schermgrootte.md) | 0.44.0–0.44.1: het scherm Venster bij het opstarten; de meldingen van Oplossen in het vak Klad (#102) |
| [datum-invoer.md](afgewerkt/datum-invoer.md) | 0.45.0: een datum kiezen in het ouderdeel, met een kalender (#105) |
| [hint-vraagstukken.md](afgewerkt/hint-vraagstukken.md) | 0.45.1: de hint van Vraagstukken past helemaal, de teksten in de kern |
