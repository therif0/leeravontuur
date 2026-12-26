# Leeravontuur wordt Zevenmijl

**Status:** afgewerkt: 1.52.0 (25/12/2026)

## Stand
- **Nu:** alles is gebouwd. Pas samenvoegen als 1.51.0 uitgebracht is.
- **Nog voor de ontwikkelaar:** op een echte Windows-computer kijken (`docs/testlijst.md`, 0aa).

## Waarom
De naam is beslist. Wat een kind, ouder of leraar ziet, krijgt de nieuwe naam en de laars. Wat het programma vanbinnen gebruikt, blijft.
Geen enkel kind verliest werk, en elke oude code en map blijft werken.

**Ander werk:** geen. Er staat geen pull request open en elke branch op GitHub zit in `main`.

## Gekozen (de ontwikkelaar, 25/12)
**De naam**
- Altijd *Zevenmijl*: één woord, met een hoofdletter. Op het titelscherm in grote letters. De toetsen: *Zevenmijl Toetsen*.
- `Zevenmijl.exe` en `Zevenmijl-1.x.0-Windows.zip`.
- *Solve It Now* blijft de maker. De 2 zinnen van het motto blijven letterlijk zo.
- De naam staat op één plaats: `NAAM` in `leeravontuur/__init__.py`.

**De laars** (gekozen op 25/12: *Classic*, getekend met Claude Design; dit vervangt de laars van de website uit de opdracht)
- 15 × 16, dus 8 regels in de terminal. De tekening staat op één plaats. Het titelscherm, de iconen en het papier worden daaruit gemaakt.
  Niet hertekenen.
- `#` is geel (220, `#ffd700`), `+` is donkerder geel voor de boord en de zool (172, `#d78700`).
- In één kleur is er een eigen tekening: lege rijen scheiden de boord en de zool. Nooit elke `+` in een `#` veranderen, want dan verdwijnen ze.
  Die versie is er voor papier, `--geen-kleur`, `--contrast` en een terminal die de 2 gelen niet uit elkaar houdt.
- Wel: titelscherm, icoon van het programma en de snelkoppelingen, papier, handleiding.
- Niet: oefeningen, menu's, rapporten, winkel. Geen "mijlen".

```
2 kleuren          1 kleur
++++++++.......    ########.......
++++++++.......    ########.......
.######........    ...............
.######........    .######........
.######........    .######........
.######........    .######........
.######........    .######........
.######........    .######........
.#######.......    .#######.......
.#########.....    .#########.....
.############..    .############..
.##############    .##############
.##############    .##############
.##############    ...............
.++++++++++++++    .##############
.++++...+++++++    .####...#######
```

**Website en e-mail:** constanten naast `NAAM`, met een schakelaar die uit staat. Uit = niemand ziet ze. Aan = het webadres op het
titelscherm, onderaan elk blad en in `--versie`. Beide standen krijgen een test. `feedback.ADRES` blijft. Het programma maakt nooit zelf
verbinding met internet.

**De map in Documenten:** nieuwe bestanden in `Documenten/Zevenmijl`. De oude map blijft staan, en zoeken gebeurt in allebei.

**Startbestanden:** 4 nieuwe (`zevenmijl-…`). De 4 oude blijven en starten de nieuwe.

**Geen databankmigratie.** Eén tussenversie voor alles samen.

## Inventaris
Geteld met `git grep -i leeravontuur` op `f0576d4`: 1967 regels in 471 bestanden, en 2 keer de naam met spaties ertussen. Elke regel zit in
een van de groepen hieronder.

