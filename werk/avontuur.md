# Avontuur: een eiland met een dagboek

**Status:** in aanbouw. Fase 1, het eiland, is gebouwd in 1.56.0 (25/12/2026, na "actie" van de ontwikkelaar); fase 2, het dorp, is in aanbouw ("actie" op 25/12). De bladzijden staan in
[avontuur-eiland.md](avontuur-eiland.md), het ontwerp van de schermen in [dagboek/](dagboek/dagboek-schermen.md). Dit is één plan uit 2 voorstellen: het
dagboek met een weetje per onderwerp, en het tegenvoorstel met het eiland (#332).

## Hervatten (na een compact: lees eerst dit)
- **Nu:** fase 2 op de branch `dorp` (bouwt op 1.74.0). De code voor meer gebieden en de grote kaart is klaar. De tekeningen maakt Claude Design (gevraagd op 25/12): 12 beelden, de
  kaart van het dorp en de grote kaart. Komen ze, zet ze dan in `inhoud/dagboek.json` (`gebieden` en `zee`). De teksten staan klaar in [dagboek/dorp.json](dagboek/dorp.json).
- **Daarna:** de tests in `tests/test_dagboek.py` (6 ervan wachten op het dorp), de woordcontrole, de schermen bekijken, CHANGELOG en versie, en pas dan een pull request.
- **Wacht op de ontwikkelaar:** de zip met de tekeningen. De oplossing van het dorp mag in deze openbare repo staan (25/12).
- **Bewijs:** `python3 -m unittest tests.test_dagboek`, `python3 werk/dagboek/dagboek_demo.py controle`, en de beelden met
  `python3 docs/tools/schermafdrukken.py dagboek`.
- **Valkuilen:** de teksten staan op 3 plaatsen (avontuur-eiland.md, `dagboek_beelden.json`, `inhoud/dagboek.json`); `controle` vergelijkt ze.

## Waarom
- De ontwikkelaar (24/12): *"We hebben niet genoeg avontuur. Het idee blijft: minder afleiding, maar toch."* Punten, badges en de winkel zijn
  beloningen. Een avontuur is iets anders: je bent ergens naar op weg, en je weet niet wat je zal vinden.
- Het testkind sprak zelf over een **eiland**, en wil uit teksten **iets nieuws leren**.

## Gekozen (de ontwikkelaar, 24/12)
- **Een eiland met een dagboek:** op het eiland ga je op ontdekking, in het dagboek staat wat je vond.
- **Eén bladzijde per oefendag, wat de score ook is.** Niet per beheerst onderwerp: dan kreeg een sterk kind bijna alles in enkele weken, en wie het
  moeilijk heeft, wachtte het langst en kreeg het minst. (Nagerekend met de regel uit `kern/herhaling.py`, met verzonnen kinderen: na 5 dagen 13 à 14
  bladzijden voor een sterk kind, 2 à 3 voor een kind dat het moeilijk heeft.)

## De regels
1. **Het avontuur begint waar de oefening stopt.** Tijdens een vraag is er niets van te zien.
2. **Niets loopt af en niets gaat verloren.** Een dag niet oefenen kost niets: het eiland wacht. Er is geen geluk mee gemoeid.
3. **Geen punten voor een bladzijde.** Het verhaal en het weetje zijn de beloning.
4. **Elk weetje is waar, heeft een bron en staat nog niet in het programma.** Het past bij de plaats op het eiland.
5. **Het eiland is geen menu.** Er komt geen hut voor Wiskunde en geen hut voor Taal.

## Zo werkt het
1. Na de **eerste** reeks van de dag komt er één bladzijde bij: een plaats, een paar regels verhaal, en iets dat echt waar is.
2. **De kaart groeit mee met de bladzijden**, dus per dag en niet per reeks. Anders ziet wie 6 reeksen op een dag doet, het hele eiland na 2 dagen.
3. Het kind kiest waar het de volgende keer naartoe gaat, uit 2 plaatsen. De andere blijft op de kaart. Er gaat dus geen verhaal verloren.
4. **Elk eiland heeft één open vraag** (*wie steekt de lamp aan?*). De aanwijzingen staan verspreid, en de laatste bladzijde geeft het antwoord.
5. **De eerste en de laatste bladzijde liggen vast, de andere niet.** Elke bladzijde ertussen moet dus kloppen in elke volgorde: ze verwijst alleen
   naar de eerste. Eén uitzondering: *Het huisje*, *De vogelrots* en *De uitkijkpost* verklappen bijna de oplossing. Je kan ze pas kiezen als er geen 2
   andere plaatsen meer over zijn.

```
╭─┤ Dagboek ├────────────────────────────────────────────────────────────────╮
│                                                                            │
│  ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~     DAG 1 · DE VUURTOREN                            │
│  ~ ~ ~   ^ ^   . ? ~ ~     Boven brandt geen vuur meer, maar de lamp is    │
│  ~ ~   ^ ^ ^ ^ . . . ~     nog warm. Op de trap ligt een dikke laag stof.  │
│  ~   . . . ^   T T   ~     Er staan maar één paar voetstappen in: die van  │
│  ~ X . .     T T T ? ~     jou.                                            │
│  ~ ~             T ~ ~                                                     │
│  ~ ~ ~     ?     ~ ~ ~     Echt waar: in Egypte stond meer dan 2.000 jaar  │
│  ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~     geleden al een vuurtoren van ongeveer 100 m.    │
│                                                                            │
│                            Volgende keer: 1. het strand  2. het bos        │
╰────────────────────────────────────────────────────────────────────────────╯
```

## Aanbevelingen (de ontwikkelaar bevestigt ze na fase 0)
1. **Wanneer telt een dag?** Zodra de eerste reeks af is, dus niet pas bij het dagdoel.
2. **Doet beheersen nog iets?** Ja, in fase 2: een heel domein onder de knie geeft een herkenningspunt op de kaart, zoals een brug.
3. **Een eindproef of een rang?** Nee. Een proef die je niet haalt, past niet in het avontuur, en een rang geeft weer het meest aan wie al sterk is.
4. **Waar staat het?** De letter **D** in het hoofdmenu, met één regel die je ook kan aanklikken. Het menu heeft al 10 keuzes.
5. **Uitzetten?** Ja, door ouder/leraar, samen met de avatar en de winkel.
6. **Voor of na de demo?** Fase 0 nu. Vraagt het testkind ernaar, dan fase 1 vóór de demo; [koers.md](../docs/koers.md) wordt dan aangepast. Anders blijft
   het geparkeerd.

## Fasen
0. **Op papier, zonder code:** het testkind tekent een eiland, en een volwassene leest een week lang na de eerste reeks van de dag één bladzijde voor
   ([avontuur-eiland.md](avontuur-eiland.md)). De tekening mag de bladzijden nog veranderen.
1. ✔ **Eén eiland in het programma** (1.56.0): 12 bladzijden, de kaart, de regel na een reeks, de keuze voor ouder/leraar. `kern/dagboek.py` (geen scherm) en
   `inhoud/dagboek.json`; bewaard zoals de badges, dus zonder migratie.
2. **Een tweede plaats** (het dorp met de foute klok; een pagina per dag, en daarna de grote kaart met toets `Z`), klaar **vóór** andere kinderen het krijgen: één eiland is na 12 oefendagen uit. Ook de
   herkenningspunten.
3. **Meer afwisseling:** vraagstukken die zich op het eiland afspelen, een leestekst als gevonden brief, het huisdier dat meegaat, een eigen zin in het
   dagboek die niemand nakijkt.

## Fase 1: gebouwd (1.56.0)
- Zoals het ontwerp. Het uitzetten staat bij *Weergave*, naast *Avatar* en *Animaties*, als een eigen keuze: een kind zonder avatar mag het dagboek houden.
- Fase 0 (op papier) is overgeslagen: de ontwikkelaar zei meteen "actie". Een tekening van het testkind kan nog altijd in een volgende plaats.
- Wacht er een bladzijde en koos het kind nog niets, dan staat er *Waar ga je nu naartoe?* in plaats van *de volgende keer*.
- Het figuurtje op de kaart is de avatar van het kind, ook als de avatar in het hoofdmenu uit staat.

## Klaar als
- Een test bewaakt dat er tijdens een vraag niets van het eiland of het dagboek op het scherm staat.
- Een reeks met alleen fouten geeft dezelfde bladzijde als een reeks zonder fouten.
- **Elke route** bezoekt elke plaats één keer, houdt de 3 plaatsen van regel 5 voor het laatst en komt uit bij de laatste bladzijde.
- Elke bladzijde past in 120×30 en ook met `--ascii`, en elk weetje heeft een bron.
- Het testkind maakt niet meer fouten en antwoordt niet sneller dan ervoor. Anders haast het zich naar het verhaal.
- Het testkind vraagt zelf hoe het verdergaat.
