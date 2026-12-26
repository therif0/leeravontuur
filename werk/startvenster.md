# Het startvenster

**Status:** gebouwd voor Windows in 1.67.0 ("actie" van de ontwikkelaar op 25/12/2026). Open: de proef met een dubbelklik op een echte
Windows-computer, en later hetzelfde venster voor Linux.

## Hervatten (na een compact: lees eerst dit)
- **Nu:** de versie voor Windows is gebouwd. Hoe ze werkt: [`startvenster/README.md`](../startvenster/README.md).
- **Wacht op de ontwikkelaar:** de proef in `docs/testlijst.md` (0ag). Het voorstel voor Linux staat hieronder en wacht op "actie".
- **Bewijs:** `tests/test_startvenster.py`; op GitHub `startvenster/proef.ps1` op elke Windows-bouw, met beelden (`startvenster-beelden`).
- **Valkuilen:** GitHub kan de vraag van Windows om toestemming niet beantwoorden: dat deel test alleen een mens. Het wissen in de gegevens van een andere
  account (het kind gewoon, de ouder beheerder) test `proef.ps1` wel.

## Voorstel: hetzelfde voor Linux (25/12, wacht op "actie")
De ontwikkelaar wil Windows en Linux gelijk behandelen: een eenvoudig startvenster dat op elke Linux werkt.

**Wat een ouder doet**
1. De zip uitpakken en één keer `sh zevenmijl-linux.sh` starten in een terminal. Een dubbelklik op een gedownload bestand doet niet op elke Linux hetzelfde:
   soms opent het in een tekstverwerker. Eén opdracht werkt overal.
2. Zevenmijl zet zichzelf dan in het menu van de computer. Vanaf dan: klikken op het icoon, zoals bij Windows.

**Wat er opengaat**
- Hetzelfde startvenster: *Start*, *Toetsen*, *Ouder of leraar*, *Kleuren*, en de rest achter *Geavanceerd*. Alles staat goed zonder iets te kiezen. Het leest
  hetzelfde `startvenster.json` en bewaart in hetzelfde soort `zevenmijl.ini`.
- Als `tkinter` er is: een gewoon venster. Ontbreekt het (vaak zo op Linux): hetzelfde scherm in de terminal. Niemand moet iets installeren, behalve Python
  3.10 of nieuwer als dat er nog niet is.
- *Start* opent een terminal van de juiste maat, met de terminal die op de computer staat. Is er geen gekende terminal, dan start het in het venster van nu.

**Wachtwoord vergeten**
- Zoals op Windows: wie beheerder van de computer is, wist het zelf: `sudo sh zevenmijl-linux.sh`. Dat toont alleen het stuk over het wachtwoord, met de keuze van
  de account. Wie het gewoon opent, ziet er niets van.
- `--wachtwoord-vergeten` met de mail blijft bestaan, voor wie geen beheerder is.

**Bewijs:** automatisch op Ubuntu, Debian, Fedora, Arch en openSUSE, telkens met en zonder `tkinter`, en het wissen met 2 accounts. Een echte klik in het
menu test de ontwikkelaar op zijn eigen Linux.

**Wanneer (aanbeveling):** na Leerstof 5f en vóór de opruimronde. Zo zit het in dezelfde uitgave als het venster voor Windows, en kijkt de opruimronde
het meteen mee na.

## Waarom
Een ouder dubbelklikt op een programma en verwacht een venster, geen terminal. En wie het wachtwoord vergeet, moet dat zelf kunnen oplossen,
zonder op een mail te wachten.

## Gekozen (de ontwikkelaar, 25/12)
- C#, gewoon Windows, in de stijl van Zevenmijl. De keuzes staan in een ini-bestand.
- Alles staat goed zonder iets te kiezen. Alleen *Kleuren* staat vooraan; tekens, muis, klok, venster en terminal staan achter *Geavanceerd*.
- **Wachtwoord vergeten:** wie het startvenster als beheerder van de computer opent, kan het wissen. Al het werk van het kind blijft.
  - Wie het niet als beheerder opent, ziet er niets van. Zevenmijl zegt alleen: *Vergeten? Kijk op zevenmijl.be bij Hulp.*
  - Ouders hoeven zich nergens te registreren, en niemand moet op Solve It Now wachten.
  - De codes `HV-…` en `HO1-…` blijven bestaan, voor Linux en als het anders niet lukt.
- De uitgave bevat geen uitleg uit de code meer (commentaar zat er nooit in).

## Kleine keuzes van Claude
- Het programma zelf kijkt nog eens na of Windows echt toestemming vroeg. Een beheerdersaccount alleen is niet genoeg.
- Heeft de computer meer accounts met Zevenmijl, dan kiest de ouder welke.
- Het startvenster sluit na *Start*: het kind ziet alleen Zevenmijl.
