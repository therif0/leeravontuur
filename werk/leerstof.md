# Leerstof: zelf proberen, en hulp die vervaagt

**Status:** in aanbouw ("actie" voor fase 1 op 23/12/2026, voor fase 2 op 24/12/2026, voor *Kijk* en *Probeer* bij de andere 11 onderwerpen op 24/12/2026,
voor het vervagen bij de andere 11, voor *Speel* en voor *Speel* bij de andere 11 op 25/12/2026).

## Hervatten (na een compact: lees eerst dit)
- **Nu:** *Kijk* en *Probeer* zijn gebouwd voor alle 12 onderwerpen (1.35.0 en 1.50.0), 15 lessen met een tekening die beweegt
  en oplicht (1.51.0). Fase 2 en 3 (vervagen) draaien bij alle 12 onderwerpen (1.39.0 en 1.54.0): het testkind deed het heel goed met *Slim × en :*.
  Fase 4, *Speel*, bij *Slim × en : (splitsen)* (1.55.0) en bij de andere 11 (1.57.0). **Gestopt:** kijken wat het testkind ermee doet.
- **Fase 5:** "actie" voor alle delen (25/12), na elkaar, zonder stop. 5a = 1.61.1. 5b = 1.62.0. 5c = 1.63.0 en 1.64.0. 5d = 1.65.0 (Spelling) 1.66.0 (Werkwoordspelling) en 1.68.0 (Frans en *Bijzondere vormen*). 5e = 1.69.0 (zinnen) en 1.70.0 (tekeningen). 5f = 1.71.0: alles is gebouwd.
- **Hierna, in deze volgorde** (de ontwikkelaar, 25/12): de licentieversie ([licentie.md](licentie.md), "actie" 25/12), dan `F12` op Windows (de verkenner opent
  met de zip aangeduid, ook als OneDrive de map Documenten verplaatste), en dan een **opruimronde** vóór de uitgave (gevraagd door de ontwikkelaar op 25/12): dode en dubbele code, trage of dubbele tests, verouderde documenten.
- **Waar staat het:** `kern/les.py`, `terminal/schermen/les.py`, `Onderwerp.les` (fase 1); `kern/tekeningen/`, `terminal/tekening.py`,
  `Onderwerp.les_tekening` (de tekeningen); `kern/vervagen.py`, `Onderwerp.steun` (fase 2);
  `tests/test_les.py`, `tests/test_tekeningen.py`, `tests/test_vervagen.py`.
- **Lees ook:** *Fase 2: gebouwd* hieronder.

## Waarom
De ontwikkelaar (23/12): de leerstof staat op de juiste plaats in het programma, maar ze is saai en niet intuïtief. Er zijn 2 problemen:

- **In het menu Leerstof** kan een kind alleen lezen. Het wil de leerstof ook kunnen uitproberen, zonder dat het een oefening is.
- **In een reeks** staat de leerstof er altijd, en zo geeft ze een deel van het antwoord. In het echt wil je het na een tijd zonder kunnen. Ze moet er in
  het begin staan, beetje bij beetje verdwijnen, en terugkomen als het kind meer fouten maakt.

Nagekeken in de code (1.29.0 en 1.34.0):
- 126 onderwerpen, samen 89 verschillende bladen. Het langste heeft ongeveer 80 regels.
- Bij 92 onderwerpen staat de leerstof open naast elke vraag, bij de eerste en bij de 200ste. Bij 34 is ze dicht
  (`leerstof_tijdens_vraag = False`), omdat ze het antwoord verklapt.
- Een juist antwoord met de leerstof ernaast telt als helemaal zelfstandig, ook voor de [vaardigheidspunten](vaardigheidspunten.md).

