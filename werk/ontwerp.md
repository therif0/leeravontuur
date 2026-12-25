# Ontwerpcontrole: eenheid en gebruik van het scherm

**Status:** in aanbouw (25/12/2026: "action, starting with readability"; de volgorde kiest Claude).
**Nu:** gebouwd: 1.58.0 = A + F (branch `leesbaar`), 1.58.1 = B (`vraagscherm`), 1.58.2 = C (`kleuren`), 1.59.0 = D (`volle-schermen`). Nog: samenvoegen. E wacht op [ouder-en-leraar.md](ouder-en-leraar.md). Daarna F12 ([melden.md](melden.md)).

**Hervatten:** elke versie op een eigen branch bovenop de vorige; de schermafdrukken in één keer na D.
- De ontwikkelaar (25/12): een terminal die al zwart is, krijgt geen eigen achtergrond; wat een terminal moet kunnen, staat in `docs/handleiding/opties.md`.

## Waarom
De ontwikkelaar (25/12): een laatste blik op het uiterlijk: is alles één geheel, en gebruiken we het scherm goed?
Bekeken: 52 schermen op 120×30, met de vragen van een ontwerpkritiek (wat valt eerst op, leesvolgorde, eenheid, leesbaarheid). Gemeten: 6.600 schermen van gewone vragen, met
willekeurige onderwerpen.

## Wat goed is (niet aankomen)
- Broodkruimel boven en toetsen onder, op elk scherm. De menu's zijn overal gelijk.
- Het titelscherm en het eiland: eigen, rustig en vol kleur.
- *Kijk*, *Probeer* en *Speel*: getal, tekening en uitleg horen zichtbaar bij elkaar.
- De vraag staat altijd op dezelfde plaats in dezelfde band, en juist is groen.

## Wat beter kan
### A. Foutjes (geen keuze nodig)
1. Bij een tweede kans staat *Nog niet juist* alleen in het rood, zonder ✘. Onze regel is: altijd ook een symbool (kleurenblind). Bij Taal staat het er wel.
2. Ouder/leraar › Antwoorden: *Kleur 30 % van het honderdveld. ? → 30 vakjes*: het vraagteken hoort er niet.
3. *Esc* staat onderaan soms in het midden (bij een vraag), elders als laatste. Overal als laatste.
4. Voor "er is nog meer" zijn er 4 schrijfwijzen: *pagina 1 van 2*, *▼ meer*, *▼ scroll voor meer*, *▼ nog 28*. Naar 2: bladzijden, of *▼ meer*.
5. Een lege rij onder de rand: bij menu's wel, bij Resultaat, Rapport, Badges, Kast en Welkom niet. Overal wel als er plaats is.

### B. Het scherm van een vraag: plaats op de verkeerde plek (het belangrijkste)
- **Het vak Tip** heeft bij 85 % van de vragen 3 of meer lege rijen: er staat alleen *F1 = een tip*. De Leerstof eronder is dan in 30 % van de vragen in bladzijden geknipt.
- **Na het nakijken** is de Leerstof bij 58 % in bladzijden geknipt. In 7 op de 10 daarvan heeft het vak *Wat ging er mis?* erboven 3 of meer lege rijen.
- **De score staat er dubbel:** het vak *Vrij oefenen* (*juist 1 van 2*) en de titel eronder (*Vrij oefenen: 1 van 2 juist*).

Voorstel:
1. Een dichte tip is 1 regel hoog (3 rijen met de rand). Na `F1` groeit het vak, en wordt de Leerstof korter. Dan verspringt de Leerstof wel één keer.
2. *Wat ging er mis?* is zo hoog als de tekst; de rest gaat naar de Leerstof.
3. De titel van de vraag wordt gewoon *Vraag 3*; de score blijft in het vak erboven.

### C. Kleur: geel betekent te veel
Geel is nu een kop, de gekozen regel, punten, wat het maatje zegt én de hele uitleg na een fout. Als alles opvalt, valt niets op. Rood is *fout*, maar ook *gekocht* bij Punten.

Voorstel: de uitleg in gewoon wit, met alleen de kop geel. Bij Punten alleen het getal in kleur, en een aankoop niet in het rood. In het Resultaat hoogstens 3 kleuren.

### D. Schermen die anders of leeg zijn
1. **Snelrekenen** heeft geen vakken, geen band rond de som en geen zichtbaar antwoordvak. Voorstel: dezelfde vakken als een gewone vraag, met de som in het midden.
2. **Winkel:** rechts is leeg bij het kiezen van een soort. Voorstel: daar je avatar. De som bij een aankoop krijgt een zichtbaar antwoordvak.
3. **Mijn avatar:** W, K, B en L staan er 2 keer (in het scherm en onderaan), en de onderste helft is leeg. Voorstel: de keuzes als een gewoon menu.
4. **Hoofdmenu:** OEFENEN plakt aan de regel van de week; VAKKEN en JIJ hebben wel een lege rij. Er is plaats.

### E. Rapport voor de ouder
*zegt: … meet: …* staat 15 keer onder elkaar, soms tegen elkaar aan. Een tabel met 3 kolommen leest sneller. Samen met [ouder-en-leraar.md](ouder-en-leraar.md).

### F. Toegankelijkheid
Nagekeken met de lijst van WCAG 2.1 AA (tekst: contrast minstens 4,5). Het contrast is berekend voor de 4 gekleurde thema's in 5 kleurenpaletten: onze schermafdrukken, Windows Terminal, GNOME, xterm en een wit venster.

| # | Wat | Gemeten | Voorstel |
|---|---|---|---|
| 1 | **Een wit terminalvenster:** het thema neemt de achtergrond van de terminal over. Hoog contrast wordt dan wit op wit | 1,6 | Het programma tekent zijn eigen donkere achtergrond, in elk thema |
| 2 | **Lijdend voorwerp** in de 2 kleurenblind-thema's: wit op groen | 1,7 tot 2,2 | Zwart op groen, zoals de andere labels |
| 3 | **Rood voor fout** (standaard en blauw-geel) | 3,0 tot 3,9 | Een lichter rood |
| 4 | **Grijze hulptekst** (*Typ het getal en druk Enter*), ook in hoog contrast | 3,6 tot 7,4, naargelang de terminal dimt | Een vast, lichter grijs; in hoog contrast gewoon wit. Randen blijven gedimd |
| 5 | **Tweede kans zonder ✘** (A1): in hoog contrast is er dan geen enkel teken dat het fout was, alleen de woorden | – | ✘ bij fout, ! bij *Typ eerst je antwoord* |

Goed: de vraag, juist, de menu's en de balken halen 4,5 bijna overal op een donker venster. Animaties kunnen uit. Naast *60 seconden* is er *20 sommen* zonder tijdslimiet.

Niet nagekeken: een schermlezer (het programma tekent een heel scherm; dat leest een schermlezer moeilijk voor), en elk scherm met alleen het toetsenbord.

Een test bewaakt daarna het contrast van elke rol in elk thema.

## Aanbeveling
Eerst A en F samen (leesbaarheid), dan B, dan C, dan D. E wacht op de antwoorden over het rapport.
