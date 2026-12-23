# Motivatie: regelmaat, badges en de winkel

**Status:** afgewerkt: R1 (1.4.0), R2 (1.6.0) en R3 (1.9.0) zijn gebouwd.
**Hoort bij:** [hervatten.md](hervatten.md) (de pot en de bonus "in één keer") en [avatar-ouders.md](../avatar-ouders.md) (de winkel pas
open na het doel van vandaag).

## Waarom
- **De winkel raakt leeg.** Wie veel oefent, heeft na een tijd alles gekocht. Dan zijn punten niets meer waard.
- **Elke dag oefenen telt**, ook als het iets makkelijks is: een vast half uur wordt een gewoonte. Nu beloont het programma dat
  niet: een vraag die het kind al eens juist had, geeft 0 punten.

## Gemeten (22/12)
De winkel heeft 70 items te koop, samen **22.228 punten**. Drie ervan (Komeetkroon 5000, Aurora-aura 3000,
Sterrenbeeldschmink 2000) zijn bijna de helft.

| Vragen per dag | Punten per dag | Alles gekocht na |
|---|---|---|
| 20 | 150–200 | 113–148 dagen |
| 40 | 300–395 | 56–74 dagen |
| 60 | 450–590 | 38–50 dagen |

Een schatting (70 tot 85 % juist, elke dag, eigen niveau, alleen nieuwe vragen). In het echt duurt het langer, want herhaalde
vragen geven niets. Een schooljaar van 180 dagen met 40 vragen geeft hoogstens 54.000 tot 71.000 punten: twee tot drie keer de
winkel van nu.

## Gekozen (de ontwikkelaar, 22/12)
- Eerst dit bestand, dan pas bouwen.
- Een kleine bonus voor een reeks **in één keer** (gebouwd in 1.3.0, bij hervatten).
- **Het dagdoel** is 20 minuten als niemand iets kiest; ouder/leraar kiest 10, 20, 30, 40 of uit.
- **De week:** 5 van de 7 dagen.
- **Wegblijven kost geen punten:** je mist alleen de bonus.
- **Badges:** een twaalftal om te beginnen, met speciale items die niet te koop zijn.
- **De winkel:** achtergronden én een maatje.
- **Ouder/leraar kan kiezen** dat de winkel pas opengaat na het dagdoel; standaard uit.

## Deel 1 · Regelmaat (voorstel: 1.4.0)
**Het dagdoel.** Een aantal minuten per dag, per kind, gekozen in Ouder/leraar. Alles telt mee: elk vak, elk niveau, ook vrij
oefenen, Snelrekenen en Herhalen.

**Wat is een minuut oefenen?** De tijd van de antwoorden (`tijd_ms`, die bewaart het programma nu al), hoogstens 3 minuten per
vraag. Het programma open laten staan telt dus niet. Er komt geen migratie.

**De week.** In het hoofdmenu, met een symbool en niet alleen een kleur:
```
Deze week   ma ✔   di ✔   wo ·   do ✔   vr 18 van 30 min   za   zo
```
- Dagdoel gehaald: **+20 punten**, één keer per dag.
- Weekdoel gehaald (5 van de 7 dagen): **+50 punten**. Twee dagen vrij horen erbij; het moeten geen dagen na elkaar zijn.
- Zo komt er ongeveer 150 punten per week bij: genoeg om te tellen, te weinig om de winkel te legen.

**Wegblijven kost niets.** Geen punten weg en geen teller die terug op nul springt. Wie ziek was of op vakantie, begint anders met
een straf, net als opnieuw beginnen het moeilijkst is. Na een week of langer: *"Fijn dat je er weer bent!"*

**Voor ouder/leraar:** in het rapport de weken met het aantal gehaalde dagen en de minuten per dag.

## Deel 2 · Badges (gebouwd, 1.6.0: `leeravontuur/inhoud/badges.json`)
Een badge verdien je, je kan ze niet kopen, en je verliest ze nooit. Eén scherm bij JIJ, met wat al gehaald is en hoe ver de
volgende is.

| Soort | Voorbeelden |
|---|---|
| Regelmaat | 10, 50 en 100 dagen je dagdoel gehaald · 4 weken je weekdoel gehaald |
| Volhouden | 10 en 50 reeksen afgemaakt · een reeks afgemaakt die nog openstond |
| Bijleren | een domein beheerst · 100 herhaalvragen juist · een vraag juist die eerst fout was |
| Proberen | elk vak geoefend · een uitdaging gedaan |

