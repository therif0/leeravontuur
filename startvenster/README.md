# Het startvenster (Windows)

Een klein venster dat Zevenmijl start in een terminal van de juiste maat. Een ouder dubbelklikt op `Zevenmijl.exe` en klikt op *Start*.

| Bestand | Wat |
|---|---|
| `Zevenmijl.cs` | het venster (C# 5, .NET Framework 4: zit in elke Windows) |
| `Zevenmijl.manifest` | scherp op elk scherm; vraagt nooit zelf om rechten van een beheerder |
| `bouwen.ps1` | maakt `Zevenmijl.exe` met de compiler van Windows zelf |
| `proef.ps1` | test op een echte Windows: beelden, elke opdracht, het wachtwoord wissen met 2 accounts (`tools/startvenster_accounts.py`), en echt op *Start* klikken |
| `../leeravontuur/inhoud/startvenster.json` | **alle** instellingen, keuzes, argumenten en teksten |
| `../leeravontuur/kern/beheerder.py` | wist het wachtwoord van ouder/leraar, alleen als beheerder |

- In de zip staan naast elkaar: `Zevenmijl.exe` (dit venster) en `zevenmijl-terminal.exe` (het programma zelf).
- De keuzes staan in `zevenmijl.ini`, in de map met de gegevens. Een foute regel telt niet: dan geldt de aanbevolen keuze.
- Een nieuwe instelling: alleen in `startvenster.json`. De eerste keuze is de aanbevolen, zonder argumenten (`tests/test_startvenster.py`).
- Is Windows Terminal 1.17 of nieuwer er, dan opent het die in de juiste maat. Anders het klassieke venster (`--venster 120x40`).
- **Als beheerder geopend** toont het alleen het stuk over het wachtwoord. Oefenen kan dan niet: dat zou de gegevens van een andere gebruiker openen.
- **Linux, later:** een venster dat hetzelfde `startvenster.json` leest.
- Zonder Windows kijken: `mcs` en `mono` (met `xvfb-run`) bouwen en tekenen het venster ook op Linux, met `Zevenmijl.exe --proef MAP`.
