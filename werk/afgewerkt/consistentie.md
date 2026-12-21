# Consistentie: één codepad, één stijl

**Status:** gebouwd (0.43.1–0.43.3, samengevoegd 8/12/2026: therif0/leeravontuur#103, #104, #106). Bouwde verder op
`werk/afgewerkt/oude-schermen-weg.md`. **Niets veranderde voor het kind.** Wat overblijft, staat in issues: #102
(afgekapte melding/hint) en #105 (geen `/` in een datum in het ouderdeel); de ontwikkelaar beslist.

## Hervatten (na een compact: lees eerst dit)
- **Nu:** klaar. E1 (0.43.1, #103), E2 (0.43.2, #104) en E3 (0.43.3, #106) zijn samengevoegd.
  Gevonden in E1: afgekapte melding/hint in Vraagstukken en Taal = issue #102 (de ontwikkelaar beslist). De melding-grens
  van het invoer-object (2 eronder, 3 ernaast) en `OPDRACHT_BREED`/`KOP` vond E1 niet: in E2 meegenomen.
- **Eerst opnieuw meten:** de audit is gemeten op 0.40.0; sinds 0.40.1–0.43.0 veranderden `oefenscherm.py`,
  `oefenaar.py`, `rooster.py` en `cijferen.py`. De regelnummers hieronder zijn dus richtwaarden.
- **Bewijs (per commit):** de volledige suite, de lange aapjestest (`LEERAVONTUUR_AAP=3000 LEERAVONTUUR_AAP_SEEDS=20
  LEERAVONTUUR_AAP_RONDES=3`, `-p test_stabiliteit.py`), de Gemengd-aapjestest, `zoals_vroeger`; beelden vergeleken
  (NepScherm, vaste seed, 80×24 en 120×40) met de vorige commit; tmux per soort scherm.
- **Valkuilen:** tests roepen methodes rechtstreeks aan (dood meten met `trace` vanuit `App.start`); de versie en
  tijdelijke paden gelijkmaken voor het vergelijken; geen `chr(k)`, geen nieuwe kleuren.

## Gemeten (0.40.0, `oude-schermen-d`)
- `terminal/` (`*.py` + `schermen/`): 9 281 regels (was 10 044 vóór C). Alles samen: 34 931.
- **Bestanden > 600 regels:** `kern/wiskunde/vraagstukken.py` 1 435 · `kern/taal/werkwoorden.py` 1 023 ·
  `terminal/oefenscherm.py` 913 · `terminal/vraagstuk.py` 807 · `terminal/scherm.py` 696 ·
  `terminal/schermen/ouder.py` 686 · `kern/opslag.py` 648 · `kern/wiskunde/breuken.py` 626 ·
  `kern/wiskunde/hoofdrekenen.py` 620 · `kern/klad.py` 604.
- **Functies > 80 regels (8):** `OefenScherm._stel_gewoon` 164 · `vraag_inhoud` 109 · `_stel_rooster` 103 ·
  `Scherm.menu` 102 · `klad.lees_regel` 97 · `__main__.main` 94 · `VraagstukVakken._stel_vraagstuk` 94 ·
  `teken_vraagstuk` 93.
- **Dubbel:** geen twee functies hetzelfde (ast); wel stukken van 5+ regels: het bewaren na een vraag
  (`oefenscherm.py:179` = `vraagstukvakken.py:150`), `begin_hulp` (`werkwoord.py:38` = `zinsdelen.py:55`). Het echte
  dubbele werk zit in **vier vraag-lussen** (punt 3).

## Inventaris
Per punt: risico · merkt het kind iets? · fase.

**1. Twee codepaden** (✔ grotendeels gedaan in C en D)
- [x] De oude Oefenaar-tekencode, `voortgang.py`, de `teken`-code van de objecten (C, −742 regels).
- [x] Wat nog dood is: `RIJ`, `OPDRACHT_BREED` (`werkwoord.py:21-22`, `zinsdelen.py:22-23`), `KOP`
  (`vraagstuk.py:23`), `LINKS` (`werkwijze.py`, alleen nog vermeld in `venster/klokvenster.py:17`), de attributen
  `eigen_tekst`/`eigen_tip` (gezet in `vraagstuk.py:35,582`, `stappenhulp.py:10-11`, nergens meer gelezen), de
  ongebruikte import `replace` (`schermen/gemengd.py:7`). · laag · nee · E1

**2. "beta"-namen** (✔ D)
- [x] `BetaOefenaar`, `beta*.py`, `BetaMatenOefenaar`, `DOMEINEN`, `oefenaar_klasse`/`oefenaar_voor`/`maten_klasse`.

**3. Dubbele logica**
- [x] **Vier vraag-lussen** met elk hun eigen F1 → spiekbrief, tweede kans, knoppen en bewaren:
  `OefenScherm._stel_gewoon` (`oefenscherm.py:389`), `_stel_rooster` (`:92`), `VraagstukVakken._stel_vraagstuk`
  (`vraagstukvakken.py:69`), `Oefenaar._stel_vraag_scherm` (`oefenaar.py:97`). Dezelfde stukken: de knoppen "naar je
  resultaat/volgende vraag" (`oefenscherm.py:118,418`, `vraagstukvakken.py:98`), `spiek_top` (`:136,448`, `:116`), de
  spiekbrief openen (`:154,472`, `:133`, `oefenaar.py:137`), de tweede kans (`:168,524`, `:78`), bewaren (`:179`,
  `:150`, `oefenaar.py:146`). → Eén lus (`Oefenaar.vraag_lus`) met per soort alleen tekenen en toetsen. · **hoog** ·
  nee (beelden vergelijken) · E2
- [x] **"Tip n van m" op vier plaatsen:** `oefenaar.py:172`, `oefenscherm.py:829`, `taalvakken.py:37` (leest het
  nummer terug uit de tekst met een regex), `vraagstukvakken.py:325` (altijd "van 4"). → Eén functie
  (`tip_titel(i, aantal)`) en het object geeft `tip_nr`/`aantal_tips`. · middel · nee · E2
- [x] **Afbreken:** `regels` twee keer (`oefenscherm.py:66`, `vraagstukvakken.py:40`), `hint_regels`
  (`oefenscherm.py:70`), `uitleg_regels` (`:851`), en 20× `textwrap.wrap` los. → Eén module `terminal/tekst.py`
  (`regels`, `hint_regels`, `uitleg_regels`). · laag · nee · E1
- [x] **De melding en de hint tekenen** gebeurt in `vraag_inhoud` (`oefenscherm.py:689-699`), `teken_rooster`
  (`:238-246`) en `teken_vraagstuk` (`vraagstukvakken.py:202-269`) telkens anders. → Eén `teken_melding_hint(s, r,
  melding, hint)`. · middel · zie vraag 1 · E2
- [x] De tip-code van zinsdelen/werkwoord (`werk/afgewerkt/opruimen.md` 1–2): al samen in `stappenhulp.py`.

**4. Getallen die per scherm verschillen**
- [x] De melding afgekapt op **2** rijen (`vraagstukvakken.py:202`), **4** (`oefenscherm.py:689`) of **6** (`:888`);
  de hint op **2** (`vraagstukvakken.py:203`) of **3** (`oefenscherm.py:693`); de kop op 3 (`:699`). → Eén plaats
  (`indeling.py`: `MELDING_MAX`, `HINT_MAX`). · laag · **zie vraag 1**
- [x] `TAB = 9` vijf keer (`rooster.py:15`, `vraagstuk.py:21`, `werkwoord.py:20`, `zinsdelen.py:21`, `werkwijze.py`);
  de Enter-knop als `10` (`oefenscherm.py:118,418,424,427`, `vraagstukvakken.py:98`) naast `scherm.ENTER`;
  `VAK.get(v.invoer, 12)` twee keer (`oefenscherm.py:505,614`). → `TAB` in `scherm.py` naast `ENTER`/`ESC`; overal de
  naam. · laag · nee · E1
- [x] Maten van vakken: `KLAD_B = 34`, `ONDER_MIN = 5`, `UITLEG_MIN = 5` (`vraagstukvakken.py:35-37`), `HOOG = 7`,
  `KLAD_ONDER = 5`, `DIGI_B` (`oefenscherm.py:43-45`) naast `indeling.py`. → Alle maten van vakken in `indeling.py`.
  · laag · nee · E1

**5. Hetzelfde, andere namen; tekst in een scherm**
- [x] `melding`/`kans_melding` (`oefenscherm.py`, 5×), `tiptekst`/`hint_tekst`/`tab_tekst`/`randtekst`: één
  woordenlijst (in `docs/architectuur.md`), namen gelijktrekken waar het hetzelfde is. · laag · nee · E2
- [x] **Tekst voor het kind in de terminal** (regel 1/2): de tips van een vraagstuk (`vraagstuk.py:533-539`), "… loste
  het zo op. Zit er een fout in?" (`vraagstuk.py:663`), `HINTS`, `ONLEESBAAR`, `LOF` (`werkwijze.py`). → Naar de
  kern (data per soort invoer, de tips bij het vraagstuk). · middel · nee · E2

**6. Te groot** (opsplitsen per taak, niet per grootte)
- [x] `oefenscherm.py` (913): gewone vraag · rooster/objecten · na het nakijken (uitleg, Zo kan het, klad-kolom). De
  lus gaat naar E2 (punt 3), de rest in drie bestanden. · middel · nee · E3 — gedaan: `oefenscherm.py` (wat alle
  vragen delen, ook de uitleg na het nakijken), `vraag_gewoon.py`, `vraag_object.py`.
- [x] `_stel_gewoon` (164), `_stel_rooster` (103), `_stel_vraagstuk` (94): vanzelf kleiner door de ene lus (E2).
- [x] `vraag_inhoud` (109), `teken_vraagstuk` (93): meten en tekenen apart. · middel · nee · E3 — bewust niet: meten
  gebeurt door te tekenen op een `_Meetvlak`, zodat meten en tekenen nooit uit elkaar lopen (één codepad).
- [x] `vraagstuk.py` (807): Oplossen, Speurneus en Schatten elk een eigen bestand. · laag · nee · E3 — `speurneus.py`, `schatten.py`.
- [x] Laten zoals het is (geen schermen, of al één taak): `kern/wiskunde/vraagstukken.py` (data: de structuren),
  `kern/taal/werkwoorden.py`, `Scherm.menu`, `klad.lees_regel`, `__main__.main`. · — · — · niet

**7. Tests**
- [x] Dubbele hulpjes: `speel_zin` 5× (`test_taal_scherm.py:34,149`, `test_taal_werkwoorden.py:469`,
  `test_taalvakken.py:25,162`), `laatste` 2× (`test_taalvakken.py:29,165`), `speel_vast` 3× (`test_gemengd.py:82`,
  `test_oefenscherm.py:305,633`), en `vraagbeeld`, `ergens`, `staat_in` die elk bestand opnieuw importeert. → Eén
  `tests/hulp.py`. · laag · nee · E3 — gedaan voor `staat_in`, `plek`, `leestekst`, `vraagbeeld`,
  `laatste`; `speel_zin` en `speel_vast` blijven per bestand (ze spelen elk iets anders).
- [x] Tests die naar posities kijken: `("klik", y, x)` 1× (`test_schermen.py`), `splitlines()[n]`/vaste kolommen in
  `test_oefenscherm.py` (5), `test_schermen.py` (3), `test_taalvakken.py` (2). → Tekst en klikzones. · laag · nee · E3 — de klik gaat nu via de zone; de
  `splitlines()[n]` testen de indeling zelf (de reeks op rij 1, de voetregel onderaan) en blijven.
- [x] Gat: `Ouderdeel.wachtwoord_wijzigen` en `vraag_datum` lopen in geen enkele test. → Twee tests. · laag · nee · E3 — gedaan; daarbij gevonden: een `/` kan je
  niet typen in de datum (issue #105, de ontwikkelaar beslist).

**8. Documenten over code die er niet meer is**
- [x] Docstrings die naar het weggehaalde `Oefenaar._stel_vraag` verwijzen ("zoals Oefenaar._stel_vraag", 9× in
  `oefenscherm.py`, `vraagstukvakken.py`), `eigen_tekst` in `vraagstuk.py:4-5`, `werkwoord.py:2`, `zinsdelen.py:2`,
  `docs/architectuur.md` (de haakjes van een invoer-object). · laag · nee · E1
- [x] De structuurkaart (`leeravontuur structuur/`, momentopname 0.28.0, met een noot over 0.39.1–0.40.0). · zie
  vraag 3 · E3 — bijgewerkt voor 0.43.3 (zie de README van de kaart).

## Fasen (elk: eigen branch, gestapeld, PR naar `main`, herstelversie, CHANGELOG "niets verandert voor het kind")
Aangepast tegenover de opdracht: de C en D van de opdracht zijn al gebouwd (0.39.1, 0.40.0). De rest wordt E1–E3,
in een volgorde waarin elke stap de volgende kleiner maakt.
- **E1 · 0.43.1 — Dood weg, één plaats voor getallen en afbreken.** Punt 1 (rest), 3 (afbreken), 4 (zonder de
  waarden te veranderen), 8 (docstrings). Klein, per bestand een commit.
- **E2 · 0.43.2 — Eén vraag-lus.** Punt 3 (de vier lussen, "Tip n van m", melding en hint), 5. Het grote stuk:
  na elke stap de beelden vergelijken op alle soorten schermen.
- **E3 · 0.43.3 — Opsplitsen, testhulp, documenten.** Punt 6, 7, de structuurkaart. Daarna het stoppunt met een
  volledig verslag.

## Beslist (de ontwikkelaar, 8/12: "de meest efficiënte en effectieve methode om consistentie en stabiliteit te waarborgen")
Claude koos dus de aanbevelingen:
1. **Afkappen (melding, hint):** in E1 alleen één plaats met namen (`indeling.py`), dezelfde waarden: niets
   zichtbaar. Nakijken of er bij Vraagstukken of Taal echt tekst wegvalt; zo ja: een GitHub-issue, de ontwikkelaar beslist.
2. **Tekst voor het kind naar de kern:** ja, in E2, woord voor woord dezelfde teksten.
3. **De structuurkaart:** alleen wat veranderde sinds 0.28.0, plus `index.json`, in E3.
4. **E1–E3 na elkaar zonder stop**, één verslag op het einde; toch stoppen na E2 als er één beeld verschilt (en bij
   de gewone stopredenen van CLAUDE.md).
