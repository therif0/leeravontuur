# Bladeren: overal per pagina lezen

**Status:** afgewerkt (1.4.2, 22/12/2026). De lange verhalen (P4) staan in [leesteksten.md](../taal/leesteksten.md), idee B.
**Gevraagd door de ontwikkelaar:** lange verhalen per pagina in plaats van scrollen, en dan ook de leerstof: één manier van werken.

## De regel
**Wat het kind leest, staat op pagina's. Wat ouder/leraar opzoekt in een lijst, scrolt.**
- Een pagina toont alleen hele stukken: een alinea, een kopje met zijn regels, een fout met haar uitleg. Nooit een half stuk.
- Overal dezelfde toetsen: PgDn en PgUp, het wieltje, of een klik op ◀ ▶ in de rand. Overal dezelfde aanduiding: *pagina 2 van 6*.
- Past alles op één pagina, dan staat er geen aanduiding: er valt niets te bladeren.

## Inventaris: waar scrolt het nu?
- [x] **Leesteksten** (`terminal/leestekst.py`): Nederlands en Frans, ook bij Herhalen.
- [x] **Leerstof in een oefening** (F1 na de laatste tip; `Oefenaar.spiek_zicht`).
- [x] **Leerstof in het menu** (`Scherm.lezer`).
- [x] **"Wat ging er mis?"** als de uitleg niet past (`Oefenaar.uitleg_zicht`).
- [x] **Het resultaat van een reeks** met de fouten (`Scherm.lezer`).
- [x] **Uitleg bij de eerste start, de instaptoets, Gemengd oefenen** (`Scherm.lezer`).
- Blijft scrollen: antwoorden, rapport, foutenlogboek en opmerkingen bij ouder/leraar; lijsten waaruit je kiest (kast, winkel).

**Gemeten:** 120 onderwerpen hebben leerstof van 7 tot 84 regels, de helft hoogstens 20. Ze bestaat uit 934 stukken; 856 daarvan zijn hoogstens
7 regels en 918 hoogstens 17. Een zestiental stukken is langer (tot 37 regels, vooral bij Getallen): die worden geknipt waar dat het minst stoort: vóór een
regel, nooit na een kopje en nooit midden in een zin.

## Verschil tussen een verhaal en de leerstof
| | Verhaal | Leerstof |
|---|---|---|
| Wat is een pagina? | vast: op elk scherm dezelfde, zodat "het stond op pagina 3" klopt | zoveel hele stukken als er passen: op een groot scherm minder pagina's |
| Waar opent ze? | op de pagina waar het kind was | op het kopje dat bij de vraag past (zoals nu) |

## Hoe
Eén functie in de kern verdeelt stukken over pagina's, één stuk tekent de aanduiding en leest de toetsen. `scroll_rand` en `scroll_stap` van
`terminal/vak.py` verdwijnen bij het kind. Bewaarde gegevens veranderen niet.

## Keuzes van de ontwikkelaar (22/12: drie keer ja)
1. Geldt de regel voor alles wat het kind leest, dus ook de gewone teksten en het resultaat? (ja)
2. Blijven de lijsten van ouder/leraar scrollen? (ja: daar zoek je, je leest er niet)
3. Bladeren ↑ en ↓ ook, waar ze niets anders doen? (ja, bv. in Leerstof en het resultaat)

## Fasen
- **P1:** de functie, en de leesteksten (gewone teksten 2 à 3 pagina's).
- **P2:** de leerstof, in een oefening en in het menu.
- **P3:** "Wat ging er mis?", het resultaat en de uitlegschermen; het oude scrollen weg.
- **P4:** de lange verhalen (5 à 6 pagina's, ± 400 woorden), zie [taal/leesteksten.md](../taal/leesteksten.md) idee B.

## Hoe het geworden is
- Een pagina van een leestekst heeft 7 regels. Het vak kreeg er op 80×24 maar 5 à 6; nu wijken eerst de hint en de lege rijen. De 46 teksten
  hebben 2 tot 5 pagina's, meestal 3, en geen enkele alinea werd geknipt. Franse teksten: 1 of 2.
- De tekst is op elk scherm 74 tekens breed. Het maatje staat er alleen als daar plaats voor is.
- Staan er twee vakken met meer pagina's, dan bladeren PgUp en PgDn in de uitleg; de tekst heeft klikbare pijlen.

## De leerstof in een klein vak (22/12)
Tijdens een oefening op 80×24 krijgt het vak Leerstof vaak maar 2 à 4 rijen. Een lang blad telt daar dan 10 tot 39 kleine pagina's, en een stuk
past er niet altijd heel op. Op 120×40 zijn het er 1 tot 5. **Voorstel:** in een klein vak alleen het stuk dat bij de vraag hoort (1 à 3
pagina's); het hele blad blijft op F1 na de laatste tip en in het menu Leerstof. **Akkoord, gebouwd in 1.4.3** ([venstergrootte.md](venstergrootte.md)).
