# Klaar voor de verkoop: onboarding en feedback

**Status:** in aanbouw ("actie", 21/12/2026).
**Hoort bij:** mijlpaal 1.2.0 (de ontwikkelaar, 21/12).

## Hervatten (na een compact: lees eerst dit)
- **Nu:** 1.0.1–1.0.10 in `main`; 1.0.11 (de uitdaging en de korte check) is gebouwd: stap 3 is af.
- **Daarna:** fase 5 (de check en de release 1.2.0).

## Wat de ontwikkelaar vroeg (21/12)
De MVP werkt; de volgende mijlpaal maakt het programma klaar voor de verkoop.
1. **Onboarding:** eerst de ouder (of leraar), dan het kind. Het kind vertellen wat het moeilijk vindt. Vragen of er
   **demogegevens** komen (die moeten we nog maken), en of je die wil bekijken of overslaan.
2. **Zeg het ons wordt een functie van ouder/leraar.** Het kind kan nog altijd iets schrijven, maar het gaat naar de
   ouder of leraar; die beslist of het verstuurd wordt. Versturen opent een **e-mail**, zodat de opmerking bij Solve
   It Now aankomt. Lukt e-mail niet (geen e-mailprogramma), dan een andere weg (bv. een API).
3. **Een feedbacktoets overal (F12):** een berichtvak bovenop de oefening die bezig is. De opmerking krijgt
   automatisch mee **waar** het was (het onderwerp, de vraag, het antwoord, het klad, de versie), zodat ze later te
   analyseren is. Wegklikken mag; de oefening loopt gewoon verder.

## Wat er nu is
- [x] `kern/feedback.py`: een opmerking als één regel in `feedback.txt` (tijd, naam, waar, versie, tekst); niets
  wordt verstuurd.
- [x] **Zeg het ons** in het hoofdmenu (kind); de ouder leest alles bij **Ouder/leraar › Opmerkingen**.
- [x] "waar" is nu een korte tekst (het menu); de vraag, het antwoord en het klad zitten er niet in.
- [x] De eerste start: het wachtwoord van ouder/leraar kiezen bij de eerste keer in dat deel, een kind toevoegen bij
  "Wie ben jij?". Geen rondleiding, geen vragen aan het kind.
- [x] F10, F11 en F12 zijn nog vrij (F1 = tips, F3 = Rustig, F4 = NL/FR).
- [x] Er is geen netwerkcode: het programma verstuurt nooit iets.

## Voorstel (Claude), met de open vragen

### A. Feedback met context (F12, overal)
- Eén centrale plek in de invoer (`terminal/scherm.py`): F12 werkt in elk scherm, ook midden in een oefening. Een
  berichtvak ("Wat loopt er mis of wat vind je?"), Enter = bewaren, Esc = weg; daarna precies terug waar je was
  (de vraag, het klad, de tijd van de vraag loopt niet verder).
- De kern bewaart een **opmerking met context**: het onderwerp (kern-id en menupad), het niveau, de vraag zoals het
  kind ze zag, het antwoord tot nu toe, het klad, de tip waar het kind was, de versie, het systeem en de
  venstergrootte. Nieuw in de opslag (een tabel, dus een **migratie**; zie vraag 6).
- Ook in het deel ouder/leraar en in de menu's (dan zonder vraag).

### B. Opmerkingen gaan via ouder/leraar
- Het kind (Zeg het ons of F12) schrijft; de opmerking komt in **Ouder/leraar › Opmerkingen** met de context.
- De ouder of leraar ziet ze, kan er iets bij schrijven, en kiest **Versturen** of **Niet versturen**. Niets gaat ooit
  vanzelf weg.
- **Versturen** opent het e-mailprogramma met een klaargemaakte mail (`mailto:`, standaardbibliotheek): het adres,
  een onderwerp ("Leeravontuur 1.x: opmerking over Breuken › Vereenvoudigen") en de tekst met de context. De ouder
  ziet de mail en klikt zelf op verzenden.
- **Geen e-mailprogramma** (vraag 4): de mail als tekstbestand in Documenten/Leeravontuur, en de tekst op het klembord,
  met het adres op het scherm ("plak dit in je webmail"). Een eigen API (internet, een server van Solve It Now) kan
  later; dat vraagt een server, toestemming van de ouder en een privacyverklaring.

### C. Onboarding (de eerste start)
1. **Welkom** (één scherm): wat Leeravontuur is.
2. **Ouder of leraar:** het wachtwoord kiezen (twee keer), dan "Ben je een ouder of een leraar?" (de woorden
   daarna passen zich aan, bv. "je kind" of "je leerlingen"; zie vraag 3).
3. **Kinderen toevoegen:** naam en leerjaar, eventueel een pincode.
4. **Demogegevens** (vraag 5), **alleen met `--demo`** (de ontwikkelaar, 21/12): start je met
   `leeravontuur.py --demo`, dan vraagt het programma of de demogegevens geladen moeten worden (het demokind, de
   democlas, of overslaan). Zonder `--demo` komt die vraag nooit. De demo blijft apart en is met één klik weg.
