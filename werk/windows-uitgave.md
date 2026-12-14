# Windows-uitgave

**Status:** afgewerkt (0.75.0, PR #174).

## Hervatten (na een compact: lees eerst dit)

- **Nu:** fase 1–2 op branch `windows-uitgave`: Windows-bouw en tagworkflow; daarna testen en een pull request openen.
- **Wacht op de vader:** de pull request nakijken; niet zelf samenvoegen.
- **Bewijs:** volledige tests op Linux en Windows; de gebouwde `.exe` starten op een Windows-runner; klokterugval en opslag controleren; releaseworkflow op een testtag controleren.
- **Valkuilen:** de klok start als apart proces; inhouds-JSON moet mee in de bundel; tags die al bestaan starten de workflow niet vanzelf. Tags tot en met 0.74.0 hebben de ingebouwde klokstart voor een `.exe` nog niet.

## Waarom

Ouders moeten Leeravontuur op Windows kunnen starten zonder zelf Python of `windows-curses` te installeren. De Windows-uitgave komt bij de GitHub-release van dezelfde versie.

## Gekozen

- Eerste doelplatform: alleen Windows (13/12/2026).
- Een zip met PyInstaller-map en consoleprogramma `Leeravontuur.exe`; PyInstaller bouwt op een Windows-runner (13/12/2026).
- De workflow maakt voor nieuwe tags vanaf `v0.75.0` de release aan en voegt de zip toe; een handmatige run kan diezelfde of nieuwere tags herbouwen (13/12/2026).
- Tags tot en met `v0.74.0` krijgen geen Windows-bundel: hun broncode start de klok niet correct vanuit een gebouwde `.exe` (13/12/2026).

## Open vragen

Geen.

## Fasen

1. De Windows-build onderzoeken en maken: PyInstaller, de inhoudsbestanden, `windows-curses`, opslag van kindgegevens en het klokvenster. Bewijs: bouwen op Windows, starten zonder Python-installatie, oefenen, klokvenster en terminalterugval testen, opgeslagen gegevens behouden.
2. De volledige tests op Windows laten slagen en de GitHub Actions-workflow op tags laten bouwen. De `.zip` als releasebestand publiceren met `contents: write`; controleren dat de release en download bij dezelfde tag horen.
3. Na de merge en tag `v0.75.0`: de release controleren; toekomstige versies krijgen de Windows-bundel automatisch.
