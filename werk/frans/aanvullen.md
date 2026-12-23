# Frans: de dunne onderwerpen aanvullen

**Status:** in aanbouw ("actie" 22/12/2026, met de aanbevelingen). Issue: therif0/leeravontuur#226. **Nu:** A1 tot A4 zijn klaar (1.8.0, 1.11.0 en
1.14.0); A5 wacht op de officiële woordenlijst (#161). Eerst gepland voor
januari 2027; de ontwikkelaar trok het naar voren (22/12).

## Waarom
Een kind herkent de vragen na 2 of 3 reeksen van 10. Bij Taal is het minimum 60 verschillende vragen per leerjaar; bij Frans niet.

## Gemeten (22/12, verschillende vragen per onderwerp)
| Onderwerp | 5de | 6de |
|---|---|---|
| Zinnen verbinden | 16 | 16 |
| Cultuur: waar spreekt men Frans | 19 | 26 |
| Cultuur: België | 20 | 26 |
| Naar het Frans | 20 | 35 |
| Lidwoorden: samen (*au, du*) | 20 | 40 |
| Raad het woord | 21 | 29 |
| Lidwoorden: structuren | 22 | 37 |
| Cultuur: weetjes | 23 | 31 |
| Antwoorden | 24 | 43 |
| Lidwoorden: *du, de la, des* | 24 | 45 |
| Naar het Nederlands | 25 | 35 |
| *moi, toi* | 32 | 40 |
| Vragen stellen | 28 | 41 |
| *quel, quelle* | 29 | 52 |
| *le, la, les* (lijdend) | 32 | 32 |
| Zinnen bouwen | 32 | 40 |
| Bijvoeglijk naamwoord | 33 | 79 |
| Ontkennen | 34 | 39 |
| Woordveld | 34 | 66 |
| *il, elle* | 35 | 44 |
| Woordenschat (8 thema's) | 29–43 | 43–52 |
| **Korte teksten** | **6 teksten** | **6 teksten** |

Genoeg: de werkwoorden, getallen, *ce/cette*. *Van buiten leren* is met opzet een vaste tekst.

## Voorstel
- **Het doel:** 60 per leerjaar, zoals bij Taal, voor elk onderwerp behalve *Van buiten leren*.
- **Woordenschat groeit met woorden**, niet met zinnen: 60 per thema vraagt meer woorden. Eerst #161 (de officiële woordenlijst). Zolang die
  er niet is: tot 50 per thema.
- **Korte teksten:** van 6 naar 15 per leerjaar, met dezelfde aanpak als [leesteksten](../afgewerkt/taal/leesteksten.md): thema's waar je iets van leert.
- **Regels waar het kan:** lidwoorden, ontkennen, *le/la/les* en *quel* kunnen uit patronen met vaste woorden komen (geslacht en meervoud
  liggen vast). Cultuur, vertalen en dialogen worden één voor één geschreven.
- **Nakijken:** dezelfde rondes met andere AI's: klopt het Frans, één juist antwoord, past het bij het leerjaar?

## Gekozen (telkens de aanbeveling, tussen haakjes)
1. Het doel per onderwerp en leerjaar: 40 of 60? (60)
2. De volgorde? (de 11 dunste eerst, dan de teksten, dan de rest)
3. Woordenschat nu al, of wachten op de officiële lijst (`Frans_Bijlage_1-woordenlijst.pdf`)? (wachten, de rest kan door)

## Fasen
- [x] **A1** (1.8.0)**:** Zinnen verbinden, *au/du*, structuren, *du/de la/des*, Antwoorden.
- [x] **A2** (1.8.0)**:** Naar het Frans, Naar het Nederlands, Raad het woord, de drie van Cultuur.
- [x] **A3** (1.11.0)**:** Korte teksten: 15 per leerjaar, elk met een thema en (de nieuwe) een weetje; het kind kiest zelf.
- [x] **A4** (1.14.0)**:** voornaamwoorden, vragen, ontkennen, bouwen, bijvoeglijk, woordveld; en nieuw: De -e en de -s (#179).
- [ ] **A5:** Woordenschat, na #161.

## Na A1 en A2 (verschillende vragen, 5de / 6de)
*du, de la, des* 64 / 85 · *au, du* 67 / 87 · structuren 64 / 79 · Antwoorden 62 / 81 · Zinnen verbinden 60 / 60 · Naar het Nederlands 61 / 71 ·
Naar het Frans 62 / 77 · Raad het woord 61 / 69 · Cultuur: waar 62 / 69, België 61 / 67, weetjes 61 / 69.
Na A4: bijvoeglijk 67 / 107 · woordveld 70 / 98 · *il, elle* 70 / 79 · *moi, toi* 64 / 74 · *quel* 64 / 84 · *le, la, les* 66 / 66 · bouwen 64 / 72 ·
ontkennen 64 / 69 · vragen 61 / 74 · De -e en de -s 65 / 75.
`tests/test_genoeg_vragen.py` bewaakt het minimum van 60. De nieuwe kaartjes zijn nog niet door andere AI's nagelezen.
