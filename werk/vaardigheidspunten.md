# Vaardigheidspunten: oefeningen die zich aanpassen aan het kind

**Status:** fase 1 gebouwd in 1.22.0 (onzichtbaar meten; "actie" voor alles wat geparkeerd was, 22/12/2026). Fase 2 tot 4 wachten: eerst kijkt
de ontwikkelaar of de getallen kloppen met wat hij bij het testkind ziet.

## Gebouwd: fase 1 (1.22.0)
- `kern/vaardigheidspunten.py` berekent de punten per vaardigheid uit de bewaarde antwoorden. Niets wordt bewaard, dus geen migratie.
- **100 punten = 1 leerjaar.** 500 = ongeveer 3 op 4 vragen van het 5de meteen juist, en de helft van die van het 6de (vragen 4 en 7 hieronder).
- Een vaardigheid begint op het leerjaar van haar eerste vraag. De eerste 20 vragen bewegen de punten sneller (vraag 3).
- Meteen juist = 1, juist met een tip of een tweede kans = een half, fout = 0. De tijd en snelrekenen tellen niet mee (vraag 5).
- **Bekijken:** `python3 tools/vaardigheidspunten.py` (of met het pad van een kopie erbij, of `--kind naam`). Het leest een kopie en verandert niets.
  Het is geen startargument van het programma: anders ziet iemand de punten van een kind zonder het wachtwoord van ouder/leraar.
- **Nakijken:** onderaan staat per groep wat de punten voorspelden en wat het echt was. Getest met nagebootste kinderen: na 120 vragen zit het
  getal er gemiddeld minder dan 15 punten naast, en voor één kind meestal minder dan een half leerjaar.
- **Weet dat:** bij een meerkeuzevraag is gokken soms juist; zulke vaardigheden staan dus wat te hoog.

**Voor fase 2** (aanpassen binnen het leerjaar) is nodig: de ontwikkelaar vindt de getallen geloofwaardig, op echte gegevens.

**Ouder en leraar:** wie wat ziet in het rapport, staat in het voorstel [ouder-en-leraar.md](ouder-en-leraar.md) (24/12).

**Het dagboek** dat op deze punten wachtte, staat nu in [avontuur.md](avontuur.md) (24/12).

## Waarom
- "Leeravontuur", maar er is weinig avontuur (de ontwikkelaar, 4/12). Uit drie voorstellen (dagboek, kaart, expedities)
  koos hij het **ontdekkersdagboek** als basis, maar dat botst op één vraag: **wanneer weet het programma dat een kind
  iets beter of minder kent?**
- Het antwoord: **vaardigheidspunten**, zoals de ELO van schaken. Elke oefening verandert de punten; de oefeningen
  worden moeilijker of makkelijker naarmate het kind werkt. Het leerjaar blijft op de achtergrond.
- Bewezen: **Rekentuin** (Oefenweb, op veel Vlaamse en Nederlandse scholen) werkt zo: het kind én elke vraag krijgen
  een rating; het programma kiest vragen die het kind ongeveer 3 op 4 keer juist heeft.
- De punten **meten**; het dagboek of de grappige rang **toont** het. Dit idee is dus de basis onder het dagboek.

## Het idee van de ontwikkelaar (4/12)
- Elk kind begint met 0 vaardigheidspunten; elke oefening geeft (of kost) punten; de moeilijkheid volgt de punten.
- De **echte punten** ziet alleen de **leerkracht** (niet de ouder, niet het kind).
- Het kind ziet een **grappige versie** (een rang), en het programma past zich aan op die score.
- De leerkracht kan de echte punten **zichtbaar maken** voor de leerlingen; dan verdwijnt de grappige versie.

## Voorstel van Claude (bijsturingen)
1. **Punten per vaardigheid**, niet één getal voor alles: een kind kan sterk zijn in de tafels en zwak in breuken.
   De grappige rang kan het geheel tonen; eronder een rating per vaardigheid (`vaardigheid` bestaat al).
2. **Starten vanaf het leerjaar**, niet vanaf 0: anders krijgt een kind van het 5de eerst veel te makkelijke vragen
   (saai, en het vertrouwen is weg). Het leerjaar is de eerste schatting; na enkele reeksen stuurt de rating bij.
3. **Het leerjaar blijft het kader:** het leerjaar kiest **welke** onderwerpen (het leerplan en de eindtermen zijn per
   jaar; "het testkind: wat hij dit jaar nodig heeft"), de punten kiezen **hoe moeilijk**.
4. **De grappige rang zakt zelden:** de echte punten gaan op en neer, de rang stijgt vooral en zakt pas na een lange
   slechte reeks (een rang die zakt, voelt als straf voor een kind van 10).