### A. Verandert: het programma
| Plaats | Wat |
|---|---|
| `leeravontuur/__init__.py` 1, 3 | `NAAM` en de beschrijving |
| `leeravontuur.py` 2, 11 | beschrijving; de melding bij een te oude Python (moet zonder import van het pakket werken) |
| `__main__.py` 1, 36, 60, 61, 69 | hulptekst en snelkoppelingen op Linux |
| `kern/feedback.py` 155, 156, 187 | onderwerp en tekst van de mail |
| `kern/rapporten.py` 345, 375 | bestandsnamen bij het exporteren |
| `kern/toetsen/verslag.py` 90 | *gemaakt met … (versie)* |
| `kern/paden.py` 23, 44, 45, 54 | de map in Documenten, `vindplaatsen()` |
| `kern/logo.py` 2 · `kern/toetsen/deel.py` 120 · `papier/openen.py` 9 | uitleg in de code over die map |
| `papier/pagina.py` 15, 349 | onderaan het blad; de zin bij de antwoorden |
| `terminal/app.py` 41, 332 | `HOOFD`; de naam op het titelscherm |
| `schermen/ouder.py` 29, 238, 342, 1166 | `HOOFD`; de map; *Stoppen op slot* |
| `schermen/reeksen.py` 9 · `schermen/winkel.py` 13, 146 | `HOOFD` |
| `schermen/instaptoets.py` 14, 48 · `schermen/demo.py` 22, 34 · `schermen/kinderen.py` 6, 11, 79 | de kruimel |
| `schermen/onboarding.py` 9, 27, 38, 60, 93, 116 | de kruimel en 3 zinnen |
| `schermen/noodmap.py` 17, 24 | `lees mij.txt` in de noodmap |
| `schermen/toetsdelen.py` 34 · `toetsdeur.py` 113 · `toetsklas.py` 122 · `toetsverslag.py` 1, 55, 203 | *Zevenmijl Toetsen*; de map |
| `venster/klokvenster.py` 31 | titel van het klokvenster |

In `leeravontuur/inhoud/` (oefeningen, teksten, woorden) staat de oude naam nergens.

### B. Verandert: starten, bouwen, hulpjes en tests
| Plaats | Wat |
|---|---|
| `leeravontuur-win.bat`, `-linux.sh`, `-toetsen-win.bat`, `-toetsen-linux.sh` | elk regel 2; ze starten voortaan het nieuwe bestand |
| `.github/workflows/windows-bouwen.yml` 74, 81, 88, 92, 99, 116 | exe, map, controle en zip |
| `.github/workflows/windows-release.yml` 73 | naam van de zip |
| `tools/windows_bundle_smoke.py` 12 · `tools/licentie_maken.py` 73 | hulptekst |
| `tools/woordcontrole.json` 729 | de nieuwe naam moet erbij als gekend woord |
| `tests/ci_niveau.py` 25 | ook de nieuwe startbestanden horen bij niveau Maximum |
| `docs/tools/schermafdrukken.py` 276 · `docs/tools/scenarios.py` 1182 | wachten op de naam op het scherm |
| `werk/dagboek/dagboek_demo.py` 24, 331 | kruimel in de proef |
| tests: `afdrukken`, `eerlijk_bewaren`, `gemengd`, `lopend`, `melden`, `menu_architecture`, `onboarding`, `ouder`, `schermen`, `starten`, `t3_spelling`, `toets_toezicht`, `uitgave`, `vakken`, `wiskunde_gemengd` | 15 tests met de naam als tekst: voortaan `NAAM` |

Nagekeken en goed zoals het is: `tools/release_notes.py` en `tools/uitgave.*` zoeken op `-Windows.zip`, niet op de naam.

### C. Verandert: documenten
| Plaats | Regels |
|---|---|
| `README.md` | 1, 6, 113, 114; ook de nieuwe startbestanden (125, 131, 134, 141) |
| `CLAUDE.md` | 1; startbestanden (53) |
| `LICENSE` · `werk/licentietekst.md` | 1 · 1, 5 (alleen de naam) |
| `docs/architectuur.md` | 31; plus de tabel met namen die blijven |
| `docs/bijbel.md` · `docs/testlijst.md` | 1, 3 · 103, 159, 165, 179, 184, 186, 225, 229, 233, 235, 446 |
| `docs/handleiding/README.md` · `ouderdeel.md` | 1, 3, 90, 186 · 75, 85, 114, 119, 166, 226, 230, 245 |
| `docs/handleiding/problemen-oplossen.md` · `startargumenten.md` | 5, 28, 45, 50, 55, 57, 87 · 34, 43, 44, 92, 97, 110 |
| `docs/handleiding/snelgids.html` | 6, 7, 46, 55, 322, 342, 657, 761, 880 (4 daarvan zijn schermafdrukken) |
| `docs/handleiding/beelden/` | 182 van de 184 svg's, en `klokvenster-scherm.png` (de titel van het venster) |
| `werk/afdrukken.md` · `werk/toetsen.md` · `werk/windows-scholen.md` | 19, 55, 59, 90, 106, 148, 152 · 396 · 22, 30, 41 |