## Gekozen (de ontwikkelaar, 23/12)
1. De plaats van de leerstof in het programma blijft.
2. In het menu wordt ze dynamisch: het kind kan er dingen uitproberen, los van het oefenen.
3. In een reeks toont ze kort wat bij deze oefening hoort, en vervaagt ze volgens hoe het kind het doet. Bij meer fouten komt ze terug.
4. Het kind ziet dat de hulp vervaagt; het gebeurt niet stil.
5. De 5 bijsturingen van Claude na een blik op de code (hieronder verwerkt):
   - terug opener pas **na 7 dagen** zonder die soort vraag, niet elke nieuwe dag. Met 20 vragen per dag krijgt een kind ongeveer 4 vragen per soort: 1 stap
     dichter. Ging er elke ochtend 1 stap af, dan vervaagde de hulp nooit;
   - **2 keer** juist in plaats van 3. Met 3 vraagt van open tot dicht 9 juiste antwoorden per soort, of ongeveer 45 vragen;
   - "2 fouten na elkaar" = 2 vragen van dezelfde soort die bij de eerste poging fout waren;
   - een vraag zonder uitwerking in stappen slaat stap 2 over;
   - *Probeer* komt vóór het vervagen: stap 2 en *Probeer* gebruiken hetzelfde voorbeeld met gaten, dus één stuk code.

## Voorstel

### 1. In een reeks: 4 stappen

| Stap | Wat staat er in het vak Leerstof? | Voorbeeld |
|---|---|---|
| 1. Open | het hele voorbeeld | `91 : 7 = 70 : 7 + 21 : 7 = 10 + 3 = 13` |
| 2. Met gaten | hetzelfde voorbeeld, met stukken weg | `91 : 7 = 70 : 7 + __ : 7 = 10 + _ = __` |
| 3. Geheugensteun | één zin over de aanpak | *Zoek eerst een tafel met een 0. Wat blijft er over?* |
| 4. Dicht | alleen de knop | `[F1] toon de leerstof` |

- **Per soort vraag, niet per onderwerp:** een kind kan splitsen al kennen en compenseren nog niet. De meeste vragen hebben hun soort al
  (`v.data["soort"]`): bij *Slim × en :* zijn dat er 6. Het kopje van de vraag (`kop_op_spiekbrief`) is te grof: alle 6 staan ze onder SPLITSEN.
- **2 keer na elkaar zelf juist:** 1 stap dichter. **2 fouten na elkaar:** 1 stap terug. Een fout = fout bij de eerste poging.
- **Juist na een tip, na spieken of met de tweede kans** telt niet mee om dichter te gaan. Na een tip of spieken is het ook geen fout.
- **Spieken mag altijd.** Het voorbeeld gaat dan open voor deze ene vraag.
- **7 dagen niet geoefend:** die soort begint 1 stap opener.
- **Geen uitwerking in stappen?** Dan van stap 1 meteen naar stap 3. Dat is zo bij *Welke manier?* en bij de verhaaltjes van *Optellen en aftrekken*.
- **Nog 2 fouten met alles open?** Dan stelt het programma het blad in het menu Leerstof voor, zoals *Leg het me uit* na `F5`.
- **Na het nakijken** staat de leerstof altijd open: dan verklapt ze niets meer.
- **Het voorbeeld gebruikt nooit de getallen van de vraag.** Het komt uit een andere vraag van dezelfde soort.
- **Wat het kind leest:** bv. *"Dit kan je al goed. De leerstof gaat een stukje dicht."* en *"Hier is de leerstof terug."* Nooit als straf.

Wat niet verandert: de 34 onderwerpen waar de leerstof nu dicht is, en de toetsen (daar is er nooit leerstof).

### 2. In het menu Leerstof: Kijk, Probeer, Speel
1. **Kijk:** het voorbeeld komt regel per regel, op het tempo van het kind (`Enter` = volgende regel).
2. **Probeer:** hetzelfde voorbeeld met gaten om in te vullen. *Andere getallen* maakt een nieuw voorbeeld.
3. **Speel:** het kind verandert zelf een getal en ziet de stappen mee veranderen.

- Geen score, geen punten, geen tijd. Een fout wordt nergens bewaard en komt niet in de herhaalbak of het rapport.
- Het volledige blad blijft bestaan als *Alles op 1 blad*.
- Onderaan staat een knop *Nu oefenen*, naar het onderwerp zelf.
- Dit is het begin van een les. Komen er later lessen, dan bouwen die hierop verder: geen tweede systeem ernaast.

### 3. Waar beginnen?
Deze 12 onderwerpen van Wiskunde maken nu al een uitwerking in stappen (`oplossing(v)`) voor de meeste vragen. Gaten en *Speel* kunnen daarop steunen:

