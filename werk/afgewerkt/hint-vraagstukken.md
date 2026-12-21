# De hint bij Vraagstukken: helemaal in beeld

**Status:** gebouwd (0.45.1, 8/12/2026). Gekozen door de ontwikkelaar in het gesprek (8/12): "A and move it in the best place
in the project too in 1 go".

## Waarom
Na 0.44.1 gemeten (alle schermtests): bij Oplossen vielen nog 2 hints na 2 regels weg, op elke grootte (ook 120×40),
allebei in stap 4 bij een tijd: "Typ uren en minuten, bv. 1 u 35 min (of 95 voor 95 minuten), en druk Enter. · ↑ =
Reken" en "Typ een tijdstip, bv. 11.20 of 1120 (de : komt vanzelf), en druk Enter. · ↑ = Reken". Alleen "↑ = Reken"
viel weg.

## Voorgesteld en gekozen
- **A (gekozen):** de hint mag 3 regels krijgen (`indeling.HINT_KLEIN_MAX = 3`; de melding blijft 2). De plaats is er
  sinds de meldingen in het klad staan (0.44.1). Is er geen plaats, dan wijkt de hint eerst, zoals altijd.
- B (niet gekozen): de twee teksten korter maken.
- Niet gekozen: een berichtvenster (onderbreekt), pas na F1 (F1 = tips en leerstof), in de Leerstof (die is voor de
  leerstof, en staat er op 80×24 in stap 1 en 2 niet).
- **Erbij:** de teksten van de hints stonden in het scherm (`terminal/vraagstuk.py`), tegen gouden regel 2. Nu in
  `kern/werkwijze.py` (`VRAAGSTUK_HINTS`), bij de hints van de andere soorten invoer; woord voor woord dezelfde.

## Bewijs
Afgekapte hints: 120×40 300 → 0, 80×24 300 → 0. Alleen de beelden van één test veranderen (de duur in stap 4: "↑ =
Reken" staat er nu). Een nieuwe test (`test_elke_hint_past_helemaal`) faalt met 2 regels en slaagt met 3.
