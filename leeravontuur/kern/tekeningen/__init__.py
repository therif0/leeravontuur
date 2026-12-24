"""Tekeningen bij een voorbeeld in de Leerstof (werk/leerstof.md): één tekening per regel, op een raster van 66 × 14 tekens.

Een tekening is een recept: ze volgt de getallen van de vraag. Lukt dat niet (te groot, of iets wat ze nog niet kan), dan geeft
`voor` None en staan de regels er zonder tekening. Elk vakje is (teken, kleur, achtergrond) met de naam van een kleur; de terminal
kiest de kleur zelf. Kleur is nooit het enige verschil: elke soort heeft ook een eigen teken.

Elk getal van een regel hoort bij een deel van de tekening (`delen`): ze lichten samen op. De recepten zijn ontworpen met Claude Design."""
