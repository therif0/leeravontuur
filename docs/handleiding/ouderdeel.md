# Ouder/leraar

**Waar:** "Wie ben jij?" → **Ouder/leraar** (of start met `--ouder`) · [← terug naar de inhoud](README.md)

Hier volgt de ouder de vooruitgang op en stelt de kinderen in. Het deel ouder/leraar is beveiligd met een
**wachtwoord** en sluit vanzelf na **10 minuten zonder toets**.

## Het wachtwoord

De eerste keer kies je een wachtwoord (minstens 4 tekens, twee keer typen); bij een nieuwe installatie gebeurt dat
meteen bij [de eerste start](README.md#de-eerste-start). Stelde je die uit met `Esc`, dan komt ze terug zodra je ouder/leraar opent. Daarna vraagt het programma het telkens;
na 3 keer fout stopt het. Het wachtwoord wordt veilig bewaard (niet als gewone tekst).

![Het wachtwoord](beelden/ouder-wachtwoord.svg)

Vergeten? Als beheerder van de computer wis je het zelf met het startvenster: zie [Problemen oplossen](problemen-oplossen.md#het-wachtwoord-van-het-deel-ouderleraar-vergeten).
Lukt dat niet, start het programma dan met `python3 leeravontuur.py --wachtwoord-vergeten`. Het toont een **vraagcode**
(`HV-…`). Mail die naar **hallo@zevenmijl.be**; je krijgt een **ontgrendelcode** terug (`HO1-…`). Start opnieuw met
`--wachtwoord-vergeten` (de vraagcode blijft dezelfde) en plak de ontgrendelcode: het wachtwoord wordt gewist, de
gegevens van de kinderen blijven bewaard. De volgende keer kies je een nieuw. Zo kan een kind het wachtwoord niet zelf
wissen; een ontgrendelcode werkt maar één keer.

![Het deel ouder/leraar](beelden/ouder-menu.svg)

| Keuze | Wat het doet |
|---|---|
| **1. Rapporten** | De vooruitgang per kind en per periode, een kalender, het gebruik en exporteren. |
| **2. Antwoorden** | Elke vraag en wat het kind antwoordde, de nieuwste eerst; een vraag in de herhaalbak leggen. |
| **3. Kinderen** | Per kind: naam, leerjaar, weergave, timer, pincode, Stoppen op slot, Gemengd oefenen, de winkelstraf, exporteren of wissen. |
| **4. Punten** | Het puntenlogboek en bonuspunten geven. |
| **5. Wachtwoord en pin** | Het ouderwachtwoord wijzigen, of de pin van ouder/leraar kiezen (die opent Stoppen op slot). |
| **6. Opmerkingen (n)** | Wat er met [F12](zeg-het-ons.md) gemeld werd, met waar het kind was en de vraag. |
| **7. Eigen inhoud** | Een eigen Frans tekstje om van buiten te leren, per kind. |
| **8. Teksten (n te lezen)** | Lezen wat het kind zelf schreef, en er iets bij schrijven. |
| **9. Afdrukken** | Een [blad op papier](#afdrukken) maken, met een antwoordblad. |
| **0. Sluiten** | Terug naar "Wie ben jij?". |

Stonden er fouten in het foutenlogboek, dan meldt het deel ouder/leraar dat onderaan (zie
[Problemen oplossen](problemen-oplossen.md#het-foutenlogboek)).

## Rapporten

Kies een kind en een periode, of onderaan **Toetsen**: de resultaten van elke toets, met wat er gebeurde, om te
verbeteren, vrij te geven of te exporteren (zie [Toetsen](startargumenten.md#toetsen---toets-en---toetsid)). Bovenaan elk rapport staat **wat het kind zegt en wat het programma meet** (de laatste
60 dagen): per domein wat het kind moeilijk vindt (bij de eerste start), naast wat het programma meet (*beheerst*,
*bijna*, *oefenen*, of *nog niet bekend* bij te weinig antwoorden; met *(instaptoets)* als het programma het voorlopig
uit de instaptoets haalt), met een korte duiding: *kan meer dan het denkt*,
*hier helpt oefenen*, of *zegt niets, maar loopt vast* (een blinde vlek). Daaronder staan de **voorstellen** van het
programma voor het [leerjaar en het niveau](#leerjaar-en-niveau).

![Welke periode?](beelden/ouder-periode.svg)

Vandaag, deze week, deze maand, de laatste 30 dagen, dit schooljaar (vanaf 1 september), of **Zelf kiezen**: typ
een begin- en einddatum in het vak `../../....` (alleen de cijfers, bv. `24102026`), of kies een dag in de kalender
eronder (pijltjes, PgUp/PgDn of een klik). De dagen waarop geoefend werd, zijn gekleurd.

![Een rapport](beelden/ouder-rapport.svg)

Het rapport (scrollen met `↑` `↓`):
- **Samenvatting**: hoeveel vragen, hoeveel juist, op hoeveel dagen, de actieve tijd en de tijd per vraag.
- **Per dag**: vragen en % juist, met een balkje.
- **Per onderwerp** (per vak en domein): hoeveel vragen, % juist en de status (nog niet gezien, bezig, beheerst:
  minstens 10 vragen en 80 % van de laatste 20 juist).
- **Meest gemaakte denkfouten**: welke typische fouten het vaakst voorkwamen (zie bij de onderwerpen in deel 1 tot 3 wat ze
  betekenen).
- **Laatste fouten**: de vraag, wat het kind schreef en het juiste antwoord.

![Het rapport per dag](beelden/ouder-rapport-onderwerpen.svg)

**Kalender** (`K`): per maand de dagen waarop geoefend werd, met hoeveel vragen en % juist. `←` `→` = vorige of
volgende maand.

![De kalender](beelden/ouder-kalender.svg)

**Exporteren** (`E`): het rapport als tekstbestand (`.txt`) en alle antwoorden van die periode als `.csv` (opent in
Excel of LibreOffice Calc). Ze komen in de map **Documenten/Zevenmijl** (of `Documents/Zevenmijl`).

![Een rapport exporteren](beelden/ouder-export.svg)

**Gebruik** (`G`): blijft het kind oefenen? De laatste 30 dagen: op hoeveel dagen, hoe vaak en hoelang het het programma
gebruikte, en welke onderwerpen het opende. Een stilte van meer dan 5 minuten telt niet mee in de tijd.

![Het gebruik](beelden/ouder-gebruik.svg)

Het programma houdt dat zelf bij in een **gebruikslog** op deze computer, zonder namen, antwoorden of scores. Er wordt niets
verstuurd. Wil je het delen met Solve It Now, dan bewaart `B` een kopie in Documenten/Zevenmijl, die je zelf mailt. Ze
gaat over alle kinderen op de computer.

## Antwoorden

Kies een kind: de laatste 50 antwoorden, de nieuwste eerst, met de datum, ✔ of ✘, het onderwerp, de vraag, wat het
kind typte en (bij een fout) het juiste antwoord. Scrollen met `↑` `↓`, `PgUp` `PgDn` of het scrollwiel.

![De laatste antwoorden](beelden/ouder-antwoorden.svg)

- `Enter` (of een klik): de **details** van dat antwoord: het niveau, de vorm (reeks, vrij …), het klad, de tijd, of
  er een tip of de spiekbrief gebruikt werd en welke denkfout het programma herkende.
- `H`: die vraag **in de herhaalbak** leggen: morgen komt bij [Herhalen](herhalen.md) een gelijkaardige vraag terug
  (met nieuwe getallen of woorden). Handig als het kind een vraag juist had maar je twijfelt of het echt zit.

## Kinderen

Kies een kind. Met `↑` `↓` en Enter wijzig je een instelling:

![De instellingen van een kind](beelden/ouder-kind.svg)

| Instelling | Wat het doet |
|---|---|
| **Naam** | De naam wijzigen (twee kinderen mogen niet dezelfde naam hebben). |
| **Leerjaar en niveau** | Het leerjaar van het kind en per vak, het niveau per domein, en de voorstellen van het programma. Zie [hieronder](#leerjaar-en-niveau). |
| **Weergave** | Eenvoudige tekens, muis, typrichting, avatar, animaties, klokvenster, plaatswaarden bij cijferen, of het kind zijn tijd ziet, en of de leerstof naast een vraag mag dichtgaan. Zie [Weergave](opties.md). |
| **Weergave › Timer zichtbaar voor het kind** | ja / nee. Nee: het kind ziet geen seconden en bij [Snelrekenen](snelrekenen.md) alleen "20 sommen" zonder klok. De tijd staat wel in het rapport. |
| **Aanpassingen bij een toets** | Meer tijd, in delen met een pauze, een spelfout telt niet (jij beslist bij *bijna juist*), meer lucht in teksten, en 2 vinkjes voor het verslag (voorgelezen, rekenmachine). Elke toets neemt ze over. We bewaren alleen de maatregel, nooit de reden. |
| **Pincode bij het starten** | Een pincode van 4 cijfers die het kind moet typen als het zijn naam kiest (zodat een broer of zus niet in zijn account oefent). Ook: een nieuwe pincode of de pincode weghalen. |
| **Stoppen op slot** | ja / nee. Ja: bij de volgende start opent Zevenmijl meteen bij dit kind, en **Stoppen** kan alleen met de **pin van ouder/leraar**. Voor een klas of als het kind niet zomaar mag stoppen. De eerste keer kies je een pin voor ouder/leraar (4 cijfers). |
| **Gemengd oefenen** | Wie de thema's van [Gemengd oefenen](herhalen.md#gemengd-oefenen) kiest: *het kind* (standaard), *vast* (altijd de thema's die jij aanvinkt) of *één keer* (alleen de volgende reeks). |
| **Dagdoel en winkel** | Het dagdoel (10, 20, 30, 40 minuten of uit) en wanneer de winkel open is: *altijd open*, *open na het dagdoel* of *dicht, de kast ook*. De punten tellen altijd verder. |
| **Dagdoel en winkel › Tijd in de winkel en de kast** | Hoelang de winkel en de kast samen open zijn per dag: 3, 5 (standaard), 10 of 15 minuten, of geen grens. |
| **Dagdoel en winkel › Winkel: 2x een foute som** | Wat er gebeurt als het kind bij het kopen 2 keer een foute som maakt: pakje na 10 juiste antwoorden, pakje na 15 minuten oefenen, 5 punten verzendkosten of geen straf. Zie [de winkel](avatar-en-winkel.md#kopen-eerst-even-rekenen). |
| **Gegevens exporteren** | Alle antwoorden ooit, als `.csv` en `.json` (in Documenten/Zevenmijl). |
| **Alles van dit kind wissen** | Het account, de instellingen, alle antwoorden en opmerkingen, en zijn regels in het gebruikslog, ook in de reservekopieën. Rapporten die je zelf bewaarde en het werk in een gedeelde toetsmap blijven staan. Typ ter controle de naam van het kind. Dit kan niet ongedaan gemaakt worden: exporteer eerst. |

**Voor een klas** (onderaan de lijst met kinderen) zet voor alle kinderen samen de *klasstand* aan of uit: de avatar blijft, maar de winkel en de
kast zijn dicht en er beweegt niets. Daarna kan je per kind nog iets veranderen. Komt er later een kind bij, kies het dan nog eens.
Zag de klas iets nog niet, of intussen wel? Kies *Nog niet geleerd* of *Nu wel geleerd* en vink de onderwerpen aan: het
geldt meteen voor alle kinderen. Wat je niet aanvinkt, blijft per kind zoals het was.

Een nieuw kind maak je bij "Wie ben jij?" → **+ Nieuw kind**.

### Leerjaar en niveau

![Leerjaar en niveau](beelden/ouder-leerjaar.svg)

- **Leerjaar (alle vakken):** 3de leerjaar … 2de middelbaar. Alle [niveaus](README.md#niveaus-makkelijk-tot-heel-moeilijk)
  schuiven mee. Doe dit bij het begin van een nieuw schooljaar.
- **Leerjaar per vak:** bv. Wiskunde in het 6de en Taal in het 5de. *Zoals het kind* = het leerjaar hierboven.
- **Niveau per domein:** dat niveau staat klaar bij *Hoe moeilijk?*. Het kind kan nog altijd zelf kiezen.
- **Nog niet geleerd in de klas:** vink per vak de onderwerpen aan die de klas nog niet zag. Het programma vraagt ze dan niet
  bij Voor jou, Herhalen of de instaptoets; het menu blijft open. Ook wat het kind zelf aanvinkte, staat hier,
  en in het rapport, met de datum. Voor alle kinderen samen: Kinderen › *Voor een klas*.
- **De voorstellen (→):** het programma stelt een niveau hoger voor na minstens 20 antwoorden met meer dan 90 % juist, en
  een niveau lager bij minder dan 50 %. Een leerjaar hoger (of lager) stelt het voor als minstens 2/3 van de gemeten
  domeinen van een vak beheerst zijn (of nog oefenen vragen), op het leerjaar van nu. `Enter` past een voorstel aan;
  **er verandert nooit iets vanzelf**.

Verander je een leerjaar, dan staan de klaargezette niveaus weer op Normaal: ze waren gekozen tegenover het oude leerjaar.

## Punten

Het **puntenlogboek**: elk punt dat het kind kreeg of uitgaf, met de datum en de reden (juist antwoord, 5 juist op
rij, record, gekocht …). Met `B` geef je **bonuspunten** (een aantal en een reden, bv. "goed rapport").

![Het puntenlogboek](beelden/ouder-punten.svg)

## Wachtwoord en pin

- **Wachtwoord wijzigen**: eerst het huidige, dan twee keer het nieuwe.
- **Pin kiezen**: 4 cijfers (twee keer typen). Staat Stoppen op slot, dan typt de ouder of leraar deze pin
  om het kind te laten stoppen. Ze is niet hetzelfde als het wachtwoord van ouder/leraar, zodat je ze in de klas kan gebruiken
  zonder het deel ouder/leraar te openen.

## Opmerkingen

Wat het kind of de ouder met [F12](zeg-het-ons.md) liet weten, de nieuwste eerst, met de naam, de datum, waar het was en
bij welke vraag. Bij *Er klopt iets niet* staat er ook hoe het programma rekent. Er wordt niets vanzelf verstuurd: jij beslist.

Met **V** maak je van alle nieuwe opmerkingen één **pakje**: `zevenmijl-melding-<datum>.zip` in Documenten/Zevenmijl. Per
opmerking zitten er een tekst en een afdruk van het scherm in (een `.svg`: ze opent in je browser). De namen van de
kinderen gaan niet mee: er staat overal *het kind*. De map gaat open (op Windows is het pakje al aangeduid); sleep het pakje in een mail naar wie het programma
maakt. De mail naar **hallo@zevenmijl.be** gaat ook open, als je computer een mailprogramma heeft. Kijk ze na en druk zelf op Verzenden.
**Opzijzetten** = niet versturen.
Een verstuurde of opzijgezette opmerking blijft in de lijst staan, maar gaat niet opnieuw mee.

![Opmerkingen](beelden/ouder-opmerkingen.svg)

## Eigen inhoud

Kies een kind en typ een **titel** en een **tekst** (een versje, een dialoog uit de les, "Je me présente" …):
hoogstens 7 regels van 40 tekens. Typ of plak de tekst; accenten (é, è, ç, ê …) mogen. Alles leegmaken en bewaren
haalt de eigen tekst weg. Het kind vindt de tekst in Frans → Van buiten leren → **Mijn eigen tekst** en leert hem
stap voor stap van buiten. Zie [Van buiten leren](frans/van-buiten.md#mijn-eigen-tekst).

## Teksten

Bij Taal → Begrijpend lezen → [Zelf schrijven](taal/lezen.md#zelf-schrijven) schrijft het kind een eigen tekst. Hier lees je wat het inleverde; wat je
nog niet las, staat bovenaan. Onder de tekst staat wat het kind zelf aanvinkte.

![Een tekst lezen](beelden/ouder-tekst.svg)

`G` = gelezen: schrijf er iets bij (hoogstens 4 regels, leeg mag ook) en bewaar met `F2`. Begin met iets wat goed is, en geef dan hoogstens één tip.
Het kind ziet je opmerking bij zijn tekst en krijgt 50 punten, één keer per opdracht. Het kan de tekst daarna verbeteren en opnieuw inleveren.

**Zelf schrijven uitzetten:** kies het kind en dan onderaan **Zelf schrijven** (aan of uit), of kies **Voor alle kinderen**. Staat het uit, dan ziet het
kind het niet in het menu en niet in de Leerstof. De teksten blijven bewaard.

![De teksten van een kind](beelden/ouder-teksten.svg)

## Afdrukken
Een reeks op A4, om zonder computer te oefenen. Alleen achter het wachtwoord, want er hoort een antwoordblad bij.

| Keuze | Wat je krijgt |
|---|---|
| **Wiskunde, Taal, Frans** | Kies een domein, dan een onderwerp of *Gemengd*. |
| **Wiskunde, Taal of Frans, gemengd** | Het hele vak door elkaar. |
| **Wat een kind moeilijk vindt** | Hoogstens 3 onderwerpen waar het kind bij de laatste 20 vragen minder dan 8 op de 10 juist had. |
| **De noodmap** | Bladen voor 5 dagen, voor als de computers uitvallen. Zie hieronder. |
| **Een blad opnieuw** | Kies een blad dat je al maakte, of typ de code bovenaan een blad: je krijgt precies dezelfde vragen. Letters, voorbeeld en antwoordblad kies je opnieuw. |

Daarna kies je het leerjaar, hoe moeilijk, het aantal vragen (10, 15, 20 of 30), gewone of grote letters, een voorbeeld bij elk onderwerp, en het
antwoordblad: *met alle stappen*, *alleen de antwoorden* of *geen*. Het antwoordblad begint altijd op een nieuwe bladzijde.

**Verfijnen:** bij sommige onderwerpen kies je ook wat er precies op het blad komt. Bestaat een keuze niet in dit leerjaar, dan zie je ze niet.

| Onderwerp | Wat je kiest |
|---|---|
| **Tafels** | welke tafels (een of meer), maal of delen |
| **Optellen en aftrekken** | plus of min, tot 100 of tot 1000, met of zonder brug |
| **De klok** | hele uren, ook halve uren, ook kwartieren of per 5 minuten; aflezen, wijzers tekenen of in woorden |
| **Cijferen** | zonder of met komma; bij de staartdeling zonder rest, met rest of met komma |
| **Teksten lezen** | welke tekst |
| **Franse woordenschat** | naar het Nederlands of naar het Frans |

**Korte sommen:** bij *Tafels* en *Optellen en aftrekken* kan het aantal vragen ook 50 of 100 zijn. Ze staan naast elkaar, en het antwoordblad toont enkel de antwoorden.
Zijn er minder verschillende sommen (de tafel van 7), dan zegt het programma hoeveel er wel op het blad staan.

**De kop** heeft een plaats voor het logo van de school en lijnen voor naam, voornaam, datum en klas. De code staat rechts. Klik op het scherm op de code, of druk op `C`,
om ze te kopiëren.

**Het logo van de school:** zet 1 afbeelding in de map *Logo* (in Documenten/Zevenmijl). Ze staat dan op elk blad. De naam van het bestand maakt niet uit. Het moet een png
of jpg zijn, minstens 480 beeldpunten breed of 240 hoog, en hoogstens 1 MB. Een witte achtergrond kopieert het best. *Afdrukken* zegt of het logo goed is, en uit
welke map het komt: stond het al in de map van vroeger (Documenten/Leeravontuur), dan blijft het gewoon werken. Zonder logo blijft
er een leeg vak, bijvoorbeeld voor een stempel.

Het blad opent in de browser. Druk het daar af (Ctrl+P), of kies *Opslaan als pdf*. Het bestand blijft staan in Documenten/Zevenmijl/Afdrukken. Gaat er
geen browser open, dan toont het programma waar het bestand staat. Je mag een blad vrij kopiëren.

**Tekeningen:** klokken, getallenlijnen, breukbalken, roosters, kaarten, hoeken, figuren en grafieken staan getekend op het blad. Soms tekent het kind zelf: de wijzers, een pijltje, of het arceert een balk. Bij *Oppervlakte en omtrek* is 1 vakje echt 1 cm²: druk af op 100 %.

**Wat niet kan:** wat pas zin heeft op een scherm. *Snel gemengd*, *Uit het
geheugen* en *Van buiten leren* kunnen alleen op het scherm.

**De noodmap:** vallen de computers uit, dan kan je ook niets meer afdrukken. Maak de map dus nu, en druk ze af. Kies het leerjaar en Enter op *Maak de noodmap*.

| Keuze | Wat ze doet |
|---|---|
| **Leerstof** | Vink uit wat de klas nog niet leerde. Alles staat aan; enkel Frans staat uit in het 3de en 4de leerjaar. |
| **Hoe moeilijk**, **Letters** | Zoals bij een blad. |

Je krijgt een map *Noodmap* in Documenten/Zevenmijl, met per leerjaar 3 bestanden:
- `1 bladen.html`: van *Dag 1* tot *Dag 5* een blad Wiskunde en een blad Taal, en op dag 2 en 4 ook Frans. Geen vraag staat er 2 keer in, tenzij je bijna alles uitvinkt.
- `2 antwoorden.html`: alleen voor de leraar. Vooraan een overzicht per dag, daarna alle antwoorden met de stappen.
- `lees mij.txt`: hoe je de map gebruikt.

Het programma onthoudt je keuzes per leerjaar en toont wanneer je de map maakte. Maak je ze opnieuw, dan vervangt ze de oude. Raakt er een blad kwijt, typ dan zijn code bij
*Een blad opnieuw*. Zet de map ook op een USB-stick: elke computer met een browser kan ze openen.

**Een code werkt niet meer?** Een nieuwe versie van het programma kan andere vragen maken. Dan zegt het programma dat, en maakt het geen ander blad. Bewaar
een blad dat je later nog nodig hebt dus als pdf.

## Licentie

Bij **Licentie** zie je voor wie de sleutel is, hoelang ze geldig is en voor hoeveel kinderen. Met `S` voer je een nieuwe sleutel in: plak ze in één keer. Komt ze uit een
mail, dan mag er tekst rond staan en mag ze over meer regels lopen.
Vanaf 30 dagen voor het einde staat er een melding in het deel ouder/leraar en bij *Wie ben jij?*. Na de einddatum kan je kind nog 14 dagen oefenen. Daarna wordt er niets gewist: de rapporten blijven te bekijken.
De licentie is voor thuis. Voor een school of een bedrijf: mail naar hallo@zevenmijl.be.
