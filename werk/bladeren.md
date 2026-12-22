# Bladeren: overal per pagina lezen

**Status:** in overleg (22/12/2026). Er wordt pas gebouwd na "actie".
**Gevraagd door de ontwikkelaar:** lange verhalen per pagina in plaats van scrollen, en dan ook de leerstof: één manier van werken.

## De regel
**Wat het kind leest, staat op pagina's. Wat ouder/leraar opzoekt in een lijst, scrolt.**
- Een pagina toont alleen hele stukken: een alinea, een kopje met zijn regels, een fout met haar uitleg. Nooit een half stuk.
- Overal dezelfde toetsen: PgDn en PgUp, het wieltje, of een klik op ◀ ▶ in de rand. Overal dezelfde aanduiding: *pagina 2 van 6*.
- Past alles op één pagina, dan staat er geen aanduiding: er valt niets te bladeren.

## Inventaris: waar scrolt het nu?
- [ ] **Leesteksten** (`terminal/leestekst.py`): Nederlands en Frans, ook bij Herhalen.
- [ ] **Leerstof in een oefening** (F1 na de laatste tip; `Oefenaar.spiek_zicht`).
- [ ] **Leerstof in het menu** (`Scherm.lezer`).
- [ ] **"Wat ging er mis?"** als de uitleg niet past (`Oefenaar.uitleg_zicht`).
- [ ] **Het resultaat van een reeks** met de fouten (`Scherm.lezer`).
- [ ] **Uitleg bij de eerste start, de instaptoets, Gemengd oefenen** (`Scherm.lezer`).
- Blijft scrollen: antwoorden, rapport, foutenlogboek en opmerkingen bij ouder/leraar; lijsten waaruit je kiest (kast, winkel).

**Gemeten:** 120 onderwerpen hebben leerstof van 7 tot 84 regels, de helft hoogstens 20. Ze bestaat uit 934 stukken; 856 daarvan zijn hoogstens
7 regels en 918 hoogstens 17. Een zestiental stukken is langer (tot 37 regels, vooral bij Getallen): die krijgen een extra kopje.

## Verschil tussen een verhaal en de leerstof
| | Verhaal | Leerstof |
|---|---|---|
| Wat is een pagina? | vast: op elk scherm dezelfde, zodat "het stond op pagina 3" klopt | zoveel hele stukken als er passen: op een groot scherm minder pagina's |
| Waar opent ze? | op de pagina waar het kind was | op het kopje dat bij de vraag past (zoals nu) |

## Hoe
Eén functie in de kern verdeelt stukken over pagina's, één stuk tekent de aanduiding en leest de toetsen. `scroll_rand` en `scroll_stap` van
`terminal/vak.py` verdwijnen bij het kind. Bewaarde gegevens veranderen niet.

## Keuzes voor de ontwikkelaar (aanbeveling tussen haakjes)
1. Geldt de regel voor alles wat het kind leest, dus ook de gewone teksten en het resultaat? (ja)
2. Blijven de lijsten van ouder/leraar scrollen? (ja: daar zoek je, je leest er niet)
3. Bladeren ↑ en ↓ ook, waar ze niets anders doen? (ja, bv. in Leerstof en het resultaat)

## Fasen
- **P1:** de functie, en de leesteksten (gewone teksten 2 à 3 pagina's).
- **P2:** de leerstof, in een oefening en in het menu; de te lange stukken krijgen een kopje.
- **P3:** "Wat ging er mis?", het resultaat en de uitlegschermen; het oude scrollen weg.
- **P4:** de lange verhalen (5 à 6 pagina's, ± 400 woorden), zie [taal/leesteksten.md](taal/leesteksten.md) idee B.