Optellen en aftrekken · Verdubbelen en halveren · Slim × en : (splitsen) · Optellen en aftrekken van breuken · Breuk van een getal ·
Procent van een getal · Korting en btw · Tijd · Geld · Snelheid · Formules · Schaal

Taal en Frans vragen een andere vorm (een regel aanvullen, woorden sorteren). Dat is een later stuk.

### 4. En de vaardigheidspunten?
De [vaardigheidspunten](vaardigheidspunten.md) (het idee van de ontwikkelaar, zoals de ELO van schaken) meten hetzelfde kind op een andere schaal. Ze vullen elkaar aan:

| | Vaardigheidspunten | De stap van de leerstof |
|---|---|---|
| Per | onderwerp | soort vraag |
| Beweegt | traag, over weken | snel, binnen een reeks |
| Kiest (later) | hoe moeilijk de vraag is | hoeveel hulp erbij staat |

- **Nu:** los van elkaar. De punten meten sinds 1.22.0 onzichtbaar en zijn nog niet nagekeken op echte gegevens.
- **Misschien later** (24/12: voorlopig alleen voor rapporten): de punten kiezen de eerste stap van een nieuw onderwerp. Wie er al sterk in staat, begint niet met alles open.
- **Eén ding tegelijk:** wordt een vraag moeilijker, dan gaat de hulp niet tegelijk dicht. Anders weet niemand waarom het misging.

## Technisch (na te kijken vóór het bouwen)
- De regels voor de stappen horen in de kern; het scherm tekent alleen.
- De stap is te berekenen uit de bewaarde antwoorden, zoals de vaardigheidspunten. Daarvoor moet elk antwoord 3 dingen meer onthouden: de soort,
  de stap en of er gespiekt werd. Er is al een veld `extra` (JSON), dus wellicht zonder migratie. Is er toch een nodig: stoppen en vragen.
  `punten.voor_antwoord` leest dat veld ook: geef de 3 een eigen naam.
- Oude antwoorden hebben die gegevens niet: iedereen begint op stap 1.
- De stap ligt vast zodra een vraag begint. Anders klopt het scherm niet meer als een reeks weer opengaat (`kern/lopend.py`).
- Een kortere leerstof maakt plaats vrij. Aanbeveling: het vak blijft even groot, zodat het scherm niet verspringt.

## Beslist (de ontwikkelaar, 24/12)
1. **De vaardigheidspunten sturen niet mee.** Ze dienen alleen voor rapporten (gegevens verzamelen).
2. **Een antwoord met de leerstof open telt niet minder** voor de vaardigheidspunten. Elk antwoord bewaart de stap en of er gespiekt werd, eerst alleen
   voor het rapport.
3. **Ouder/leraar mag de leerstof altijd open laten**, per kind, bij *Weergave*. Nuttig voor een kind met dyscalculie.
4. **Het geldt ook in Gemengd oefenen en bij de herhaalvragen**, met dezelfde stap per soort vraag.
5. **De 3 delen heten Kijk, Probeer en Speel.**

**Het rapport** (goedgekeurd, 24/12): per onderwerp met leerstof die vervaagt één regel, bv.
*"Slim × en : · juist zonder voorbeeld: 14 van 20"*. De vaardigheidspunten zelf komen later in het rapport, volgens [vaardigheidspunten.md](vaardigheidspunten.md).

## Fase 1: gebouwd (1.35.0)
- *Leerstof* › *Wiskunde* › *Hoofdrekenen* toont nu eerst het onderwerp en daaronder *Alles op 1 blad*. Met `S` op het onderwerp zelf kom je op dezelfde
  plaats. Het kind kiest eerst een soort vraag (5 van de 6: *Welke manier?* heeft geen stappen).
- Kleine keuzes: `K` en `P` wisselen tussen *Kijk* en *Probeer*; één gat per regel; `F1` vult het getal in; het waarom van een regel komt bij *Probeer* pas
  na het juiste getal; *Nu oefenen* start de gewone reeks.
- Vraag 5 is beslist: de namen zijn *Kijk*, *Probeer* en *Speel*.

