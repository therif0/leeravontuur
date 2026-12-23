# Rekentaal: een oefenbundel als voorbeeld voor oefeningen in het programma

**Status:** afgewerkt in 1.21.0 ("actie" voor alles wat geparkeerd was, 22/12/2026, met de aanbevelingen). De ontwikkelaar gaf een oefenbundel
(3/12/2026) en wil dat "zo'n oefeningen" in het programma komen. Dit bestand beschrijft de bundel; wat er kwam, staat onder **Gebouwd**.
De PDF zelf staat niet in de repo (7,5 MB, en niet door ons gemaakt): zeg het als ze er toch in moet.

## De bundel
**"Rekentaal. Oefenbundel"**, 16 bladen (deze selectie): 10 dagen, 8 leerkaarten, elke dag ± een kwartier.
De oplossingen staan volgens het titelblad op 2 laatste bladen die in deze selectie ontbreken.

- **Titelblad:** de werkwijze in 5 stappen (1 dagblad per dag · eerst de leerkaart hardop lezen en van buiten leren ·
  "Weet je het nog?" invullen zonder spieken · de oefeningen, pas bij twijfel de kaart · elk antwoord terug in de zin
  lezen: klinkt het juist?) en een tabel "Mijn 10 dagen" (dag, leerkaart, datum, juist ___ / N, klaar ☐).
- **8 leerkaarten** (uitknipbaar, twee per blad), elk één regel om van buiten te leren:

