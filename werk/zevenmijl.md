# Leeravontuur wordt Zevenmijl

**Status:** in overleg (25/12/2026): fase 0 klaar, wacht op de antwoorden en op "actie" voor fase 1

## Hervatten (na een compact: lees eerst dit)
- **Nu:** fase 0 (deze inventaris) op branch `zevenmijl`, gemaakt op 1.51.0 (`f0576d4`). Daarna fase 1.
- **Wacht op de ontwikkelaar:** de open vragen, en "actie".
- **Bewijs:** per fase de volledige suite en de PR-lus; vanaf fase 1 ook de test die de oude naam bewaakt.
- **Valkuilen:** nooit gewoon zoeken en vervangen. Fasen 1 tot 4 gaan samen naar `main`, niet vroeger.

## Waarom
De naam is beslist. Wat een kind, ouder of leraar ziet, krijgt de nieuwe naam en de laars. Wat het programma vanbinnen gebruikt, blijft.
Geen enkel kind verliest werk, en elke oude code en map blijft werken.

**Ander werk:** geen. Er staat geen pull request open en elke branch op GitHub zit in `main`.

## Gekozen (de ontwikkelaar, 25/12)
**De naam**
- Altijd *Zevenmijl*: één woord, met een hoofdletter. Op het titelscherm *Z E V E N M I J L*. De toetsen: *Zevenmijl Toetsen*.
- `Zevenmijl.exe` en `Zevenmijl-1.x.0-Windows.zip`.
- *Solve It Now* blijft de maker. De 2 zinnen van het motto blijven letterlijk zo.
- De naam staat op één plaats: `NAAM` in `leeravontuur/__init__.py`.

**De laars**
- 12 × 14, één kleur, op één plaats bewaard. Het titelscherm, de iconen en het papier worden daaruit gemaakt. Niet hertekenen.
- Wel: titelscherm, icoon van het programma en de snelkoppelingen, papier, handleiding.
- Niet: oefeningen, menu's, rapporten, winkel. Geen nieuwe kleuren, geen "mijlen".

```
...#####....
...#####....
...#####....
...#####....
...#####....
...#####....
...#####....
...#####....
...#######..
..##########
..##########
............
..###.######
..###.......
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
`docs/plan.md` 1, 27, 575, 588 · `docs/todo.md` 1 · `docs/taal.md` 86 · `docs/werkwijzen.md` 69 · `docs/leerkracht-coach.md` 46: zie vraag 8.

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
7. **De kleur op het titelscherm:** kleuren gaan via een rol. De laars krijgt de rol *accent*, dezelfde als de naam. Dat is het geel van de
   terminal, niet precies het geel van de website. In hoog contrast is ze wit.

## Open vragen
1. **Welke laars?** Op het beeld van 25/12 staat ook *Seven* (13 × 16, 3 kleuren), nog niet gebruikt. **Aanbeveling:** beslis vóór fase 2.
   Fase 1 hangt er niet van af. Kies je *Seven*, dan is er ook een versie in één kleur nodig voor papier en `--geen-kleur`.
2. **Eerst 1.51.0 uitbrengen?** De laatste release is 1.25.0. **Aanbeveling:** ja, vóór de nieuwe naam op `main` komt. Dan is er een
   nagekeken laatste *Leeravontuur* om op terug te vallen.
3. **Het adres in de code.** De repo is openbaar, dus een constante is leesbaar, ook met de schakelaar uit. **Aanbeveling:** het webadres
   mag erin. Het e-mailadres blijft leeg tot de mailbox bestaat. Daarom staan ze ook niet voluit in dit bestand.
4. **Een logo wissen.** Haalt een school haar logo uit de nieuwe map, dan komt een oud logo uit de oude map terug. **Aanbeveling:** zo laten,
   en op het scherm *Afdrukken* altijd de map tonen waar het logo echt uit komt.
5. **Toetsbestanden zoeken: "eerst in de nieuwe map".** Nu staat het nieuwste bestand bovenaan, uit welke map het ook komt.
   **Aanbeveling:** dat zo houden, met beide mappen erbij. Bij het logo gaat de nieuwe map wel voor.
6. **Kleine iconen.** In de svg is de laars 12 van 20 breed. Op 16, 32 of 48 pixels komt dat niet op hele pixels uit en wordt ze wazig.
   **Aanbeveling:** in png en ico elk vakje een heel aantal pixels (1, 2, 3 en 12). De rand is dan iets smaller of breder.
7. **Het nummer van de versie.** **Aanbeveling:** 1.52.0.
8. **De 5 documenten bij F.** **Aanbeveling:** `todo.md`, `taal.md`, `werkwijzen.md` en `leerkracht-coach.md` krijgen de nieuwe naam. In
   `plan.md` alleen de titel, met de zin dat het vroeger Leeravontuur heette: de rest is een oud plan.

## Fasen
| Fase | Wat | Klaar als |
|---|---|---|
| **0** | deze inventaris | de ontwikkelaar heeft ze gelezen |
| **1** | eerst voorbeelden maken met 1.51.0 (toetsbestand, klasmap, bladcode, ontgrendelcode, databank); dan de naam op één plaats, alle schermen en teksten, de map in Documenten, de constanten (uit) | suite groen, met de test op de oude naam |
| **2** | de laars: raster, titelscherm (eerst 2 voorstellen), iconen, papier | de ontwikkelaar heeft de schermen en een blad gezien |
| **3** | startbestanden, snelkoppelingen, Windows-bouw | oud en nieuw starten; `Zevenmijl.exe --versie` klopt in CI |
| **4** | documenten, handleiding, schermafdrukken | `tests/test_handleiding.py` groen, geen dode links |
| **5** | nakijken en uitbrengen als één tussenversie | de lijst hieronder is afgevinkt |

**De test op de oude naam** zoekt in het programma, de startbestanden, `tools/`, `.github/` en de actieve documenten. Wat mag blijven, staat
in één lijst met een reden. Tot fase 4 klaar is, staan de documenten en de startbestanden daar tijdelijk ook in.

## Nakijken in fase 5
- [ ] Een kopie van echte gegevens uit 1.51.0: zelfde kinderen, antwoorden, punten, avatar en badges
- [ ] Een toetsbestand, toetscode, bladcode, klasmap en ontgrendelcode uit 1.51.0 werken nog
- [ ] Een reeks die in 1.51.0 halfweg stopte, gaat verder met de nieuwe naam bovenaan
- [ ] Een schoollogo in `Documenten/Leeravontuur/Logo` staat nog op een nieuw blad
- [ ] De oude `leeravontuur-win.bat` en een oude Linux-snelkoppeling starten het programma, ook tijdens de update zelf
- [ ] De oude en nieuwe versie kunnen niet tegelijk open op dezelfde gegevens
- [ ] Het aantal vragen en bladzijden op papier is hetzelfde als in 1.51.0
- [ ] Elk hoofdscherm bekeken in tmux 120×30, ook ouder/leraar, *Zevenmijl Toetsen* en de demo
- [ ] Nergens het webadres of het e-mailadres zolang de schakelaar uit staat
- [ ] Op een echte Windows-computer: naam, icoon, starten (de ontwikkelaar; komt in `docs/testlijst.md`)

## Buiten deze opdracht
De website, de repo hernoemen, nieuwe functies, andere teksten verbeteren, prijzen of verkoop.
