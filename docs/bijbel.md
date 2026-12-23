# De Bijbel van Leeravontuur

Alles wat je moet weten om Leeravontuur te begrijpen, te beslissen en verder te bouwen, op één plaats. Dit boek zegt **waarom**. Hoe iets precies werkt, staat
in de documenten waar het naar verwijst; staat er iets anders, dan geldt het document.

**Inhoud:** [Waarom](#1-waarom-het-bestaat) · [Voor wie](#2-voor-wie) · [Wat we geloven](#3-wat-we-geloven-over-leren) ·
[Wat nooit mag](#4-wat-nooit-mag) · [Wat erin zit](#5-wat-erin-zit) · [Een oefening van begin tot einde](#6-een-oefening-van-begin-tot-einde) ·
[Hoe het gebouwd is](#7-hoe-het-gebouwd-is) · [Bewaren](#8-bewaren) · [Inhoud schrijven](#9-inhoud-schrijven) · [Iets toevoegen](#10-iets-toevoegen) ·
[Nakijken](#11-nakijken) · [Samenwerken en uitbrengen](#12-samenwerken-en-uitbrengen) · [Wat we leerden](#13-wat-we-leerden) ·
[De weg verder](#14-de-weg-verder) · [Woordenlijst](#15-woordenlijst) · [Waar staat wat](#16-waar-staat-wat)

## 1. Waarom het bestaat
Het begon klein: een ouder wilde een kind helpen met **eenheden omzetten**, eerst alleen lengte en massa. Eén bestand, een terminal, een vraag en een
antwoord. Het kind vond het leuk en vroeg meer. Zo werd het een programma voor Wiskunde, Taal en Frans.

Dat begin zit er nog in: het moet een echt kind vandaag helpen. Daarnaast is er een tweede doel, even belangrijk: een **product** dat andere Vlaamse gezinnen,
scholen en coaches kunnen gebruiken. De twee komen om beurten aan bod. Wat geen van beide dient, komt er niet.

**De belofte:** *Jij en de leerstof. Elke oefening een stap verder in je avontuur, zonder afleiding.*

## 2. Voor wie
| Wie | Wat die nodig heeft |
|---|---|
| **Het kind** (3de–6de leerjaar) | weten wat te doen, snel beginnen, zien waarom iets fout is, merken dat het vooruitgaat |
| **De ouder** | in één blik zien hoe het gaat, zonder zelf leerkracht te moeten zijn |
| **De leraar of coach** | zien welke denkfout achter een antwoord zit, en het niveau sturen |

Het kind leest geen handleiding. Dus zegt elk scherm zelf wat er kan.

## 3. Wat we geloven over leren
- **Een fout is het begin van de uitleg.** Daarom herkent het programma denkfouten ("half vier gelezen als 4.30") en zegt het niet alleen dat iets fout is.
- **Zelf vinden werkt beter dan krijgen.** Eerst een tweede kans, dan pas de oplossing. Een tip verklapt het antwoord nooit.
- **Wat je niet oefent, vergeet je.** Wat fout ging, komt terug na 1, 3 en 7 dagen, en Gemengd oefenen haalt op wat lang geleden is.
- **De denkweg telt.** Daarom is er een klad dat meekijkt, en bewaart het programma dat klad voor de ouder.
- **Regelmaat wint van veel ineens.** Het dagdoel is klein. Wegblijven kost niets, want terugkomen is al moeilijk genoeg.
- **Lezen gaat ergens over.** Een kind leest liever over de brandweer of piramides dan over niets. Een tekst mag je iets nieuws leren.
- **Belonen zonder verslaven.** Punten voor juist werk, badges voor inzet. Geen echt geld, geen toeval, geen ranglijst, geen haast.

## 4. Wat nooit mag
1. Een kind dat werk verliest, of een foutmelding van de computer ziet.
2. Een juist antwoord fout rekenen. Twijfel je of een antwoord ook kan, keur het dan goed of haal de vraag weg.
3. Gegevens van een kind versturen zonder dat de volwassene het zelf doet.
4. Een bewaard id hernoemen of een oud antwoord veranderen.
5. Kinderen met elkaar vergelijken, of een kind straffen omdat het er niet was.
6. Afleiden: reclame, geluid, meldingen, bewegende dingen tijdens het denken.
7. Alleen kleur gebruiken om iets te zeggen. Er staat altijd een symbool bij (✔ ✘ !).

## 5. Wat erin zit
**Vak › Domein › Onderwerp.** Alle menu's komen uit dat ene leerplan (`leeravontuur/terminal/curriculum/`). Hoogstens 10 keuzes per menu, zodat elk
cijfer één toets is.

- **Wiskunde:** getallen, hoofdrekenen, cijferen, breuken, procenten, meten, tijd/geld/snelheid, meetkunde, data/kans/logica, vraagstukken.
- **Taal:** zinsontleding, woordsoorten, werkwoordspelling, spelling, woordenschat, begrijpend lezen.
- **Frans** (vanaf het 5de): woordenschat, lidwoorden, werkwoorden, voornaamwoorden, zinnen, lezen, cultuur, van buiten leren.

**Niveaus zijn relatief.** Normaal is het eigen leerjaar, Makkelijk een jaar lager, Moeilijk en Heel moeilijk een of twee jaar hoger. Wordt een kind een jaar ouder,
dan schuift alles mee. Een ouder kan per vak een ander leerjaar kiezen.

**De wegen naar een oefening:** ▶ Verder (waar je was), ★ Voor jou (wat nu helpt), Herhalen (wat fout ging, of alles door elkaar) en het vak zelf. Ze komen allemaal bij
hetzelfde oefenscherm uit.

## 6. Een oefening van begin tot einde
1. Het leerplan wijst naar een **onderwerp** in de kern. Dat maakt een vraag voor het leerjaar van het kind, en vermijdt wat pas aan bod kwam.
2. De **Oefenaar** toont ze: de vraag, het klad, de tip, de leerstof en het maatje, altijd op dezelfde plaats.
3. Het kind antwoordt. De kern kijkt na en zoekt de **denkfout**.
4. Fout: één tweede kans. Nog fout: de uitleg, naast het eigen klad.
5. De **sessie** bewaart alles meteen: vraag, antwoord, denkfout, tijd, tips en klad.
6. De punten wachten in een pot tot de reeks af is. Een fout gaat in de herhaalbak.

Eén werkwijze voor alles. Wie het in één onderwerp kan, kan het overal. Een nieuw onderwerp dat een eigen werkwijze nodig heeft, is meestal nog niet goed genoeg
uitgedacht.

## 7. Hoe het gebouwd is
```
terminal/curriculum/  het leerplan = de menu's
terminal/             tekenen en toetsen (curses)
venster/              kleine vensters in een eigen proces (de klok)
kern/                 alle logica en opslag; weet niets van schermen
inhoud/               woorden, zinnen, teksten en leerlijnen (JSON)
```
Elke laag kent alleen de lagen eronder. De reden: later kan er een ander scherm op dezelfde kern (een venster, het web), en de kern is te testen zonder scherm.

- **Alleen de standaardbibliotheek van Python.** Niets te installeren, niets dat morgen verdwijnt.
- **Exact rekenen** met `Decimal` en `Fraction`. Een kommagetal mag nooit 0,30000000000000004 worden.
- **Toets en klik doen hetzelfde**, via dezelfde code.
- **Het venster is minstens 120×30 tekens.** 80×24 werd losgelaten in 1.4.3: bijna elk scherm is groter, en een kind verdient plaats.
- **Lezen gaat per pagina, opzoeken gaat scrollend.** Een kind bladert zoals in een boek; een ouder scrolt door een rapport.

Details: [architectuur.md](architectuur.md). Elke functie: [leeravontuur structuur](<../leeravontuur structuur/README.md>).

## 8. Bewaren
Eén SQLite-bestand op de computer van het gezin. Antwoorden worden alleen toegevoegd; de databank weigert zelf dat iemand ze verandert. Zo kan een nieuw rapport altijd
terugkijken. Er is elke dag een reservekopie, en een beschadigd bestand herstelt zichzelf.

Een nieuwe functie rekent bij voorkeur uit wat al bewaard is (het dagdoel, de badges en de tweede reeks leesvragen doen dat). Dan telt ook het verleden mee, en is er
geen verandering aan de databank nodig. Een migratie is het laatste middel.

**De demo** gebruikt een databank in het geheugen en een tijdelijke map. Ze raakt nooit echte gegevens aan.

## 9. Inhoud schrijven
- **Vlaams**, zoals op een Vlaamse school. Frans zoals in België: septante, nonante.
- Korte zinnen. Woorden die een kind van dat leerjaar kent, of uitleg in de tekst zelf.
- **Eén juist antwoord.** Lees elke foute keuze en vraag: kan iemand dit verdedigen?
- **De juiste keuze valt niet op:** niet altijd de langste, niet altijd dezelfde plaats.
- Feiten zijn opgezocht en de bron staat erbij. Verhalen uit een heilig boek volgen het boek, met respect en zonder te vergelijken.
- **Andere ogen kijken mee.** Meerdere AI's lezen na. Is er maar één het oneens, dan telt dat niet, tenzij die op een echte fout wijst. Een mens beslist.

## 10. Iets toevoegen
1. **Dient het een van de twee doelen?** Een fout die een kind merkt: meteen. Past het in de rij: in de rij. De rest: een issue.
2. **Bestaat het al ergens?** Breid dat uit.
3. **Een werkbestand** in `werk/`: het probleem, de keuzes, de fasen. Bouwen na "actie".
4. **Een onderwerp** = een klasse in de kern + een leerlijn + een regel in `kern/catalogus.py` + een regel in het leerplan.
5. **Een test** voor elke nieuwe regel, en een regel in de [testlijst](testlijst.md) voor wat een mens moet zien.

## 11. Nakijken
Iets is pas klaar als het bewezen is:
- de volledige suite, met de **aapjestest**: duizenden willekeurige toetsen en klikken die het programma nooit mogen doen vallen;
- de schermen bekeken in een echte terminal van 120×30;
- gespeeld zoals een kind: fouten maken, stoppen, morgen verdergaan, het venster verkleinen;
- bij een verbouwing: vergeleken met de vorige versie, op een kopie van echte gegevens.

Na elke drie versies komt een ronde die alleen nakijkt en opruimt: één werkwijze, hergebruik, dode code, tests die niets meer bewaken.

## 12. Samenwerken en uitbrengen
**De ontwikkelaar beslist** wat het kind en de ouder zien. Claude stelt voor, met een aanbeveling, en bouwt. Een lopend mandaat om zelfstandig te werken staat in
[werk/zelfstandig.md](../werk/zelfstandig.md).

- `main` is wat het kind gebruikt. Er wordt nooit rechtstreeks op gewerkt en de geschiedenis wordt nooit herschreven.
- Elke versie heeft een eigen branch en een pull request, en gaat pas in `main` als *CI klaar* groen is. Hoeveel er
  getest wordt, hangt af van wat er veranderde ([architectuur.md](architectuur.md), CI).
- Een hoofd- of tussenversie krijgt een tag, met `tools/uitgave.sh` of `tools/uitgave.ps1`. Van een reeks versies krijgt alleen de laatste een release.
- Geheime sleutels, prijzen en klanten staan nooit in de repo.

## 13. Wat we leerden
- **Een kind dat "te makkelijk" of "saai" zegt, heeft gelijk.** De leesteksten werden pas goed toen ze over iets echts gingen.
- **Wat het programma zegt, moet waar zijn.** "Bewaard" mag alleen op het scherm als het bewaard is.
- **Een scherm op papier is geen scherm.** Fouten kwamen boven door te kijken, niet door te redeneren.
- **Een lijst met "en" als juist antwoord lijkt gevarieerd tot je telt.** Meet hoe vaak elk antwoord juist is.
- **Een generator vindt altijd het rare geval.** Speel elke generator voor elk leerjaar, met veel zaadjes.
- **Eén uitzondering wordt er snel tien.** Bladeren kwam er eerst alleen voor leesteksten, en werd daarna de regel voor alles wat een kind leest.
- **Een motivatiesysteem raakt op.** De winkel was sneller leeg dan gedacht; daarom beloont het programma nu ook regelmaat en inzet.

## 14. De weg verder
Het vaste punt is een **demo in een school, rond half augustus 2027**. De twee weken ervoor komt er niets nieuws meer. De volgorde tot dan staat in
[werk/zelfstandig.md](../werk/zelfstandig.md), de periodes in [koers.md](koers.md).

## 15. Woordenlijst
| Woord | Betekenis |
|---|---|
| **aapjestest** | een test die willekeurig toetst en klikt |
| **badge** | een teken voor inzet; niet te koop en nooit kwijt |
| **denkfout** | de vermoedelijke reden van een fout antwoord |
| **herhaalbak** | de vragen die terugkomen na 1, 3 en 7 dagen |
| **klad** | het vak waar het kind tussenstappen typt, die meteen nagekeken worden |
| **kern** | alle logica, zonder scherm |
| **leerlijn** | wat een onderwerp per leerjaar vraagt, als data |
| **leerstof** | de uitleg bij een domein (vroeger spiekbrief) |
| **maatje** | de avatar die naast een oefening meeleeft |
| **Oefenaar** | het ene oefenscherm voor alle onderwerpen |
| **pot** | de punten van een reeks die nog niet af is |
| **reeks** | een vast aantal vragen met een resultaat op het einde |
| **testkind** | het kind waarvoor het programma begon |

## 16. Waar staat wat
| Je zoekt | Kijk in |
|---|---|
| snel beginnen | [snelgids](handleiding/snelgids.html) (één bestand, klaar om te publiceren) |
| een vraag van een ouder | [veelgestelde vragen](veelgestelde-vragen.md) |
| elke functie van het programma | [handleiding](handleiding/README.md) |
| wat er veranderde | [CHANGELOG](../CHANGELOG.md) |
| de richting en de rij | [koers](koers.md), [werk/zelfstandig.md](../werk/zelfstandig.md) |
| waarom iets zo gekozen is | [werk/](../werk/README.md) en [werk/afgewerkt/](../werk/README.md) |
| de techniek | [architectuur](architectuur.md), [de kaart van de code](<../leeravontuur structuur/README.md>) |
| de regels voor wie bouwt | [CLAUDE.md](../CLAUDE.md) |
