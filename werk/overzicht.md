# Overzicht: het leerplan in werkbestanden

**Status:** idee (4/12/2026). De kaart van alle werkbestanden die uit het leerplan komen. Elk bestand volgt
[README.md](README.md): status, waarom, gekozen, open vragen, fasen. Niets wordt gebouwd zonder "actie".
Sinds 8/12 staan de bestanden per vak in `wiskunde/`, `taal/` en `frans/`; voor Wiskunde L3–L6 is
[wiskunde/README.md](wiskunde/README.md) de kaart die ze samenlegt en inplant. Wat daarvan gebouwd is en niets meer open
heeft, staat sinds 0.52.0 in `afgewerkt/`.

## Waarom
De ontwikkelaar wil het programma zo volledig mogelijk maken volgens het Vlaamse leerplan, liefst dat van het katholiek
onderwijs (3/12/2026). Per thema en subthema een werkbestand, met genoeg detail om er de oefeningen en de leerstof
uit te bouwen.

## De bronnen
- **Op.stap, leerroutes voor iedereen** (Katholiek Onderwijs Vlaanderen): het nieuwe leerplan basisonderwijs, dat
  ZILL vervangt. Voor Nederlands en communicatie, wiskunde en wetenschap en techniek geldt het vanaf 2026-2027, voor
  Frans en de andere disciplines vanaf 2027-2028. Het geeft de doelen **per leerjaar** (L1–L6) met G-doelen (voor
  iedereen) en +doelen (extra uitdaging). Gebruikt: de Excel-bestanden met de leerplandoelen (wiskunde, Nederlands en
  communicatie, Frans), Bijlage 1 (domeinen, subdomeinen en clusters) en de woordenlijst Frans.
  Downloads: pro.katholiekonderwijs.vlaanderen › leerplan-wiskunde, leerplan-nederlands-en-communicatie, leerplan-frans.
- **De minimumdoelen** van de Vlaamse overheid (Bijlage 6 bij het decreet basisonderwijs): alleen voor het einde van
  de kleuterschool, het **4de** en het **6de** leerjaar. Een code zoals **4-2.1.x** = minimumdoel voor het 4de,
  vakdiscipline 2 (wiskunde), domein 1; **6-1.2.4** = 6de, Nederlands, schrijven, doel 4. Voor wiskunde staan de
  doelnummers niet exact in de bestanden ("x"): ze komen bij het bouwen uit de Excel (kolom MD).
- **Het programma** zoals het nu is (`terminal/curriculum/`, `inhoud/leerlijnen/`), en de bestaande werkbestanden
  ([breuken.md](afgewerkt/wiskunde/breuken.md), [rekentaal.md](afgewerkt/wiskunde/rekentaal.md)) en `docs/taal.md`.

De Excel-bestanden en de PDF staan nu in de root van de repo. Ze zijn van Katholiek Onderwijs Vlaanderen.

## Gekozen
- **De spiekbrief heet voortaan "leerstof"** (de ontwikkelaar, 3/12/2026). In elk bestand heet het blad met de regels en
  voorbeelden daarom **Leerstof**. (In het menu heet de verzameling al Leerstof; het hernoemen in de code en de
  handleiding is een eigen werkbestand of een kleine taak, pas na "actie".)
- **Bron:** het katholieke leerplan (Op.stap), naast de minimumdoelen (de ontwikkelaar, 3/12/2026).
- **Vakken:** wiskunde, Nederlands (alle domeinen) en Frans (de ontwikkelaar, 3/12/2026: "zo volledig mogelijk").

## Open vragen (gelden voor veel bestanden)
1. **L1 en L2 in het programma?** Het programma begint in het 3de (`kern/leerjaren.py`). 44 bestanden hebben ook inhoud
   voor L1 of L2, en 2 gaan er alleen over (getallen tot 100, sommen tot 20).
   **Aanbeveling:** ja voor het product, maar na de vaste datum (1/9/2027); het kind van nu heeft het niet nodig.
2. **Geluid** (afspelen; geen opname)? Zonder geluid geen dictee, geen luisteren, geen "kort of lang horen", geen
   Frans luisteren. **Aanbeveling:** niet nu (de regel "alleen de standaardbibliotheek" blijft); eerst alles wat
   zonder kan. Opnieuw bekijken als Frans gebouwd wordt.
