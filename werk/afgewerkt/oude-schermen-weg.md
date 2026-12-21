# De oude schermen weg: één codepad, een slanke app

**Status:** gebouwd (0.38.0–0.40.0, samengevoegd 6/12/2026: therif0/leeravontuur#92, #93). Doel van de ontwikkelaar: "de oude schermen weg en de app
weer slank". Dit is fase 8 van `werk/afgewerkt/schermen.md` ("Beta → iedereen"); de voorwaarde daar ("het testkind oefende een tijd
op de nieuwe schermen") vervalt: de ontwikkelaar beslist nu.

## Hervatten (na een compact: lees eerst dit)
- **Nu:** klaar. Alle fasen A–D zijn samengevoegd; het vervolg is de audit `werk/afgewerkt/consistentie.md`.
- **Wacht op de ontwikkelaar:** niets (de release van 0.40.0: `release-0.40.0.sh`, de sessie mocht geen tag maken).
- **Bewijs:** de volledige suite, de lange aapjestest (`LEERAVONTUUR_AAP=3000 LEERAVONTUUR_AAP_SEEDS=20
  LEERAVONTUUR_AAP_RONDES=3`, `-p test_stabiliteit.py`), de Gemengd-aapjestest (`-p test_gemengd.py -k aapjes`) en de
  beelden vergeleken met de vorige fase (NepScherm, vaste seed, 80×24 en 120×40).
- **Valkuilen:** tests roepen oude methodes rechtstreeks aan (meet met `trace` vanuit `App.start`, niet alleen over
  de suite); tijdelijke paden en de versie in de beelden gelijkmaken voor het vergelijken.

## Inventaris (6/12, main fb0f096)
**De schakelaar** (kiest oud of nieuw):
- [x] `terminal/beta.py`: `aan` weg; `oefenaar_klasse`, `oefenaar_voor` kiezen altijd nieuw (namen opruimen: fase D)
- [x] `terminal/schermen/eenheden.py`: `maten_klasse` = altijd BetaMatenOefenaar
- [x] gebruikt in `app.py` (Herhalen, Verder), `curriculum/modi.py`, `schermen/gemengd.py` (ongewijzigd: kiezen altijd nieuw)
- [x] `kern/instellingen.py`: `nieuwe_schermen` blijft in de JSON, niemand kijkt er nog naar
- [x] `schermen/ouder.py`: Weergave › item 7 "Nieuwe schermen" weg
- [x] `LEERAVONTUUR_BETA` weg (startargumenten, architectuur, structuurkaart-woordenlijst; CHANGELOG blijft)

**Oude tekencode** (alleen het oude scherm gebruikt ze; precies te meten in fase C):
- [x] `terminal/oefenaar.py`: `_stel_vraag` (357 r.), `teken_scherm`, `voortgang` weg; `_stel_vraag_scherm` blijft
  (Eenheden en de tabel gebruiken het nog)
- [x] `terminal/voortgang.py` weg (alleen de oude Oefenaar gebruikte het); ook `Kladblad.teken_kader`
- [x] de eigen `teken`-code van de invoer-objecten: weg in `vraagstuk.py` (−200), `werkwoord.py` (−80),
  `zinsdelen.py` (−46). De rest van die bestanden loopt nog: de nieuwe schermen gebruiken de objecten (toetsen,
  `vak_regels`, `teken_controle` …). `tabel.py` en `rooster.py`: hun `teken` is ook het nieuwe scherm (blijft).
- [x] `MatenOefenaar`: `BetaMatenOefenaar` weg, `MatenOefenaar` is een gewone Oefenaar (fase D)

**Tests:** 736 tests; op de nieuwe schermen falen er **33** (`LEERAVONTUUR_BETA=1`): test_schermen 18 (Werkwijze,
Vraagstuk, Reeks), test_taal_werkwoorden 10, test_taal_scherm 3, test_grootheden 1, test_cijferen 1. Ze kijken naar
teksten of plaatsen van het oude scherm. ✔ 0.38.0: alle 33 bewaken nu de nieuwe schermen; `tests/test_schermen.py`
zet `LEERAVONTUUR_BETA=1` als standaard (hulp: `staat_in`, vindt een zin ook als een vak hem breekt).
- [x] `tests/test_beta.py`, `test_beta_taal.py`, `test_nieuwe_schermen.py`: de vergelijkingen oud ↔ nieuw (0.39.0:
  wat de oude schermen bewaarden, staat vast in `tests/vast/bewaard_vroeger.json`; `zoals_vroeger` vergelijkt)

**Blijft (geen oud scherm, één codepad):** de menu's, de leerstof, Snelrekenen, het einde van een reeks, ouderdeel,
winkel. Die in de nieuwe stijl zetten is fase 7 van `werk/afgewerkt/schermen.md`: niet in dit plan (zie vraag 3).

## Fasen
Elke fase: eigen branch en PR, de volledige suite + aapjestest groen, tmux 80×24 (en 120×40), dan stoppen.

**A · 0.38.0 — De tests op de nieuwe schermen.** ✔ Niets verandert voor het kind (op één fout na: het hulpje na
een eerste fout viel op 80 × 24 na 2 regels weg; nu tot 4 regels).
- De 33 tests zo herschrijven dat ze hetzelfde gedrag op de nieuwe schermen bewaken (zelfde bewaarde antwoorden,
  zelfde werkwijze: klad, tips, tweede kans, leerstof), via klikzones en rollen, niet via plaatsen.
- De standaard in de tests wordt "nieuw"; de oude schermen houden alleen nog hun vergelijkingstests.
- Bewijs: suite groen met de standaard; geen test meer die alleen het oude scherm bewaakt (lijst in de PR).

**B · 0.39.0 — De schakelaar weg.** ✔ Iedereen krijgt altijd de nieuwe schermen.
- `beta.aan` & co. weg: Oefenaar = de nieuwe Oefenaar; Ouders › Weergave zonder "Nieuwe schermen".
- `nieuwe_schermen` in de JSON van een kind: wordt genegeerd (geen migratie; gouden regel 4: niets wissen).
- `LEERAVONTUUR_BETA` weg (startargumenten, architectuur).
- Bewijs: een kopie van echte gegevens met de schakelaar uit → opent op de nieuwe schermen, alles bewaard.

**C · 0.39.1 — De oude tekencode weg.** ✔ −742 regels in `terminal/` (10 044 → 9 302).
- Meten wat nooit meer loopt met `trace` uit de standaardbibliotheek (`python3 -m trace --count` over de suite en
  de aapjestest), dan weghalen in kleine commits per bestand; na elke commit de suite.
- Ook: de vergelijkingstests oud ↔ nieuw (vervangen door de tests van fase A).
- Bewijs: het aantal regels vóór/na in de PR; de aapjestest (lang) groen.

**D · 0.40.0 — Eén Oefenaar, nette namen.** ✔ Opruimen zonder gedrag te veranderen (beelden: 0 verschillen).
Gekozen: `beta.py` → `oefenscherm.py` (mengklasse `OefenScherm`), de vaste waarden in `werkwijze.py` (anders een
kring van imports); de tip-code van zinsdelen/werkwoord was al samen (`stappenhulp.py`).
- `BetaOefenaar` in `Oefenaar` (geen "beta" meer in de code): `beta.py` → in `oefenaar.py` of `oefenscherm.py`,
  `beta_taal.py` → `taalvakken.py`, `beta_vraagstuk.py` → `vraagstukvakken.py` (keuze in de PR).
- De dubbele tip-code van zinsdelen/werkwoord samen (`werk/afgewerkt/opruimen.md`, punt 1 en 2), als ze er dan nog is.
- Documenten: `docs/architectuur.md`, de structuurkaart (`leeravontuur structuur/`), CLAUDE.md,
  `werk/afgewerkt/schermen.md` (fase 8 ✔), `docs/testlijst.md`.
- **Compact-regel** (de ontwikkelaar, 6/12): in CLAUDE.md één regel die naar het actieve werkbestand wijst (Status: in
  aanbouw, het blok "Hervatten" en de regel "Nu"); in `werk/README.md` het vaste blok Hervatten als sjabloon (Nu,
  Wacht op de ontwikkelaar, Bewijs, Valkuilen).
- Daarna: de audit `werk/afgewerkt/consistentie.md` (taak van de ontwikkelaar, 6/12: inventaris, fasen, vragen; stoppen, bouwen pas na
  "actie").

Daarna (apart, als issue of eigen werkbestand): #85, #86 (kleine dingen op de nieuwe schermen), fase 7.

## Beslist (de ontwikkelaar, 6/12)
- A, B, C, D als "grotere stukken": één akkoord, een PR per versie, **stoppen na B** (de ontwikkelaar test met het testkind),
  dan C en D in één keer.
- B haalt "Nieuwe schermen" uit het ouderdeel (geen terugweg).
- Fase 7 (menu's, leerstof, Snelrekenen, einde van een reeks): **geparkeerd**, eigen verbeteringen later (de ontwikkelaar
  heeft zijn ideeën op papier).
- Versies 0.38.0 … 0.40.0; **alleen een release voor 0.40.0** (de laatste), geen tussenreleases.

## Vragen voor de ontwikkelaar (met aanbeveling) — beantwoord, zie Beslist
1. **Volgorde en stoppunten:** A, B, C, D na elkaar als "grotere stukken" (één akkoord, een PR per versie, één
   verslag op het einde)? *Aanbeveling:* ja, maar **stop na B** (dan gebruikt iedereen alleen nog de nieuwe
   schermen; jij test even met het testkind), en C+D daarna in één keer.
2. **"Nieuwe schermen" uit het ouderdeel halen** in B (de ouder kan niet meer terug)? *Aanbeveling:* ja; een
   terugweg houden betekent de oude code houden.
3. **Fase 7** (menu's, leerstof, Snelrekenen, einde van een reeks in de nieuwe stijl) hoort **niet** bij dit plan?
   *Aanbeveling:* niet erbij: die schermen hebben maar één codepad, dus ze maken de app niet dik. Eerst slank,
   dan mooi.
4. **Versienummers** zoals hierboven (0.38.0 … 0.40.0)? *Aanbeveling:* ja.
