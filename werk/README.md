# Werkbestanden: eerst denken, dan bouwen

Afgesproken met de ontwikkelaar op 12/11/2026. Hier worden nieuwe functies en updates uitgedacht, **voordat** er code komt.

## Zo werken we
1. **Eén bestand per functie of update** (`werk/<onderwerp>.md`; wat bij één vak hoort in `werk/wiskunde/`,
   `werk/taal/` of `werk/frans/`, zonder het vak in de naam; de ontwikkelaar, 8/12). Een nieuw idee = een nieuw bestand, of
   een stuk in een bestaand bestand.
2. **Sprints van overleg:** in het bestand staan de vragen, de keuzes van de ontwikkelaar en de fasen. We werken het samen
   uit, zo vaak als nodig. Claude schrijft kort: wat er gekozen moet worden, met een aanbeveling.
3. **"Actie"** van de ontwikkelaar = pas dan wordt er gebouwd, fase per fase, volgens wat in het bestand staat. Niets wordt
   gebouwd zonder dat woord.
4. **Na het bouwen** komt in het bestand wat er gebouwd is (versie, pull request) en wat anders werd dan afgesproken.
5. **Korte plannen.** Het bestand is het plan; Claude herhaalt het niet in lange plannen.

## Elk bestand heeft
- **Status** bovenaan: idee · in overleg · klaar voor actie · in aanbouw · gebouwd (versie) · geparkeerd (waarom, tot
  wanneer).
- **Afgewerkt** (de ontwikkelaar, 7/12): een bestand met status gebouwd en niets meer open, gaat naar `werk/afgewerkt/`,
  in de submap van zijn vak (`afgewerkt/wiskunde/`, `afgewerkt/taal/`, `afgewerkt/frans/`; wat bij geen vak hoort,
  direct in `afgewerkt/`; de ontwikkelaar, 16/12). Zo staat in `werk/` alleen wat nog moet. Links ernaar worden mee
  aangepast. **In dezelfde pull request die het bouwt** (16/12): de statusregel van het bronbestand wordt "afgewerkt:
  gebouwd in (versie, PR)", en het bestand verhuist. Niet alleen de kaart bijwerken. Wat niet gebouwd is, wordt een
  geparkeerd issue en staat in de statusregel.
- **Hervatten** (zodra het in aanbouw is; de ontwikkelaar, 6/12): wie na een onderbreking verder werkt (ook Claude na een
  compact), leest eerst dit blok. Altijd dezelfde vier regels:
  ```
  ## Hervatten (na een compact: lees eerst dit)
  - **Nu:** de fase van nu (versie, branch) en wat erna komt.
  - **Wacht op de ontwikkelaar:** wat hij moet beslissen of testen (of "niets").
  - **Bewijs:** welke tests en metingen per fase (de commando's).
  - **Valkuilen:** wat al eens misliep of makkelijk vergeten wordt.
  ```
- **Waarom:** wat de ontwikkelaar of het kind zag, met een voorbeeld.
- **Gekozen:** wat de ontwikkelaar al besliste, met de datum.
- **Open vragen:** wat nog beslist moet worden (met de aanbeveling van Claude).
- **Fasen:** wat er per versie gebouwd wordt, pas als alles gekozen is.

## Wat hier niet komt
Code, tests en documenten voor het kind of de ouder (CHANGELOG, testlijst, handleiding): die komen pas bij het
bouwen, op hun gewone plaats.