| Kaart | Titel | Kern |
|---|---|---|
| 1 | Half | "Half drie? Drie is er nog niet!": 1 uur minder en :30 erachter (half drie = 2:30); Frans *deux heures et demie* = 2:30 |
| 2 | Voor en over | voor = vroeger = min, over = later = plus, kwart = 15 min; eerst het **anker** (half drie = 2:30), dan rekenen: 10 voor half drie = 2:20 |
| 3 | Na de middag | wijzerklok tot 12, digitaal tot 24: na de middag **+ 12** (7 uur 's avonds = 19:00); 12:00 blijft 12:00, middernacht is 0:00 |
| 4 | Tijd meten | tabel minuut, kwartier, half uur, uur, dag, week, maand (28–31, ongeveer 30), jaar, eeuw; anderhalf uur = 90 min; 135 min = 2 u 15 min |
| 5 | Hoe lang duurt het? | 5 stappen met sprongen: begin en einde eerst in cijfers, naar het volle uur, volle uren, naar het einde, optellen |
| 6 | Voor en na bij getallen | getallenas: voor = links = min, na = rechts = plus; E, T, H, D (3T voor 899 = 869); meer/minder dan = het verschil |
| 7 | Helft, dubbel, drievoud | woord → teken (helft :2, dubbel ×2, drie- ×3, vier- ×4, vijf- ×5, tien- ×10); **valkuil**: "750 is de helft van …" geeft een GROTER getal; truc: antwoord in de zin lezen |
| 8 | Getallen lezen | plaats en waarde (TD, D, H, T, E), afronden (cijfer rechts: 0–4 beneden, 5–9 boven), reeks en sprong, getallenas, breuk met stippen (2/5 van 15 = 6) |

- **10 dagbladen** (elk met datum, "Leer vandaag: kaart N" of "Herhaal", een grijs vak **"Weet je het nog?"** met 3
  uit-het-hoofd-vragen uit vorige kaarten, oefeningen A–D, onderaan "Juist ___ / N"):

| Dag | Kaart | Oefeningen | Punten |
|---|---|---|---|
| 1 Half | 1 | A cijfers schrijven (half drie = ?) · B welk uur hoort erbij (4:30 = half ?) · C omcirkel de juiste tijd (4 keuzes) · D juist/fout (ook Frans) | 23 |
| 2 Voor en over | 2 | A tabel "eerst het anker, dan rekenen" (woorden → anker → cijfers) · B omcirkelen · C cijfers → woorden | 16 |
| 3 De wijzerklok | 1 en 2 | A klok lezen in cijfers en woorden · B beide wijzers tekenen · C juist/fout over de wijzers | 18 |
| 4 Na de middag | 3 | A tabel gewone ↔ digitale klok · B klok → digitaal (na de middag) · C eerst de klok, dan + 12 · D digitaal → "zoals je het zegt" | 27 |
| 5 Tijd meten | 4 | A eenheden van buiten (1 minuut = ? seconden …) · B omrekenen (2 uur = ? min; 135 min = ? u ? min) · C ongeveer (maand = 30 dagen), meerkeuze | 26 |
| 6 Hoe lang duurt het? | 5 | 4 vraagstukjes met begin, einde, sprongen en antwoord (3 vragen "hoe lang", 1 "hoe laat gedaan", in 24 uur) | 7 |
| 7 Voor en na bij getallen | 6 | A 3T voor 899 · B tabel (1T/1H voor en na) · C meer dan / minder dan | 27 |
| 8 Helft, dubbel, drievoud | 7 | A woord → getal · B antwoord GROTER ("750 is de helft van …") · C antwoord KLEINER · D alles door elkaar | 25 |
| 9 Getallen lezen | 8 | A plaats en waarde (tabel) · B afronden · C zoek de sprong · D getallenas aanvullen | 23 |
| 10 Grote test (2 bladen) | alle, **zonder kaarten** | 17 gemengde vragen: tijd in woorden/cijfers/klok, hoe lang, eenheden, ongeveer, na de middag, wijzers tekenen, helft/drievoud, voor/na, plaats en waarde, afronden, minder dan, reeks, dichtst bij, stippen kleuren, "welk rekenteken hoort erbij?" | 12 + 17 |

Totaal 221 vragen. Opmerking over de PDF: op kaart 1 zijn de regeleinden in de voorbeelden verloren ("2:30half elf",
een opmaakfout in het bestand).

## Wat in de bundel past bij wat het programma al heeft
| Bundel | In het programma | Verschil |
|---|---|---|
| half, voor, over: woorden ↔ cijfers, klok lezen en tekenen, na de middag (24 uur), later en vroeger | ✔ `wiskunde.eenheden.klok` (lezen, woorden_naar, naar_woorden, zetten, 24uur, later, vroeger) | geen **anker-stap** ("eerst half drie = 2:30, dan 10 min eraf") en geen tabel gewone ↔ digitale klok |
| tijdseenheden omrekenen, 135 min = 2 u 15 min, hoe laat gedaan | ✔ `wiskunde.eenheden.tijd` (omrekenen, gemengd_naar, naar_gemengd, duur, eindtijd) | geen **sprongenschema** als stappen (begin, einde, sprongen), geen "ongeveer" met een maand van 30 dagen, geen "leer van buiten"-feiten |
| plaats en waarde, afronden | ✔ `wiskunde.getallen.plaatswaarde`, `.afronden` | – |
| sprongen op de getallenas | ◐ `wiskunde.getallen.getallenlijn` (a ± sprong, aflezen, aanduiden) | niet: "zoek de sprong in een reeks" en "vul de getallenas aan" |
| helft en dubbel | ◐ `wiskunde.hoofdrekenen.dubbelhelft` (alleen het dubbel en de helft van een getal) | niet: drie-, vier-, vijf-, tienvoud, en de **omgekeerde vorm** ("750 is de helft van …") met de valkuil |
| breuk van een getal met stippen | ◐ `wiskunde.breuken.van` (uitleg met groepjes) | niet: zelf de stippen kleuren |
| **3T voor 899**, tabel voor/na, meer dan / minder dan | ✘ niet | nieuw: **voor en na bij getallen** (E, T, H, D als eenheid) |
| juist/fout-stellingen (ook Frans), "welk rekenteken hoort erbij" | ✘ niet (wel ja/nee in Deelbaarheid) | nieuw: **rekentaal**: woorden ↔ tekens |
| leerkaart per onderwerp | ✔ de spiekbrieven (F1, na de laatste tip) | de kaarten zijn korter en bevatten een zin om hardop te zeggen |
| "Weet je het nog?" bovenaan, "Herhaal", grote test zonder kaarten, "Mijn 10 dagen" | ◐ Herhalen en Gemengd oefenen (✔), Examens en Dagtaak (nog niet, zie `docs/koers.md`) | de opwarmer, het schema van 10 dagen en de test zonder hulp |

## De ideeën achter de bundel (wat we eruit kunnen overnemen)
1. **Het anker**: eerst het vaste punt (half drie = 2:30), dan de verschuiving (voor = min). Past als stappen
   (`terminal/stappenhulp.py`, zoals Werkwoordspelling: stap, tip, tweede kans) en als spiekbrief.
2. **Een zin hardop zeggen** op elke leerkaart ("Half drie? Drie is er nog niet!") en **het antwoord in de zin lezen**:
   kan als tip in de spiekbrief en als controlestap.
3. **Valkuilen bij naam**: "is de helft van" geeft een groter getal; voor is altijd minder. Dat zijn denkfouten voor
   `diagnose`, met een vaste uitleg.
4. **Elke dag eerst terughalen** ("Weet je het nog?"), dan nieuw, en een **test zonder kaarten** op het einde.
5. **Woord ↔ teken**: het kind leest het woord (helft, dubbel, voor, na) en kiest de bewerking.

## Gebouwd
Het voorstel van 3/12 was een eigen domein *Rekentaal*. Sindsdien kwam het meeste al in de bestaande onderwerpen; een eigen domein zou
dezelfde vragen op een tweede plaats zetten. Dus alleen wat nog ontbrak, waar het thuishoort:

| Uit de bundel | Waar | Sinds |
|---|---|---|
| De ankerstap (half drie = 2.30, dan 10 minuten eraf) | *De klok*, als soort en als tip | W6 |
| "750 is de helft van …", "is 3 keer …", meer en minder, de spin: met structuurgetallen | *Plaatswaarde*, *Getallenkennis* | W8, 0.99.12 |
| Het getal net vóór en net na, een ontbrekend getal in een rij | *Getallenlijn* | W2, W8 |
| **3 T vóór 899**, 2 H na 4 950, 869 is 3 T minder dan …: met gewone getallen | *Getallenkennis*, *Plaatswaarde* | **1.21.0** |
| **Drievoud, viervoud, vijfvoud, tienvoud**; "118 is de helft van …", "120 is het drievoud van …" | *Verdubbelen en halveren* | **1.21.0** |

**Niet gebouwd:** de 10 dagen als bundel (dat is werk voor de Dagtaak), de Franse vergelijking van *half drie*, en de PDF zelf (niet van ons).
"Welk rekenteken hoort erbij?" zit al in *Bewerkingen begrijpen* (kies de bewerking bij een verhaal).
