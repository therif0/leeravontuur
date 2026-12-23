"""Overhoring, toets en examen (werk/toetsen.md): de kern, zonder schermen.

- matrijs.py: wat er in een toets komt (per onderwerp het aantal vragen, het niveau en de punten);
- voorstel.py: de matrijs die een soort toets voorstelt;
- automatisch.py: de matrijs uit een vak en een duur, volgens wat de kinderen oefenden;
- raming.py: hoe lang een toets duurt, en de tijdslimiet;
- controles.py: wat er aan een toets ontbreekt, in gewone taal;
- afdruk.py: de vingerafdruk van een vraag;
- recept.py: de toets maken, het recept om haar op een andere computer opnieuw te maken, het ID en de volgorde
  per kind;
- ontwerp.py: de toets die de leraar nog aan het maken is; publicatie.py: de toets die klaarstaat;
- afname.py: wat een kind met een toets doet; toezicht.py: de tijd en de redenen; aanpassing.py: wat een kind anders krijgt; spelfout.py: is een
  antwoord bijna juist?
- resultaat.py: de punten, verbeteren en vrijgeven; verslag.py: dat in gewone taal en als bestand;
- deel.py: een toets voor een collega; toetsmap.py: een klas met veel computers.

Een toets hangt nooit af van wat een kind eerder deed: hetzelfde recept geeft overal dezelfde vragen. Alle toeval komt
dus uit een startgetal (random.Random(zaad)), nooit uit de module random zelf."""
