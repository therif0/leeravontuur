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
| [wiskunde/](wiskunde/README.md) | afgewerkt (W1–W9, 0.46.0–0.54.0): de kaart van Wiskunde L3–L6; hier blijven alleen de bestanden met een open stuk (L1–L2) |
| [taal/](taal/README.md) | afgewerkt (T1–T11, 0.55.0–0.65.0): de kaart van Taal; hier blijven alleen de ideeën "Niet nu" (technisch lezen, klanken en alfabet L1–L2, klankzuivere woorden, luisteren en spreken: #142, #143, op 25/12 gesloten: niet gepland zonder goede opnames) |
| [nakijkronde-1.76.md](nakijkronde-1.76.md) | in aanbouw (26/12): 1.76.1, 1.76.2 en 1.77.0 na de nakijkronde; **begin hier na een pauze** |
| [windows-scholen.md](windows-scholen.md) | geparkeerd tot 1.90 (25/12): installeren op Windows en Linux: grootte bij de start, installatieprogramma, Intune, de code afschermen, ondertekenen, de snelkoppeling op Linux; eerst de test van de ontwikkelaar |
| [startvenster.md](startvenster.md) | gebouwd voor Windows (1.67.0) en Linux (1.73.0), nieuw uiterlijk in 1.74.0; **open:** de proef op een echte Windows-computer en op de Linux van de ontwikkelaar |
| [zelfstandig.md](zelfstandig.md) | in aanbouw (22/12): de volgorde van alles wat gepland en geparkeerd is, tot hoogstens 1.99; **begin hier na een pauze** |
| [toetsen.md](toetsen.md) | in aanbouw (E1 tot E3 klaar): overhoring, toets en examen; de volgende fasen na elkaar |
| [licentie.md](licentie.md) | gebouwd en uitgeschakeld (0.28.1–0.29.1): tijdslicenties en de demo; **open:** aanzetten en gebouwde versies per systeem |
| [licentietekst.md](licentietekst.md) | de uitgewerkte licentietekst (de ontwikkelaar, 7/12); staat nog niet in `LICENSE` |
| [leerstof.md](leerstof.md) | in aanbouw: fase 1 gebouwd in 1.35.0 (*Kijk* en *Probeer* in het menu Leerstof); fase 2 in 1.39.0 (de leerstof naast een vraag vervaagt), sinds 1.54.0 bij alle 12 onderwerpen; fase 4 (*Speel*) in 1.55.0, sinds 1.57.0 bij alle 12 onderwerpen |
| [afdrukken.md](afdrukken.md) | in aanbouw: fase 1 (het blad) gebouwd in 1.40.0, fase 2a (klok, getallenlijn, breuken) in 1.41.0, fase 2b (roosters en kaarten) in 1.42.0, fase 2c (alle andere tekeningen) in 1.43.0, fase 3 (*Verfijnen*, de kop) in 1.44.0, het logo in 1.45.0, toetsen in 1.46.0, de noodmap in 1.47.0; alleen *Resultaten invoeren* is nog open (geparkeerd) |
| [ouder-en-leraar.md](ouder-en-leraar.md) | voorstel (24/12): wie ziet wat in het rapport? Wacht op 4 antwoorden |
| [overzicht.md](overzicht.md) | idee (4/12: het leerplan Op.stap in 73 werkbestanden, wiskunde, taal en Frans; wacht op de keuzes van de ontwikkelaar) |
| [vaardigheidspunten.md](vaardigheidspunten.md) | fase 1 gebouwd in 1.22.0, de rest wacht (4/12: punten per vaardigheid zoals ELO, oefeningen passen zich aan; een grappige rang voor het kind, de echte punten voor de leerkracht) |
| [avontuur.md](avontuur.md) | in aanbouw: fase 1, het eiland met het dagboek, gebouwd in 1.56.0; fase 2, het [dorp](avontuur-dorp.md), in 1.75.0; daarna fase 3, meer afwisseling |
| [ontwerp.md](ontwerp.md) | in aanbouw (25/12): ontwerpcontrole van 52 schermen: leesbaarheid, het vraagscherm, kleur, lege schermen |
| [vraagstukkenbouwer.md](vraagstukkenbouwer.md) | idee (24/12): ouder of leraar maakt een eigen wereld voor de vraagstukken; na de mijlpaal van de examens |

## Afgewerkt (`werk/afgewerkt/`)
Per vak een submap; wat bij geen vak hoort, staat direct in `afgewerkt/`. De opruiming van 16/12 staat in
[afgewerkt/opruimen-werk.md](afgewerkt/opruimen-werk.md).

| Bestand | Gebouwd |
|---|---|
| [wiskunde/](afgewerkt/wiskunde/) (43 bronbestanden, bv. [hoeken.md](afgewerkt/wiskunde/hoeken.md)) | 0.42.0–0.99.12: gebouwd volgens de kaart [wiskunde/README.md](wiskunde/README.md), met de staartdeling (#17), Gemengd (0.99.8) en Getallenkennis (0.99.12) |
| [taal/](afgewerkt/taal/) (21 bronbestanden, bv. [woordsoorten.md](afgewerkt/taal/woordsoorten.md)) | 0.55.0–0.65.0: T1–T11, heel Taal L3–L6 volgens de kaart [taal/README.md](taal/README.md) |
| [frans/](afgewerkt/frans/README.md) (de kaart en 12 bronbestanden) | 0.66.0–1.36.0: F1–F9, Frans compleet (0.99.0), Frans in het Frans (#180), aanvullen tot 60 vragen (#226) en de officiële woordenlijst (#161) |
| [naar-1.0.md](afgewerkt/naar-1.0.md) | 0.99.15–1.0.0 (18/12): Ouder/leraar en ontgrendelen via Solve It Now, #199 opruimen, 1.0.0; daarna 1.1.0 |
| [pdca.md](afgewerkt/pdca.md) | 0.99.1–0.99.7: elke module nagekeken, de handleiding herschreven; het voorstel 1.0.0 werd [naar-1.0.md](afgewerkt/naar-1.0.md) |
| [werkwijzen.md](afgewerkt/werkwijzen.md), [menu-inventaris.md](afgewerkt/menu-inventaris.md), [voorstel-0.21.md](afgewerkt/voorstel-0.21.md), [voorstel-0.22.md](afgewerkt/voorstel-0.22.md) | 0.20–0.23: de eerste inventarissen en schetsen; op 26/12 uit `docs/` verhuisd |
| [autonoom.md](afgewerkt/autonoom.md) | 12–16/12: het zelfstandige plan (heel Taal, heel Frans, de PDCA) terwijl de ontwikkelaar weg was |
| [verkoopklaar.md](afgewerkt/verkoopklaar.md) | 1.2.0 (1.0.1–1.0.11): de eerste start, F12, Voor jou, de instaptoets, voorstellen, opmerkingen versturen, `--demo` |
| [kiesrij.md](afgewerkt/kiesrij.md) | 1.76.0 (26/12): een paar antwoorden (<, = en >, ja of nee, ei of ij …) staan onder het antwoordvak om uit te kiezen |
| [laarzen.md](afgewerkt/laarzen.md) | 1.53.0 (25/12): de 13de badge *Zevenmijl*, met de laars als avatar |
| [zevenmijl.md](afgewerkt/zevenmijl.md) | 1.52.0 (25/12): het programma krijgt de naam Zevenmijl, een laars en een nieuw titelscherm; wat bewaard is, blijft |
| [structuur.md](afgewerkt/structuur.md) | 23/11–23/12: de kaart van de hele code; weggehaald op 23/12, want niets gebruikte ze |
| [ci-niveaus.md](afgewerkt/ci-niveaus.md) | 23/12: de controle op GitHub in vier niveaus, volgens wat er veranderde |
| [nog-niet-geleerd.md](afgewerkt/nog-niet-geleerd.md) | 1.24.0 en 1.25.0: "nog niet geleerd in de klas" is iets anders dan "moeilijk"; de knop in een oefening, en voor een hele klas |
| [motivatie.md](afgewerkt/motivatie.md) | 1.4.0, 1.6.0 en 1.9.0: het dagdoel, de badges, achtergronden en huisdieren in de winkel |
| [avatar-ouders.md](afgewerkt/avatar-ouders.md) | 1.4.0 en 1.19.0: de winkel na het dagdoel of dicht, en de klasstand voor alle kinderen |
| [bladeren.md](afgewerkt/bladeren.md) | 1.4.2: overal per pagina lezen in plaats van scrollen |
| [venstergrootte.md](afgewerkt/venstergrootte.md) | 1.4.3: het venster minstens 120×30, de leerstof naast een vraag korter |
| [hervatten.md](afgewerkt/hervatten.md) | 1.3.0: verder in dezelfde vraag, hoogstens 5 open reeksen, punten in een pot, de bonus in één keer |
| [pdca-1.2.md](afgewerkt/pdca-1.2.md) | 1.0.12 en 1.2.0: alles sinds 1.0.0 samen nagekeken |
| [gebruikslog.md](afgewerkt/gebruikslog.md) | 1.0.10: een lokaal gebruikslog zonder namen of scores, en het scherm Gebruik in Rapporten |
| [taal/kaartjesmaker.md](afgewerkt/taal/kaartjesmaker.md) | 1.2.1–1.2.5: minstens 60 verschillende vragen per leerjaar in elk onderwerp van Taal (#158), met een eigen thesaurus |
| [taal/leesteksten.md](afgewerkt/taal/leesteksten.md) | 1.3.1–1.13.0: 60 nieuwe leesteksten waar je iets van leert, zelf kiezen, *Wist je dat?*, een tweede reeks vragen en 6 lange teksten |
| [avatar-aanpassen.md](afgewerkt/avatar-aanpassen.md) | 0.73.0–0.74.0: meer keuze voor de avatar (fasen A–C; fase D staat geparkeerd in `docs/todo.md`) |
| [issues.md](afgewerkt/issues.md) | 0.40.1–0.45.0: de open GitHub-issues van december opgelost (#95 blijft een issue) |
| [windows-uitgave.md](afgewerkt/windows-uitgave.md) | 0.75.0 (PR #174): Windows-zip met PyInstaller; oudere tags zijn niet geschikt voor de klok in een gebouwde `.exe` |
| [opruimen.md](afgewerkt/opruimen.md) | 16/11: drie pull requests, een audit van main |
| [schermen.md](afgewerkt/schermen.md) | 0.27.0–0.40.0: schermen 1.0, elke oefening in vakken (het kader rond de andere schermen: therif0/Zevenmijl#95) |
| [schermen-inventaris.md](afgewerkt/schermen-inventaris.md) | 22/11: de inventaris (fase 0) van schermen 1.0 |
| [vraagstukken-scherm.md](afgewerkt/vraagstukken-scherm.md) | 0.33.0–0.34.0: Vraagstukken in vakken (fase 5 van schermen 1.0) |
| [werkwoord-scherm.md](afgewerkt/werkwoord-scherm.md) | 0.36.0: Werkwoordspelling in vakken (fase 6b van schermen 1.0) |
| [oude-schermen-weg.md](afgewerkt/oude-schermen-weg.md) | 0.38.0–0.40.0: de oude schermen weg, één Oefenaar |
| [consistentie.md](afgewerkt/consistentie.md) | 0.43.1–0.43.3: één codepad, één stijl (de audit, E1–E3) |
| [schermgrootte.md](afgewerkt/schermgrootte.md) | 0.44.0–0.44.1: het scherm Venster bij het opstarten; de meldingen van Oplossen in het vak Klad (#102) |
| [datum-invoer.md](afgewerkt/datum-invoer.md) | 0.45.0: een datum kiezen in het ouderdeel, met een kalender (#105) |
| [hint-vraagstukken.md](afgewerkt/hint-vraagstukken.md) | 0.45.1: de hint van Vraagstukken past helemaal, de teksten in de kern |
