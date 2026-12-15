# Tijd, geld en snelheid

**Waar:** Hoofdmenu → Wiskunde → **Tijd, geld en snelheid** · [← terug naar de inhoud](../README.md)

Alle oefeningen volgen [de vaste werkwijze](../README.md#de-vaste-werkwijze-lees-klad-antwoord): lees, reken in het klad (`Tab`), antwoord; `F1` voor een tip, en bij een fout een tweede kans.

Grootheden die niet met de eenhedentabel werken. Tijd rekent met **60**, niet met 100: daar gaat het vaak mis, en
daar zoekt het programma naar.

| Onderwerp | Wat het is |
|---|---|
| **De klok** | De wijzerklok lezen en zetten, tijden in woorden, 24 uur, later en vroeger. Vanaf het 3de leerjaar. |
| **Tijd** | Omrekenen (u, min, s, dagen …), een tijdsduur, een aankomstuur, de kalender en de eeuw. |
| **Geld** | Euro en cent, wisselgeld, samen betalen, winst en verlies. |
| **Snelheid** | Afstand, tijd en snelheid. Vanaf het 5de leerjaar. |

Kies een onderwerp met `↑` `↓` en dan de manier van oefenen, zoals bij [elk onderwerp](../README.md#een-onderwerp-kiezen):
`Enter` = een reeks van 10, `V` = vrij oefenen en `S` = de leerstof. Daarna kies je het
[niveau](../README.md#niveaus-makkelijk-tot-heel-moeilijk).

## De klok

Een wijzerklok lezen en zetten, tijden in woorden ("vijf voor half vier"), de 24-uursnotatie en rekenen met
kloktijden: hoe laat is het 35 minuten later, of 25 minuten vroeger?

**Zo typ je een antwoord:**

| Vraag | Typ bv. | Ook goed |
|---|---|---|
| Hoe laat is het? (wijzerklok) | `3.25` | `3:25`, `3 u 25`, `15.25` (een wijzerklok toont 12 uur) |
| Hoe zeg je 3.25? | `vijf voor half vier` | `5 voor half 4` |
| vijf voor half vier = ? | `3.25` | `15.25` |
| In 24 uur? | `15.25` | hier telt alleen de 24-uursnotatie |
| Zet de klok op … | ←→ = 1 minuut, ↑↓ = 5 minuten, `+` `−` = een uur | of klik waar de lange wijzer moet staan; Enter |

Op de wijzerklok is de **korte, dikke** (blauwe) wijzer het uur en de **lange** (oranje) wijzer de minuten.

### Het klokvenster

De klok verschijnt in een **eigen venster**: een echte leerklok met alle cijfers en klein de minuten erbuiten
(op 1 = 05, op 2 = 10 …). In de terminal staat dan "De klok staat in een eigen venster".

![Het klokvenster naast een terminal op het hele scherm](../beelden/klokvenster-scherm.png)

Het venster zit de oefening nooit in de weg:

- Het staat **bovenop** zolang er een klok in beeld is, ook als je in de terminal klikt. Is er geen klok meer
  (een andere vraag, het menu), dan verdwijnt het.
- Het komt **naast de terminal**, of rechtsboven op het scherm, en is hoogstens een kwart van het scherm breed. De
  terminal houdt zijn tekst dan links, zodat het venster nooit over de vraag of de uitleg staat.
- Het neemt de **toetsen niet over**: je typt gewoon verder in de terminal. Klik je toch in het venster, dan gaat
  wat je typt ook naar het programma.
- Sleep je het venster ergens anders heen, dan komt het de volgende keer weer daar (per computer).

![Het klokvenster](../beelden/klokvenster-lezen.svg)

- **Wijzers zetten:** klik of sleep de lange wijzer in het klokvenster, of gebruik de pijltjes. De uurwijzer
  draait mee, zoals bij een echte klok. Was het fout, dan tonen groene, gestreepte wijzers hoe het moest:

  ![Wijzers zetten: zo moest het](../beelden/klokvenster-zetten.svg)

- **Zie je het venster niet?** Druk **F2** (of klik op de tekst in de terminal): dan komt de klok in de terminal,
  voor de rest van de keer. Nog eens F2 = terug naar het venster. Dat is nodig als de terminal echt "volledig
  scherm" staat (F11): daar laat het systeem geen ander venster bovenop.
  Een gemaximaliseerde terminal (niet volledig scherm) werkt wel.
- Sluit het kind het venster, dan tekent de terminal de klok tot de volgende vraag zelf.
- Geen venster mogelijk (Linux zonder `python3-tk`, via ssh), of [Weergave](../opties.md) → **Klok in een eigen
  venster** → uit, of gestart met `--zonder-klokvenster`: dan tekent de terminal de klok. In ASCII-modus is de uurwijzer `#` en de
  minutenwijzer `*`:

![De wijzerklok in de terminal](../beelden/klok-lezen.svg)

![De wijzers zetten in de terminal](../beelden/klok-zetten.svg)

Wie "half vier" leest als 4.30, krijgt uitleg: in het Vlaams is half vier een half uur **vóór** vier.

![Half vier = 3.30](../beelden/klok-woorden-fout.svg)

Zonder kleur of in ASCII ziet de klok er zo uit:

![De wijzerklok in ASCII](../beelden/klok-ascii.svg)

**Per leerjaar**

<!-- auto:leerlijn wiskunde.eenheden.klok -->
|  | 3de leerjaar | 4de leerjaar | 5de leerjaar | 6de leerjaar | 1ste middelbaar |
|---|---|---|---|---|---|
| **soorten vragen** | de wijzerklok lezen, woorden → cijfers, cijfers → woorden, de wijzers zetten, later, dagdeel, anker | + 24 uur, vroeger | idem | idem | de wijzerklok lezen, cijfers → woorden, de wijzers zetten, 24 uur, later, vroeger |
| **minuten (lezen) in stappen van** | 1 | idem | idem | idem | idem |
| **later/vroeger: hoogstens (minuten)** | 60 | 120 | 180 | 240 | 300 |
| **ook over middernacht** | nee | idem | idem | ja | idem |
<!-- /auto -->

**Herkende denkfouten**

<!-- auto:denkfouten wiskunde.eenheden.klok -->
- uurwijzer en minutenwijzer verwisseld
- 'half vier' gelezen als 4.30 (half vier = 3.30)
- het volgende uur genomen (de uurwijzer staat er nog maar bijna)
- 24-urennotatie: 12 niet (of te veel) bij het uur opgeteld
- 60 minuten niet omgezet in een uur
- later en vroeger verwisseld
- gerekend alsof een uur 100 minuten heeft
<!-- /auto -->

**Leerstof van de klok**

<!-- auto:spiekbrief wiskunde.eenheden.klok -->
```text
DE WIJZERKLOK
  De korte wijzer = het uur.  De lange wijzer = de minuten.
  Staat de korte wijzer tussen 3 en 4? Dan is het nog 3 uur (en iets).
  De lange wijzer op 1 = 5 minuten, op 2 = 10, op 3 = 15 … (tel per 5).

IN WOORDEN
  3.00 drie uur          3.30 half vier  (half vóór vier!)
  3.05 vijf over drie    3.35 vijf over half vier
  3.15 kwart over drie   3.40 tien over half vier
  3.20 tien voor half vier   3.45 kwart voor vier
  3.25 vijf voor half vier   3.55 vijf voor vier
  Ankerstap: zoek eerst het vaste punt. Vijf over half vier: half vier = 3.30, + 5 = 3.35.

24 UUR
  Na de middag tel je 12 bij het uur: 3.15 's middags = 15.15 u.
  00.00 u = middernacht   12.00 u = de middag
  's nachts 0–6 u   's morgens 6–12 u   's middags 12–18 u   's avonds 18–24 u

LATER EN VROEGER
  Een uur heeft 60 minuten! Tel in stapjes tot het volle uur.
  8.50 + 20 min: tot 9.00 is 10 min, nog 10 → 9.10.
  9.10 − 25 min: terug tot 9.00 is 10 min, nog 15 terug → 8.45.
```
<!-- /auto -->

Tijd zit ook in de [vraagstukken](vraagstukken.md): een tijdsduur, een aankomstuur of een vertrekuur, met
kloktijden in het klad (`9.45 u + 35 min = 10.20 u`).

## Tijd

Omrekenen (u, min, s, dagen, weken, maanden), uren en minuten samen, een tijdsduur en een aankomstuur.

**Zo typ je een antwoord:**

| Vraag | Typ bv. | Ook goed |
|---|---|---|
| `2 u 15 min = ? min` | `135` | `135 min` |
| `135 min = ? u ? min` | `2 u 15 min` | `2u15`, `2 uur 15 minuten` (minuten hoogstens 59) |
| `Hoe laat kom je aan?` | `11.15` | `11:15`, `11 u 15`, `11u15`, `1115`, `11 u` |

Alleen "135" typen bij "135 min = ? u ? min" telt niet: dan vraagt het programma uren en minuten.

![Minuten omzetten in uren en minuten](../beelden/tijd-gemengd.svg)

Wie met 100 rekent in plaats van 60, krijgt daar uitleg over:

![Gerekend met 100 in plaats van 60](../beelden/tijd-gemengd-fout.svg)

Bij een tijdsduur en een aankomstuur telt de uitleg in stapjes tot het volle uur:

![Hoe laat kom je aan?](../beelden/tijd-eindtijd.svg)

![Aankomstuur: nagekeken](../beelden/tijd-eindtijd-uitleg.svg)

**Per leerjaar**

<!-- auto:leerlijn wiskunde.eenheden.tijd -->
|  | 3de leerjaar | 4de leerjaar | 5de leerjaar | 6de leerjaar | 1ste middelbaar |
|---|---|---|---|---|---|
| **soorten vragen** | omrekenen (u, min, s …), 2 u 15 min = ? min, tijdsduur, weekdag | + 135 min = ? u ? min, aankomstuur, kalender | + eeuw | idem | idem |
| **minuten in stappen van** | 15 | 5 | idem | 1 | idem |
| **omrekenen tussen** | u ↔ min, min ↔ s, dag ↔ u | u ↔ min, min ↔ s, dag ↔ u, week ↔ dagen | u ↔ min, min ↔ s, dag ↔ u, week ↔ dagen, jaar ↔ maanden | idem | idem |
| **tijdsduur hoogstens (minuten)** | 90 | 150 | 240 | 300 | 360 |
<!-- /auto -->

**Herkende denkfouten**

<!-- auto:denkfouten wiskunde.eenheden.tijd -->
- met 100 gerekend in plaats van met 60
- 60 minuten niet omgezet in een uur
- vermenigvuldigd in plaats van gedeeld (of omgekeerd)
- de eeuw gelijk genomen aan de honderdtallen (1302 ligt in de 14de eeuw, niet de 13de)
- gerekend alsof elke maand 30 dagen heeft
<!-- /auto -->

## Geld

Euro ↔ cent, wisselgeld ("Je betaalt met € 20. Hoeveel krijg je terug?") en vanaf het 4de wat je samen betaalt
voor een paar stuks fruit. Typ het bedrag met een komma (`8,80`); een `€` ervoor mag.

![Wisselgeld](../beelden/tijd-geld.svg)

![Wisselgeld: de uitleg](../beelden/tijd-geld-uitleg.svg)

**Per leerjaar**

<!-- auto:leerlijn wiskunde.eenheden.geld -->
|  | 3de leerjaar | 4de leerjaar | 5de leerjaar | 6de leerjaar | 1ste middelbaar |
|---|---|---|---|---|---|
| **soorten vragen** | euro → cent, cent → euro, wisselgeld, stukken | + samen betalen | + winst | idem | idem |
| **bedragen tot (cent)** | 999 | 2000 | 9999 | idem | idem |
| **munten** | 2000, 1000, 500, 200, 100 | + 50 | idem | idem | idem |
<!-- /auto -->

**Herkende denkfouten**

<!-- auto:denkfouten wiskunde.eenheden.geld -->
- de komma verkeerd: 1 euro = 100 cent
- opgeteld in plaats van afgetrokken
- het juiste bedrag, maar niet met zo weinig mogelijk stukken
- de winst of het verlies voor één stuk berekend (niet × het aantal)
- wat je verkoopt gegeven in plaats van de winst
<!-- /auto -->

## Snelheid

Vanaf het 5de leerjaar: afstand = snelheid × tijd, tijd = afstand : snelheid, snelheid = afstand : tijd, met
fietsers, auto's, treinen en wandelaars. Vanaf het 6de ook halve uren (30 en 90 minuten). In het 1ste middelbaar ook km/u ↔ m/s (× of : 3,6). De uitleg zet de
minuten eerst om in uren (30 min = 0,5 u).

![Snelheid](../beelden/tijd-snelheid.svg)

**Per leerjaar**

<!-- auto:leerlijn wiskunde.eenheden.snelheid -->
|  | 3de leerjaar | 4de leerjaar | 5de leerjaar | 6de leerjaar | 1ste middelbaar |
|---|---|---|---|---|---|
| **soorten vragen** | — | — | afstand, tijd, snelheid | idem | + km/u ↔ m/s |
| **tijden (minuten)** | — | — | 60, 120, 180 | + 30, 90 | + 15, 45, 150 |

— = komt nog niet aan bod in het 3de leerjaar en 4de leerjaar: dat niveau kun je dan niet kiezen (er staat "nog niet in dit leerjaar").
<!-- /auto -->

**Herkende denkfouten**

<!-- auto:denkfouten wiskunde.eenheden.snelheid -->
- vermenigvuldigd in plaats van gedeeld (of omgekeerd)
- minuten niet omgezet in uren
- bij km/u en m/s de verkeerde kant op met 3,6
<!-- /auto -->

## Leerstof

`S` in het menu toont de leerstof; tijdens het oefenen staat ze onderaan in het vak **Leerstof** (`PgUp` `PgDn`).
Tijd, Geld en Snelheid delen deze leerstof; die van de klok staat [bij De klok](#de-klok).

<!-- auto:spiekbrief wiskunde.eenheden.tijd -->
```text
TIJD
  1 u = 60 min     1 min = 60 s     1 dag = 24 u
  1 week = 7 dagen     1 jaar = 12 maanden
  Een uur heeft 60 minuten, geen 100!
  135 min = 2 u 15 min  (2 × 60 = 120, en nog 15)
  Tijdsduur: tel in stapjes tot het volle uur.
  8.45 u → 9.00 u = 15 min, 9.00 u → 10.20 u = 1 u 20 min, samen 1 u 35 min

KALENDER
  30 dagen: april, juni, september, november. Februari 28 (of 29), de rest 31.
  Na 7 dagen is het weer dezelfde dag.
  De 14de eeuw = 1301 tot 1400. 1302 → 13 + 1 = 14de eeuw.

GELD
  1 euro = 100 cent      € 3,45 = 345 cent      275 cent = € 2,75
  Wisselgeld = wat je betaalt − de prijs.  € 20 − € 12,35 = € 7,65
  Zo weinig mogelijk stukken: begin met het grootste. € 37 = 20 + 10 + 5 + 2
  Winst = verkoopprijs − inkoopprijs (per stuk, dan × het aantal).
  Verlies: je verkoopt goedkoper dan je kocht.

SNELHEID
  afstand = snelheid × tijd      tijd = afstand : snelheid
  snelheid = afstand : tijd
  60 km/u = 60 km in 1 uur.  30 min = 0,5 u   15 min = 0,25 u
  1 m/s = 3,6 km/u   (van km/u naar m/s: : 3,6)
```
<!-- /auto -->

> **Voor het kind:** Een uur heeft 60 minuten, geen 100! Tel in stapjes tot het volle uur: 8.45 u → 9.00 u is
> 15 minuten.
