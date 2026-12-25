# Het startvenster

**Status:** gebouwd voor Windows in 1.67.0 en voor Linux in 1.73.0 ("actie" van de ontwikkelaar op 25/12/2026). Open: de proef met een dubbelklik op een
echte Windows-computer, en een klik in het menu op de Linux van de ontwikkelaar.

## Hervatten (na een compact: lees eerst dit)
- **Nu:** allebei gebouwd. Hoe het werkt: [`startvenster/README.md`](../startvenster/README.md).
- **Wacht op de ontwikkelaar:** de proeven in `docs/testlijst.md` (0ag en 0aj).
- **Bewijs:** `tests/test_startvenster.py`; op GitHub `startvenster/proef.ps1` op elke Windows-bouw, met beelden (`startvenster-beelden`), en
  `tools/startvenster_distros.sh` op 5 soorten Linux.
- **Valkuilen:** GitHub kan de vraag van Windows om toestemming niet beantwoorden: dat deel test alleen een mens. Het wissen in de gegevens van een andere
  account (het kind gewoon, de ouder beheerder) testen `proef.ps1` en `startvenster_linux.py` wel.

## Linux (gebouwd in 1.73.0, "actie" op 25/12)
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

**Kleine keuzes van Claude**
- tkinter, en niet Qt of GTK: het zit bij Python en ziet er op KDE, GNOME en Xfce hetzelfde uit. Er is niets apart te onderhouden.
- Het venster kent 17 terminals. Die van het bureaublad gaat voor; lukt ze niet, dan de volgende. *Console* van GNOME laat geen maat kiezen: daar maakt de ouder het
  venster één keer groter, en dan onthoudt ze het.
- Wie een nieuwe zip uitpakt en start, krijgt vanaf dan de nieuwe in het menu. Een oudere kopie vervangt nooit een nieuwere.
- Met `sudo` gaat het programma verder als de gebruiker van het kind: geen enkel bestand wordt van de beheerder.

## Waarom
Een ouder dubbelklikt op een programma en verwacht een venster, geen terminal. En wie het wachtwoord vergeet, moet dat zelf kunnen oplossen,
zonder op een mail te wachten.

## Gekozen (de ontwikkelaar, 25/12)
- C#, gewoon Windows, in de stijl van Zevenmijl. De keuzes staan in een ini-bestand.
- Alles staat goed zonder iets te kiezen. Alleen *Kleuren* staat vooraan; tekens, muis, klok, venster en terminal staan achter *Geavanceerd*.
- **Wachtwoord vergeten:** wie het startvenster als beheerder van de computer opent, kan het wissen. Al het werk van het kind blijft.
  - Wie het niet als beheerder opent, ziet er niets van. Zevenmijl zegt alleen: *Vergeten? Kijk op zevenmijl.be bij Hulp.*
  - Ouders hoeven zich nergens te registreren, en niemand moet op Solve It Now wachten.
  - De codes `HV-…` en `HO1-…` blijven bestaan, als het anders niet lukt.
- De uitgave bevat geen uitleg uit de code meer (commentaar zat er nooit in).

## Kleine keuzes van Claude
- Het programma zelf kijkt nog eens na of Windows echt toestemming vroeg. Een beheerdersaccount alleen is niet genoeg.
- Heeft de computer meer accounts met Zevenmijl, dan kiest de ouder welke.
- Het startvenster sluit na *Start*: het kind ziet alleen Zevenmijl.