In `docs/koers.md` en `docs/veelgestelde-vragen.md` staat de oude naam niet: daar is niets te doen.

### D. Blijft
| Wat | Waar | Bewaakt door |
|---|---|---|
| de gegevensmap | `kern/paden.py` 15, 17, 19 | **nog geen test**: komt in fase 1, voor de 3 systemen |
| `leeravontuur.db`, reservekopieën | `kern/opslag.py` | `test_stabiliteit`, maar de naam zelf nog niet: fase 1 |
| `leeravontuur.lock` | `kern/slot.py` 14 | **nog geen test op de naam**: fase 1 |
| `LEERAVONTUUR-TOETS-1`, `LEERAVONTUUR-KLAS-1` | `kern/toetsen/deel.py`, `toetsmap.py` | **nog geen**: bestanden uit 1.51.0 komen als voorbeeld in `tests/` |
| `LT1-` en de bladcodes | `kern/toetsen/deel.py`, `kern/blad.py` | `test_toets_delen` met `oude_deelcodes.json`; van een bladcode **nog geen** oude: ook een voorbeeld uit 1.51.0 |
| `LA1-`, `HV-`, `HO1-`, `leeravontuur-herstel-1:` | `kern/licentie.py`, `kern/herstel.py` 25 | `test_licentie`, `test_herstel`; een vaste oude ontgrendelcode komt erbij |
| `~/.leeravontuur/geheim.key` | `tools/licentie_maken.py` 33 | fase 1 |
| alle `LEERAVONTUUR_…` | overal | de bestaande tests gebruiken ze |
| het pakket, `leeravontuur.py`, `oefeningen.py` | overal | `test_starten` |
| de repo, haar links, oude tags en releases | `README.md`, `werk/` | niet nodig |
| tijdelijke mappen en de naam van `uitgave.py` bij GitHub | `kern/demo.py`, `docs/tools/`, `tools/uitgave.py` 84 | intern, niemand ziet ze |

### E. Geschiedenis: niet aanpassen
Oude stukken in `CHANGELOG.md`, `werk/afgewerkt/`, `docs/voorstel-*.md` (samen 185 regels). Ook `werk/vaardigheidspunten.md` 24 en
`werk/wiskunde/splitsen.md` 77: daar staat wat de ontwikkelaar toen zei.

### F. Niet in de opdracht genoemd
`docs/plan.md` 1, 27, 575, 588 · `docs/todo.md` 1 · `docs/taal.md` 86 · `docs/werkwijzen.md` (nu in `werk/afgewerkt/`) 69 · `docs/leerkracht-coach.md` 46: zie antwoord 8.

## Wat ik vond in de code
Dit lost de opdracht niet vanzelf op. Het zit in de fasen, tenzij de ontwikkelaar anders beslist.

1. **Een reeks die halfweg bewaard is, bewaart de oude kruimel.** Wie na de update op *Verder* klikt, ziet nog *Leeravontuur › …*. Bij het
   openen komt de eerste naam voortaan altijd uit `NAAM`. Aan de gegevens verandert niets.
2. **Oude opmerkingen van een kind** tonen waar ze gemaakt zijn, met de oude naam. Dat blijft: het zijn bewaarde gegevens.
3. **Een oudere tag bouwen loopt vast.** De bouw van nu zoekt dan een *Zevenmijl.exe* die *Leeravontuur* antwoordt, en een icoon dat er nog
   niet was. De bouw leest de naam voortaan uit de code van die tag. Zo werken oud en nieuw.
