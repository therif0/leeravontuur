# Verdergaan na een onverwacht einde (1.1)

**Status:** in overleg (22/12/2026): de aanpak is uitgezocht en gemeten; de keuzes zijn gemaakt. Wacht op "actie".

## Waarom
De ontwikkelaar (15/12): als het kind het programma met geweld verlaat (het venster sluit, de computer valt uit, het
programma wordt afgesloten), dan toont het startscherm bij het heropenen gewoon "verder", en het kind komt meteen
terug waar het was.

## Wat er al is
- **▶ Verder** in het hoofdmenu: `App.onthoud_oefening`, `laatste_oefening` en `oefening_af` (`terminal/app.py`)
  bewaren het laatste onderwerp met vorm en niveau (`laatste_oefening:<kind>` in `algemeen`). Verder start dat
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

## De aanpak (uitgezocht op 22/12)
**Dezelfde vraag terugmaken uit een klein getal.** `Onderwerp.maak` krijgt een eigen toevalsgenerator (`rng`). Met een
bewaard startgetal (het zaad) maakt het programma exact dezelfde vraag opnieuw. Gemeten: 120 onderwerpen, 4 leerjaren,
12 zaden, in 3 aparte processen: **5760 van de 5760** gelijk, met tekst, antwoord en beeld. Vragen zelf bewaren (met al
hun modellen) is dus niet nodig, en er komt **geen migratie**.

**De records "lopende reeks"** (hoogstens 5 per kind, in `algemeen`, alleen via `kern/opslag.py`; de logica in de kern):
- welke oefening het is (dezelfde gegevens als Verder nu bewaart), het soort reeks en het leerjaar;
- per vraag: het onderwerp, het leerjaar, het zaad en de sleutel;
- per antwoord: wat het kind gaf, juist of fout, de tijd, de hulp en de denkfout (voor het resultaat op het einde);
- de sessie, de punten en het aantal juist op rij;
- van de vraag van nu: het klad, de getoonde tips en of de tweede kans al gebruikt is.

**Bewaren:** samen met elk antwoord, bij elke regel in het klad en na een eerste foute poging. **Wissen:** als de reeks af
is of het kind ze zelf stopt.

**Past het record niet meer** (een nieuwe versie van het programma, kapotte gegevens): de sleutel van elke vraag wordt
vergeleken. Klopt één vraag niet, dan komt daar een nieuwe vraag; is het record onleesbaar, dan wordt de pot
uitbetaald en start Verder een gewone nieuwe reeks. Nooit een crash.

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

**Eerlijk blijven (voorstel van Claude, bij 6 en 7)**
- Vragen uit een gestopte reeks kunnen later opnieuw punten geven. Nu geeft een vraag die ooit juist was, nooit meer punten.
- Alleen de keuze van het kind kost punten. Kan een reeks niet meer open (een nieuwe versie, kapotte gegevens), dan wordt de pot
  gewoon uitbetaald.
- Vrij oefenen en Snelrekenen betalen meteen: daar is geen reeks om af te maken. De punten van vroeger veranderen niet.
- De winkel telt alleen punten die uitbetaald zijn.

## Kleine keuzes van Claude
- Een eerste foute poging blijft bewaard: het programma sluiten geeft geen extra kans.
- De tijd dat het programma dicht was, telt niet mee.
- De bonus voor een reeks zonder fout blijft mogelijk na het hervatten.
- Geen tijdslimiet: een reeks wacht tot ze af is of tot het kind ze stopt.
- Een crash is geen onderbreking die het kind koos: de bonus "in één keer" blijft dan mogelijk.

## Fasen (pas na "actie"; voorstel: versie 1.3.0)
- **H1 · de kern:** vragen maken met een zaad, het record bewaren, lezen en wissen; tests voor alle onderwerpen, voor
  oude en voor kapotte gegevens.
- **H2 · de pot:** punten wachten tot de reeks af is; de bonus "in één keer"; vragen uit een gestopte reeks tellen weer mee.
- **H3 · de Oefenaar en Verder:** gewone reeksen en Maten, de lijst van 5 en de keuze als ze vol is. Bewijs: een test die het programma midden in een reeks afbreekt
  en heropent.
- **H4 · de andere reeksen:** Gemengd, Herhalen, Begrijpend lezen (één tekst per reeks), Fouten opnieuw en Gelijkaardige
  vragen; nagaan of de instaptoets ook past.
- **Bewijs:** de suite, de lange aapjestest die het programma op willekeurige momenten afbreekt, en tmux 80×24 met een
  echte `kill` midden in een reeks.
