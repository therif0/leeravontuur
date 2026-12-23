"""Overhoring, toets en examen (werk/toetsen.md): de kern, zonder schermen.

- matrijs.py: wat er in een toets komt (per onderwerp het aantal vragen, het niveau en de punten);
- voorstel.py: de matrijs die een soort toets voorstelt;
- raming.py: hoe lang een toets duurt, en de tijdslimiet;
- controles.py: wat er aan een toets ontbreekt, in gewone taal;
- afdruk.py: de vingerafdruk van een vraag;
- recept.py: de toets maken, het recept om haar op een andere computer opnieuw te maken, het ID en de volgorde
  per kind.

Een toets hangt nooit af van wat een kind eerder deed: hetzelfde recept geeft overal dezelfde vragen. Alle toeval komt
dus uit een startgetal (random.Random(zaad)), nooit uit de module random zelf."""