## Fase 2: gebouwd (1.39.0)
- Alles uit *In een reeks: 4 stappen*, zonder migratie: elk antwoord bewaart de soort, de stap, of er gespiekt werd en of de eerste poging fout was.
- Kleine keuzes:
  - `F1` geeft ook bij een dicht vak eerst de tips en dan pas de leerstof, zoals bij elke andere oefening. In dit onderwerp is dat meestal de 4de `F1`.
  - Elk gat is even breed, zodat de plaats niets verklapt.
  - Een vraag met een tip of met spieken verandert niets: ze telt niet als juist, niet als fout, en ze onderbreekt de reeks van 2 niet.
  - *Welke manier?* heeft geen voorbeeld in stappen: bij *open* staat daar het gewone blad.
  - Na 7 dagen zegt het vak: *Dit is even geleden. De leerstof staat weer een stukje open.*
- **Ouder en leraar:** de ontwikkelaar (24/12): hier begint de splitsing. Voorstel in [ouder-en-leraar.md](ouder-en-leraar.md).

## Fase 3: gebouwd (1.54.0)
- Vervagen bij de andere 11 onderwerpen, met dezelfde regels, ook zonder migratie. Elke soort vraag heeft een geheugensteuntje; een test wordt rood als er een ontbreekt.
- Kleine keuzes:
  - Soorten die in het menu Leerstof een les delen (een cirkel: omtrek en oppervlakte), vervagen elk apart: wie de ene kan, kan de andere nog niet.
  - Het voorbeeld toont het antwoord op de vraag nooit, behalve een vast getal zoals 60 minuten of een schaal van 1 : 100.
  - Past het voorbeeld niet in het vak, dan staan zijn regels naast elkaar: op een tweede blad zou het kind ze missen.
  - Verhaaltjes, *Welke manier?* en andere soorten zonder vaste stappen: eerst het gewone blad, dan het geheugensteuntje, dan dicht.
  - Bij *Hoe laat is het dan?* is er naast de grote klok geen plaats voor de leerstof in het kleinste venster, zoals vroeger. `F1` toont ze.

## Fase 4: gebouwd (1.55.0)
- *Speel* bij de 5 lessen van *Slim × en : (splitsen)*, met `S`. Een onderwerp doet mee met `Onderwerp.les_speel`.
- Kleine keuzes:
  - `↑` en `↓` maken het gekozen getal groter of kleiner, `←` en `→` kiezen een ander getal; `PgUp` en `PgDn` gaan 10 stappen ver. Elk getal heeft ook een pijltje om op te klikken.
  - Het kind typt geen getal: zo kan het nooit een som maken die niet uitkomt.
  - Bij drie getallen veranderen de 2 die samen rond zijn, altijd samen.
  - Bovenaan staat één ding om te zoeken. Er is geen antwoord en geen controle.
  - *Kijk* en *Probeer* houden hun eigen getallen: anders verklapt *Speel* een gat.

## Speel bij de andere 11: gebouwd (1.57.0)
- Kleine keuzes:
  - Elk getal dat in de vraag telt, kan veranderen. Bij een breuk zijn de teller en de noemer elk een getal. Een woord kan ook: *drievoud*, *zeshoek*, *maart*.
  - De getallen blijven in de grenzen van het leerjaar, en elke uitkomst is een getal dat ook in een oefening kan komen.
  - Wat blijft staan als een ander getal verandert, hoort bij de les: bij *naar de kaart* blijft de weg in het echt, bij *hoe snel* de afstand, bij *zoek het hele getal* het deel.
  - Een breuk staat altijd in haar eenvoudigste vorm (behalve bij *zelfde noemer*): anders staat er iets anders dan het kind koos.
  - Een voorwerp verandert niet mee met de prijs: de prijs blijft er een die bij dat voorwerp past.
  - Een les met een tekening houdt haar tekening: een getal dat er niet in past, wordt overgeslagen.

