# Windows voor scholen: starten, installeren, uitrollen

**Status:** geparkeerd tot 1.90 (de ontwikkelaar, 25/12/2026): alles rond installeren komt samen, later. Dan eerst de test op een echte
Windows-computer, de keuzes hieronder, en "actie".

**Hoort er ook bij:** de snelkoppeling in het startmenu van Linux, die zelf niets bijwerkt (therif0/leeravontuur#340). Een AppImage raadt Claude af:
Zevenmijl draait in een terminal, en die zit er niet in.

## Waarom
De ontwikkelaar (15/12) wil dat een school de app makkelijk kan starten, zonder dat de code te zien is, en dat ze kan worden
uitgerold, bijvoorbeeld met Intune. Ook: start de app meteen in de beste grootte (120 × 40)?

## Wat er al is
- Elke versie vanaf 0.75.0 heeft een Windows-zip (`windows-release.yml`, PyInstaller, `--onedir --console`). De
  workflow bouwt ze bij elke PR en test ze: de suite, `--versie` en de klok (`tools/windows_bundle_smoke.py`).
  De workflow publiceert ze bij een tag `v*`. Er staat nog geen zip op GitHub: de tags `v0.75.0`…`v0.99.0` ontbreken
  (#141).
- De gegevens staan per gebruiker in `%APPDATA%\Leeravontuur` (`kern/paden.py`). De programmamap mag dus
  alleen-lezen zijn (Program Files): goed voor een installatie door de school.
- Het scherm Venster (`kern/schermmaat.py`): is het venster kleiner dan 120 × 40, dan vraagt de app om het groter te
  slepen.

## Nu testen (de ontwikkelaar, op de Windows-computer)
De zip van 0.99.4 staat bij de build van PR #192 (Actions › Windows-uitgave › de run van 15/12 › Artifacts ›
`windows-uitgave`; blijft tot 22/12). Uitpakken en `Zevenmijl.exe` dubbelklikken. Noteer per punt ✔ of ✘:
1. Welke Windows (10 of 11)? Opent de app in **Windows Terminal** (tabbladen bovenaan) of in het **klassieke
   venster**?
2. Hoe groot is het venster bij de start (het scherm Venster toont het)? Wordt het groter als je het maximaliseert?
3. Komt er een blauwe waarschuwing "Windows heeft uw pc beschermd" (SmartScreen)?
4. Werken de muis (klikken, wiel), de kleuren, de ronde hoeken en F1/F2?
5. Opent F2 de klok in een eigen venster?
6. Na het stoppen: staat er een map `%APPDATA%\Leeravontuur`?
7. Als het kan: hetzelfde vanuit een map waar je niet mag schrijven (bv. naar `C:\Program Files\Zevenmijl`
   kopiëren als beheerder, dan starten als gewone gebruiker).

## Open vragen (aanbeveling van Claude tussen haakjes)
1. **De grootte bij de start.**
   - Klassiek venster: de app kan zichzelf groter zetten met de Windows-consolefuncties.
   - Windows Terminal: dat kan niet van binnenuit, wel met een snelkoppeling `wt.exe --size 120,40 …`.
   - Altijd alleen groter, nooit groter dan het scherm. Lukt het niet, dan blijft het scherm Venster.

   (Doen. Eerst de snelkoppeling van het installatieprogramma, daarna de app zelf voor het klassieke venster.)
2. **Installeren.**
   - Een installatieprogramma `Zevenmijl-setup.exe` (Inno Setup, gratis), gebouwd door de workflow. Het bevat:
     - de installatie in Program Files;
     - een snelkoppeling in het Startmenu (en eventueel op het bureaublad);
     - verwijderen via Instellingen;
     - stil installeren (`/VERYSILENT`), voor Intune.

   (Doen; de zip blijft voor wie niet wil installeren.)
3. **Intune.**
   - Een *Win32-app*: de setup.exe ingepakt met Microsofts IntuneWinAppUtil, met een opdracht voor stil installeren
     en verwijderen, en een detectieregel (de exe in Program Files).
   - Een MSI (WiX) kan later, als een school daarom vraagt.

   (Een korte uitrolgids voor de ICT-coördinator in `docs/`.)
4. **"De code niet zichtbaar".** Twee eerlijke opmerkingen:
   - **De repo is openbaar:** de broncode staat op GitHub, wat de exe ook doet. Wil de ontwikkelaar de code echt
     afschermen, dan moet de repo eerst privé (een keuze van de ontwikkelaar: de CI blijft werken, de releases ook).
   - In de exe zit nu Python-bytecode (PyInstaller). Die is met gratis gereedschap terug te halen. **Nuitka** maakt
     er C-code van: veel moeilijker te lezen, ook gratis, iets langere bouwtijd. Helemaal onzichtbaar maakt niets
     het. De woordenlijsten (JSON) zijn in beide gevallen leesbaar, tenzij ze worden ingebakken.

   (Eerst beslissen over de repo; daarna Nuitka proberen naast PyInstaller en vergelijken: grootte, starttijd, de
   klok.)
5. **Ondertekenen.** Zonder handtekening waarschuwt SmartScreen, en sommige scholen blokkeren een
   niet-ondertekende exe. Opties:
   - een codesigning-certificaat op naam van Solve It Now (een paar honderd euro per jaar);
   - Microsoft *Trusted Signing* (een klein bedrag per maand; voor bedrijven in de EU).

   (Nodig voor scholen. Kiest de ontwikkelaar, want het kost geld.)
6. **Gedeelde computers.**
   - Elke Windows-gebruiker heeft zijn eigen `%APPDATA%`. Op een klas-pc met één account delen alle kinderen dus één
     map, met elk een eigen kind en een eigen pin.
   - Bij zwervende profielen reist de map mee.

   (Zo laten; in de uitrolgids zetten.)

## Fasen (ruw, pas na de test en "actie")
1. **Venstergrootte:** de app zet het klassieke venster op 120 × 40 als dat past (kern: de berekening en tests;
   terminal: de aanroep op Windows). Een Linux-terminal krijgt de standaard grootte-code.
2. **Installatieprogramma** in de workflow (Inno Setup), met de snelkoppeling die Windows Terminal op 120 × 40
   opent, en een stille installatie die in CI wordt getest.
3. **Uitrolgids** voor scholen (Intune Win32, stil installeren, verwijderen, gegevens).
4. **Afschermen en ondertekenen:** na de keuzes 4 en 5.
