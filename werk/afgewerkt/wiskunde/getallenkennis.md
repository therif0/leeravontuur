# Getallenkennis (0.99.12)

**Status:** afgewerkt: gebouwd in 0.99.12 (therif0/leeravontuur#207).

## De vraag van de ontwikkelaar (16/12)
"Waar vind ik getallentaal of getallenbegrippen, zoals: 75 000 minder dan 100 000?" Die vragen zaten alleen in
Wiskunde › Getallen › Plaatswaarde, als 2 van de 9 soorten (`relatie`, `spin`), tussen de andere. Het kind kon ze
dus niet apart oefenen.

## De keuzes van de ontwikkelaar
- Een eigen onderwerp **Getallenkennis**, net **na Plaatswaarde** in Wiskunde › Getallen.
- Plaatswaarde blijft zoals het was (de relaties blijven er ook in).
- Eerst dit, meteen; daarna verder met Frans in het Frans (#180).

## Hoe
- `Getallenkennis(Plaatswaarde)` in `kern/wiskunde/getallen.py`: eigen id `wiskunde.getallen.getallenkennis`, naam,
  `spiek_kop`; geen nieuwe logica (`relaties.py` maakt, kijkt na, geeft uitleg, tip en denkfout).
- Leerlijn `inhoud/leerlijnen/wiskunde.getallen.getallenkennis.json`: een kopie van Plaatswaarde met alleen
  `soorten: ["relatie", "spin"]` en dezelfde `relaties` per leerjaar.
- Menu: één regel in `terminal/curriculum/wiskunde.py`; Gemengd van Getallen neemt het vanzelf mee.
- De spiekbrief van Getallen krijgt een eigen kopje GETALLENKENNIS (de relaties stonden onder PLAATSWAARDE), met
  een uitgebreide leerstof (de ontwikkelaar, 16/12): per soort vraag een voorbeeld (`relaties.SPIEK`, tussenkopjes in de rol
  `bold`, geen lege regel binnen het stuk zodat het vak Leerstof het hele stuk oplicht).
- De leerstof breekt met `terminal/tekst.regels` (een getal als 10 000 blijft heel), in het vak naast de vraag en in
  de volledige Leerstof.
- Tests: `tests/test_getallenkennis.py`; het id in `test_menu_architecture.py` en `NOG_TE_BESCHRIJVEN`.