## Kijk en Probeer voor de andere 11: gebouwd (1.50.0)
- Kleine keuzes:
  - Hoogstens 9 lessen per onderwerp: soorten die op elkaar lijken, delen een les en wisselen af (bij *Formules* bv. balk, kubus en cilinder).
  - Verhaaltjes en *Welke manier?* hebben geen les: daar zijn geen vaste stappen.
  - Een gat aanvaardt elke juiste schrijfwijze. Een breuk die nog eenvoudiger kan, krijgt een zachte melding, geen fout.
  - Een latere regel toont een *?* voor een getal dat het kind nog zoekt.
- **Tekeningen** (ontworpen met Claude Design): meeuwen, chocoladereep, urentrein, knippen en schuiven. Ze volgen de getallen van het voorbeeld. Een driehoek
  krijgt altijd een even hoogte: alleen dan klapt de punt open tot hele tegels.
- **De andere 8 tekeningen** (1.51.0): kikker, staven, balk, batterij, prijskaartje, muur, 2 linialen en harmonica. Elk getal licht op, samen met zijn deel van de
  tekening (idee van de ontwikkelaar), en waar de beweging zelf de wiskunde is, komen er 2 of 3 beelden na elkaar. Een parallellogram heeft altijd een schuine
  kant van 5: alleen dan klopt de tekening van de denkfout.
- Zonder tekening: aftrekken van breuken, een duur binnen één uur of vanaf een vol uur, 1 % en 5 % korting, een schaal boven 1 : 2000, en alle andere lessen.

## Fase 5 ("actie" voor alles op 25/12/2026, met de 5 aanbevelingen)
De ontwikkelaar (25/12): toont de leerstof wat bij de oefening van nu hoort, of nog het algemene van de hele reeks?

### Nagekeken in de code (1.60.0)
| Onderwerpen | Wat staat er naast de vraag? |
|---|---|
| 12 (Wiskunde) | Een voorbeeld van deze soort vraag, dat vervaagt. Klaar. |
| 39 | Het blad, met het stuk van deze soort vraag (of deze stap) in het licht. *Zinsdelen* en *Woordsoorten* horen hierbij: ze volgen de stap. |
| 41 | Bij elke vraag hetzelfde stuk in het licht. |
| 34 (Frans) | Dicht, want ze verklapt het antwoord. |

Die 41 zijn niet allemaal fout:

| Hoeveel | Wat is er? | Welke? |
|---|---|---|
| 25 | **Goed zo:** één korte regel past bij elke vraag | bv. *Afronden*, *Staartdeling*, *Ce, cet, cette, ces* |
| 3 | **Het verkeerde stuk** licht op | *Getallenlijn* (3 of 4 op de 10 vragen gaan over vergelijken en ordenen), *Sorteren en logica* (1 op de 3 is redeneren), *Kans* (de kans als breuk en het experiment) |
| 1 | **Het blad zegt er niets over** | *Breuken herkennen*: breuken op een getallenas, groter dan 1, als deling, het geheel zoeken |
| 4 | **Te veel** soorten in één stuk | *Deelbaarheid*, *Hoeken*, *Schatkaart*, *Procent, breuk en kommagetal* |
| 8 | **Alle regels** tegelijk in het licht (10 tot 19 regels) | Spelling: *Meervoud*, *Verkleinwoord*, *Open en gesloten lettergreep*, *d/t, b/p, ch/g*, *ei/ij, au/ou*, *De doffe klank*, *Trema, apostrof, koppelteken*, *Leenwoorden* |

### Het probleem bij Spelling: de juiste regel verklapt het antwoord
Bij *naam → ?* de regel *Na m: -pje* laten oplichten, is het antwoord geven. De regel kiezen **is** daar de oefening. Bij Wiskunde is dat niet zo.

Voorstel: de juiste regel licht pas op **na een tip, na een eerste fout en na het nakijken**. Daarvoor staan alle regels er even helder. *Woordsoorten* doet dat al bij
vrij kleuren. Elke vraag van Spelling bewaart nu al welke regel ze oefent.

### 5a: gebouwd (1.61.1)
- Kleine keuze, anders dan het voorstel: bij *ei/ij*, *d/t, b/p, ch/g*, *De doffe klank*, *Open en gesloten lettergreep* en *Leenwoorden* licht de regel pas op **na het
  nakijken**, niet na een tip of een fout. Daar is de regel zelf al het antwoord, en een tip geeft nooit het antwoord.
