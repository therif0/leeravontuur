# De website volgt het programma

De website (zevenmijl.be) staat niet in deze repo. Claude Design bouwt ze en levert een zip; de ontwikkelaar zet die online. Claude Code houdt hier
bij wat er op de website moet veranderen, en maakt bij elke release de prompt voor Claude Design.

## Het versienummer
- De website krijgt **hetzelfde nummer als de release** waar ze over gaat. Bij release 1.80.0 hoort `zevenmijl-site-1.80.0.zip`.
- Verandert alleen de website (een tikfout, een nieuw beeld), dan komt er een volgnummer bij: `1.80.0-2`, `1.80.0-3`.
- Het nummer staat op 3 plaatsen: in de naam van de zip, in `versie.txt` bovenaan in de zip (één regel, alleen het nummer) en op de downloadpagina.
- Een versie zonder release krijgt geen website: van een reeks telt alleen de laatste.

## Bij elke versie
Kijk na of de versie iets verandert dat op de website staat. Zo ja: een regel erbij onder *Nog op de website*, in dezelfde pull request.

| Verandert dit in het programma? | Kijk dan na op de website |
|---|---|
| een vak, een onderwerp of een leerjaar | de startpagina |
| een scherm dat op de website staat (tafels, zinsdelen, breuken, getallenlijn, staartdeling, Frans, winkel, afdrukken) | het beeld en de tekst erbij |
| installeren, starten, het startvenster, wat de computer nodig heeft | de downloadpagina en de hulp |
| het wachtwoord, meldingen (F12), de gegevens | de hulp |
| de toetsen of het afdrukken | de startpagina, de hulp |
| `LICENSE` | `voorwaarden.html`: daar staat woord voor woord dezelfde tekst |
| de licentie of de demo | de downloadpagina, de veelgestelde vragen |
| een antwoord in `veelgestelde-vragen.md` | de veelgestelde vragen |
| de naam, de slogan, een kleur, de laars, een adres | alle pagina's |

## Bij elke release
1. Claude maakt de prompt: de vaste tekst hieronder, met het nummer, de datum en alles onder *Nog op de website*. Hij staat in het bericht aan de
   ontwikkelaar, in één blok om te kopiëren. Is er niets veranderd, dan vraagt de prompt alleen het nieuwe nummer en de datum.
2. De ontwikkelaar geeft de prompt aan Claude Design en krijgt de zip terug.
3. Claude kijkt de zip na: het nummer op de 3 plaatsen, de links, de afspraken, of `voorwaarden.html` gelijk is aan `LICENSE`, en of alles wat er staat klopt met het programma.
4. De release heeft 2 zips, met precies de namen van de downloadknoppen: `Zevenmijl-<nummer>-Windows.zip` en `Zevenmijl-<nummer>-Linux.zip`. Ze komen naast de
   pagina's in `www`. De ontwikkelaar zet alles online, **na** de release: de downloadpagina mag nooit naar iets wijzen dat er nog niet is.
5. Claude maakt de lijst leeg en past *Online* aan.

## De vaste tekst van de prompt
```
De website volgt het programma. Dit is de website voor Zevenmijl <nummer> (<datum>).

Vertrek van je laatste versie en verander alleen wat hieronder staat.
<de lijst>

Afspraken:
- Nederlands (Vlaams), in gewone taal. Beloof niets dat hier niet staat.
- Geen link naar GitHub, geen cookies, geen bestanden van andere websites.
- Contact: hallo@zevenmijl.be.

Lever één zip: zevenmijl-site-<nummer>.zip
- bovenaan versie.txt, met één regel: <nummer>
- op de downloadpagina: versie <nummer>, <datum>
Is het alleen een verbetering van de website, zet er dan -2, -3 … achter.
Zeg in je antwoord welk nummer de zip heeft, welke bestanden veranderd zijn en wat je niet zeker weet.
```

## Online
Nog zonder nummer (december 2026). De eerste website met een nummer hoort bij de eerstvolgende release.

## Nog op de website
Pas te gebruiken als de versie uitgebracht is.
- **1.67.0** De downloadpagina: op Windows de zip uitpakken, `Zevenmijl.exe` openen en op *Start* klikken. Een beeld van het startvenster.
- **1.67.0 en 1.73.0** De hulp: wachtwoord van ouder of leraar vergeten. Windows: het startvenster openen als beheerder. Linux: `sudo sh zevenmijl-linux.sh`. Het werk
  van het kind blijft bewaard.
- **1.72.0** De licentie: een sleutel plak je één keer, zonder internet. Zonder sleutel is er de demo, die niets bewaart. Alleen voor thuis; school, praktijk of
  bedrijf: mailen.
- **1.76.1** De veelgestelde vragen: na de einddatum van de licentie kan een kind nog 14 dagen oefenen.
- **1.72.1** De hulp: iets melden met F12. Op Windows gaat de map open met de zip al aangeduid.
- **1.73.0** Linux heeft ook een startvenster: `sh zevenmijl-linux.sh`, en vanaf dan het menu van de computer. De zin dat Linux-gebruikers moeten mailen, mag weg
  zodra er een download voor Linux is.
- **1.74.0** Het startvenster ziet er anders uit: een nieuw beeld (Claude Code levert het); het vervangt `[TODO: schermafbeelding van het startvenster]` op de
  downloadpagina. Het venster heeft een link naar `voorwaarden.html`: die pagina moet dus altijd blijven bestaan.
- **1.75.0** Het dagboek gaat verder dan het eiland. *Hier werken we aan* (startpagina en *Over*) noemt het dorp nog als iets voor later: dat klopt dan niet meer. Eén
  zin die nieuwsgierig maakt mag, zonder iets van de oplossing en zonder beelden van de laatste bladzijden.
- **1.75.0** Een nieuw beeld van het startvenster (Claude Code levert het): bij *Kleuren* staat nu *Standaard*, en de link *Voorwaarden en privacy* staat erop.
- **Toetsen (bestaat al, stond nog niet op de website)** Een stuk "Zelf een toets maken" voor ouders: een overhoring, een toets of een examen; de ouder kiest de
  onderwerpen en het aantal vragen en kijkt elke vraag na, het kind maakt de toets op een rustig scherm, daarna is er een verslag. Ook op papier. In het
  startvenster is er de knop *Toetsen*. Zeg erbij dat school, praktijk en bedrijf een aparte licentie vragen.
- **Altijd al zo** Wat heb je nodig: een toetsenbord met een apart cijferblok is handig, zeker bij een laptop.
