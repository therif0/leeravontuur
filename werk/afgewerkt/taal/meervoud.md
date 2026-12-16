# Meervoud: -en, -s, 's, -eren en afwijkende meervouden

**Status:** afgewerkt: gebouwd in T2 · 0.56.0 (therif0/leeravontuur#138). Uit het leerplan Op.stap; de keuzes staan in
`docs/taal.md` en op [de kaart van Taal](../../taal/README.md).
**Vak › domein:** Taal › Spelling (grijs; het menu noemt "meervoud") · **Leerjaren:** L2–L6 · **Op.stap:** Schrijven ›
Correct schrijven › meervouden spellen; Taalsysteem › woordvorming (enkelvoud en meervoud) · **Minimumdoelen:**
4-1.2.5 (meervouden), 6-1.2.4 (meervouden op -ie en -ee, afwijkende meervouden)

## Waarom
Meervoud vormen combineert de regel van de open en gesloten lettergreep, de keuze -en of -s, de apostrof en een rij
uitzonderingen. Op.stap: L2 -en, -s, -eren; L4 -s en 's; L6 -ie en -ee en afwijkende meervouden. De woordenlijst van
de app (`inhoud/taal/woorden.json`) heeft al het meervoud van veel zelfstandige naamwoorden.

## Wat het kind moet kennen en kunnen
| Leerjaar | Meervoud |
|---|---|
| L2 | **-en** (*boek → boeken*), **-s** (*tafel → tafels*), **-eren** (*kind → kinderen, ei → eieren*); enkelvoud en meervoud herkennen |
| L4 | **-s en 's**: *auto's, menu's, foto's* (op a, o, u, i, y); *tantes* (op -e: alleen s) |
| L6 | op **-ie** en **-ee** (*knieën, zeeën, ideeën*: trema); **afwijkend** (*stad → steden, schip → schepen, museum → musea/museums, gelid → gelederen*) |

## Oefeningen (voorstel)
| Oefening | Voorbeeld |
|---|---|
| Maak het meervoud | het boek → de ▢ · de auto → de ▢ |
| -en of -s? | tafel · stoel · bakker · appel |
| Kies | auto's · autos · auto’en |
| Foutenjager | *De kinders speelden met de ballons en de fotoos.* |
| Afwijkend (L6) | de stad → de ▢ |

## Leerstof
- **Meestal -en** (*boeken*); **-s** na -el, -em, -en, -er, -je en vaak bij woorden die op een doffe klank eindigen
  (*tafels, bezems, kussens*).
- **'s** na a, i, o, u, y: *auto's, taxi's* (anders lees je *autos* als "autoos"); na -e gewoon -s (*tantes*).
- **Open en gesloten lettergreep** bij -en: *maan → manen, bal → ballen*.
- **-ie en -ee met trema** als de klemtoon op de laatste lettergreep ligt: *knieën, zeeën*.
- **v en z:** *brief → brieven, huis → huizen*.

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `mv_apostrof` | *autos* | "Op een a, o, u, i, y: 's. Auto's." |
| `mv_f_v` | *briefen* | "f wordt v voor -en: brieven." |
| `mv_lettergreep` | *maanen* | "Open lettergreep: manen." |

## Gekozen
- (nog niets)

## Open vragen
1. **Bron van de woorden:** de woordenlijst van Taal heeft al het meervoud. **Aanbeveling:** die lijst gebruiken en
   uitbreiden met een veld "regel" (-en, -s, 's, -eren, afwijkend).

## Fasen
Pas als alles gekozen is.