3. **Spelling zonder dictee:** welke oefenvormen? **Aanbeveling:** een vaste set voor elk spellingbestand:
   gatenwoord (kies de letters), foutenjager (vind het fout geschreven woord in een zin), woord bij een omschrijving,
   een woord vormen (meervoud, verkleinwoord), en de regel kiezen. Met een herhaalbak per **woord**.
4. **Figuren tekenen** (meetkunde): de terminal is grof voor schuine lijnen en hoeken. **Aanbeveling:** een proef met
   het klokvenster (tkinter) voor figuren; roosters (spiegelen, ontvouwingen, grondplannen) blijven in de terminal.
5. **Nagekeken lijsten:** veel bestanden hebben woorden, zinnen of teksten nodig (spelling, synoniemen,
   uitdrukkingen, leesteksten, Frans). **Aanbeveling:** zoals bij Zinsontleding: Claude schrijft, de ontwikkelaar kijkt
   één keer na, per lijst in `inhoud/`.
6. **Nieuwe domeinen en een nieuw vak:** Statistiek en kans (wiskunde), Schrijven (taal), Frans (een derde vak in
   het hoofdmenu). Het hoofdmenu en de menu's (max. 10) beslist de ontwikkelaar. **Aanbeveling:** eerst de domeinen binnen
   de bestaande vakken; Frans na Taal T2.
7. **Volgorde:** wiskunde is niet meer bevroren (de ontwikkelaar, 7/12; `docs/koers.md`); Taal loopt nu (T2 woordsoorten).
   **Aanbeveling:** dit overzicht verandert de koers niet. Bij elke nieuwe periode kiest de ontwikkelaar welke bestanden in
   overleg gaan. Voorstel voor de eerste keuze: de Taal-bestanden die bij T4 (spelling) en T5 (woordenschat en lezen)
   horen, en de "lijm" van de leerlijnen (vraag 8).
8. **Het programma loopt soms voor of achter op Op.stap.** Dat is geen fout (Normaal mag voorlopen), maar de ontwikkelaar
   beslist per geval. **Aanbeveling:** de leerlijnen bij wiskunde v2 naast Op.stap leggen, en de Op.stap-codes in het
   veld `doelen` van elke leerlijn-JSON zetten (het veld bestaat al en is leeg).

   | Onderwerp | Programma | Op.stap |
   |---|---|---|
   | Hoofdrekenen + en − | L3 tot 100 | L3 tot 1 000 |
   | Tafels | L3 alleen 1–5 en 10 | alle tafels paraat in L2 |
   | Oppervlakte (m², dm², cm²) | vanaf L5 | vanaf L4 |
   | Deelbaarheid door 3 en 9 | L5 | L6 (in L5: 4 en 25) |
   | Ongelijknamige breuken ± | L5 | L4 |
   | Breuk × breuk · breuk : breuk | L6 · m1 | L5 · L6 |
   | × 0,5 · 0,2 · 0,1 | m1 | L5 |
   | Graden en de geodriehoek | L4 | L5 |
   | Assenstelsel (3, 4) | m1 | L5 |
   | Snelheid · schaal | L6 · L6 | L5 · L5 |
   | Groeipercentage | m1 | L6 |
   | Lijdend en meewerkend voorwerp | L5 (keuze van de ontwikkelaar) | L6 |
   | Werkwoordspelling | vanaf L4 | tt vanaf L2, ovt vanaf L3 |
9. **Niet in een terminal:** handschrift (pengreep, verbonden schrift) en het echte meten met een lat, weegschaal of
   geodriehoek. Die staan niet in een bestand. Spreken, luisteren en gesprekken staan in een geparkeerd bestand
   ([luisteren-spreken.md](taal/luisteren-spreken.md)).

## Alle bestanden
◐ = het programma heeft al een deel · ✘ = nog niets. Elk bestand zegt wat er al is en wat ontbreekt.

