# Frans: cultuur, van buiten leren en door elkaar (F8)

**Status:** afgewerkt (F8 · 0.76.0, branch `f8-cultuur`; Claude zelfstandig, 13/12/2026; de vader kijkt later na).
Uit het leerplan Op.stap (cultuur) en docs/plan.md D2.4 (uit het hoofd leren).
**Vak › domein:** Frans (nieuw) · **Leerjaren:** L5–L6 · **Op.stap:** Frans › Cultuur (de Franse taal; de francofone
cultuur) · **Minimumdoelen:** 6-10.8.1–10.8.3

## Waarom
Een klein maar apart domein: het Frans als **wereldtaal**, als **officiële taal van België**, en "markante inhouden"
uit de francofone cultuur (personen, gebeurtenissen, plaatsen, voorwerpen; geschiedenis, kunst, tradities, eten).
Geschikt voor korte quizvragen en als verrijking tussen de oefeningen.

## Wat het kind moet kennen en kunnen
| Leerjaar | Kennen |
|---|---|
| L5–L6 | waar Frans gesproken wordt (Frankrijk, Wallonië en Brussel, Zwitserland, Canada (Québec), landen in Afrika); Frans is een van de 3 officiële talen van België; enkele bekende personen, plaatsen, gerechten en tradities uit Wallonië, Brussel en Frankrijk |

## Oefeningen (voorstel)
| Oefening | Voorbeeld |
|---|---|
| Waar spreekt men Frans? | kies de landen op een lijst |
| België | Welke 3 talen zijn officieel in België? |
| Wist je dat? | een korte weetjeskaart na een reeks, met één vraag |

## Leerstof
- Een kaartje van de francofonie in woorden (geen landkaart in de terminal) en de 3 landstalen.

## Gekozen (Claude, zelfstandig, 13/12/2026; de vader kijkt na)
De vraag bij elke keuze: wat is de beste ervaring voor een kind van 10–12 dat net Frans begint?

### 1. Cultuur (domein `frans.cultuur`, 3 onderwerpen + Gemengd)
- **Meerkeuze-kaartjes** (`FransKaartjes`, vorm kies, 3 of 4 keuzes), vraag in het Nederlands. Na **elk** antwoord,
  ook een juist, staat het weetje ("Wist je dat …"): dat is het leuke en het leerrijke. Daarvoor krijgt de meerkeuze
  `bij_juist` (bestond al voor getypte antwoorden; standaard leeg, dus elders verandert niets).
- **Belgisch, niet Frans:** België staat centraal (3 landstalen, Brussel tweetalig, Wallonië, de Duitstalige
  Gemeenschap, *septante/nonante*, *le dîner* = middagmaal, *une fois*, *le GSM*); wat de Fransen anders doen
  (*soixante-dix*, *le déjeuner*) komt als weetje.
