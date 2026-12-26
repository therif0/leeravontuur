# Licenties: een eigen licentie, tijdslicenties en een demo

**Status:** gebouwd (4/12/2026): A in 0.28.1 (de teksten), B in 0.29.0 (de kern), C in 0.29.1 (de demo), alles
**uitgeschakeld** tot de ontwikkelaar het aanzet (zijn publieke sleutel in `PUBLIEKE_SLEUTEL`, dan `ACTIEF = True`).
**Aangezet** in 1.72.0 ("actie" 25/12/2026): de controle aan, een sleutel voor altijd, 1 sleutel kunnen intrekken, en de uitgewerkte tekst in `LICENSE`.
**Pas samenvoegen als de sleutels van de computers die Zevenmijl nu al gebruiken, gemaakt zijn.**
**Geen juridisch advies:** de licentietekst komt van de jurist.

**De uitgewerkte licentietekst** van de ontwikkelaar (7/12) staat in [licentietekst.md](licentietekst.md). Sinds 1.72.0 staat ze
in `LICENSE`, met 2 kleine wijzigingen: een licentie kan zonder einddatum zijn, en het contactadres.

## Wat de jurist zegt (de ontwikkelaar, 4/12)
Niemand downloadde de code (volgens de tellers van GitHub kwamen alleen crawlers en de ontwikkelaar op de pagina), dus de
ontwikkelaar mag de licentie vrij veranderen.

## Gekozen (de ontwikkelaar, 4/12)
- **Een eigen licentie:** alle rechten voorbehouden bij Solve It Now. Voorlopige tekst in `LICENSE` tot die van de
  jurist er is. Versies tot en met 0.28.0 stonden onder CC BY-NC-SA 4.0.
- **"Gratis" weg** uit het programma en de documenten (behalve in de winkel, waar "gratis" de items zijn die elk kind
  heeft: een bewaarde sleutel).
- **Tijdslicenties:** elke klant krijgt een eigen licentiesleutel met een einddatum. Zonder geldige sleutel start een
  **demo**.
- **De demo** (22/12, vervangt de keuze van 4/12): het hele programma, zonder licentie, maar er wordt niets bewaard. Zo heeft het geen zin om de licentie te
  omzeilen. Bewaarde antwoorden gaan nooit weg, en de rapporten blijven open voor de ouder als een licentie afloopt.
- **De geheime sleutel staat alleen op de computer van de ontwikkelaar.** Het programma bevat alleen de publieke sleutel.
- **Alles uitgeschakeld** tot de ontwikkelaar het aanzet. De repo privé zetten doet de ontwikkelaar in de instellingen van GitHub.

## Hoe het werkt
| Onderdeel | Hoe |
|---|---|
| Licentiesleutel | een tekst die de ouder plakt: `LA1-` + base32 van (JSON met klant, editie, begin, einde, max. kinderen) + de handtekening |
| Handtekening | **Ed25519** (RFC 8032), in zuiver Python (`kern/ed25519.py`, alleen de standaardbibliotheek). Met de publieke sleutel kan je controleren, niet zelf sleutels maken |
| Controle | `kern/licentie.py` (geen curses): geldig, vervalst, verlopen, onleesbaar; de tijd via `kern/klok.py`; de laatst geziene datum blijft bewaard (wie de klok terugzet, wint niets). Nooit een crash |
| De schakelaar | `kern/licentie.ACTIEF = True` (1.72.0). Geen omgevingsvariabele zet ze uit |
| Voor altijd | `tools/licentie_maken.py --klant … --altijd`; gewoon: `--maanden 10` |
| Intrekken | het nummer staat in `licenties.csv`, naast de geheime sleutel; zet het in `INGETROKKEN` en breng een nieuwe versie uit |
| Bewaren | via `kern/opslag.py` (`algemeen`): geen migratie |
| Sleutels maken | `tools/licentie_maken.py`, alleen voor de ontwikkelaar: leest de geheime sleutel uit een bestand buiten de repo (bv. `~/.leeravontuur/geheim.key`); `--nieuw` maakt één keer een sleutelpaar en toont de publieke sleutel voor de code |
| De demo | `kern/demo.py` en `schermen/demo.py` (1.7.0): een databank in het geheugen en een tijdelijke map; geen enkel onderwerp is dicht |
| Ouders › Licentie | een sleutel plakken, van wie en tot wanneer; 30 dagen voor het einde een melding voor de ouder, sinds 1.76.1 ook bij *Wie ben jij?*; na het einde nog 14 dagen (de ontwikkelaar, 26/12) |

## Veiligheid
- De geheime sleutel komt nooit in de repo, een chat of een pull request (`.gitignore`: `*.key`).
- Een controle in een Python-programma kan iemand met de code omzeilen. Daarom later gebouwde versies (Nuitka) en een
  private repo; het contract blijft de echte bescherming.

## Fasen
- ✔ **A · 0.28.1** de teksten (`LICENSE`, `LICENTIE`, titelscherm, `--versie`, README, CLAUDE.md, koers, handleiding).
- ✔ **B · 0.29.0** `kern/ed25519.py`, `kern/licentie.py`, `tools/licentie_maken.py`, tests. Uitgeschakeld.
- ✔ **C · 0.29.1** de demo en Ouders › Licentie, `--licentie BESTAND`. Uitgeschakeld.
- ✔ **E · 1.72.0** de licenties aan. De ontwikkelaar (25/12): de licentie is voor thuis; een school of een bedrijf vraagt een aparte. De maanden tellen vanaf
  de dag dat de sleutel gemaakt wordt. Er komt geen versie zonder sleutel.
- ✔ **D · 1.7.0** de demo zonder licentie, die niets bewaart (vervangt de demo van C).
- **Later:** gebouwde versies per systeem (Nuitka);

**Niet aangepast:** de schermafdrukken van de handleiding (ze tonen nog 0.19 met "gratis" en de oude licentie); ze
worden in het handleidingproject opnieuw gemaakt.