## Overzicht (wat nog open is)
| Bestand | Status |
|---|---|
| [wiskunde/](wiskunde/README.md) | **in aanbouw (8/12, "actie"): de kaart** van de wiskunde-hiaten L3–L6 tot de demo; met de bronbestanden die nog een open stuk hebben (L1–L2, rekentaal, breuken leren zien …) |
| [taal/](taal/README.md) | afgewerkt (T1–T11, 0.55.0–0.65.0): de kaart van Taal; hier blijven alleen de ideeën "Niet nu" (technisch lezen, klanken en alfabet L1–L2, klankzuivere woorden, luisteren en spreken: #142, #143) |
| [taal/kaartjesmaker.md](taal/kaartjesmaker.md) | **in aanbouw** (22/12; K1 = 1.2.1): meer verschillende vragen in de dunne lijsten van Taal (#158), met sjablonen en een nagekeken matrix |
| [windows-scholen.md](windows-scholen.md) | in overleg (15/12): Windows voor scholen: grootte bij de start, installatieprogramma, Intune, de code afschermen, ondertekenen; eerst de test van de ontwikkelaar |
| [hervatten.md](hervatten.md) | idee (15/12, voor 1.1): na een onverwacht einde meteen verder in de reeks, waar het kind was |
| [avatar-ouders.md](avatar-ouders.md) | idee, niet dringend (4/12: de ouder of leerkracht zet de winkel en de avatar uit of op momenten) |
| [avatar-aanpassen.md](avatar-aanpassen.md) | Fasen A–C gebouwd (0.73.0–0.74.0, PR #171 en #172); **open: Fase D** (geparkeerd) |
| [issues.md](issues.md) | in aanbouw (7/12): de open GitHub-issues oplossen; alleen #95 blijft (wacht op de schets) |
| [licentie.md](licentie.md) | in uitvoering (4/12: eigen licentie in 0.28.1; tijdslicenties en demo, uitgeschakeld) |
| [overzicht.md](overzicht.md) | idee (4/12: het leerplan Op.stap in 73 werkbestanden, wiskunde, taal en Frans; wacht op de keuzes van de ontwikkelaar) |
| [structuur.md](structuur.md) | gebouwd (23/11), bijgewerkt tot 0.99.14 (16/12): de kaart van de code in `leeravontuur structuur/`; wacht op het nakijken door de ontwikkelaar |
| [vaardigheidspunten.md](vaardigheidspunten.md) | idee (4/12: punten per vaardigheid zoals ELO, oefeningen passen zich aan; een grappige rang voor het kind, de echte punten voor de leerkracht) |

## Afgewerkt (`werk/afgewerkt/`)
Per vak een submap; wat bij geen vak hoort, staat direct in `afgewerkt/`. De opruiming van 16/12 staat in
[afgewerkt/opruimen-werk.md](afgewerkt/opruimen-werk.md).

| Bestand | Gebouwd |
|---|---|
| [wiskunde/](afgewerkt/wiskunde/) (42 bronbestanden, bv. [hoeken.md](afgewerkt/wiskunde/hoeken.md)) | 0.42.0–0.99.12: gebouwd volgens de kaart [wiskunde/README.md](wiskunde/README.md), met de staartdeling (#17), Gemengd (0.99.8) en Getallenkennis (0.99.12) |
| [taal/](afgewerkt/taal/) (21 bronbestanden, bv. [woordsoorten.md](afgewerkt/taal/woordsoorten.md)) | 0.55.0–0.65.0: T1–T11, heel Taal L3–L6 volgens de kaart [taal/README.md](taal/README.md) |
| [frans/](afgewerkt/frans/README.md) (de kaart en 10 bronbestanden) | 0.66.0–0.99.14: F1–F9, Frans compleet (0.99.0) en Frans in het Frans (#180) |
| [naar-1.0.md](afgewerkt/naar-1.0.md) | 0.99.15–1.0.0 (18/12): Ouder/leraar en ontgrendelen via Solve It Now, #199 opruimen, 1.0.0; daarna 1.1.0 |
| [pdca.md](afgewerkt/pdca.md) | 0.99.1–0.99.7: elke module nagekeken, de handleiding herschreven; het voorstel 1.0.0 werd [naar-1.0.md](afgewerkt/naar-1.0.md) |
| [autonoom.md](afgewerkt/autonoom.md) | 12–16/12: het zelfstandige plan (heel Taal, heel Frans, de PDCA) terwijl de ontwikkelaar weg was |
| [verkoopklaar.md](afgewerkt/verkoopklaar.md) | 1.2.0 (1.0.1–1.0.11): de eerste start, F12, Voor jou, de instaptoets, voorstellen, opmerkingen versturen, `--demo` |
| [pdca-1.2.md](afgewerkt/pdca-1.2.md) | 1.0.12 en 1.2.0: alles sinds 1.0.0 samen nagekeken |
| [gebruikslog.md](afgewerkt/gebruikslog.md) | 1.0.10: een lokaal gebruikslog zonder namen of scores, en het scherm Gebruik in Rapporten |
| [windows-uitgave.md](afgewerkt/windows-uitgave.md) | 0.75.0 (PR #174): Windows-zip met PyInstaller; oudere tags zijn niet geschikt voor de klok in een gebouwde `.exe` |
| [opruimen.md](afgewerkt/opruimen.md) | 16/11: drie pull requests, een audit van main |
| [schermen.md](afgewerkt/schermen.md) | 0.27.0–0.40.0: schermen 1.0, elke oefening in vakken (het kader rond de andere schermen: therif0/leeravontuur#95) |
| [schermen-inventaris.md](afgewerkt/schermen-inventaris.md) | 22/11: de inventaris (fase 0) van schermen 1.0 |
| [vraagstukken-scherm.md](afgewerkt/vraagstukken-scherm.md) | 0.33.0–0.34.0: Vraagstukken in vakken (fase 5 van schermen 1.0) |
| [werkwoord-scherm.md](afgewerkt/werkwoord-scherm.md) | 0.36.0: Werkwoordspelling in vakken (fase 6b van schermen 1.0) |
| [oude-schermen-weg.md](afgewerkt/oude-schermen-weg.md) | 0.38.0–0.40.0: de oude schermen weg, één Oefenaar |
| [consistentie.md](afgewerkt/consistentie.md) | 0.43.1–0.43.3: één codepad, één stijl (de audit, E1–E3) |
| [schermgrootte.md](afgewerkt/schermgrootte.md) | 0.44.0–0.44.1: het scherm Venster bij het opstarten; de meldingen van Oplossen in het vak Klad (#102) |
| [datum-invoer.md](afgewerkt/datum-invoer.md) | 0.45.0: een datum kiezen in het ouderdeel, met een kalender (#105) |
| [hint-vraagstukken.md](afgewerkt/hint-vraagstukken.md) | 0.45.1: de hint van Vraagstukken past helemaal, de teksten in de kern |
