# Verdergaan na een onverwacht einde (1.1)

**Status:** idee (de ontwikkelaar, 15/12/2026): voor 1.1.0, na 1.0.0. Nog niet bouwen: eerst samen een zuinige aanpak
kiezen.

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

## Mogelijke aanpak (zuinig, nog niet gekozen)
- **Een klein record "lopende reeks"** in `algemeen`, alleen via `kern/opslag.py`. Het bevat:
  - het onderwerp, de vorm en het niveau;
  - de vragen van de reeks (of genoeg om dezelfde vraag terug te maken);
  - de plaats in de reeks en de score;
  - de klad.

  Zo is er geen migratie van de databank nodig.
- **Wanneer bewaren:** na elk antwoord. Dan wordt er nu al geschreven. De klad eventueel ook bij Tab.
- **Wanneer wissen:** als de reeks gewoon eindigt (het resultaat) of als het kind zelf stopt.
- **Bij het starten:** blijft er een record over (eventueel samen met een oud slot), dan maakt Verder er "verder in
  de reeks" van in plaats van een nieuwe reeks.
- **Eerst in de kern met tests**, dan één scherm (de Oefenaar), en pas daarna de andere schermen.

## Open vragen (aanbeveling van Claude tussen haakjes)
1. Komt dezelfde vraag terug, of een nieuwe vraag op dezelfde plaats? (dezelfde: dat voelt als "verder")
2. Blijft de klad bewaard? (ja, als hij klein blijft)
3. De timer van Snelrekenen: opnieuw of verder? (opnieuw: een halve minuut terugrekenen is verwarrend)
4. Gemengd oefenen, Vraagstukken, de Taal- en Frans-schermen: dezelfde regel voor alle? (ja, maar in fasen: eerst
   de Oefenaar)
5. Het kind stopte zelf (Stoppen): gewone Verder of ook verder in de reeks? (ook verder in de reeks: dat is
   eenvoudiger en eerlijker)
6. Hoe lang blijft een onderbroken reeks geldig? (tot het kind een andere oefening begint, zonder tijdslimiet)
7. Moet het kind kunnen kiezen tussen "verder in de reeks" en "opnieuw beginnen"? (nee: Verder gaat verder; het
   menu geeft al de rest)

## Fasen (ruw, pas na "actie")
1. **Kern:** het record "lopende reeks" (bewaren, lezen, wissen) en tests, ook voor oude of kapotte gegevens.
2. **Oefenaar en startscherm:** verder in de reeks. Bewijs: een test die het programma midden in een reeks
   "afbreekt" en het opnieuw opent.
3. **De andere schermen** (Gemengd, Vraagstukken, Taal, Frans).
4. **Bewijs:** de suite, de lange aapjestest, en tmux 80×24 met een echte `kill` midden in een reeks.