5. **Wat telt:** juist na een tip of een tweede kans telt minder; heel traag misschien ook. In een examen past niets
   zich aan.
6. **Punten en winkel niet tegen elkaar:** als winkelpunten per juist antwoord komen, kan een kind expres fout
   antwoorden voor makkelijke vragen. Winkelpunten belonen inzet op het eigen niveau, niet het aantal.

## Wat er al is
- Elk antwoord is bewaard: juist of fout, tijd, tips, tweede kans, de herkende denkfout. De punten zijn dus te
  berekenen uit wat er al is, ook met terugwerkende kracht.
- De leerlijnen hebben per leerjaar instellingen voor de moeilijkheid (makkelijk = 4de, normaal = 5de, moeilijk = 6de,
  heel moeilijk = 1ste middelbaar): dat zijn de eerste treden.
- Herhaling (`kern/herhaling.py`) en de rapporten voor de ouder.

## Wat er ontbreekt
- **Een leerkracht-rol.** Nu zijn er alleen het kind en de ouder (met wachtwoord). "Alleen de leerkracht" vraagt een
  nieuw soort account, met eigen toegang en een overzicht van meer kinderen. Het grootste stuk; het hoort bij het
  product voor scholen en de licentie (`werk/licentie.md`).
- **Fijnere treden:** vier niveaus zijn grof. Vloeiend aanpassen vraagt tussenstappen in de instellingen van elke
  leerlijn (werk per onderwerp in de leerlijn-JSON).
- **Een moeilijkheid per vraag** (zoals Rekentuin) of per trede: te kiezen (vraag 2).
- **Bewaren:** de punten bewaren vraagt een migratie van de databank (stoppen en vragen), tenzij ze telkens berekend
  worden uit de antwoorden (dat kan volstaan).

## Open vragen (met de aanbeveling van Claude)
1. **Per vaardigheid of ook per onderwerp?** Aanbeveling: per vaardigheid (= per onderwerp met een leerlijn), en de
   grappige rang over alles samen.
2. **Krijgt elke vraag ook een rating (zoals Rekentuin), of alleen elke trede van de leerlijn?** Aanbeveling: eerst
   per trede (eenvoudiger, de treden bestaan al); per vraag pas als er genoeg kinderen zijn om vragen te meten.
3. **Hoe snel mogen de punten bewegen?** Aanbeveling: snel bij de start (de eerste 20 vragen), daarna rustiger.
4. **Welk slaagpercentage?** Aanbeveling: ongeveer 75 % juist (zoals Rekentuin); lager voelt als falen.
5. **Telt de tijd mee?** Aanbeveling: niet in het begin (tijdsdruk past niet bij "zonder afleiding"); hoogstens heel
   traag = iets minder.
6. **De grappige rang: welke titels?** Bv. dieren (mier → arend), avonturiers (verkenner → kapitein), of per vak eigen
   titels (Breukenbaron, Tafelridder). De ontwikkelaar kiest; aanbeveling: avonturiers, dat past bij de naam.
7. **Starten vanaf 0 of vanaf het leerjaar?** Aanbeveling: vanaf het leerjaar (zie Voorstel 2).
8. **Wie mag de echte punten zien?** De ontwikkelaar: alleen de leerkracht. Vraag: ziet de ontwikkelaar ze in de testfase wel (om
   na te kijken of ze kloppen)? Aanbeveling: ja, in een testrapport, tot de leerkracht-rol er is.
9. **Bewaren of berekenen?** Aanbeveling: eerst berekenen uit de antwoorden (geen migratie); bewaren pas als het te
   traag wordt.

## Fasen (pas na de keuzes en "actie")
1. ✔ **Onzichtbaar meten** (1.22.0): de punten per vaardigheid berekend uit de bestaande antwoorden, alleen zichtbaar voor de
   ontwikkelaar in een testrapport. Hij kijkt of de getallen kloppen met wat hij bij het testkind ziet. Voor het kind verandert
   niets.
2. **Aanpassen binnen het leerjaar:** de punten kiezen de moeilijkheid van de volgende vraag; het leerjaar kiest nog
   de onderwerpen. Fijnere treden in de leerlijnen waar nodig.
3. **De grappige rang** voor het kind (titels, zakt zelden). Daarna kan het ontdekkersdagboek op deze punten steunen.
4. **De leerkracht-rol** met de schakelaar "echte punten tonen" (in plaats van de grappige rang). Samen met het
   product voor scholen en de licentie; een project op zich.

Haalbaarheid: fase 1 en 2 zijn een flink stuk werk maar passen in de huidige opbouw (alles in de kern, niets in de
schermen); fase 3 is klein; fase 4 is groot.