4. **Het startbestand vervangt zichzelf** bij het bijwerken op Windows. Het oude bestand moet daarom ook goed gaan tijdens die ene update.
   Dat krijgt een test, van 1.51.0 naar de nieuwe versie.
5. **`Documenten` met `LEERAVONTUUR_DOCUMENTEN`:** die map gaat voor, dan is er geen oude en nieuwe.
6. **`--ascii`:** de halve blokjes worden daar `_` en `"`. Dat is geen laars meer. Voorstel: daar geen laars.
7. **De kleur op het titelscherm:** kleuren gaan via een rol. De 2 gelen krijgen elk een rol in `terminal/thema.py`, alleen voor de laars.
   Kent de terminal ze niet, dan komt de tekening in één kleur.

## Antwoorden (de ontwikkelaar, 25/12: akkoord met alle aanbevelingen)
1. **De laars:** *Classic* (hierboven).
2. **1.51.0** wordt eerst uitgebracht, vóór de nieuwe naam op `main` komt. Dat doet de ontwikkelaar.
3. **Het webadres** mag in de code. Het e-mailadres komt er pas in als de mailbox bestaat.
4. **Een logo wissen:** dan geldt weer het logo in de oude map. Het scherm toont altijd uit welke map het logo komt.
5. **Toetsbestanden:** het nieuwste bovenaan, uit welke map het ook komt. Bij het logo gaat de nieuwe map voor.
6. **Kleine iconen:** elk vakje een heel aantal pixels.
7. **De versie:** 1.52.0.
8. **De 5 documenten bij F:** 4 krijgen de nieuwe naam, van `plan.md` alleen de titel.

## Fasen
| Fase | Wat | Klaar als |
|---|---|---|
| **0** | deze inventaris | de ontwikkelaar heeft ze gelezen |
| **1** | eerst voorbeelden maken met 1.51.0 (toetsbestand, klasmap, bladcode, ontgrendelcode, databank); dan de naam op één plaats, alle schermen en teksten, de map in Documenten, de constanten (uit) | suite groen, met de test op de oude naam |
| **2** | de laars: raster, titelscherm (getekend met Claude Design, 25/12), iconen, papier | de ontwikkelaar heeft de schermen en een blad gezien |
| **3** | startbestanden, snelkoppelingen, Windows-bouw | oud en nieuw starten; `Zevenmijl.exe --versie` klopt in CI |
| **4** | documenten, handleiding, schermafdrukken | `tests/test_handleiding.py` groen, geen dode links |
| **5** | nakijken en uitbrengen als één tussenversie | de lijst hieronder is afgevinkt |

**De test op de oude naam** zoekt in het programma, de startbestanden, `tools/`, `.github/` en de actieve documenten. Wat mag blijven, staat
in één lijst met een reden. De documenten komen erbij in fase 4.

## Fase 1: gebouwd
- `NAAM`, `NAAM_TOETSEN` en `OUDE_NAAM` in `leeravontuur/__init__.py`. Elk scherm, elke export, elk blad en elke mail gebruikt ze.
- `paden.documenten_mappen()`: eerst `Documenten/Zevenmijl`, dan de oude map. `logo.kies()` zegt ook uit welke map het logo komt.
- `webadres()` met de schakelaar `WEB_AAN` (uit).
- `tests/test_oude_naam.py` met `tests/oude_namen.json`: een klastoets, 3 bladcodes en een ontgrendelcode, gemaakt met 1.51.0.

**Keuzes**
- Er is nog geen constante voor het e-mailadres: een lege die niemand gebruikt, keurt `test_opgeruimd` af. Ze komt erbij met de mailbox.
- Oude toetsbestanden stonden al in `tests/oude_deelcodes.json`. Een oude databank komt niet in `tests/`; die vergelijking is met de hand
  gedaan en komt in fase 5 opnieuw.