### Wiskunde › Getallenkennis
| Bestand | Wat | Leerjaren | In het programma | Status |
|---|---|---|---|---|
| [getallen-tot-100](wiskunde/getallen-tot-100.md) | Getallen tot 100: tellen, splitsen, tientallen en eenheden (L1–L2) | L1, L2 | ✘ nieuw | idee |
| [getallen-lezen-schrijven](afgewerkt/wiskunde/getallen-lezen-schrijven.md) | Getallen lezen en schrijven: cijfers ↔ woorden, miljoen en miljard | L1–L6 | ✘ nieuw | gebouwd (afgewerkt) |
| [plaatswaarde](afgewerkt/wiskunde/plaatswaarde.md) | Plaatswaarde: splitsen, samenstellen en herstructureren | L1–L6 | ◐ deels | gebouwd (afgewerkt) |
| [getallenas-ordenen](afgewerkt/wiskunde/getallenas-ordenen.md) | Getallenas, vergelijken, ordenen en tellen met sprongen | L1–L6 | ◐ deels | gebouwd (afgewerkt) |
| [afronden-schatten](afgewerkt/wiskunde/afronden-schatten.md) | Afronden, schatten en grootteorde | L3–L6 | ◐ deels | gebouwd (afgewerkt) |
| [deelbaarheid](afgewerkt/wiskunde/deelbaarheid.md) | Deelbaarheid, delers, veelvouden, ggd en kgv | L2–L6 | ◐ deels | gebouwd (afgewerkt) |
| [patronen](afgewerkt/wiskunde/patronen.md) | Patronen en rijen: getallen en figuren | L1–L6 | ✘ nieuw | gebouwd (afgewerkt) |
| [negatieve-getallen](afgewerkt/wiskunde/negatieve-getallen.md) | Negatieve getallen | L4–L6 | ✘ nieuw | gebouwd (afgewerkt) |
| [kommagetallen](afgewerkt/wiskunde/kommagetallen.md) | Kommagetallen: tienden, honderdsten, duizendsten | L4–L6 | ✘ nieuw | gebouwd (afgewerkt) |
| [breuken-begrip](afgewerkt/wiskunde/breuken-begrip.md) | Breuken: begrip, gelijkwaardig, vergelijken, vereenvoudigen | L2–L6 | ◐ deels | gebouwd (afgewerkt) |
| [breuk-procent-kommagetal](afgewerkt/wiskunde/breuk-procent-kommagetal.md) | Breuk, procent en kommagetal: hetzelfde getal anders geschreven | L4–L6 | ◐ deels | gebouwd (afgewerkt) |

### Wiskunde › Bewerkingen
| Bestand | Wat | Leerjaren | In het programma | Status |
|---|---|---|---|---|
| [optellen-aftrekken-tot-100](wiskunde/optellen-aftrekken-tot-100.md) | Optellen en aftrekken tot 20 en tot 100 (L1–L2) | L1, L2 | ✘ nieuw | idee |
| [hoofdrekenen-plus-min](afgewerkt/wiskunde/hoofdrekenen-plus-min.md) | Hoofdrekenen: optellen en aftrekken tot 10 000 en met kommagetallen | L3–L6 | ◐ deels | gebouwd (afgewerkt) |
| [tafels](wiskunde/tafels.md) | Maal- en deeltafels | L2–L6 | ◐ deels | idee |
| [bewerkingen-begrip](afgewerkt/wiskunde/bewerkingen-begrip.md) | Bewerkingen begrijpen: betekenis, eigenschappen, rekenvolgorde en haakjes | L1–L6 | ✘ nieuw | gebouwd (afgewerkt) |
| [handig-rekenen](afgewerkt/wiskunde/handig-rekenen.md) | Handig rekenen: compenseren, schakelen, × en : met 10 en andere handige getallen | L1–L6 | ◐ deels | gebouwd (afgewerkt) |
| [vermenigvuldigen-delen-uit-het-hoofd](afgewerkt/wiskunde/vermenigvuldigen-delen-uit-het-hoofd.md) | Vermenigvuldigen en delen uit het hoofd (splitsen, verdelen) | L3–L6 | ◐ deels | gebouwd (afgewerkt) |
| [cijferen](afgewerkt/wiskunde/cijferen.md) | Cijferen: onder elkaar optellen, aftrekken, vermenigvuldigen, delen | L3–L6 | ◐ deels | gebouwd (afgewerkt) |
| [schattend-rekenen](afgewerkt/wiskunde/schattend-rekenen.md) | Schattend rekenen, controleren en de rekenmachine | L3–L6 | ◐ deels | gebouwd (afgewerkt) |
| [bewerkingen-breuken](afgewerkt/wiskunde/bewerkingen-breuken.md) | Bewerkingen met breuken: optellen, aftrekken, vermenigvuldigen, delen | L4–L6 | ◐ deels | gebouwd (afgewerkt) |
| [procent-van-een-getal](afgewerkt/wiskunde/procent-van-een-getal.md) | Procent van een getal, korting, btw en groeipercentage | L5–L6 | ◐ deels | gebouwd (afgewerkt) |

