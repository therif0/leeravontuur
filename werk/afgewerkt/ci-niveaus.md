# CI op maat: vier niveaus

**Status:** afgewerkt: gebouwd op 23/12/2026 (zonder versienummer: het kind merkt er niets van). Zo werkt het nu:
[architectuur.md](../../docs/architectuur.md), CI.

## Waarom
De ontwikkelaar (23/12) vroeg of de controle op GitHub kan meegroeien met wat er veranderde: niets bij alleen een
document, veel bij een grote verandering. Nu krijgt bijna alles hetzelfde:

- Een pull request met programmacode draait de volledige suite **9 keer**: 4 keer voor de push, 4 keer voor de pull
  request en 1 keer in de Windows-build. De 4 voor de push doen hetzelfde werk als de 4 voor de pull request.
- Na het samenvoegen draait ze nog 4 keer op `main`.
- Eén keer duurt 9 tot 19 minuten op Linux en 37 tot 72 minuten op Windows (gemeten bij #265 en #267).
- Ook een pull request met alleen een werkbestand draait 8 keer de volledige suite.

## Gekozen (de ontwikkelaar)
- 23/12: niveaus voor de CI, eerst uitgeschreven in dit bestand. Daarna "actie", met alle 6 aanbevelingen.
- Eerder: tests naast elkaar laten draaien in de CI komt er niet (geen risico). Dit plan raakt daar niet aan.

## De vier niveaus
De bestanden beslissen. Raakt een pull request bestanden van meer niveaus, dan telt het **hoogste**.

| Niveau | Wanneer | Wat draait |
|---|---|---|
| **Geen** | alleen `werk/`, `leeravontuur structuur/` | alleen het bepalen van het niveau |
| **Documenten** | `docs/` (zonder de Python), `README.md`, `CHANGELOG.md`, `CLAUDE.md`, `LICENSE` | `test_handleiding`, `test_release_notes` en de releasetekst uit de changelog, 1 keer op Linux |
| **Normaal** | al de rest: programma, `inhoud/`, tests, en elk bestand dat het script niet kent | de volledige suite, 1 keer op elk van de 4 combinaties (Linux en Windows, Python 3.10 en 3.14), en de Windows-build zonder suite |
| **Maximum** | wat bij een fout het meeste kwaad doet (hieronder), 20 of meer programmabestanden, en elke uitgave | Normaal, de suite ook in de Windows-build, en de lange aapjestest op Linux |

**Altijd Maximum:**
- de gegevens: `kern/opslag.py`, `kern/bewaarvorm.py`, `kern/paden.py`, `kern/slot.py`;
- wachtwoord en licentie: `kern/wachtwoord.py`, `kern/herstel.py`, `kern/licentie.py`, `kern/ed25519.py`;
- het starten: `leeravontuur.py`, `leeravontuur/__main__.py`, de startbestanden per systeem, `requirements.txt`;
- de CI zelf: `.github/`, `tests/ci.py`, het nieuwe script, en alles in `tools/`.

**Waarom geen "Minimaal"?** Van een kleine verandering in de code kan niemand vooraf zeker zeggen dat ze niets raakt.
Eén verkeerde regel in de opslag is erger dan honderd nieuwe zinnen. Daarom telt eerst *welke* bestanden, en maakt
*hoeveel* het niveau alleen hoger, nooit lager.

## Nagekeken
- **Welke test leest welk bestand?** Van alle 114 testmodules is gemeten welke bestanden ze openen. Alleen
  `test_handleiding` leest `docs/`. Geen enkele leest `werk/`, de kaart van de code, `README.md` of `CHANGELOG.md`. De
  releasetekst komt wel uit `CHANGELOG.md`; daarom staat die bij Documenten.
- **De laatste 60 samenvoegingen** volgens deze regels: 4 × Geen, 0 × Documenten, 36 × Normaal, 20 × Maximum (16 door
  de lijst, vooral `kern/opslag.py`, en 4 alleen door de grootte).

## Wat het oplevert

| | nu | straks |
|---|---|---|
| Geen | 8 keer de suite | 0 keer |
| Documenten | 8 of 9 keer | 2 testmodules, samen ongeveer een seconde (plus het opstarten) |
| Normaal | 9 keer | 4 keer |
| Maximum | 9 keer | 5 keer, en de lange aapjestest |

**Wat het niet oplevert:** een verandering in het programma wacht nog altijd op de traagste Windows-test, dus tot
ongeveer een uur. Er zijn dan wel minder tests die op elkaar wachten.

## Zo blijft het veilig
1. **Een script beslist** (`tests/ci_niveau.py`), niet Claude. Het schrijft het niveau en de reden bij elke run.
2. **Bij twijfel hoger:** een onbekend bestand = Normaal; lukt het vergelijken met `main` niet = Maximum. Een hernoemd
   bestand telt op zijn oude en zijn nieuwe plaats.
3. **Met de hand alleen hoger**, nooit lager.
4. **Eén eindcontrole "CI klaar"**, die altijd draait. Ze is alleen groen als alles wat bij het niveau hoort, geslaagd
   is. Een overgeslagen test die had moeten draaien, maakt ze rood. Samenvoegen mag alleen als ze groen is.
5. **Een uitgave (tag) draait altijd Maximum** op precies die versie, en pas dan komt de release op GitHub.
   `tools/uitgave.sh` en `tools/uitgave.ps1` blijven zoals ze zijn.
6. Er verdwijnt geen enkele test, en geen enkele wordt korter.

## De 6 keuzes (allemaal volgens de aanbeveling)
1. **De vier niveaus en de lijst "Altijd Maximum":** goed zo? (Ja.)
2. **20 programmabestanden = Maximum?** Dat waren 5 van de laatste 60. (Ja.)
3. **Na het samenvoegen, op `main`:** opnieuw testen volgens hetzelfde niveau, of niet meer? (Opnieuw: het kost niets
   en `main` is wat het kind gebruikt. Claude wacht er niet op, maar meldt het als het rood wordt.)
4. **Een nieuwe push in een pull request stopt de oude run?** (Ja: de oude code telt niet meer mee.)
5. **Zelf een niveau hoger zetten:** met een label `ci-maximum` op de pull request? (Ja.)
6. **"CI klaar" verplicht maken op GitHub** voor `main`? Nu is `main` beschermd, maar geen enkele controle is verplicht.
   Alleen de ontwikkelaar kan dat instellen. (Ja, nadat het een paar keer goed gewerkt heeft.)

## Fasen (na "actie")
Eén branch en één pull request, zonder nieuw versienummer: het kind merkt er niets van.

| Fase | Wat | Bewijs |
|---|---|---|
| C1 | `tests/ci_niveau.py` en zijn tests | een tabel met bestanden en niveaus; de laatste 60 samenvoegingen geven dezelfde telling als hierboven |
| C2 | `tests.yml` en `windows-release.yml`: niveaus, geen dubbele runs, "CI klaar", Maximum bij een tag | deze pull request zelf draait Maximum en telt evenveel tests als de volledige suite nu |
| C3 | proef met wegwerp-pull requests, die daarna gesloten worden | Geen, Documenten en Normaal kiezen juist; een test die met opzet faalt en een overgeslagen test maken "CI klaar" rood |
| C4 | `docs/architectuur.md` (Testen), `CLAUDE.md` (wanneer Claude mag samenvoegen), de kaart van de code | links en kaart zonder fouten |

Wat vooraf niet te testen is: de echte uitgave met een tag. De eerste uitgave erna kijkt Claude daarom stap voor stap mee.

## Gebouwd
- `tests/ci_niveau.py` kiest het niveau en doet de eindcontrole; `tests/test_ci_niveau.py` bewaakt beide.
- `tests.yml` bevat alle niveaus. De Windows-build staat in `windows-bouwen.yml`, zodat een pull request en een uitgave
  dezelfde gebruiken. `windows-release.yml` roept bij een tag `tests.yml` op met niveau Maximum en publiceert daarna.
- **Anders dan gepland:** de proef (C3) kon pas toen dit in `main` zat. Gedaan op 23/12: Geen, Documenten en Normaal kozen juist, en een fout in een
  document en een test die met opzet faalt, maakten "CI klaar" rood. De overgeslagen test is alleen in `tests/test_ci_niveau.py` nagekeken.