- | Onderwerp | Wat | Leerjaar |
  |---|---|---|
  | Waar spreekt men Frans? | Frankrijk, Wallonië en Brussel, Zwitserland, Luxemburg, Monaco, Québec, Afrikaanse landen (Congo, Senegal …) | 4 (begin) – 6 |
  | België | 3 landstalen, de gewesten en gemeenschappen, Brusselse en Waalse plaatsen, Belgisch Frans | 4 – 6 |
  | Wist je dat? | personen (Hergé, Peyo, Adolphe Sax, Louis Braille), plaatsen (Eiffeltoren, Atomium, Mont Blanc), eten (gaufre de Liège, croissant), tradities (Driekoningen, 14 juillet, poisson d'avril, carnaval van Binche) | 4 – 6 |
- ± 36 kaartjes (gebouwd: 41); elk kaartje: één juist antwoord, foute keuzes die niet *ook* een beetje juist zijn, het weetje
  ≤ 110 tekens. Denkfouten alleen waar ze iets leren (Vlaanderen ↔ Wallonië, Frankrijk ↔ België, Nederlands in
  Brussel). Reviewer-agent: feiten nagekeken, Belgisch, niets eng.

### 2. Van buiten leren (domein `frans.uit_het_hoofd`, één onderwerp per tekst + Mijn eigen tekst)
- **Zo leer je van buiten** (plan.md D2.4): de tekst verliest stap voor stap meer woorden. Bij elke vraag staat de
  hele tekst er, met gaten (`____`); één gat is aan de beurt (`[?]`): dat woord typ je (Frans antwoordvak, accenten,
  "Bijna!" bij een accent, tweede kans). Na het nakijken staat de volledige regel er.
- **Stappen = Hoe moeilijk?** (leerlijn): 4 = om de 5 woorden een gat, 5 = om de 3, 6 = om de 2, m1 = alleen de
  beginletter van elk woord (`d___`), m2 = geen enkel woord meer. Voor een kind van het 5de: Makkelijk = stap 1 …
  Heel moeilijk = stap 4. Welke woorden wegvallen, verschuift per vraag (geen vast patroon om te onthouden).
- **De spiekbrief = de tekst zelf** (s in het menu: eerst lezen; F1 tijdens een vraag: eerst 2 tips, dan de tekst,
  en dat telt als hulp). De Leerstof staat niet naast de vraag (ze zou alles verklappen).
- **Denkfouten:** een woord dat elders in de tekst staat ("staat ook in de tekst, maar niet hier"), het woord ernaast,
  één letter fout ("Bijna! Eén letter klopt niet"), het accent.
- **6 eigen teksten** (Claude, nagekeken door de reviewer): *Je me présente* (een Vlaams kind: j'habite à Gand),
  *Les jours de la semaine*, *Frère Jacques* (traditioneel), *Au magasin* (een gesprek), *Ma famille*, *Mon week-end*
  (passé composé, 6de). Elk ≤ 7 regels van ≤ 40 tekens (gebouwd: 7, zodat de hint op 80×24 onder de tekst past).
- **Mijn eigen tekst:** de ouder zet een tekst klaar in **Ouders › Eigen inhoud** (item 7, achteraan, zodat
  de vertrouwde nummers blijven; titel + hoogstens 7 regels; plakken mag: elke Enter is een nieuwe regel, F2 bewaart). Bewaard in de instellingen
  van het kind (een JSON-veld; **geen migratie**). Zonder tekst: "Je mama of papa zet hier een tekst klaar."
  De herhaalbak onthoudt een gat met een vingerafdruk van de tekst: verandert de tekst, dan komt er een nieuw gat.
- Niet in Gemengd (een gat uit een tekst die je niet aan het leren bent, helpt niet); wel in Herhalen.

### 3. Door elkaar (Gemengd Frans)
- **Gemengd** onderaan elk domein met plaats (Lidwoorden, Werkwoorden, Voornaamwoorden, Zinnen, Lezen, Cultuur),
  zoals bij Taal: de onderwerpen van dat domein door elkaar, alleen wat al geoefend werd.
- Woordenschat zit vol (10). Daarom een nieuw item in het Frans-menu: **Door elkaar** › *Heel Frans* (alles van Frans
  wat al geoefend werd) en *Alle woorden* (de woorden van alle thema's). Herhalen › Gemengd oefenen blijft zoals het is.

### Het scherm (80×24)
Cultuur: de gewone meerkeuze. Van buiten leren: de vraag op de band ("Welk woord hoort bij [?]"), daaronder de tekst
(titel vet, maar niet onder 30 rijen; ≤ 7 regels, het gat `[?]` in de accentkleur), daaronder het antwoordvak en de accentbalk.

## Fasen
- [x] 1. Analyse (dit stuk) · [x] 2. Lijsten en teksten + reviewer · [x] 3. Bouwen (kern, model, ouderscherm,
  menu) · [x] 4. Bewijs (suite, aapjes, tmux, /code-review) · [ ] 5. PR, samenvoegen, #141

## Open vragen
- Geen (zelfstandig gekozen; de vader kijkt de weetjes en teksten na in de PR).