### Wiskunde › Meten en metend rekenen
| Bestand | Wat | Leerjaren | In het programma | Status |
|---|---|---|---|---|
| [lengte-oppervlakte-inhoud-volume](afgewerkt/wiskunde/lengte-oppervlakte-inhoud-volume.md) | Lengte, oppervlakte, inhoud en volume: maten, herleiden, schatten | L1–L6 | ◐ deels | gebouwd (afgewerkt) |
| [massa](afgewerkt/wiskunde/massa.md) | Massa: wegen, herleiden, ton, bruto, netto, tarra | L1–L6 | ◐ deels | gebouwd (afgewerkt) |
| [omtrek-oppervlakte-volume](afgewerkt/wiskunde/omtrek-oppervlakte-volume.md) | Omtrek, oppervlakte en volume berekenen (formules) | L3–L6 | ◐ deels | gebouwd (afgewerkt) |
| [geld](afgewerkt/wiskunde/geld.md) | Geld: betalen, teruggeven, prijzen, winst en verlies | L1–L6 | ◐ deels | gebouwd (afgewerkt) |
| [klok](afgewerkt/wiskunde/klok.md) | De klok: tijdstip lezen, zetten, in woorden, 24 uur | L1–L6 | ◐ deels | gebouwd (afgewerkt) |
| [tijdsduur-kalender](afgewerkt/wiskunde/tijdsduur-kalender.md) | Tijdsduur, kalender en jaartallen | L1–L6 | ◐ deels | gebouwd (afgewerkt) |
| [snelheid](afgewerkt/wiskunde/snelheid.md) | Snelheid en gemiddelde snelheid | L5–L6 | ◐ deels | gebouwd (afgewerkt) |
| [temperatuur](afgewerkt/wiskunde/temperatuur.md) | Temperatuur | L3–L6 | ✘ nieuw | gebouwd (afgewerkt) |
| [hoeken](afgewerkt/wiskunde/hoeken.md) | Hoeken: soorten, meten en tekenen | L3–L6 | ◐ deels | gebouwd (afgewerkt) |
| [schaal](afgewerkt/wiskunde/schaal.md) | Schaal: kaart en werkelijkheid | L5–L6 | ◐ deels | gebouwd (afgewerkt) |

### Wiskunde › Meetkunde
| Bestand | Wat | Leerjaren | In het programma | Status |
|---|---|---|---|---|
| [vlakke-figuren](afgewerkt/wiskunde/vlakke-figuren.md) | Vlakke figuren: driehoeken, vierhoeken, veelhoeken, cirkel | L1–L6 | ✘ nieuw | gebouwd (afgewerkt) |
| [ruimtefiguren](afgewerkt/wiskunde/ruimtefiguren.md) | Ruimtefiguren, ontvouwingen en aanzichten | L1–L6 | ✘ nieuw | gebouwd (afgewerkt) |
| [lijnen-evenwijdig-loodrecht](afgewerkt/wiskunde/lijnen-evenwijdig-loodrecht.md) | Lijnen: punt, rechte, lijnstuk; evenwijdig, loodrecht, snijdend | L3–L6 | ✘ nieuw | gebouwd (afgewerkt) |
| [spiegelen-symmetrie](afgewerkt/wiskunde/spiegelen-symmetrie.md) | Spiegelen, symmetrie, verschuiven, draaien, congruent en gelijkvormig | L1–L6 | ✘ nieuw | gebouwd (afgewerkt) |
| [plaatsbepaling](afgewerkt/wiskunde/plaatsbepaling.md) | Plaatsbepaling: coördinaten, plattegrond, kijklijnen | L1–L6 | ◐ deels | gebouwd (afgewerkt) |
| [logica-verzamelingen](afgewerkt/wiskunde/logica-verzamelingen.md) | Logica en verzamelingen: sorteren, Venndiagram, waar of niet waar | L1–L6 | ✘ nieuw | gebouwd (afgewerkt) |