- De startbestanden en `.github/` staan nog in de lijst `LATER` van de test, tot fase 3. Tot dan is de Windows-bouw op deze branch rood.

**Bewijs:** 143 testbestanden met 2639 tests, met de lange aapjestest. Eén was rood door de proef zelf (`test_bijwerken` bouwde een kopie
zonder naam); verbeterd en opnieuw gedraaid. In tmux 120×30 deden 1.51.0 en deze versie dezelfde stappen op dezelfde gegevens: alle
schermen zijn gelijk op de naam na, en de regel met de map van het logo. Elke rij in de databank is dezelfde. Een reeks die in 1.51.0
halfweg stopte, gaat verder met de nieuwe naam. De 2 versies kunnen niet ongemerkt samen open.

## Fase 2: gebouwd
- `kern/laars.py`: de laars, op één plaats. `tests/test_laars.py` bewaakt dat alles haar volgt.
- `terminal/titelbeeld.py` en `App.startscherm`: het titelscherm van de ontwikkelaar, een landschap met de laars en 7 mijlstenen.
- `tools/icoon.py` maakt `inhoud/icoon/zevenmijl.ico` (16, 32, 48, 256), `.png` en `.svg`. Het klokvenster heeft hetzelfde icoon.
- Onderaan elk blad een kleine laars in één kleur, even hoog als de tekst.

**Keuzes** (anders dan in de code van Claude Design)
- De naam komt uit `NAAM` en de laars uit `kern/laars.py`, niet nog eens in het titelscherm.
- *Wordt niet bewaard* staat ook op dit scherm rechtsboven, al is de titelbalk er weg.
- Het webadres staat op de regel met de versie, als de schakelaar aan staat.
- Toetsen tijdens de stap van de laars tellen niet mee: anders kiest wie 2 keer drukt meteen het eerste kind.
- In een laag venster zat 's morgens iets half achter de laars. Het staat nu wat meer naar rechts.
- Iconen van 16 en 32 zijn de laars alleen. Vanaf 48 staat ze op het donkere vlak van de website.

**Voor fase 4:** `docs/tools/schermafdrukken.py` wacht op de naam als tekst, maar op het titelscherm staan nu grote letters; en `tmux capture-pane`
heeft `-N` nodig, anders valt de kleur rechts in het beeld weg.

**Bewijs:** de volledige suite met de lange aapjestest: 145 testbestanden, 2648 tests. Er waren er 2 rood: `test_afdrukken` (kende de laars
in de voet nog niet) en `test_woordcontrole` (de lijst was nog niet bijgewerkt). Verbeterd, en die bestanden opnieuw gedraaid: groen. In tmux bekeken: 120×30 en 120×40, de
4 momenten van de dag, de stap van de laars, de demo, `--geen-kleur`, `--contrast`, `--ascii` en een terminal met 8 kleuren. Op 168 bladen
naast 1.51.0: evenveel bladzijden, en de voet is even hoog. Het icoon in het klokvenster is nagekeken op Linux. Niet nagekeken: Windows.

## Fase 3: gebouwd
- 4 nieuwe startbestanden (`zevenmijl-win.bat`, `-linux.sh`, `-toetsen-win.bat`, `-toetsen-linux.sh`). De 4 oude starten enkel de nieuwe.
- De snelkoppelingen op Linux hebben de nieuwe naam en de laars.
- De Windows-bouw leest de naam uit de code van die versie: `Zevenmijl.exe` in `Zevenmijl-1.52.0-Windows.zip`, met het icoon van de laars.
  Een oudere tag bouwt nog met haar oude naam en zonder icoon.
- `tools/windows_bundle_smoke.py` kijkt na of de laars echt in de `.exe` zit.
- `test_bijwerken`: een snelkoppeling van 1.51.0 werkt tijdens de update zelf en de keer daarna, op Linux en op Windows.

**Keuzes**
- De bestanden van de snelkoppelingen (`leeravontuur.desktop`) houden hun naam: zo vervangt de nieuwe de oude. Wie de nieuwe naam en de laars in
  het menu wil, voert `--snelkoppeling` één keer opnieuw uit. Tot dan blijft de oude gewoon werken.
