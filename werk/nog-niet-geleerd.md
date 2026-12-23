# Nog niet geleerd: iets anders dan moeilijk

**Status:** in aanbouw ("actie" van de ontwikkelaar, 23/12/2026; de 6 aanbevelingen gelden). 1.24.0 is gebouwd, 1.25.0 volgt.

## Hervatten (na een compact: lees eerst dit)
- **Nu:** 1.25.0 (branch `versie-1.25.0`, op `versie-1.24.0`): de knop in een oefening en de rest van de tabel onderaan.
- **Wacht op de ontwikkelaar:** niets.
- **Bewijs:** `tests/test_niet_geleerd.py`, de volledige suite met de lange aapjestest, en de weg van dit kind in tmux.
- **Valkuilen:** één bewaarde id kan bij meer onderwerpen horen (de maten): `niet_geleerd.bewaarde_ids`. Een kind dat enkel een deel van
  een domein niet leerde, mag dat niet verliezen als het de domeinen opnieuw aanvinkt.

## Waarom
Een nieuw kind uit het 5de leerjaar (23/12) deed de eerste start en vinkte bij *Wat vind je moeilijk?* aan wat het in de
klas **nog niet geleerd** had. Daarna gaf het programma net dat om te oefenen.

Zo komt het (nagekeken in de code):
- Het programma kent alleen "moeilijk" en "niet moeilijk". Voor "nog niet geleerd" is er geen plaats.
- Wat aangevinkt is, komt bij ★ Voor jou te staan, en wordt de **enige** inhoud van Gemengd oefenen.
- De instaptoets vraagt elk domein, ook wat het kind nooit zag.
- Een thema is een heel domein (Breuken). Een klas zag vaak al een deel (herkennen), maar nog niet alles (optellen).
- Alles weer uitvinken kan niet: het scherm vraagt minstens één vinkje.

Elke klas volgt haar eigen volgorde. Het programma kan dus niet zelf weten wat al gezien is: het moet het vragen.

## Voorstel

### 1. De eerste start: twee vragen in plaats van één
1. **"Wat heb je nog niet geleerd in de klas?"** (per domein aanvinken; niets aanvinken mag).
2. **"Wat vind je moeilijk?"**, met alleen wat overblijft.

"Nog niet geleerd" komt eerst: dan is het verschil meteen duidelijk.

### 2. In een oefening: "Dit leerde ik nog niet"
Bij elke vraag een toets en een knop, voor dat ene **onderwerp** (dus Breuken › Optellen en aftrekken, niet heel Breuken).
Daarna kiest het kind:
- **Leg het me uit:** de leerstof van dit onderwerp, en dan proberen op Makkelijk.
- **Iets anders oefenen:** terug naar het menu.

Zo'n vraag telt niet als fout en geeft geen punten. Een klein vangnet: heeft een kind de eerste 3 vragen van een nieuw
onderwerp fout, dan vraagt het programma één keer zelf: "Heb je dit al geleerd in de klas?"

### 3. Wat het programma ermee doet

| Waar | Nog niet geleerd |
|---|---|
| ★ Voor jou, Gemengd oefenen, herhaalvragen, instaptoets | komt niet aan bod |
| Het menu | blijft open, met "nog niet geleerd" ernaast: wie nieuwsgierig is, mag |
| Het rapport | een eigen lijstje, apart van "moeilijk" |

### 4. Wanneer het weer meedoet
- Het kind opent het onderwerp zelf: "Heb je dit intussen geleerd?" Ja = het doet weer mee.
- Om de 4 weken vraagt het programma het zelf, met hoogstens 3 onderwerpen tegelijk.
- Ouder/leraar vinkt het aan of uit bij het kind. Een leraar kan het in één keer voor alle kinderen doen: de klas zag het
  samen.

### 5. Kinderen die al oefenen
Wie al iets aanvinkte, krijgt één keer de vraag: "Dit vond je moeilijk. Heb je het al geleerd in de klas?"

## Gekozen (23/12/2026: alle aanbevelingen)
1. Twee vragen bij de eerste start, met "nog niet geleerd" eerst? (Ja.)
2. De knop "Dit leerde ik nog niet" in elke oefening, per onderwerp? (Ja: dit helpt ook wie de eerste start oversloeg.)
3. Het onderwerp blijft open in het menu, of verdwijnt? (Open: verbergen neemt nieuwsgierigheid weg.)
4. Om de 4 weken opnieuw vragen? (Ja.)
5. Ouder/leraar kan het aanpassen, ook voor alle kinderen samen? (Ja.)
6. Misbruik: een kind drukt de knop om een lastige vraag te vermijden. (Geen straf: het onderwerp verdwijnt uit de
   voorstellen en ouder/leraar ziet het in het rapport, met de datum.)

## Fasen (na "actie")

| Versie | Wat | Bewijs |
|---|---|---|
| 1.24.0 | de twee vragen, alles uitvinken kan, Voor jou, Gemengd, herhalen en de instaptoets houden er rekening mee; ouder/leraar past het aan; de vraag aan wie al oefent | tests per plaats; de eerste start van een nieuw kind helemaal gespeeld |
| 1.25.0 | de knop in een oefening, de uitleg, het vangnet na 3 fouten, opnieuw vragen na 4 weken, alle kinderen samen, het rapport | de lange aapjestest; de weg van dit kind nagespeeld |

De gegevens komen bij de instellingen van het kind: geen migratie van de databank.
