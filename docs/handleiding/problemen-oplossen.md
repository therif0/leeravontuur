# Problemen oplossen

[← terug naar de inhoud](README.md)

Zevenmijl is gemaakt om nooit werk te verliezen: elk antwoord wordt meteen bewaard en er zijn elke dag
reservekopieën. Hier staat waar alles staat en wat je doet als er toch iets misloopt.

## Waar staan de gegevens?

Alles staat in één **gegevensmap** op de computer. Er wordt niets verstuurd.

| Systeem | Gegevensmap |
|---|---|
| Windows | `%APPDATA%\Leeravontuur` (bv. `C:\Users\<naam>\AppData\Roaming\Leeravontuur`) |
| Linux | `~/.local/share/leeravontuur` |

Met de omgevingsvariabele `LEERAVONTUUR_DATA` kies je een andere map (zie [Startargumenten](startargumenten.md)).

| In de gegevensmap | Wat het is |
|---|---|
| `leeravontuur.db` | De databank: kinderen, instellingen, alle antwoorden, punten, avatar, herhaalbak. |
| `reserve/` | Reservekopieën van de databank (zie hieronder). |
| `fouten.log` | Het foutenlogboek. |
| `gebruikslog.jsonl` | Het [gebruikslog](ouderdeel.md#rapporten): wanneer, hoelang en welke onderwerpen; geen namen of scores. |
| `feedback.txt` | Oude opmerkingen, van vóór versie 1.0.2 (de nieuwe staan in de databank). |
| `leeravontuur.lock` | Het slotbestand: zo merkt het programma dat het al openstaat. Het mag blijven staan. |

Geëxporteerde rapporten komen in **Documenten/Zevenmijl** (zie [het deel ouder/leraar](ouderdeel.md#rapporten)).

**Vroeger Leeravontuur:** tot versie 1.51.0 heette het programma zo. De gegevensmap en de bestanden erin houden die naam, zodat niets verloren
gaat: hernoem ze niet. Wat al in Documenten/Leeravontuur stond, blijft daar staan. Nieuwe bestanden komen in Documenten/Zevenmijl.

**Naar een andere computer?** Kopieer de hele gegevensmap naar dezelfde plaats op de nieuwe computer (terwijl het
programma gesloten is).

## Reservekopieën en automatisch herstel

- Elke dag wordt er een reservekopie gemaakt in `reserve/` (ververst als je het programma sluit). De kopieën van de
  laatste **7 dagen** blijven bewaard; de oudste verdwijnen vanzelf.
- Vóór elke nieuwe versie van de databank (na een update) komt er ook een kopie (de laatste 3 blijven).
- Is de databank **beschadigd** (bv. na een stroompanne), **leeg of weg**, dan zet het programma **vanzelf** de nieuwste
  goede reservekopie terug. Een beschadigd bestand blijft opzij bewaard (`leeravontuur.db.beschadigd-…`). Bij het starten
  meldt het dat. Je verliest dan hoogstens wat er na die kopie geoefend werd.
- Wil je echt helemaal opnieuw beginnen? Verplaats dan de hele gegevensmap, ook `reserve/`.
- Lukt bewaren niet (bv. een volle schijf), dan blijft het programma werken, maar staat er rechts bovenaan elk scherm
  **! Er wordt nu niets bewaard**. Maak plaats op de schijf: de waarschuwing verdwijnt zodra bewaren weer lukt.

## "Zevenmijl staat al open"

Twee keer tegelijk openen kan antwoorden doen verloren gaan. Daarom zie je dan in de terminal:

```text
Zevenmijl staat al open (sinds …).
Twee keer tegelijk openen kan antwoorden doen verloren gaan.
Toch starten? Typ j en Enter (anders stopt het):
```

Kijk of er nog een venster met Zevenmijl openstaat en sluit het. Weet je zeker dat het nergens meer openstaat,
typ dan `j`. Na een crash of een stroompanne verschijnt deze vraag niet: het slot van een programma dat niet meer
draait, neemt Zevenmijl vanzelf over.

## "Oei, er ging iets mis"

Gaat er in een scherm toch iets fout, dan ziet het kind een vriendelijke melding en gaat het terug naar het
hoofdmenu. **De punten en antwoorden zijn bewaard.** De fout komt in het foutenlogboek.

### Het foutenlogboek

- `python3 leeravontuur.py --fouten` toont de laatste 3 fouten en waar het bestand staat.
- Het deel ouder/leraar meldt onderaan als er fouten in het logboek staan.
- Stuur het bestand `fouten.log` door naar **hallo@zevenmijl.be**; dan kan de fout opgelost worden.
- Om een fout zelf te zoeken: start met `--debug`; dan stopt het programma met de volledige melding.

## Het wachtwoord van het deel ouder/leraar vergeten

**Op Windows** (met `Zevenmijl.exe`):
1. Sluit Zevenmijl.
2. Klik met de rechtermuisknop op `Zevenmijl.exe` en kies *Als administrator uitvoeren*. Windows vraagt of het mag: *Ja*, of het wachtwoord van
   de beheerder van de computer.
3. Staat er een lijst *Windows-account*? Kies de account waarop je kind met Zevenmijl werkt. Klik op *Wis het wachtwoord* en sluit het venster. De
   gegevens van de kinderen blijven.
4. Start Zevenmijl weer gewoon, op de account van je kind, en open Ouder/leraar: je kiest meteen een nieuw wachtwoord.

Een kind met een gewone Windows-account kan dit niet. Is het kind zelf beheerder van de computer, dan kan het dit wel: geef het beter
[een eigen, gewone account](#het-kind-een-eigen-windows-account-geven).

**Op Linux:**
1. Sluit Zevenmijl.
2. Open een terminal in de map van Zevenmijl en doe `sudo sh zevenmijl-linux.sh`. Typ het wachtwoord van de computer.
3. Typ het nummer van de gebruiker waarop je kind met Zevenmijl werkt. De gegevens van de kinderen blijven.
4. Start Zevenmijl weer gewoon, als die gebruiker, en open Ouder/leraar: je kiest meteen een nieuw wachtwoord.

Een kind met een gewone gebruiker (zonder `sudo`) kan dit niet.

**Als het zo niet lukt:** start `python3 leeravontuur.py --wachtwoord-vergeten` en stuur de vraagcode (`HV-…`) naar hallo@zevenmijl.be. Plak de
ontgrendelcode (`HO1-…`) die je terugkrijgt (start daarvoor gerust opnieuw: de vraagcode blijft dezelfde). Het
wachtwoord is dan gewist; de gegevens van de kinderen blijven. De volgende keer in het deel ouder/leraar kies je een
nieuw. Een vergeten **pincode** van een kind haal je
weg in het deel ouder/leraar → Kinderen → Pincode.

## Het kind een eigen Windows-account geven

Een kind kan het wachtwoord van ouder/leraar niet zelf wissen. Wie aan de bestanden kan, kan wel de hele gegevensmap
verwijderen; dan is ook al het werk van het kind weg. De beste bescherming, thuis en op school:

- geef het kind een **standaard** Windows-account (Instellingen → Accounts → Gezin of Andere gebruikers);
- houd het **beheerdersaccount** voor jezelf, met een eigen wachtwoord.

Elk Windows-account heeft zijn eigen gegevensmap: installeer en start Zevenmijl in het account van het kind.

## Het scherm ziet er raar uit

| Wat je ziet | Oplossing |
|---|---|
| "Het venster is te klein" | Het moet minstens 120 × 30 tekens groot zijn. Maak de letters kleiner (`Ctrl` en `-`), sleep de rand groter of zet het venster op volledig scherm. Je werk blijft staan. |
| Bij het opstarten het scherm "Venster" | Het venster is kleiner dan 120 × 40, de beste grootte. Maak de letters kleiner (`Ctrl` en `-`), sleep de rand groter of zet het op volledig scherm. Vanaf 120 × 30 gaat Enter verder; daaronder gaat het programma vanzelf verder zodra het past. |
| Vreemde tekens in plaats van lijnen of symbolen | Ouder/leraar → Kinderen → een kind → Weergave → Eenvoudige tekens → aan, of start met `--ascii`. |
| Kleuren zijn moeilijk te onderscheiden | Mijn avatar → `L` schermkleuren (kleurenblind, hoog contrast), of start met `--kleurenblind` of `--contrast`. |
| Klikken doet rare dingen, of je wil tekst kopiëren | Ouder/leraar → Kinderen → een kind → Weergave → Muis → uit, of start met `--geen-muis`. |
| Bij De klok verschijnt er geen klokvenster | Op Linux heeft Python soms het pakket voor vensters niet: `sudo apt install python3-tk` (Ubuntu, Debian) of `sudo dnf install python3-tkinter` (Fedora). Via ssh of zonder bureaublad kan het niet; dan tekent de terminal de klok zelf. |
| Het klokvenster is niet te zien (terminal op volledig scherm) | Druk `F2`: de klok komt in de terminal. Of zet de terminal niet op volledig scherm maar gemaximaliseerd: dan blijft het klokvenster rechtsboven zichtbaar. |
| Het klokvenster staat op een onhandige plek | Sleep het weg: de volgende keer komt het weer op die plek. |
| `Esc` reageert traag | Een terminal kan `Esc` even laten wachten; het programma zet dat zelf kort. Werkt het toch traag, gebruik dan de knoppen onderaan. |

## Nog iets anders?

Druk **F12** in het programma ([Zeg het ons](zeg-het-ons.md)), of mail naar **hallo@zevenmijl.be**, samen met
`fouten.log` en de versie (`python3 leeravontuur.py --versie`).