### Wiskunde › Kansrekenen en statistiek
| Bestand | Wat | Leerjaren | In het programma | Status |
|---|---|---|---|---|
| [tabellen-grafieken](afgewerkt/wiskunde/tabellen-grafieken.md) | Tabellen, diagrammen en grafieken | L1–L6 | ✘ nieuw | gebouwd (afgewerkt) |
| [gemiddelde-mediaan](afgewerkt/wiskunde/gemiddelde-mediaan.md) | Gemiddelde en mediaan | L5–L6 | ✘ nieuw | gebouwd (afgewerkt) |
| [kans](afgewerkt/wiskunde/kans.md) | Kans | L5–L6 | ✘ nieuw | gebouwd (afgewerkt) |

### Wiskunde › Probleemoplossend denken
| Bestand | Wat | Leerjaren | In het programma | Status |
|---|---|---|---|---|
| [vraagstukken](afgewerkt/wiskunde/vraagstukken.md) | Vraagstukken en probleemoplossend denken | L1–L6 | ◐ deels | gebouwd (afgewerkt) |
| [verhoudingen](afgewerkt/wiskunde/verhoudingen.md) | Verhoudingen, verhoudingstabel en de regel van drie | L3–L6 | ✘ nieuw | gebouwd (afgewerkt) |

### Taal › Lezen
| Bestand | Wat | Leerjaren | In het programma | Status |
|---|---|---|---|---|
| [technisch-lezen](taal/technisch-lezen.md) | Technisch lezen: woorden vlot lezen (decoderen) | L1–L5 | ✘ nieuw | idee |
| [begrijpend-lezen](afgewerkt/taal/begrijpend-lezen.md) | Begrijpend lezen | L1–L6 | ✘ nieuw | idee |
| [tekstsoorten-conventies](afgewerkt/taal/tekstsoorten-conventies.md) | Tekstsoorten en tekstconventies: leesdoel, titels, alinea's, inhoudsopgave, legende | L1–L6 | ✘ nieuw | idee |

### Taal › Schrijven: spelling
| Bestand | Wat | Leerjaren | In het programma | Status |
|---|---|---|---|---|
| [klanken-alfabet](taal/klanken-alfabet.md) | Klanken, letters en het alfabet | L1–L3 | ✘ nieuw | idee |
| [spelling-klankzuivere-woorden](taal/spelling-klankzuivere-woorden.md) | Spelling: klankzuivere woorden, tweetekenklanken en medeklinkergroepen (L1–L4) | L1–L4 | ✘ nieuw | idee |
| [spelling-open-gesloten-lettergreep](afgewerkt/taal/spelling-open-gesloten-lettergreep.md) | Spelling: open en gesloten lettergreep (verenkelen en verdubbelen) | L2–L6 | ✘ nieuw | idee |
| [spelling-eindletters](afgewerkt/taal/spelling-eindletters.md) | Spelling: d of t, b of p, ch of g aan het eind | L2–L5 | ✘ nieuw | idee |
| [spelling-doffe-klank](afgewerkt/taal/spelling-doffe-klank.md) | Spelling: de doffe klank (-e, -en, -er, -el, -ig, -lijk, -heid) | L1–L5 | ✘ nieuw | idee |
| [spelling-ei-ij-au-ou](afgewerkt/taal/spelling-ei-ij-au-ou.md) | Spelling: ei of ij, au of ou (woordbeelden) | L1–L4 | ✘ nieuw | idee |
| [meervoud](afgewerkt/taal/meervoud.md) | Meervoud: -en, -s, 's, -eren en afwijkende meervouden | L2–L6 | ✘ nieuw | idee |
| [verkleinwoord](afgewerkt/taal/verkleinwoord.md) | Verkleinwoord: -je, -tje, -pje, -etje, -kje | L2–L6 | ✘ nieuw | idee |
| [hoofdletters-leestekens](afgewerkt/taal/hoofdletters-leestekens.md) | Hoofdletters en leestekens | L1–L6 | ✘ nieuw | idee |
| [leenwoorden](afgewerkt/taal/leenwoorden.md) | Leenwoorden en woorden die anders klinken dan ze geschreven worden | L3–L6 | ✘ nieuw | idee |
| [apostrof-trema-koppelteken-afkortingen](afgewerkt/taal/apostrof-trema-koppelteken-afkortingen.md) | Apostrof, trema, koppelteken, accent en afkortingen | L5–L6 | ✘ nieuw | idee |
| [werkwoordspelling](afgewerkt/taal/werkwoordspelling.md) | Werkwoordspelling: wat er nog ontbreekt (alle tijden) | L2–L6 | ◐ deels | idee |

