# Werkwoordspelling in vakken (schermen 1.0, fase 6b): de schets ★

**Status:** gebouwd in 0.36.0 (branch `schermen-6b-werkwoordspelling`). **Gekozen:** de ontwikkelaar 5/12, alle 7
aanbevelingen hieronder. Afwijkingen bij het bouwen: 't kofschip staat er bij de verleden tijd zwak **en** het
voltooid deelwoord (zoals nu, dat is "zoals nu" uit vraag 1); in Stappen heet de stap "zwak/sterk" (past in de smalle
kolom op 80×24).

## Waarom
Fase 6 van `werk/afgewerkt/schermen.md`: "Werkwoordspelling (★ eerst een schets: kofschip, bron, gevonden). Tab blijft."
Zinsdelen staat sinds 0.35.0 (6a) in vakken. Werkwoordspelling krijgt dezelfde opbouw, zodat de twee Taal-schermen er
hetzelfde uitzien.

## Wat er nu is (het oude scherm, `terminal/werkwoord.py`)
- **Tegenwoordige tijd:** wie doet het, de stam, wat schrijf je, de vorm typen.
- **Verleden tijd zwak:** één of meer dan één, de stam, de regel van 't kofschip, de vorm.
- **Verleden tijd sterk** en **voltooid deelwoord:** dezelfde soort stappen.
- **Zet in de verleden tijd:** de pv zoeken in de zin van nu (de **bron**), zwak of sterk, de pv in de verleden tijd typen.
- **'t kofschip** staat als een regel letters onder de keuzes. De letter van het werkwoord licht op als de stap van de
  regel klaar is.
- **Gevonden:** een regel "✔ één · stam: bak · 't kofschip: -te".
- **Tab** = meteen de vorm typen, en terug. Op Moeilijk typ je altijd meteen.

## Gekozen (eerdere keuzes van de ontwikkelaar)
- **De vakken zoals 6a:** de reeks bovenaan, Vraag links, Tip en de Leerstof eronder, het maatje en Stappen rechts.
  (inventaris 22/11, Zinsdelen 0.35.0)
- **Tab blijft:** wisselen tussen stap voor stap en meteen typen. (schermen.md, fase 6)
- **Kleuren alleen via de rollen van het thema;** juist en fout altijd ook met ✔ ✘.

## Schetsen (80×24)