- *Breuken herkennen*: één nieuw stuk *Wat een breuk nog zegt*, met één regel per soort vraag.
- Gevonden door de nieuwe test: bij Frans, *Bijvoeglijk naamwoord*, wees de plaats (vóór of ná) naar een kopje dat niet bestond.

### 5b: gebouwd (1.62.0)
- *Kijk*: het woord, wat je eraan ziet of hoort, de regel, het juiste woord. *Probeer*: het kind kiest de regel en schrijft het woord.
- Het eerste woord bij *Probeer* is dat van *Kijk*. Daarna komen de regels door elkaar: anders weet het kind al welke regel past.
- Bij *Probeer* hoeft het kind een trema niet te typen: het ziet hem daarna staan.
- Het blad van zo'n onderwerp staat niet nog eens in het menu *Leerstof* (hoogstens 10 items), maar onder *Alles op 1 blad*.
- Voor een volgend onderwerp: `les_met_regels`, een tabel met wat je aan het woord ziet (`kern/taal/spelling_les.py`), `les` en `steun`.

### 5c: eerste deel gebouwd (1.63.0)
- *Afronden*, *× en : met 10, 100, 1000*, *Breuken herkennen* (het geheel, meer dan 1, breuk als deling), *Vereenvoudigen*, *Breuken vergelijken*,
  *Breuk en kommagetal*, *Procent, breuk en kommagetal*. De regels staan in `kern/wiskunde/les_regels.py`.
- Wat je op een tekening afleest (een balk, een getallenlijn), krijgt geen uitwerking in regels: daar staat het gewone blad, dan het geheugensteuntje, dan dicht.
- Geen *Speel*: dat kan later.

### 5c: tweede deel gebouwd (1.64.0)
- *Plaatswaarde*, *Getallenkennis*, *Deelbaarheid*, *Getallenlijn* (`les_getallen.py`), *Tafels*, *Verhoudingen* en de 4 van *Cijferen* (`les_bewerkingen.py`).
- Een voorbeeld heeft hoogstens 7 regels. Bij *Cijferen* zijn de getallen in een voorbeeld daarom kleiner dan in de oefening (`les_parameters`).
- Het voorbeeld naast een vraag heeft dezelfde vorm als de vraag (`les_vorm`). "Verklapt het antwoord niet" gaat voor.
- Geen regels, wel een geheugensteuntje: de spin, *som/product*, het verhaaltje bij de tafels, de Foutenjager en wat je op een tekening afleest.
- Bij *Cijferen* neemt het rooster veel plaats in: de leerstof staat er alleen op een groot scherm onder de vraag.

### 5d: eerste deel gebouwd (1.65.0)
- *Open en gesloten lettergreep*, *Eindletters*, *Doffe klank*, *Trema, apostrof, koppelteken*, *Leenwoorden*. De tabel staat in `kern/taal/spelling_les.py`.
- Bij *Eindletters* maakt het kind het woord eerst langer (*twee honden*) en kiest dan de letter die het hoort.
- Er staan hoogstens 7 regels om uit te kiezen. Woorden zonder regel (*pech*, *chaos*) hebben geen les, alleen het geheugensteuntje.
- *ei/ij, au/ou* hoort bij vorm E (5f). *Hoofdletters en leestekens* werkt met zinnen: dat komt bij vorm D (5e).

### 5d: tweede deel gebouwd (1.66.0)
- *Tegenwoordige tijd*, *Verleden tijd: zwak*, *Voltooid deelwoord*, *Zet in de verleden tijd* (`kern/taal/werkwoord_les.py`) en *Alle tijden* (`alle_tijden.py`).
- De regels van een voorbeeld zijn de stappen van het denkschema, zodat *Kijk* en de oefening hetzelfde zeggen. Dezelfde bouwstenen passen bij Frans.
- Het blad is een tabel: de tweede stap is daarom een eigen, kort blad (`Onderwerp.blad_kort`).
- *Sterke werkwoorden* hoort bij vorm E (5f). *Bijzondere vormen* werkt met kaartjes, zoals Frans: dat komt samen met Frans.