5. **Het kind** (bij zijn eerste keer): "Wat vind je moeilijk?" per vak, met een paar kaartjes om aan te vinken
   (bv. *de tafels*, *breuken*, *d/t*, *Frans: de woordjes*), en "Wat vind je leuk?". Wat het kind kiest, komt bij
   de ouder of leraar en zet de eerste onderwerpen klaar in Gemengd oefenen (zie vraag 7).
6. Overal **Overslaan** en later terug te vinden (Ouder/leraar › Instellingen › Rondleiding opnieuw).

## Gekozen (de ontwikkelaar, 21/12)
- **Mijlpaal 1.2.0** "klaar voor de verkoop"; 1.1.0 blijft de 4 kleine punten (#194, #158, #161, #213).
- **Geen e-mailprogramma:** de mail als tekstbestand in Documenten/Leeravontuur, op het klembord, met het adres op het
  scherm. Geen API voorlopig.
- **Demogegevens: allebei.** Een demokind (5de leerjaar, ± 3 weken geschiedenis) voor een ouder die het programma
  probeert, en een democlas met een paar kinderen voor een demonstratie op school. Allebei apart en met één klik weg.
- **De vraag naar de demo komt alleen met het startargument `--demo`** (21/12); een gewone start vraagt het nooit.
- Vraag 6 kreeg als antwoord "sqlite???": uitleg hieronder bij vraag 6.
- **Het e-mailadres** (vraag 2): de ontwikkelaar gaf een voorlopig adres en maakt later een eigen adres. Het adres
  komt **niet in deze (openbare) repo** tot de repo privé wordt (na 1.5): in de code staat één constante zonder adres,
  die bij het bouwen van een uitgave ingevuld wordt.
- **De vragen 3, 6, 7 en 8: de aanbevelingen** ("Ok", 21/12): ouder of leraar kiezen bij de start (alleen de woorden),
  de nieuwe tabel in SQLite (een migratie), "wat vind je moeilijk?" komt bij ouder/leraar en zet die onderwerpen
  bovenaan Gemengd oefenen, en F12 met een knop "Melden".

## Vragen aan de ontwikkelaar
1. **Mijlpaal:** komt dit in **1.1.0** (samen met #194, #158, #161, #213), of in een nieuwe mijlpaal (bv. **1.2.0
   "klaar voor verkoop"**)? *Aanbeveling:* 1.1.0 = de 4 open punten (klein), **1.2.0 = dit** (groot, eigen fasen).
2. **Het e-mailadres** voor de opmerkingen (en om te tonen bij "wachtwoord vergeten").
3. **Ouder of leraar** kiezen bij de start, met aangepaste woorden: ja of nee? *Aanbeveling:* ja, maar alleen de
   woorden; de functies blijven dezelfde tot er een eigen deel voor leraren is.
4. **Geen e-mailprogramma:** volstaat de terugval (tekstbestand + klembord + het adres)? Of wil je nu al een API
   (dan moet er een server komen)? *Aanbeveling:* eerst de terugval; een API later en altijd met toestemming.
5. **Demogegevens:** wat moet de demo tonen, en voor wie (een ouder die het programma probeert, of een school bij een
   demonstratie)? *Aanbeveling:* één demokind in het 5de leerjaar met 3 weken geschiedenis, alleen zichtbaar voor
   ouder/leraar, met een knop "Demo weghalen".
6. **De opslag:** de gegevens staan in **SQLite** (`leeravontuur.db`, `kern/opslag.py`, met `MIGRATIES`). Een
   opmerking met context in een nieuwe tabel betekent één nieuwe migratie: die voegt de tabel toe, verandert niets
   aan wat er al is, en een reservekopie wordt vooraf gemaakt. De oude `feedback.txt` blijft gelezen worden.
   Akkoord met die migratie? *Aanbeveling:* ja.
7. **"Wat vind je moeilijk?"**: alleen een overzicht voor de ouder/leraar, of ook meteen meer oefenen op die
   onderwerpen? *Aanbeveling:* beide: het staat bij de ouder, en het zet die onderwerpen bovenaan Gemengd oefenen.
8. **F12:** goed als toets? Sommige systemen gebruiken F11 en F12 zelf (volledig scherm, ontwikkelaarshulp in een
   browser); in de terminal werkt F12 normaal. *Aanbeveling:* F12, en ook een klikbare knop "Melden" onderaan.

## Wat we doen met "Wat vind je moeilijk?" (de ontwikkelaar, 21/12: alle drie, in deze volgorde)
Wat het kind zegt, is een aanwijzing, geen meting. Daarom samen met een korte instaptoets en met wat het programma
al meet (elk antwoord: juist of fout, de denkfout, de tijd, de tips).
1. **"Voor jou" en zeggen tegenover meten:** bovenaan het hoofdmenu 2–3 voorstellen ("Breuken: even oefenen"), uit
   wat het kind zei en wat het meet; Gemengd weegt de zwakke domeinen zwaarder. Geen "zwak" in de menu's van het
   kind. Ouder/leraar ziet per domein wat het kind zegt naast wat het programma meet (bv. "zegt moeilijk, meet:
   beheerst" = vertrouwen; "zegt niets, meet: wankel" = een blinde vlek).
2. **De instaptoets** (vrijwillig, ± 10 minuten per vak, na "Wat vind je moeilijk?"): 2–3 vragen per domein op het
   eigen leerjaar; goed = een jaar hoger, fout = een jaar lager. Per domein: beheerst, bijna of oefenen. Geen
   score en geen "gebuisd" voor het kind ("Nu weten we waar je kan beginnen.").
3. **Later:** een voorgesteld niveau per domein (na genoeg antwoorden: > 90 % of < 50 % juist; ouder/leraar of het
   kind beslist, nooit vanzelf), een voorstel om het leerjaar hoger of lager te zetten, een uitdaging (vraagstukken,
   Speurneus, snelrekenen) voor wie *Heel moeilijk* beheerst, en elke periode (± 6 weken) een korte check met "zo
   ben je gegroeid".

Gekozen voor stap 1 (21/12): "Voor jou" komt **in ▶ Verder** (geen nieuwe keuze in het hoofdmenu): is er niets om
verder te doen, dan stelt ▶ Verder de voorstellen voor, en een regel onder het menu toont ze. Zeggen tegenover meten
staat **in het rapport** van elk kind (een stuk per domein).

## Fasen (na "actie"; elk een eigen versie, PR en bewijs)
| Fase | Wat |
|---|---|
| 1 | ✔ 1.0.2 Opmerkingen met context in de kern en de opslag (migratie), F12 overal, het berichtvak |
| 3 | ✔ 1.0.3 Onboarding: welkom, ouder/leraar, kinderen, het kind ("wat vind je moeilijk?"), ook bestaande installaties |
| – | ✔ 1.0.4 Stap 1: "Voor jou" in ▶ Verder, zeggen tegenover meten in het rapport |
| – | ✔ 1.0.6 Stap 2: de instaptoets |
| 2 | ✔ 1.0.7 Opmerkingen via ouder/leraar: lezen, aanvullen, versturen per e-mail, de terugval (#224) |
| 4 | ✔ 1.0.8 Demogegevens met `--demo`: het demokind of de democlas, weghalen (#225) |
| – | ✔ 1.0.9 Stap 3, deel 1: een leerjaar per vak, voorstellen voor het niveau en het leerjaar |
| – | ✔ 1.0.11 Stap 3, deel 2: de uitdaging, de check na 6 weken |
| 5 | 1.2.0 Check: tmux 80×24 de hele eerste start, de handleiding, de testlijst, de release |

## Stap 3 (de ontwikkelaar, 21/12: ja op de vier aanbevelingen)
- **Een voorgesteld niveau per domein:** na ≥ 20 antwoorden op één niveau in de laatste 60 dagen: > 90 % juist =
  "klaar voor een niveau hoger", < 50 % = "een niveau lager". Het voorstel staat bij ouder/leraar (bij het kind en
  in het rapport) met één knop **Aanpassen**; nooit vanzelf.
- **Een voorstel voor het leerjaar** (minstens 3 gemeten domeinen): zijn ≥ 2/3 van de domeinen van een vak
  *beheerst* (of *oefenen*), dan "Wiskunde: naar het 6de leerjaar" bij ouder/leraar.
- **Een uitdaging** voor wie *Heel moeilijk* beheerst: in ▶ Verder (Voor jou) een uitdaging uit Vraagstukken,
  Speurneus of Snelrekenen van dat domein.
- **Een korte check per periode** (± 6 weken): ▶ Verder biedt de instaptoets opnieuw aan, alleen voor de domeinen
  die geoefend zijn; daarna "Zo ben je gegroeid" (vroeger tegenover nu, per domein, zonder score).

**Gebouwd in 1.0.11, en zo ingevuld:** de check komt alleen na een instaptoets (anders valt er niets te vergelijken), één
vak per keer en hoogstens 5 domeinen; "Nu niet" = een week later. De uitdaging per domein staat in `UITDAGING`
(`terminal/curriculum/__init__.py`); Verder stelt ze één keer per domein voor zolang het programma loopt.

### Vragen
1. Akkoord met de drempels (≥ 20 antwoorden, > 90 % / < 50 %)? *Aanbeveling:* ja.
2. **Leerjaar per vak** (bv. Wiskunde 6de, Taal 5de): nieuw in de Instellingen van het kind (geen migratie, de
   instellingen zijn JSON). Of alleen één leerjaar voor alles? *Aanbeveling:* per vak.
3. De check elke **6 weken**, of liever na elke schoolperiode (vaste data)? *Aanbeveling:* 6 weken na de vorige.
4. Eén versie (1.0.9) of twee (1.0.9 voorstellen + 1.0.10 uitdaging en check)? *Aanbeveling:* twee.
