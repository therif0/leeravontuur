# Verdergaan na een onverwacht einde (1.1)

**Status:** in overleg (22/12/2026): de aanpak is uitgezocht en gemeten; wacht op de keuzes van de ontwikkelaar en "actie".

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

**Het record "lopende reeks"** (per kind, in `algemeen`, alleen via `kern/opslag.py`; de logica in de kern):
- welke oefening het is (dezelfde gegevens als Verder nu bewaart), het soort reeks en het leerjaar;
- per vraag: het onderwerp, het leerjaar, het zaad en de sleutel;
- per antwoord: wat het kind gaf, juist of fout, de tijd, de hulp en de denkfout (voor het resultaat op het einde);
- de sessie, de punten en het aantal juist op rij;
- van de vraag van nu: het klad, de getoonde tips en of de tweede kans al gebruikt is.

**Bewaren:** samen met elk antwoord, bij elke regel in het klad en na een eerste foute poging. **Wissen:** als de reeks af
is of het kind een andere oefening begint.

**Past het record niet meer** (een nieuwe versie van het programma, kapotte gegevens): de sleutel van elke vraag wordt
vergeleken. Klopt één vraag niet, dan komt daar een nieuwe vraag; is het record onleesbaar, dan start Verder een gewone
nieuwe reeks. Nooit een crash.

## Keuzes voor de ontwikkelaar (aanbeveling tussen haakjes)
1. Het kind stopt zelf midden in een reeks (Esc): gaat Verder daarna ook verder in die reeks? (ja)
2. Komt het klad ook terug? (ja)
3. Wat staat er in het hoofdmenu? ("▶ Verder: breuken · vraag 7 van 10")
4. Welke oefeningen? (alle reeksen, ook Gemengd, Herhalen, Vraagstukken, Taal en Frans; Snelrekenen niet: daar loopt een
   klok, dus die begint opnieuw)

## Kleine keuzes van Claude
- Een eerste foute poging blijft bewaard: het programma sluiten geeft geen extra kans.
- De tijd dat het programma dicht was, telt niet mee.
- De bonus voor een reeks zonder fout blijft mogelijk na het hervatten.
- Geen tijdslimiet: het record blijft tot het kind een andere oefening begint.
- Geen keuzescherm "verder of opnieuw": Verder gaat verder, het menu geeft een nieuwe reeks.

## Fasen (pas na "actie"; voorstel: versie 1.3.0)
- **H1 · de kern:** vragen maken met een zaad, het record bewaren, lezen en wissen; tests voor alle onderwerpen, voor
  oude en voor kapotte gegevens.
- **H2 · de Oefenaar en Verder:** gewone reeksen en Maten. Bewijs: een test die het programma midden in een reeks afbreekt
  en heropent.
- **H3 · de andere reeksen:** Gemengd, Herhalen, Begrijpend lezen (één tekst per reeks), Fouten opnieuw en Gelijkaardige
  vragen; nagaan of de instaptoets ook past.
- **Bewijs:** de suite, de lange aapjestest die het programma op willekeurige momenten afbreekt, en tmux 80×24 met een
  echte `kill` midden in een reeks.