### 5d: derde deel gebouwd (1.68.0)
- 16 onderwerpen van Frans (`kern/frans/lessen.py`) en *Bijzondere vormen* (`kern/taal/bijzondere_les.py`), samen op `kern/kaart_les.py`.
- De stappen komen uit het kaartje: het juiste antwoord of de code van een denkfout zegt welke regel erbij hoort. Een test bewaakt dat 2 kaartjes met
  dezelfde stappen nooit een ander antwoord hebben. Een nieuw kaartje heeft dus vanzelf zijn les.
- *Een gesprekje* heeft geen regel: alleen een geheugensteuntje. *Zinnen bouwen* en *Korte teksten* komen bij vorm D (5e).
- Op *Moeilijk* staan het geheugensteuntje en de meldingen in het Frans; `F4` toont het Nederlands. *Kijk* en *Probeer* leggen uit in het Nederlands.

### 5e: eerste deel gebouwd (1.69.0), vorm D
- `kern/taal/zinnen_les.py`: Zinsdelen, Soorten zinnen, Zin bouwen, Zinnen verbinden, Taaldossier, Woordsoorten, Woorden maken, Alfabet en woordenboek, en
  Hoofdletters en leestekens. Frans *Zinnen bouwen* in `kern/frans/lessen.py`.
- Eén zin wordt helemaal uitgewerkt, met hoogstens 4 stappen. Een zin met 2 persoonsvormen en een lange Franse zin passen niet: alleen een geheugensteuntje.
- *Tekst ordenen en verbeteren* heeft geen regel met stappen: alleen een geheugensteuntje.
- *Teksten lezen*, *Tekstsoorten* en Frans *Korte teksten* blijven zoals ze zijn: daar staat de tekst naast de vraag, en niet het blad.

### 5e: tweede deel gebouwd (1.70.0), vorm C en vraagstukken
- `kern/beeld_les.py` en 4 bestanden in `kern/wiskunde/`: 12 onderwerpen met een beeld, en *Oplossen*, *Speurneus* en *Schatten en controleren*.
- Het beeld is de tekening van de vraag zelf, naast de stappen. Er was geen nieuwe tekening nodig.
- *Oplossen* en *Speurneus*: alleen verhalen met hoogstens een paar stappen, en geen uitkomst in uren en minuten.
- Alleen een geheugensteuntje, geen les: *Ontvouwing*, *Symmetrieassen*, *Referentiematen*, *Eenheid kiezen*, *Waarom?* bij breuken, en de korte schatvragen.
- *Meten in het echt* had geen plaats in Leerstof: nu wel, bij *Meten*.

### 5f: gebouwd (1.71.0), vorm E
- `kern/onthouden_les.py`: *ei/ij, au/ou*, *Sterke werkwoorden*, *Synoniemen en tegenstellingen*, *Uitdrukkingen en spreekwoorden*.
- Kijken = *Kijk*, bedekken en zelf zeggen = *Probeer*, nakijken doet het programma. Zo blijft er één manier van werken, zonder nieuw scherm.
- 4 dingen per rijtje. Meer past niet met de keuzes eronder.
- *Taal en mensen* heeft geen les: dat zijn situaties om te begrijpen, geen rijtjes. *Overkoepelend woord* en *Letterlijk of figuurlijk* ook niet.

### 5 vormen
| Vorm | Onderwerpen | Hoe vervaagt ze? | Kijk en Probeer |
|---|---|---|---|
| **A. Rekenen in stappen** (bv. *Afronden*, *Cijferen*, *Tafels*) | 17 | zoals nu: voorbeeld, met gaten, geheugensteun, dicht | zoals nu |
| **B. Regel met voorbeelden** (Spelling, Werkwoorden, Frans) | 33 | alle regels met voorbeeld, dan alleen de regels, dan de vraag die je jezelf stelt, dan dicht | een woord krijgt zijn regel, stap per stap; dan kiest het kind zelf de regel en schrijft het woord |
| **C. Beeld** (*Hoeken*, *Schatkaart*, *Klok*, *Grafieken*) | 12 | de tekening met uitleg, dan zonder uitleg, dan de geheugensteun, dan dicht | de tekening wordt stap per stap uitgelegd; dan duidt het kind zelf aan |
| **D. Stappenplan** (*Zinsdelen*, *Vraagstukken*, *Teksten*) | 11 | elke stap met zijn proef, dan alleen de namen van de stappen, dan dicht | één zin of verhaal helemaal uitgewerkt; dan vult het kind een stap aan |
| **E. Onthouden** (*Sterke werkwoorden*, *ei/ij*, *Uitdrukkingen*) | 7 | niet: dit leer je door te herhalen | kijken, bedekken, zelf zeggen, nakijken |

