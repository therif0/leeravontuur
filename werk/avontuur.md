# Avontuur: het ontdekkersdagboek

**Status:** voorstel (24/12/2026), wacht op de keuzes van de ontwikkelaar. Er wordt nog niets gebouwd.

## Waarom
De ontwikkelaar (24/12): *"We hebben niet genoeg avontuur. Het idee blijft: minder afleiding, maar toch."* De naam en de slogan beloven een avontuur
(*elke oefening een stap verder*), maar een kind ziet nu punten, badges, een winkel en een week. Dat zijn **beloningen**. Een avontuur is iets
anders: je bent ergens naar op weg, en je weet niet wat je zal vinden.

## Wat al gekozen was
- Uit dagboek, kaart en expedities koos de ontwikkelaar op 4/12 het **ontdekkersdagboek** ([vaardigheidspunten.md](vaardigheidspunten.md)).
- Het wachtte op één vraag: *wanneer kent een kind iets?* Dat weet het programma nu: *beheerst*, per onderwerp (`kern/herhaling.py`).
- Het testkind wil uit teksten **iets nieuws leren**. Dat is meteen de schat: geen munten, maar een weetje.
- Uit het oude plan ([plan.md](../docs/plan.md), H. Avontuur): werelden die vakken mengen. Dat wordt fase 3.

## De regel tegen afleiding
**Het avontuur begint waar de oefening stopt.** Tijdens een vraag is er niets van te zien: geen kaart, geen melding, geen teller. Alleen na een reeks,
en in het dagboek zelf. Niets loopt af, niets gaat verloren, en er is geen geluk mee gemoeid.

## Het voorstel
**Elk domein is een gebied, elk onderwerp een bladzijde.** Een bladzijde begint leeg en vult zich door te oefenen:

| Stap | Wanneer | Wat het kind ziet |
|---|---|---|
| Onbekend | nog niet geoefend | een lege bladzijde met een vraag: *Wie knaagt er aan het internet?* |
| Een spoor | de eerste reeks af | een hint: *Het heeft tanden, en het woont in zee.* |
| Ontdekt | beheerst | het weetje met een tekening, en de datum |

Zo wil het kind weten hoe het afloopt, en alleen leren brengt het antwoord. Een voorbeeld:

```
╭─┤ Dagboek · Gebied: Breuken ├────────────────────────────────┤ 3 van 8 ontdekt ├─╮
│  ✔ Breuken herkennen      Een octopus heeft 3 harten.                 12 nov     │
│  ✔ Gelijkwaardig          ...                                         20 nov     │
│  ◐ Vergelijken            Een spoor: "Het heeft tanden, en het woont in zee."    │
│  ·  Optellen              Wie bouwt er een huis van spuug?                       │
╰──────────────────────────────────────────────────────────────────────────────────╯
```
Na een reeks komt er hoogstens **één regel** bij: *Je vond een spoor in Breuken. (D = dagboek)*

**Elk gebied eindigt met een eindproef:** 10 gemengde vragen uit dat domein (*Gemengd* bestaat al). Gehaald = het gebied is getekend op de kaart. Niet
gehaald kost niets; je probeert opnieuw.

## De weetjes
- Kort (hoogstens 2 regels), waar, en verrassend voor een kind van 8 tot 12.
- **Elk weetje heeft een bron** in de data en wordt nagekeken, zoals de leesteksten. Een weetje zonder bron geeft een rode test.
- Eén per onderwerp in het menu: ongeveer 150. De eerste levering is Wiskunde (61), daarna Taal en Frans.
- Het hoeft niet over het onderwerp te gaan. *Juist en verrassend* gaat voor *past bij breuken*.

## Hoe het gebouwd wordt
- `kern/dagboek.py` (geen scherm) en `inhoud/dagboek.json`. *Een spoor* en *ontdekt* komen uit de antwoorden die er al zijn: wie nu al veel kan,
  begint dus niet met een leeg dagboek.
- Wat ontdekt is, blijft ontdekt. Het wordt bewaard zoals de badges, dus zonder migratie.
- **Het hoofdmenu zit vol** (10 keuzes). Het dagboek komt daarom niet als keuze 11.

## Vragen, met een aanbeveling
1. **Het dagboek als basis, zoals op 4/12?** Aanbeveling: ja.
2. **Waar staat het?** Aanbeveling: de letter **D** in het hoofdmenu, met één regel onder de badges die je ook kan aanklikken: *Dagboek: 12 van 61
   ontdekt*. Zo verandert er geen keuze van plaats.
3. **Eerst alles tegelijk tonen, of per gebied?** Aanbeveling: per gebied, en alleen wat bij het leerjaar hoort. 150 lege bladzijden ontmoedigen.
4. **Mag ouder/leraar het uitzetten?** Aanbeveling: ja, samen met de avatar en de winkel, want leraars vroegen dat al.
5. **Geeft een ontdekking punten?** Aanbeveling: nee. Het weetje is de beloning; de punten blijven voor de oefeningen.
6. **De eindproef?** Aanbeveling: ja, in fase 2.
7. **Een grappige rang (verkenner → kapitein)?** Aanbeveling: ja, in fase 2, volgens het aantal ontdekte bladzijden. Ze zakt dus nooit, en ze zegt niets
   over de echte vaardigheidspunten.

## Fasen
1. **Het dagboek voor Wiskunde:** 61 weetjes met hun hints en bronnen, het scherm, de regel na een reeks, de keuze voor ouder/leraar.
2. **De kaart:** de gebieden op één scherm, de eindproef en de rang. Weetjes voor Taal en Frans.
3. **Expedities:** één thema (Egypte, de brandweer, de ruimte) waarin een leestekst, vraagstukken en Frans samen één verhaal vormen. Dit is het meeste
   schrijfwerk en komt pas als het testkind het dagboek leuk vindt.

## Klaar als
- Een test bewaakt dat er tijdens een vraag niets van het dagboek op het scherm staat.
- Elke bladzijde heeft een vraag, een hint, een weetje en een bron, en past in 120×30.
- Op een kopie van echte gegevens klopt wat *ontdekt* is met het overzicht van wat het kind beheerst.
- Het testkind gebruikt het 2 weken. Vraagt het zelf naar de volgende bladzijde, dan volgt fase 2.