- Een `.bat` kan op Windows geen eigen icoon hebben. De `.exe` uit de zip wel.

**Bewijs:** de volledige suite met de lange aapjestest is groen (145 testbestanden, 2651 tests). Niveau Maximum op GitHub is
helemaal groen, op Linux en Windows: `Zevenmijl.exe` start en heeft de laars.

## Fase 4: gebouwd
- De README, de licentie, de handleiding, de snelgids, de testlijst en de andere actieve documenten hebben de nieuwe naam. De README, de
  handleiding en de snelgids hebben bovenaan de laars.
- Een korte uitleg over de vroegere naam staat in de README en in *Problemen oplossen*: niets is weg, en de gegevensmap houdt haar naam.
- `docs/architectuur.md` heeft een tabel met alles wat de oude naam houdt, en waarom.
- Alle schermafdrukken zijn opnieuw gemaakt (182 beelden en het klokvenster), met de versie van nu.
- `tests/test_oude_naam.py` kijkt nu ook de documenten en de beelden na.

**Keuzes**
- De schermafdruk van het titelscherm is altijd overdag, hoe laat ze ook gemaakt wordt.
- De foto van het klokvenster toonde al lang een oud scherm. De stappen ernaartoe kloppen weer met het menu.
- De geschiedenis blijft: oude stukken van de CHANGELOG, `docs/plan.md` (enkel de titel is nieuw), `docs/voorstel-*.md` en `werk/afgewerkt/`.

**Bewijs:** de volledige suite met de lange aapjestest is groen (145 testbestanden, 2652 tests). De tekst van elk beeld is vergeleken met het vorige beeld,
en een deel van de beelden is ook echt bekeken, met de snelgids op een computer en op een gsm.

## Nagekeken in fase 5
Er zijn geen echte gegevens in deze werkomgeving: alles is nagekeken met voorbeeldgegevens die 1.51.0 zelf gemaakt heeft.
- [x] Na de overstap zijn alle 555 rijen van de databank er nog. Eén veranderde: de reeks die verderging.
- [x] 103 toetsbestanden, evenveel toetsen in een klasmap en 298 bladcodes uit 1.51.0 openen met dezelfde vragen, en omgekeerd ook. Een deelcode
      en een ontgrendelcode uit 1.51.0 werken.
- [x] Een reeks die in 1.51.0 halfweg stopte, gaat verder met de nieuwe naam bovenaan.
- [x] Een schoollogo in `Documenten/Leeravontuur/Logo` staat nog op een nieuw blad, en *Afdrukken* zegt uit welke map het komt.
- [x] Een kopie van git met 1.51.0, gestart met `leeravontuur-linux.sh`: ze haalt 1.52.0 op en opent, en de keer daarna ook. Voor Windows bewaakt
      `test_bijwerken` dat.
- [x] De oude en de nieuwe versie kunnen niet samen open, wie ook eerst start.
- [x] 150 bladen zijn gelijk aan die van 1.51.0, op de naam en de laars na.
- [x] In tmux 120×30 zijn alle schermen gelijk op de naam na, ook ouder/leraar, *Zevenmijl Toetsen* en de demo. Alleen het titelscherm en de regel met de
      map van het logo zijn anders.
- [x] Nergens het webadres of het e-mailadres zolang de schakelaar uit staat (`tests/test_oude_naam.py`).
- [ ] Op een echte Windows-computer: naam, icoon, starten (de ontwikkelaar, `docs/testlijst.md`).

**Gevonden, en al zo in 1.51.0:** een snelkoppeling uit het startmenu van Linux haalt zelf geen nieuwe versie op (issue 340).

**Daarna, in 1.53.0 (de ontwikkelaar, 25/12):** de 4 oude startbestanden zijn weg. Het programma staat maar op 3 computers.

## Buiten deze opdracht
De website, de repo hernoemen, nieuwe functies, andere teksten verbeteren, prijzen of verkoop.