- **Speciale items:** sommige badges geven een item voor de avatar dat niet te koop is (fase D van de avatar).
- **Een trofeeënbalk in het hoofdmenu** (idee van de ontwikkelaar, 22/12; samen met de badges, niet eerder: een lege balk zegt niets).
  Vanaf 120 kolommen rechts onder de avatar: de laatste drie badges en hoe ver de volgende is. Op 80 kolommen één korte regel, bv.
  "3 van 12 badges". In 1.4.0 blijft die plaats vrij.
- **Geen vergelijking** met andere kinderen: geen ranglijst.
- Geen badge voor snel of voor alles juist: dat duwt een kind naar makkelijke oefeningen.

## Deel 3 · De winkel (voorstel: samen met de badges, daarna per tussenversie)
- **Grote spaardoelen:** een achtergrond voor de avatar en een maatje dat meeloopt, van 1500 tot 4000 punten.
- **Enkele nieuwe items per tussenversie**, zodat er altijd iets nieuws te zien is.
- **Richtgetal:** samen ongeveer 60.000 punten, een schooljaar. Nu is dat 22.228.
- Niet: verrassingsdozen, "alleen vandaag" of punten kopen. Dat is gokken en druk, en het past niet bij "zonder afleiding".
- De prijzen van wat er nu is, veranderen niet.

**Leerkrachten** vinden de winkel soms een afleiding. [avatar-ouders.md](../avatar-ouders.md) stelt daarom voor: de winkel gaat open als het
doel van vandaag gehaald is. Dat dagdoel is hetzelfde als in deel 1, dus het past er bijna vanzelf bij.

## Voorbeeldscherm: het hoofdmenu (goedgekeurd, 22/12)
De week komt op de lege regel onder "Hallo": het menu schuift niet op en er komt geen keuze bij. Op 80×24:
```
    Hallo Mila! Wat wil je doen?
    Deze week  ma ✔  di ✔  wo ·  do ✔  vr 12 van 20 min  za    zo
    OEFENEN                                                      ▄▄▄▄▄▄▄▄▄▄
       1. ▶ Verder       breuken herkennen · vraag 7 van 10     ▀▀▀▀▀▀▀▀▀▀▀▀
```
| Wanneer | De regel |
|---|---|
| Doel gehaald | `Deze week  ma ✔  di ✔  wo ·  do ✔  vr ✔ +20 punten  za    zo` |
| Weekdoel gehaald | `Deze week  ma ✔  di ✔  wo ✔  do ✔  vr ✔ weekdoel! +50 punten  za    zo` |
| Meer dan een week weg | `Fijn dat je er weer bent!  vr 0 van 20 min` |
| Dagdoel uit | geen regel, zoals nu |

✔ = gehaald · `·` = niet gehaald, zonder kleur of commentaar · leeg = moet nog komen.

## Kleine keuzes van Claude
- De week begint op maandag. De dag is de dag van de computer, zoals overal (`kern/klok.py`).
- Een lager of hoger dagdoel geldt vanaf vandaag; dagen die al gehaald zijn, blijven gehaald.
- Dagen van vóór de nieuwe versie tellen mee voor de badges, maar geven achteraf geen punten.
- Dagen van vóór de eerste start met 1.4.0 (of vóór een nieuw kind bestond) blijven leeg in de week, niet "gemist".
- Het resultaat van een reeks zegt het ook als het dagdoel gehaald is, want de punten staan dan al in het totaal.
- De avatar staat in het hoofdmenu een rij lager, zodat een hoed niet door de regel met de week loopt.
- Bij Kinderen staat "Dagdoel en winkel" op de plaats van "Winkel: 2x een foute som"; die keuze zit er nu in.
- Staat de avatar uit, dan blijven het dagdoel en de badges werken.

## Fasen (pas na "actie")
- **R1 · 1.4.0 Regelmaat** (gebouwd): de kern (minuten, dag, week, bonus), de keuze in Ouder/leraar, de week in het hoofdmenu en in het
  rapport, de winkel na het dagdoel.
- **R2 · Badges** (gebouwd): de kern, het scherm, de melding na een oefening, de speciale items.
- **R3 · 1.9.0 De winkel** (gebouwd): 8 achtergronden (600 tot 4000 punten) en 9 huisdieren (800 tot 3800). De hele winkel kost nu 60.028 punten.
  Een maatje heet in het programma "huisdier": "maatje" is al de naam van het vak naast een oefening. Eén goedkoop item per soort, zodat een kind snel
  een eerste heeft. Nieuwe items per tussenversie blijven een gewoonte, geen plan.
- **Let op:** de regel met de week verandert het hoofdmenu; het voorbeeldscherm gaat eerst langs de ontwikkelaar.