Voorbeeld van B bij *Verkleinwoord*:

| Stap | In het vak Leerstof |
|---|---|
| 1. Open | *Na m: -pje. naam → naampje, helm → helmpje* (en de andere regels) |
| 2. Alleen de regels | *Na m: -pje* (en de andere regels) |
| 3. Geheugensteun | *Welke klank hoor je op het einde? Is de klinker ervoor kort of lang?* |
| 4. Dicht | `[F1] toon de leerstof` |

- Bij B telt de stap **per regel** (de verdubbeling, de *-pje*), niet per woord. Zo ziet de leraar later ook welke regel nog lastig is.
- Stap 1 toont nooit het woord van de vraag zelf als voorbeeld.
- De rest blijft: 2 keer juist = dichter, 2 fouten = opener, spieken mag altijd, *altijd open* bij *Weergave*, toetsen zonder leerstof.
- Geen migratie: elk antwoord kan soort, stap en spieken al bewaren.

### Fasen
| Fase | Wat | Waarom daar |
|---|---|---|
| **5a** | **Het juiste stuk:** de 3 verkeerde stukken, het ontbrekende bij *Breuken herkennen*, de 4 te grote stukken, en bij Spelling de juiste regel na een tip of fout | klein, en het kind heeft er meteen iets aan |
| **5b** | **Proef met vorm B:** vervagen, *Kijk* en *Probeer* bij *Verkleinwoord* en *Meervoud*. Dan stoppen | de grootste groep; eerst zien of het werkt |
| **5c** | Vorm A bij de andere 17 van Wiskunde | bekende vorm; eerst hun uitwerking in stappen schrijven |
| **5d** | Vorm B bij de rest van Taal, dan bij Frans | na wat we uit 5b leren |
| **5e** | Vorm C en D | elk onderwerp vraagt eigen werk; tekeningen misschien met Claude Design |
| **5f** | Vorm E | klein; mag ook vroeger |

*Speel* hoort hier niet bij: dat past alleen bij getallen. Voor A kan het later.

Test bij 5a: voor elke soort vraag bestaat er een stuk op het blad dat over die soort gaat, en een regel van Spelling licht nooit op vóór een tip, een fout of het nakijken.

### Beslist (de ontwikkelaar, 25/12: akkoord met alle aanbevelingen)
1. **Wanneer licht bij Spelling de juiste regel op?** Aanbeveling: na een tip, na een eerste fout en na het nakijken.
2. **Eerst 5a, dan de proef 5b met *Verkleinwoord* en *Meervoud*?** Aanbeveling: ja, en na 5b stoppen om te kijken wat het testkind ermee doet.
3. **Vervaagt vorm E niet?** Aanbeveling: nee, ze blijft zoals ze is. De herhaalvragen doen daar het werk.
4. **Frans dat nu dicht is (34), blijft dicht?** Aanbeveling: ja.
5. **Bij Frans op Moeilijk: de geheugensteun in het Frans, met `F4` voor Nederlands?** Aanbeveling: ja, zoals bij de tips.

## Fasen (pas na de keuzes en "actie"; volgorde van 24/12)
1. ✔ **Kijk en Probeer** in het menu, eerst bij *Slim × en : (splitsen)*, dan bij de andere 11 onderwerpen van Wiskunde.
2. ✔ **Vervagen, als proef:** bij *Slim × en : (splitsen)*. Het testkind gebruikt het een week.
3. ✔ **Vervagen** bij de andere 11 (1.54.0).
4. ✔ **Speel**, eerst voor *Slim × en : (splitsen)* (1.55.0), dan de andere 11 (1.57.0).
5. **De rest van Wiskunde, Taal en Frans:** zie *Fase 5*.

Na elke fase: stoppen, en kijken wat het testkind ermee doet.
