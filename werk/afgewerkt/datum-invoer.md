# Datum-invoer: een vast patroon en een kalender (issue #105)

**Status:** gebouwd (0.45.0, samengevoegd 8/12/2026: therif0/leeravontuur#113, sluit #105). Zoals gekozen, met
drie kleine keuzes (in de pull request): een vol vak begint opnieuw bij een nieuw cijfer, een pijltje zonder gekozen
dag begint bij vandaag, PgUp/PgDn neemt de dag mee (31/01 → 28/02).

## Waarom
Ouderdeel › Rapporten › kind › *Zelf kiezen* vraagt een datum ("bv. 01/10/2026"), maar het invoervak laat geen `/`
toe (#105). De ontwikkelaar (8/12): "just change the input. give as input ../../.... if possible an input calendar selector.
behind the scenes in the backend, you make it a date".

## Voorstel
Eén scherm per datum (Vanaf, daarna Tot en met), passend in 80×24:
```
 Leeravontuur › Ouders › Rapporten › Kind › Vanaf welke dag?

    Vanaf welke dag?   [ 0 1 / 1 0 / . . . . ]

         December 2026
         ma  di  wo  do  vr  za  zo
              1   2   3   4   5   6
          7  [8]  9  10  11  12  13
         14  15  16  17  18  19  20
         21  22  23  24  25  26  27
         28  29  30  31

    Typ de datum, of kies een dag: ←→↑↓, PgUp PgDn (maand), klik.
    Gekleurde dagen: er werd geoefend.

 [Enter] ok  [PgUp] vorige maand  [PgDn] volgende maand  [Esc] terug
```
- **Het vak:** het patroon `../../....`; de `/` staan er al. Je typt alleen cijfers (8 stuks), de cursor springt over de
  `/`; Backspace wist het laatste cijfer. Andere tekens doen niets.
- **De kalender** staat er altijd onder: ←→ = een dag, ↑↓ = een week, PgUp/PgDn = een maand, klik op een dag = die
  dag. Een gekozen dag vult het vak; een volledig getypte datum zet de kalender op die dag.
- **Enter:** een geldige datum → verder. Een onvolledige of onmogelijke datum (31/02/2026): "✘ Dat is geen geldige
  datum." en je blijft op het scherm.
- **Achter de schermen:** de logica in de kern (een nieuw `kern/datumveld.py`: de cijfers, de cursor, naar een `date`,
  een dag/week/maand verder), zonder curses. Het scherm tekent alleen. Eén codepad: toets en klik doen hetzelfde.
- `rapporten.lees_datum` blijft (voor wie het nog gebruikt); `vraag_datum` in `terminal/schermen/ouder.py` gebruikt
  het nieuwe scherm. Geen databank, geen migratie.

## Gekozen (de ontwikkelaar, 8/12: "ok, all four recommendations, actie")
1. De kalender staat altijd onder het vak.
2. De dagen waarop geoefend werd, zijn gekleurd.
3. Vanaf: leeg vak, de kalender op vandaag. Tot en met: het vak al ingevuld met vandaag.
4. Versie 0.45.0, met release.
De ontwikkelaar vroeg ook of het betrouwbaar is en of een apart venster (zoals de klok) beter is: nee, in de terminal (de
standaardbibliotheek rekent de datums; een venster vraagt tkinter, een terugval en twee codepaden).

## Fase (na "actie")
- **0.45.0 — Datum met patroon en kalender** (sluit #105). Tests: cijfers typen, `/` overslaan, Backspace, een
  onmogelijke datum, pijltjes/PgUp/PgDn over de grens van een maand en een jaar, klik op een dag, Esc, past in 80×24,
  willekeurige toetsen. Bewijs zoals altijd: suite, aapjestests, tmux 80×24 op een kopie van echte gegevens.
