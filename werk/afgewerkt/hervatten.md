# Verdergaan na een onverwacht einde (1.3.0)

**Status:** afgewerkt: gebouwd in 1.3.0 (22/12/2026).

## Waarom
De ontwikkelaar (15/12): als het kind het programma met geweld verlaat (het venster sluit, de computer valt uit, het
programma wordt afgesloten), dan toont het startscherm bij het heropenen gewoon "verder", en het kind komt meteen
terug waar het was.

## Wat er al was
- **▶ Verder** in het hoofdmenu: `App.onthoud_oefening`, `laatste_oefening` en `oefening_af` (`terminal/app.py`)
  bewaarden het laatste onderwerp met vorm en niveau (`laatste_oefening:<kind>` in `algemeen`). Verder start dat
  onderwerp opnieuw, maar als een **nieuwe** reeks: de plaats in de reeks, de vraag van nu, de score en de klad zijn
  weg.
- **Antwoorden gaan niet verloren:** elk antwoord wordt meteen bewaard via de `Sessie`. Alleen de plaats in de reeks
  gaat verloren.
- **Het slot** (`kern/slot.py`) merkt een slotbestand van een programma dat niet meer draait. Dat is het teken dat
  het programma onverwacht stopte.
- De vragen van een reeks worden één voor één gemaakt (`EenVoorEen` in `terminal/oefenaar.py`), willekeurig: de
  volgende vraag bestaat nog niet.

## Doel
1. Het programma sluit onverwacht midden in een reeks.
2. Bij het heropenen ziet het kind het gewone startscherm, met als eerste keuze bv. "▶ Verder: Breuken · vraag 7 van
   20".
3. Eén toets of klik brengt het kind meteen terug bij die vraag, met de score tot dan en de klad.

## Zo is het gebouwd (details: [docs/architectuur.md](../../docs/architectuur.md), De vaste werkwijze)
- **De vragen zelf worden bewaard**, met hun modellen (`kern/bewaarvorm.py`). Het plan was: elke vraag opnieuw maken uit een klein
  getal (het zaad). Dat gaf in één versie altijd dezelfde vraag, maar bij een nieuwe versie met één zin of kaartje meer zou een
  andere vraag komen, en Gemengd en Maten maken hun vragen anders. Bewaren is zekerder en klein: 8 kB voor een
  gewone reeks, 139 kB voor de grootste (Speurneus). Geen migratie.
- **De vraag van nu** komt terug doordat het programma de getypte toetsen opnieuw afspeelt. Zo werken klad, tips, tweede kans en de
  stappen van een vraagstuk voor elke soort vraag, zonder eigen code per soort.
- **Eén transactie** per antwoord: het antwoord, de punten, de herhaalbak en de stand zijn er samen of helemaal niet.
- **De pot** staat los van de vragen: ook als een vraag niet meer te lezen is, krijgt het kind zijn punten.
- **De instaptoets** doet niet mee: ze bewaart zelf al wat gemeten is en geeft geen punten.

## Gekozen (de ontwikkelaar, 22/12)
1. Ook na zelf stoppen (Esc) gaat Verder verder in die reeks.
2. Het klad komt terug.
3. Het hoofdmenu toont "▶ Verder: breuken · vraag 7 van 10".
4. Alle reeksen: ook Gemengd, Herhalen, Vraagstukken, Taal en Frans. Snelrekenen niet: daar loopt een klok.
5. **Meer reeksen tegelijk:** hoogstens **5** per kind (één getal in de code). Staan er meer open, dan toont Verder een korte lijst.
6. **De pot:** de punten van een reeks wachten in een pot tot de reeks af is. Na elk juist antwoord: "+10 · in de pot: 250".
   Is de reeks af, dan komt de pot bij de punten, met de gewone +20 voor een reeks zonder fout.
7. **Alle 5 plaatsen vol?** Wie een nieuwe reeks begint, kiest zelf welke stopt, en ziet hoeveel punten daar wachten:
   ```
   Je hebt al 5 reeksen die nog niet af zijn.
   Maak er eerst een af, of kies welke je stopt.

   1  vraagstukken     8 van 10   230 punten wachten
   2  getallenkennis   9 van 10   250 punten wachten   bijna klaar!
   ```
   Daarna: **Verder met getallenkennis** (staat klaar) · **Stoppen en 250 punten verliezen** · **Terug**.
8. **In één keer:** +5 voor een reeks zonder onderbreking. Bij het stoppen: "Je reeks wacht op je, met 60 punten in de pot. Enkel de
   bonus van 5 punten voor 'in één keer' vervalt."

**Eerlijk blijven (bij 6 en 7)**
- Vragen uit een gestopte reeks kunnen later opnieuw punten geven. Een vraag die ooit juist was, geeft anders nooit meer punten.
- Alleen de keuze van het kind kost punten. Kan een reeks niet meer open (een nieuwe versie, kapotte gegevens), dan wordt de pot
  gewoon uitbetaald.
- Vrij oefenen en Snelrekenen betalen meteen: daar is geen reeks om af te maken. De punten van vroeger veranderen niet.
- De winkel telt alleen punten die uitbetaald zijn.

## Kleine keuzes van Claude
- Een eerste foute poging blijft bewaard: het programma sluiten geeft geen extra kans.
- De tijd dat het programma dicht was, telt niet mee.
- De bonus voor een reeks zonder fout blijft mogelijk na het hervatten.
- Esc vóór het eerste antwoord laat geen reeks achter.
- De bonussen (+5 en +20) zijn er alleen voor een volle reeks, en +5 niet als niets juist was.
- In het resultaat van een gestopte reeks: Enter = verder, N = een nieuwe reeks.
- Loopt het programma 3 keer vast in dezelfde vraag, dan stopt de reeks en krijgt het kind zijn pot.
- Mijn herhaalvragen openen terwijl er nog zo'n reeks wacht, gaat verder in die reeks.
- Geen tijdslimiet: een reeks wacht tot ze af is of tot het kind ze stopt.
- Een crash is geen onderbreking die het kind koos: de bonus "in één keer" blijft dan mogelijk.