### Taal › Schrijven: zinnen en teksten
| Bestand | Wat | Leerjaren | In het programma | Status |
|---|---|---|---|---|
| [zinnen-en-teksten-schrijven](afgewerkt/taal/zinnen-en-teksten-schrijven.md) | Zinnen en teksten schrijven: zinsbouw, structuur, signaalwoorden, samenvatten | L1–L6 | ✘ nieuw | idee |

### Taal › Taalsysteem en taalgebruik
| Bestand | Wat | Leerjaren | In het programma | Status |
|---|---|---|---|---|
| [zinsontleding](afgewerkt/taal/zinsontleding.md) | Zinsontleding: wat er nog ontbreekt (soorten zinnen, zinsdelen, L1–L6) | L1–L6 | ◐ deels | idee |
| [woordsoorten](afgewerkt/taal/woordsoorten.md) | Woordsoorten | L2–L6 | ✘ nieuw | idee |
| [samenstellingen-afleidingen](afgewerkt/taal/samenstellingen-afleidingen.md) | Woordvorming: samenstellingen, afleidingen, grondwoord, voor- en achtervoegsel | L2–L6 | ✘ nieuw | idee |
| [betekenisrelaties](afgewerkt/taal/betekenisrelaties.md) | Woordenschat: synoniemen, tegenstellingen, trappen van vergelijking, overkoepelende woorden | L1–L6 | ✘ nieuw | idee |
| [figuurlijk-taalgebruik](afgewerkt/taal/figuurlijk-taalgebruik.md) | Figuurlijk taalgebruik: uitdrukkingen, spreekwoorden, beeldspraak | L3–L6 | ✘ nieuw | idee |
| [taalgebruik](afgewerkt/taal/taalgebruik.md) | Taalgebruik: formeel en informeel, dialect, communicatie, taalfamilie | L1–L6 | ✘ nieuw | idee |

### Taal › Literatuur en mondeling
| Bestand | Wat | Leerjaren | In het programma | Status |
|---|---|---|---|---|
| [literatuur](afgewerkt/taal/literatuur.md) | Literatuur: personage, plot, tijd, plaats, thema, ik-verteller | L1–L6 | ✘ nieuw | idee |
| [luisteren-spreken](taal/luisteren-spreken.md) | Luisteren, spreken en gesprekken (mondeling taalgebruik) | L1–L6 | ✘ nieuw | geparkeerd |

### Frans (L5–L6)
| Bestand | Wat | Leerjaren | In het programma | Status |
|---|---|---|---|---|
| [woordenschat](afgewerkt/frans/woordenschat.md) | Frans: woordenschat (de woordenlijst Frans) | L5–L6 | ✘ nieuw | idee |
| [lidwoorden-naamwoorden](afgewerkt/frans/lidwoorden-naamwoorden.md) | Frans: lidwoorden, zelfstandige en bijvoeglijke naamwoorden (mannelijk, vrouwelijk, meervoud) | L5–L6 | ✘ nieuw | idee |
| [werkwoorden](afgewerkt/frans/werkwoorden.md) | Frans: werkwoorden (présent, futur proche, passé composé) | L5–L6 | ✘ nieuw | idee |
| [voornaamwoorden](afgewerkt/frans/voornaamwoorden.md) | Frans: voornaamwoorden (je, moi, ce, mon, quel, le/la/les) | L5–L6 | ✘ nieuw | idee |
| [zinnen-vragen-ontkenning](afgewerkt/frans/zinnen-vragen-ontkenning.md) | Frans: zinnen bouwen, vragen stellen, ontkennen | L5–L6 | ✘ nieuw | idee |
| [lezen-vertalen-schrijven](afgewerkt/frans/lezen-vertalen-schrijven.md) | Frans: lezen, vertalen en schrijven (en luisteren) | L5–L6 | ✘ nieuw | idee |
| [cultuur](afgewerkt/frans/cultuur.md) | Frans: de Franse taal en de francofone cultuur | L5–L6 | ✘ nieuw | idee |

## Fasen
Geen: dit overzicht wordt bijgewerkt als een bestand van status verandert.