**1. Een keuze (verleden tijd zwak, stap 3: 't kofschip)**
```
 Leeravontuur › Taal › Werkwoordspelling › Verleden tijd: zwakke werkwoorden
 Reeks   ◉○○○○○○○○○   vraag 1 van 10  ·  punten +0          ╭─┤ Maatje ├───────╮
╭─┤ Vraag 1 van 10 ├────────────┤ Normaal (5de leerjaar) ├─╮│                  │
│  Stap 3 van 4: Zit de k in 't kofschip?                  ││      (avatar)    │
│  Zonder -en: ‘bakk’. Kijk naar de laatste letter.        ││                  │
│                                                          ││                  │
│  Toen ___ ik koekjes.  (bakken)                          ││                  │
│                                                          ││                  │
│   1  ja: -te of -ten                                     ││                  │
│   2  nee: -de of -den                                    ││                  │
│                                                          ││                  │
│  't  k o f s c h i p                                     │╰──────────────────╯
│  ✔ De stam van ‘bakken’ is ‘bak’.                        │╭─┤ Stappen ├──────╮
│  ↑↓ of het cijfer, Enter = kies                          ││ ✔ 1  wie         │
╰─────────────────────────────────────┤ Tab meteen typen ├─╯│      één         │
╭─┤ Tip ├──────────────────────────────────────────────────╮│ ✔ 2  stam        │
│  F1 = tip 1 van 2, daarna de leerstof.                   ││      bak         │
╰───────────────────────────────────────────────────┤ F1 ├─╯│ ▸ 3  regel       │
╭─┤ Leerstof ├─────────────┤ Verleden tijd ('t kofschip) ├─╮│   4  vorm        │
│ ▸ 'T KOFSCHIP                                            ││                  │
│     Neem het werkwoord zonder -en: werk(en), spel(en).   ││                  │
╰─────────────────────────────────────────┤ ▲▼ PgUp PgDn ├─╯╰──────────────────╯
 [↑↓] kies  [Enter] ok  [F1] tip  [Tab] meteen typen  [Esc] stoppen
```

**2. Een woord typen (tegenwoordige tijd, stap 2: de stam)**
```
╭─┤ Vraag 1 van 10 ├────────────┤ Normaal (5de leerjaar) ├─╮│                  │
│  Stap 2 van 4: Wat is de stam?                           ││                  │
│  De stam = het werkwoord zonder -en.                     ││                  │
│                                                          ││                  │
│  Soms ___ ik een prijs.  (winnen)                        ││                  │
│                                                          ││                  │
│  De stam van ‘winnen’: [win_         ]                   ││                  │
│                                                          ││                  │
│  ✔ Het onderwerp is ‘ik’: ik.                            │╰──────────────────╯
│  Typ het woord, Enter = klaar                            │╭─┤ Stappen ├──────╮
╰─────────────────────────────────────┤ Tab meteen typen ├─╯│ ✔ 1  wie         │
                                                            │      ik          │
                                                            │ ▸ 2  stam        │
                                                            │   3  regel       │
                                                            │   4  vorm        │
```

**3. Zet in de verleden tijd (de bron: de zin van nu, stap 1 en stap 3)**
```
╭─┤ Vraag 1 van 10 ├────────────┤ Normaal (5de leerjaar) ├─╮
│  Stap 1 van 3: Zoek de persoonsvorm.                     │
│                                                          │
│  Nu:   Jij  belt  naar  oma.                             │
│             ▀▀▀▀                                         │
│                                                          │
│  ←→ woord, Enter = dit is de persoonsvorm                │
╰─────────────────────────────────────┤ Tab meteen typen ├─╯

╭─┤ Vraag 1 van 10 ├────────────┤ Normaal (5de leerjaar) ├─╮
│  Stap 3 van 3: Typ de persoonsvorm in de verleden tijd.  │
│                                                          │
│  Nu:    Jij  belt  naar  oma.        (belt in pv-kleur)  │
│  Toen:  Jij [belde_     ] naar oma.                      │
│                                                          │
│  ✔ ‘bellen’ is zwak: de klank blijft (bellen – belde).   │
│  Typ het woord, Enter = klaar                            │
╰─────────────────────────────────────┤ Tab meteen typen ├─╯
```

**4. Na het nakijken (fout)**
```
╭─┤ Vraag 1 van 10 ├────────────┤ Normaal (5de leerjaar) ├─╮│ Volgende lukt!   │
│  ✘ Niet juist.  (14 s)                                   │╰──────────────────╯
│  Jij schreef: ‘bakde’                                    │╭─┤ Stappen ├──────╮
│                                                          ││ ✔ 1  wie         │
│  De zin met de juiste vorm:                              ││      één         │
│  Toen bakte ik koekjes.  (bakken)                        ││ ✔ 2  stam        │
╰──────────────────────────────────────────────────────────╯│      bak         │
╭─┤ Wat ging er mis? ├─────────────────────────────────────╮│ ✘ 3  regel       │
│  ✘ ‘bakk’ eindigt op k: die zit in 't kofschip, dus -te. ││      -te         │
│  ✘ De juiste vorm is ‘bakte’: stam + te.                 ││ ✘ 4  vorm        │
╰──────────────────────────────────────────────────────────╯│      bakte       │
╭─┤ Leerstof ├─────────────┤ Verleden tijd ('t kofschip) ├─╮│                  │
```

**5. Groot scherm (120×40):** dezelfde vakken, breder. Vraag krijgt meer lucht (een lege rij tussen de zin en de
keuzes), de Leerstof staat helemaal open.

## Kleuren (alleen bestaande rollen)
| Wat | Rol | Zonder kleur |
|---|---|---|
| Het gat `___` en het typvak | `bold`, `veld` (zoals nu) | `[ ]` blijft zichtbaar |
| De gekozen keuze | `cursor` (omgekeerd, zoals nu) | omgekeerd |
| De pv in de bron, als ze gevonden is | `z_pv` (zoals bij Zinsdelen) | streep eronder blijft weg; ✔ in Stappen |
| De letter in 't kofschip | `cursor` (zoals nu) | omgekeerd |
| Stappen: ✔ / ▸ / ✘ | `goed` / `bold` / `fout` | het teken zegt het |
| De juiste vorm na het nakijken | `goed` | met ✔ of ✘ in de kop |

Kleurenblind en hoog contrast: dezelfde rollen, dus de thema's werken zoals overal.

## Open vragen (met de aanbeveling van Claude)
1. **Waar staat 't kofschip?** In Vraag, onder de keuzes, zoals nu: het hoort bij de stap van de regel. Een eigen vak
   kost 3 rijen op 80×24. *Aanbeveling: in Vraag, en alleen bij de verleden tijd zwak (zoals nu).*
2. **De regel "gevonden" (✔ één · stam: bak · -te):** die gaat naar **Stappen**, zoals bij Zinsdelen (✔ met eronder wat
   je vond). *Aanbeveling: ja, geen aparte regel meer in Vraag.*
3. **Zet in de verleden tijd:** de bron met "Nu:" ervoor en de zin met het vak met "Toen:" ervoor (nu staat er
   "Verleden tijd:" op een eigen regel). *Aanbeveling: "Nu:" en "Toen:", dat spaart een rij en is duidelijker.*
4. **Meteen typen (Tab, en altijd op Moeilijk): is er dan een vak Stappen?** Er is maar één stap. *Aanbeveling: geen
   Stappen; het maatje krijgt de hele kolom (zoals Schatten en controleren in 5b).*
5. **Na een fout: wat jij schreef?** Het oude scherm zegt "Het juiste antwoord is bakte." *Aanbeveling: "Jij schreef:
   ‘bakde’", dan de zin met de juiste vorm in kleur, en de uitleg per stap in "Wat ging er mis?" (zoals 6a).*
6. **Examen (een reeks zonder hulp):** zoals 6a: geen ✔ ✘, geen juiste vorm, geen uitleg; alleen "Je antwoord is
   bewaard." *Aanbeveling: ja, zoals 6a (de open vraag over het examen in `docs/todo.md` geldt voor beide).*
7. **Tab in de rand:** "Tab meteen typen" / "Tab stappen", klikbaar, zoals "Tab vrij" bij Zinsdelen. *Aanbeveling: ja.*

## Fasen (na akkoord en "actie")
- **6b (0.36.0):** Werkwoordspelling in vakken (alle vijf onderwerpen), met hetzelfde bewijs als 6a: het oude scherm
  blijft gelijk (beelden vergeleken), dezelfde bewaarde antwoorden met en zonder bèta, past op 80×24, 120×40 en 240×67,
  de aapjestest met bèta, tmux.
- Daarna fase 7 van `werk/afgewerkt/schermen.md` (rond de oefening).
