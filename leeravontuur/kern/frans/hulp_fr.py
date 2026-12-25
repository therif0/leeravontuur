"""Frans in het Frans, fase 2 (0.99.10, #180): de hulp in het Frans op Moeilijk. Zonder curses.

De denkfouten (de melding na een fout antwoord) en de vaste tips van Frans, in eenvoudig Frans (A1/A2, Belgisch Frans).
De sleutel is de Nederlandse tekst zoals het onderwerp ze geeft (TEKST in kern/frans/*.py); taalniveau.VERTALING
leest deze lijst. Waar het Nederlands zegt "Lees het Nederlands", zegt het Frans waar het kind wél kan kijken (de hint
tussen haakjes, of F4: op Moeilijk staat er geen Nederlands meer). tests/test_frans_in_het_frans.py bewaakt dat elke
hulptekst van Frans hier een Franse vorm heeft.
"""

import re

HULP_FR = {
    # ---- lidwoorden en naamwoorden ----
    "Bijna! Is het woord mannelijk of vrouwelijk? Dat bepaalt het lidwoord.":
        "Presque! Le mot est masculin ou féminin? C'est ça qui décide de l'article.",
    "Bijna! Kijk naar de eerste letter: begint het woord met een klinker of een h?":
        "Presque! Regarde la première lettre: le mot commence par une voyelle ou par un h?",
    "Hamster is een uitzondering: die h telt als een medeklinker.":
        "Hamster est une exception: ce h compte comme une consonne.",
    "Kijk goed: staat het woord in het enkelvoud of in het meervoud?":
        "Regarde bien: le mot est au singulier ou au pluriel?",
    "Er staat de of het: dan kies je le, la, l' of les.":
        "On parle d'une chose précise (le, la): choisis le, la, l' ou les.",
    "Er staat een (of niets, bij een meervoud): dan kies je un, une of des.":
        "On parle d'une chose pas précise (un, une): choisis un, une ou des.",
    "Het gaat over een deel of een hoeveelheid (wat brood, wat soep): gebruik du, de la, de l' of des.":
        "On parle d'une partie ou d'une quantité (du pain, de la soupe): utilise du, de la, de l' ou des.",
    "Na pas (een ontkenning) en na een hoeveelheid (beaucoup, un verre …) wordt het gewoon de.":
        "Après pas (une négation) et après une quantité (beaucoup, un verre …), on écrit simplement de.",
    "Bijna! Voor een klinker wordt de: d'.":
        "Presque! Devant une voyelle, de devient d'.",
    "Na aimer, adorer en détester praat je over iets in het algemeen: dan zeg je le, la, l' of les.":
        "Après aimer, adorer et détester, on parle d'une chose en général: on dit le, la, l' ou les.",
    "à + le kan niet: samen wordt dat au.": "On ne dit pas ‘à le’: on dit au.",
    "à + les kan niet: samen wordt dat aux.": "On ne dit pas ‘à les’: on dit aux.",
    "de + le kan niet: samen wordt dat du.": "On ne dit pas ‘de le’: on dit du.",
    "de + les kan niet: samen wordt dat des.": "On ne dit pas ‘de les’: on dit des.",
    "Het woord is vrouwelijk: dan krijgt het bijvoeglijk naamwoord meestal een -e.":
        "Le mot est féminin: l'adjectif prend souvent un -e.",
    "Het woord is mannelijk: dan krijgt het bijvoeglijk naamwoord geen -e.":
        "Le mot est masculin: l'adjectif ne prend pas de -e.",
    "Het woord staat in het meervoud: dan krijgt het bijvoeglijk naamwoord meestal een -s.":
        "Le mot est au pluriel: l'adjectif prend souvent un -s.",
    "Het woord staat in het enkelvoud: dan krijgt het bijvoeglijk naamwoord geen -s.":
        "Le mot est au singulier: l'adjectif ne prend pas de -s.",
    "Kijk naar twee dingen: is het woord mannelijk of vrouwelijk, en enkelvoud of meervoud?":
        "Regarde deux choses: le mot est masculin ou féminin, et singulier ou pluriel?",
    "Orange is ook de naam van een vrucht: dat woord verandert nooit.":
        "Orange, c'est aussi le nom d'un fruit: ce mot ne change jamais.",
    "De meeste bijvoeglijke naamwoorden (zoals de kleuren) staan in het Frans ná het woord.":
        "En français, la plupart des adjectifs (comme les couleurs) vont après le mot.",
    "Een paar korte woorden staan vóór het woord: petit, grand, beau, jeune en vieux.":
        "Quelques petits adjectifs vont devant le mot: petit, grand, beau, jeune et vieux.",
    "Dit is een vaste uitdrukking: je mag ze niet woord voor woord vertalen.":
        "C'est une expression: on ne peut pas la traduire mot à mot.",
    "Zit je óp iets (een fiets, een paard) of ga je te voet? Dan zeg je à.":
        "Tu es sur quelque chose (un vélo, un cheval) ou tu marches? Alors on dit à.",
    "Zit je ín iets (een auto, een bus, een trein)? Dan zeg je en.":
        "Tu es dans quelque chose (une voiture, un bus, un train)? Alors on dit en.",
    "Bij de seizoenen kijk je naar de eerste letter: is het een klinker of niet?":
        "Pour les saisons, regarde la première lettre: c'est une voyelle ou pas?",
    "Bij een maand gebruik je in het Frans geen lidwoord.":
        "Devant un mois, on ne met pas d'article en français.",
    "Om … uur (ook om middernacht en om 12 uur 's middags): dan zeg je à.":
        "Pour dire l'heure (aussi midi et minuit), on dit à: à trois heures.",
    "'s Morgens, 's avonds, elke zaterdag: dan gebruik je het lidwoord le.":
        "Le matin, le soir, le samedi (= chaque samedi): on met l'article le.",
    "Je leeftijd, honger, dorst, koud en pijn ‘heb’ je in het Frans: met avoir (j'ai, tu as, il a).":
        "En français, l'âge, la faim, la soif, le froid et la douleur: avec avoir (j'ai dix ans, j'ai faim, j'ai mal).",
    "Over het weer zeg je il fait: il fait beau, il fait froid.":
        "Pour parler du temps qu'il fait, on dit il fait: il fait beau, il fait froid.",
    "De zon, de wind, de sneeuw: daarbij zeg je il y a (er is).":
        "Le soleil, le vent, la neige: avec eux, on dit il y a.",
    "Hoe laat is het? Dan zeg je il est … heures.":
        "Quelle heure est-il? On dit il est … heures.",
    "Bij een stad zeg je à, bij een land zoals België of Frankrijk: en.":
        "Devant une ville, on dit à. Devant un pays comme la Belgique ou la France: en.",

    # lidwoorden: de tips en de regels onder "Zo kan het"
    "Bij een woord met l' zie je niet of het mannelijk of vrouwelijk is: dat moet je kennen.":
        "Avec l', on ne voit pas si le mot est masculin ou féminin: il faut le savoir.",
    "Dan wordt du, de la en des gewoon de (voor een klinker d').":
        "Alors du, de la et des deviennent simplement de (d' devant une voyelle).",
    "De meeste bijvoeglijke naamwoorden staan ná het woord: une voiture rouge.":
        "La plupart des adjectifs vont après le mot: une voiture rouge.",
    "Een paar korte staan ervóór: petit, grand, beau, jeune, vieux.":
        "Quelques petits adjectifs vont devant: petit, grand, beau, jeune, vieux.",
    "Gaat het over een deel of een hoeveelheid (wat brood, wat soep)? Dan du, de la, de l' of des.":
        "On parle d'une partie ou d'une quantité (du pain, de la soupe)? Alors du, de la, de l' ou des.",
    "Is het woord mannelijk (le) of vrouwelijk (la)? Begint het met een klinker of een h? Dan l'.":
        "Le mot est masculin (le) ou féminin (la)? Il commence par une voyelle ou un h? Alors l'.",
    "Is het woord mannelijk, vrouwelijk of meervoud? Begint het met een klinker?":
        "Le mot est masculin, féminin ou au pluriel? Il commence par une voyelle?",
    "Kijk op de spiekbrief (F1 nog eens): welke vaste uitdrukking hoort hierbij?":
        "Regarde la leçon (encore F1): quelle expression va avec?",
    "Lees de Nederlandse zin. Vertaal niet woord voor woord: het Frans zegt het soms anders.":
        "Ne traduis pas mot à mot: en français, on le dit parfois autrement.",
    "Ook na ne … pas aimer blijft het le, la, l' of les.": "Même après ne … pas aimer, on garde le, la, l' ou les.",
    "Over welk woord gaat het? Is het mannelijk of vrouwelijk, enkelvoud of meervoud?":
        "De quel mot on parle? Il est masculin ou féminin, singulier ou pluriel?",
    "Staat er aimer, adorer of détester? Dan praat je over iets in het algemeen.":
        "Il y a aimer, adorer ou détester? Alors on parle d'une chose en général.",
    "Staat er pas (ne … pas) of een hoeveelheid (beaucoup, un peu, un verre)?":
        "Il y a pas (ne … pas) ou une quantité (beaucoup, un peu, un verre)?",
    "Staat het in het meervoud? Dan is het altijd les.": "Le mot est au pluriel? Alors c'est toujours les.",
    "Vrouwelijk: + e. Meervoud: + s. Staat er al een e of een s, dan komt er geen tweede.":
        "Féminin: + e. Pluriel: + s. S'il y a déjà un e ou un s, on n'en met pas un deuxième.",
    "Vrouwelijk: + e. Meervoud: + s. é typ je met e' (of klik op de letter).":
        "Féminin: + e. Pluriel: + s. Pour é, tape e' (ou clique sur la lettre).",
    "Welk lidwoord hoort bij het woord: le, la, l' of les?": "Quel article va avec le mot: le, la, l' ou les?",
    "de + le wordt du, de + les wordt des. de la en de l' blijven.":
        "de + le devient du, de + les devient des. de la et de l' ne changent pas.",
    "een = un (mannelijk) of une (vrouwelijk); in het meervoud: des.":
        "un (masculin) ou une (féminin); au pluriel: des.",
    "à + le wordt au, à + les wordt aux. à la en à l' blijven.":
        "à + le devient au, à + les devient aux. à la et à l' ne changent pas.",
    "Je leeftijd, honger, dorst, koud en pijn: met avoir (j'ai dix ans, j'ai faim).":
        "L'âge, la faim, la soif, le froid et la douleur: avec avoir (j'ai dix ans, j'ai faim, j'ai mal).",
    "Na aimer, adorer en détester: le, la, l' of les (iets in het algemeen).":
        "Après aimer, adorer et détester: le, la, l' ou les (une chose en général).",
    "Na pas en na een hoeveelheid (beaucoup, un verre …) wordt het de.":
        "Après pas et après une quantité (beaucoup, un verre …), on écrit de.",
    "Na pas en na een hoeveelheid wordt het de; voor een klinker d'.":
        "Après pas et après une quantité, on écrit de; devant une voyelle, d'.",
    "Vrouwelijk: + e. Meervoud: + s (staat er al een e of s, dan niet nog eens).":
        "Féminin: + e. Pluriel: + s (s'il y a déjà un e ou un s, pas une deuxième fois).",
    "de l': een deel van iets met een klinker of h (l'eau → de l'eau).":
        "de l': une partie d'une chose; le mot commence par une voyelle ou un h (l'eau → de l'eau).",
    "de la: een deel van iets vrouwelijks (la soupe → de la soupe).":
        "de la: une partie d'une chose féminine (la soupe → de la soupe).",
    "du: een deel van iets mannelijks (le pain → du pain).":
        "du: une partie d'une chose masculine (le pain → du pain).",
    "des: een deel van iets in het meervoud (les frites → des frites).":
        "des: une partie de choses au pluriel (les frites → des frites).",
    "à: te voet en óp iets (à vélo, à cheval); en: ín iets (en bus, en voiture).":
        "à: à pied et sur quelque chose (à vélo, à cheval); en: dans quelque chose (en bus, en voiture).",
    "au printemps, en été · en mai · à midi · le matin, le samedi (elke zaterdag)":
        "au printemps, en été · en mai · à midi · le matin, le samedi (chaque samedi)",
    "à gauche, à droite, à la maison · à + een stad, en + een land (en Belgique)":
        "à gauche, à droite, à la maison · à + une ville, en + un pays (en Belgique)",

    # ---- voornaamwoorden ----
    "Ook een dier of een ding is il of elle: mannelijk (le, un) → il, vrouwelijk (la, une) → elle.":
        "Un animal ou une chose, c'est aussi il ou elle: masculin (le, un) → il, féminin (la, une) → elle.",
    "Is er één jongen (of één mannelijk woord) bij? Dan gebruik je de mannelijke vorm.":
        "Il y a un garçon (ou un mot masculin) dans le groupe? Alors on utilise le masculin.",
    "Gaat het over een jongen of een meisje (of over jongens of meisjes)?":
        "On parle d'un garçon ou d'une fille (ou de garçons ou de filles)?",
    "Is het één, of zijn het er meer?": "C'est un seul, ou il y en a plusieurs?",
    "Hoort moi (ik) erbij? Dan is het nous. Hoort toi (jij) erbij? Dan is het vous.":
        "Il y a ‘moi’ dans le sujet? Alors nous. Il y a ‘toi’? Alors vous.",
    "Na avec, pour, chez, alleen of vooraan voor de nadruk: moi, toi, lui … (niet je, tu, il).":
        "Après avec, pour, chez, tout seul ou devant pour insister: moi, toi, lui … (pas je, tu, il).",
    "Lees het Nederlands tussen haakjes: over wie gaat het?":
        "Lis l'indice entre parenthèses: on parle de qui?",
    "Na een voorzetsel (avec, pour, chez) of na c'est wordt ils: eux.":
        "Après avec, pour, chez ou après c'est, ils devient eux.",
    "Kijk naar het woord tussen haakjes: is het mannelijk of vrouwelijk?":
        "Regarde le mot entre parenthèses: il est masculin ou féminin?",
    "Son en sa kijken naar het woord, niet naar de bezitter: sa maison = zijn én haar huis.":
        "Son et sa regardent le mot, pas la personne: sa maison, c'est la maison de Lucas ou la maison de Léa.",
    "Begint het woord met een klinker of een h? Dan wordt ma: mon (mon amie), ook al is het vrouwelijk.":
        "Le mot commence par une voyelle ou un h? Alors ma devient mon (mon amie), même au féminin.",
    "Is het één ding, of zijn het er meer?": "C'est une seule chose, ou il y en a plusieurs?",
    "Lees het Nederlands tussen haakjes: van wie is het?":
        "Lis l'indice entre parenthèses: c'est à qui?",
    "Kijk naar het woord tussen haakjes: is het mannelijk (ce) of vrouwelijk (cette)?":
        "Regarde le mot entre parenthèses: il est masculin (ce) ou féminin (cette)?",
    "Cet staat alleen voor een mannelijk woord dat met een klinker of een h begint (cet ami).":
        "Cet va seulement devant un mot masculin qui commence par une voyelle ou un h (cet ami).",
    "Cet is alleen voor een mannelijk woord; bij een vrouwelijk woord is het altijd cette.":
        "Cet est seulement pour un mot masculin. Devant un mot féminin, c'est toujours cette.",
    "Is het één, of zijn het er meer? In het meervoud is het ces (ook bij een vrouwelijk woord).":
        "C'est un seul, ou il y en a plusieurs? Au pluriel, c'est ces (aussi au féminin).",
    "Quel past zich aan het woord aan: is het mannelijk of vrouwelijk (kijk tussen haakjes)?":
        "Quel change avec le mot: il est masculin ou féminin (regarde entre parenthèses)?",
    "Quel past zich aan het woord aan: is het één, of zijn het er meer?":
        "Quel change avec le mot: c'est un seul, ou il y en a plusieurs?",
    "Kijk naar het woord dat je vervangt: le voor een mannelijk woord, la voor een vrouwelijk.":
        "Regarde le mot que tu remplaces: le pour un mot masculin, la pour un mot féminin.",
    "Begint het werkwoord met een klinker of een h? Dan wordt le of la: l'.":
        "Le verbe commence par une voyelle ou un h? Alors le ou la devient l'.",
    "Kijk naar het woord dat je vervangt: is het één, of zijn het er meer?":
        "Regarde le mot que tu remplaces: c'est un seul, ou il y en a plusieurs?",
    "Il, elle, ils en elles doen iets (het onderwerp). Wat je eet, ziet of zoekt: le, la, les.":
        "Il, elle, ils et elles font l'action (le sujet). Ce que tu manges, vois ou cherches: le, la, les.",
    "Le, la en les staan in het Frans vóór het werkwoord: je le vois (ik zie hem).":
        "En français, le, la et les vont devant le verbe: je le vois.",

    # voornaamwoorden: de tips en de vaste regels
    "Een mannelijk woord met een klinker of h: cet (cet ami, cet homme).":
        "Un mot masculin qui commence par une voyelle ou un h: cet (cet ami, cet homme).",
    "Hoort moi (ik) erbij? Dan nous. Hoort toi (jij) erbij? Dan vous.":
        "Il y a ‘moi’ dans le sujet? Alors nous. Il y a ‘toi’? Alors vous.",
    "Is het woord mannelijk (ce) of vrouwelijk (cette)? Meervoud: altijd ces.":
        "Le mot est masculin (ce) ou féminin (cette)? Au pluriel: toujours ces.",
    "Is het één of zijn het er meer? Is het mannelijk of vrouwelijk?":
        "C'est un seul, ou il y en a plusieurs? C'est masculin ou féminin?",
    "Je hoort het niet: quel, quelle, quels en quelles klinken hetzelfde.":
        "On ne l'entend pas: quel, quelle, quels et quelles se disent pareil.",
    "Kijk ook naar het werkwoord: -ons hoort bij nous, -ez bij vous.":
        "Regarde aussi le verbe: -ons va avec nous, -ez avec vous.",
    "Na avec, pour, chez, na c'est, alleen of vooraan: moi, toi, lui, elle …":
        "Après avec, pour, chez, après c'est, tout seul ou devant: moi, toi, lui, elle …",
    "Ook een ding is il of elle: le vélo → il, la table → elle.":
        "Une chose, c'est aussi il ou elle: le vélo → il, la table → elle.",
    "Quel past zich aan het woord aan, zoals een lidwoord: mannelijk of vrouwelijk, één of meer?":
        "Quel change avec le mot, comme un article: masculin ou féminin, un seul ou plusieurs?",
    "Son en sa kijken naar het woord, niet naar wie het heeft.":
        "Son et sa regardent le mot, pas la personne à qui il est.",
    "Van wie is het (het Nederlands)? En dan: is het woord mannelijk, vrouwelijk of meervoud?":
        "C'est à qui (regarde l'indice)? Et puis: le mot est masculin, féminin ou au pluriel?",
    "Voor een klinker of h wordt ma, ta, sa: mon, ton, son (mon amie).":
        "Devant une voyelle ou un h, ma, ta, sa deviennent mon, ton, son (mon amie).",
    "Voor een klinker of h: l' (je l'aime).": "Devant une voyelle ou un h: l' (je l'aime).",
    "Welk woord vervang je? le (mannelijk), la (vrouwelijk), les (meervoud).":
        "Quel mot est-ce que tu remplaces? le (masculin), la (féminin), les (pluriel).",
    "sa maison = zijn huis én haar huis (maison is vrouwelijk).":
        "sa maison = la maison de Lucas ou la maison de Léa (maison est féminin).",
    "Na avec, pour, chez, na c'est, alleen of vooraan: moi, toi, lui, elle, nous, vous, eux, elles.":
        "Après avec, pour, chez, après c'est, tout seul ou devant: moi, toi, lui, elle, nous, vous, eux, elles.",
    "Le, la en les staan vóór het werkwoord.": "Le, la et les vont devant le verbe.",

    # ---- zinnen en vragen ----
    "Wie doet het? Dat komt eerst, dan het werkwoord, dan de rest. Lees het Nederlands nog eens.":
        "Qui fait l'action? Il vient en premier, puis le verbe, puis le reste.",
    "In het geschreven Frans heeft een ontkenning twee stukjes: ne vóór het werkwoord en pas erna.":
        "En français écrit, la négation a deux morceaux: ne devant le verbe et ‘pas’ après.",
    "Ne en pas (of plus, jamais) staan rond het werkwoord: ne ervoor, pas er meteen na.":
        "Ne et pas (ou plus, jamais) entourent le verbe: ne devant, ‘pas’ juste après.",
    "Voor een klinker of h wordt ne: n' (je n'aime). Voor een medeklinker blijft het ne.":
        "Devant une voyelle ou un h, ne devient n' (je n'aime). Devant une consonne, on garde ne.",
    "Na pas (of plus, jamais) worden un, une, des, du en de la gewoon: de (d' voor een klinker).":
        "Après pas (ou plus, jamais), un, une, des, du et de la deviennent de (d' devant une voyelle).",
    "Le, la en les blijven na pas staan (je n'aime pas le …). Alleen un, une, des, du en de la worden de.":
        "Le, la et les ne changent pas après pas (je n'aime pas le …). Seuls un, une, des, du et de la "
        "deviennent de.",
    "Lees het Nederlands: niet = ne … pas, niet meer = ne … plus, nooit = ne … jamais.":
        "Relis bien: ne … pas, ne … plus (plus maintenant), ne … jamais (pas une seule fois).",
    "Lees het antwoord: gaat het over een plaats, een tijd, een persoon, hoe, hoeveel of waarom?":
        "Lis la réponse: elle parle d'un lieu, d'un moment, d'une personne, d'une manière, d'un nombre ou d'une raison?",
    "Est-ce que zet je vóór de gewone zin. Daarna blijft de volgorde: wie, dan het werkwoord.":
        "On met est-ce que au début de la phrase. Après, l'ordre ne change pas: le sujet, puis le verbe.",
    "Een vraag eindigt met een vraagteken.": "Une question finit par un point d'interrogation.",
    "Voor een klinker wordt que: qu' (qu'il, qu'elle). Si wordt alleen voor il en ils: s'il.":
        "Devant une voyelle, que devient qu' (qu'il, qu'elle). Si devient s' seulement devant il et ils: s'il.",
    "Est-ce que vraagt ja of nee. Qu'est-ce que vraagt wat (het antwoord is een ding).":
        "Est-ce que demande oui ou non. Qu'est-ce que demande quoi (la réponse est une chose).",
    "Oui = ja: dan zeg je de zin gewoon. Non = nee: dan maak je de zin ontkennend (ne … pas).":
        "Oui: tu dis la phrase normalement. Non: tu mets la phrase à la forme négative (ne … pas).",
    "Over wie gaat de vraag? Tu → je, vous (jullie) → nous; over je zus of je ouders: elle, ils …":
        "La question parle de qui? Tu → je, vous → nous; ta sœur ou tes parents → elle, ils …",
    "Lees het vraagwoord nog eens: past dit antwoord erbij?":
        "Relis le mot interrogatif: cette réponse va avec?",
    "Lees wat er net gezegd is. Past jouw zin daarbij?":
        "Lis ce qu'on vient de dire. Ta phrase va avec?",
    "Et = en: het tweede deel voegt iets toe. Lees het Nederlands nog eens.":
        "Et: la deuxième partie ajoute quelque chose.",
    "Mais = maar: het tweede deel zegt iets anders dan je verwacht. Lees het Nederlands nog eens.":
        "Mais: la deuxième partie dit le contraire de ce qu'on attend.",
    "Ou = of: je kiest tussen twee dingen. Lees het Nederlands nog eens.":
        "Ou: on choisit entre deux choses.",
    "Parce que = omdat: het tweede deel zegt waarom. Lees het Nederlands nog eens.":
        "Parce que: la deuxième partie dit pourquoi.",
    "Alors = dus: het tweede deel is wat er daardoor gebeurt. Lees het Nederlands nog eens.":
        "Alors: la deuxième partie dit ce qui arrive à cause de ça.",
    "Quand = als, wanneer of toen (een tijd). Lees het Nederlands nog eens.":
        "Quand: la deuxième partie dit à quel moment.",
    "Si = als (op voorwaarde dat). Lees het Nederlands nog eens.":
        "Si: la deuxième partie est une condition.",

    # zinnen: de tips en de regels onder "Zo kan het"
    "Begin met wie het doet (het onderwerp), dan het werkwoord, dan de rest.":
        "Commence par qui fait l'action (le sujet), puis le verbe, puis le reste.",
    "De hoofdletter staat vooraan, het punt achteraan.": "La majuscule est au début, le point à la fin.",
    "Een lange zin heeft twee delen, met een komma of een woordje ertussen (mais, alors, parce que).":
        "Une longue phrase a deux parties, avec une virgule ou un petit mot entre les deux (mais, alors, parce que).",
    "Een vraagwoord of est-ce que staat vooraan.": "Le mot interrogatif ou est-ce que se met au début.",
    "Elk deel: wie, dan het werkwoord, dan de rest.": "Chaque partie: le sujet, puis le verbe, puis le reste.",
    "Is het antwoord een ding (wat?)? Dan qu'est-ce que.": "La réponse est une chose (quoi?)? Alors qu'est-ce que.",
    "Kan het antwoord ja of nee zijn? Dan est-ce que.": "On peut répondre oui ou non? Alors est-ce que.",
    "Kies het antwoord dat daarop past.": "Choisis la réponse qui va avec.",
    "Kijk naar het vraagwoord: waar, wanneer, wie, hoe, hoeveel, waarom?":
        "Regarde le mot interrogatif: où, quand, qui, comment, combien, pourquoi?",
    "Lees de laatste zin van het gesprek goed.": "Lis bien la dernière phrase du dialogue.",
    "Lees eerst het antwoord: gaat het over een plaats, een tijd, een persoon …?":
        "Lis d'abord la réponse: elle parle d'un lieu, d'un moment, d'une personne …?",
    "Lees het Nederlands: en, maar, of, omdat, dus?": "Quel petit mot va: et, mais, ou, parce que, alors?",
    "Na est-ce que: de gewone volgorde (wie, dan het werkwoord).":
        "Après est-ce que: l'ordre normal (le sujet, puis le verbe).",
    "Ne staat vóór het werkwoord, pas er meteen na.": "Ne va devant le verbe, ‘pas’ juste après.",
    "Oui: zeg de zin gewoon. Non: maak de zin ontkennend (ne … pas).":
        "Oui: dis la phrase normalement. Non: mets la phrase à la forme négative (ne … pas).",
    "Over wie gaat de vraag? Tu → je, vous → nous, ton frère → il.":
        "La question parle de qui? Tu → je, vous → nous, ton frère → il.",
    "Twee stukjes: ne vóór het werkwoord, pas er meteen na.": "Deux morceaux: ne devant le verbe, ‘pas’ juste après.",
    "Voor een klinker of h wordt ne: n' (je n'aime pas).": "Devant une voyelle ou un h, ne devient n' (je n'aime pas).",
    "Voor il of elle wordt parce que: parce qu' (parce qu'il pleut).":
        "Devant il ou elle, parce que devient parce qu' (parce qu'il pleut).",
    "Voor il, elle, ils: est-ce qu' (est-ce qu'il pleut?).": "Devant il, elle, ils: est-ce qu' (est-ce qu'il pleut?).",
    "Wat zou jij echt zeggen? Beleefd: s'il vous plait, merci.":
        "Qu'est-ce que tu dirais vraiment? Pour être poli: s'il vous plait, merci.",
    "Zet est-ce que vóór de gewone zin, en een vraagteken achteraan.":
        "Mets est-ce que au début de la phrase, et un point d'interrogation à la fin.",
    "où = waar, quand = wanneer, qui = wie, comment = hoe, combien = hoeveel.":
        "où (le lieu), quand (le moment), qui (la personne), comment (de quelle façon), combien (le nombre).",
    "Combien = hoeveel: een getal of een prijs.": "Combien: un nombre ou un prix.",
    "Comment = hoe.": "Comment: de quelle façon?",
    "Est-ce que (qu' voor een klinker) vóór de gewone zin, en een vraagteken.":
        "Mets est-ce que (qu' devant une voyelle) au début de la phrase, et un point d'interrogation.",
    "Est-ce que: het antwoord is ja of nee. Qu'est-ce que: wat?":
        "Est-ce que: la réponse est oui ou non. Qu'est-ce que: quoi?",
    "Het vraagwoord of est-ce que vooraan, dan de gewone volgorde.":
        "Le mot interrogatif ou est-ce que au début, puis l'ordre normal.",
    "Het werkwoord begint met een klinker: n', en pas erna.": "Le verbe commence par une voyelle: n' devant, ‘pas’ après.",
    "Na pas worden un, une, des, du en de la: de (d' voor een klinker).":
        "Après ‘pas’, un, une, des, du et de la deviennent de (d' devant une voyelle).",
    "Ne (n') vóór het werkwoord, pas er meteen na.": "Ne (n') devant le verbe, ‘pas’ juste après.",
    "Ne vóór het werkwoord, pas er meteen na.": "Ne devant le verbe, ‘pas’ juste après.",
    "Non: de zin ontkennend (ne … pas).": "Non: la phrase à la forme négative (ne … pas).",
    "Oui: de zin gewoon.": "Oui: la phrase normale.",
    "Over wie gaat de vraag? Tu → je, vous → nous, ta sœur → elle.":
        "La question parle de qui? Tu → je, vous → nous, ta sœur → elle.",
    "Où = waar.": "Où: le lieu.",
    "Où = waar: een plaats.": "Où: un lieu.",
    "Avec qui = met wie: een persoon.": "Avec qui: une personne.",
    "À quelle heure = om hoe laat: à … heures.": "À quelle heure: à … heures.",
    "De quelle couleur = welke kleur.": "De quelle couleur: une couleur.",
    "Quel jour = welke dag: lundi, mardi …": "Quel jour: lundi, mardi …",
    "Qu'est-ce que = wat: een ding.": "Qu'est-ce que: une chose.",
    "Quel âge = hoe oud: … ans.": "Quel âge: … ans.",
    "Qui = wie.": "Qui: la personne.",
    "Qui = wie: een persoon.": "Qui: une personne.",

    # lezen en vertalen: de tips
    "Denk aan: une voiture noire (de kleur na het woord), j'ai douze ans, je n'ai pas de …":
        "Pense à: une voiture noire (la couleur après le mot), j'ai douze ans, je n'ai pas de …",
    "Kijk naar de kleine woordjes: ne … pas (niet), j'ai (ik heb), je suis (ik ben).":
        "Regarde les petits mots: ne … pas, j'ai, je suis.",
    "Kijk naar de woorden die je wel kent in de zin.": "Regarde les mots que tu connais dans la phrase.",
    "Lees de hele zin eerst. Wie doet het? Wat gebeurt er? Wanneer?":
        "Lis d'abord toute la phrase. Qui fait l'action? Qu'est-ce qui se passe? Quand?",
    "Lees de hele zin: wat gebeurt er? Welk woord past op die plaats?":
        "Lis toute la phrase: qu'est-ce qui se passe? Quel mot va à cette place?",
    "Past dat woord ook in de zin?": "Ce mot va aussi dans la phrase?",
    "Vertaal niet woord voor woord. Wie doet het? Welk werkwoord? Dan de rest.":
        "Ne traduis pas mot à mot. Qui fait l'action? Quel verbe? Puis le reste.",
    "Zeg het woord zacht. Lijkt het op een Nederlands of Engels woord?":
        "Dis le mot tout bas. Il ressemble à un mot néerlandais ou anglais?",
    "Een valse vriend: het lijkt op een Nederlands woord, maar betekent iets anders.":
        "Un faux ami: il ressemble à un mot néerlandais, mais il veut dire autre chose.",

    # ---- werkwoorden ----
    "Bijna! Kijk naar de accenten (é è ê à ç). Typ e' voor é, of klik op de letter.":
        "Presque! Regarde les accents (é è ê à ç). Tape e' pour é, ou clique sur la lettre.",
    "In het Frans héb je een leeftijd, honger, dorst of koud: dan gebruik je avoir.":
        "En français, l'âge, la faim, la soif et le froid, on les a: on utilise avoir.",
    "Bij ils en elles is de uitgang -ent. Alleen ils ont, sont, vont en font eindigen op -ont.":
        "Avec ils et elles, la terminaison est -ent. Seuls ils ont, sont, vont et font finissent par -ont.",
    "Het klinkt juist, maar je schrijft een stille uitgang. Kijk naar het onderwerp.":
        "Ça sonne juste, mais la terminaison muette s'écrit. Regarde le sujet.",
    "In het Frans komt er geen t zoals in het Nederlands (hij werkt). Kijk naar de uitgang.":
        "En français, il n'y a pas de t comme en néerlandais (hij werkt). Regarde la terminaison.",
    "Dat is het hele werkwoord (de infinitief). Vervoeg het: de stam + de uitgang.":
        "Ça, c'est l'infinitif. Conjugue le verbe: le radical + la terminaison.",
    "Voor een klinker of een h wordt je: j'.": "Devant une voyelle ou un h, je devient j'.",
    "On hoort bij il en elle: dezelfde vorm.": "On va avec il et elle: c'est la même forme.",
    "Bijna! Het gat begint met je: typ je en dan de vorm.":
        "Presque! Le trou commence par je: tape je et puis la forme.",
    "Dit werkwoord is onregelmatig: het volgt de regel van -er niet. Ken je het rijtje?":
        "Ce verbe est irrégulier: il ne suit pas la règle des verbes en -er. Tu connais la conjugaison?",
    "Bijna! Bij manger en nager blijft er een e voor -ons: anders klinkt de g hard.":
        "Presque! Avec manger et nager, on garde un e devant -ons: sinon le g sonne dur.",
    "Zoek het onderwerp: wie doet het? Een naam is il of elle, twee namen ils of elles.":
        "Cherche le sujet: qui fait l'action? Un prénom, c'est il ou elle; deux prénoms, ils ou elles.",
    "De stam is het werkwoord zonder -er.": "Le radical, c'est le verbe sans -er.",
    "Nog niet. Zeg het rijtje hardop: je parle, tu parles, il parle, nous parlons …":
        "Pas encore. Dis la conjugaison à voix haute: je parle, tu parles, il parle, nous parlons …",

    # ---- tijden ----
    "Na aller komt het hele werkwoord (de infinitief), net als in het Nederlands: ik ga eten.":
        "Après aller vient l'infinitif: je vais manger.",
    "Er ontbreekt nog een woord: na aller komt het hele werkwoord (ik ga eten).":
        "Il manque encore un mot: après aller vient l'infinitif (je vais manger).",
    "De nabije toekomst heeft twee woorden: een vorm van aller + het hele werkwoord.":
        "Le futur proche se fait avec deux mots: une forme d'aller + l'infinitif.",
    "De passé composé heeft twee woorden: avoir (of être) + het deelwoord, zoals ik heb gespeeld.":
        "Le passé composé se fait avec deux mots: avoir (ou être) + le participe passé, comme j'ai joué.",
    "Er ontbreekt nog een woord: na avoir of être komt het deelwoord (ik heb gespeeld).":
        "Il manque encore un mot: après avoir ou être vient le participe passé (j'ai joué).",
    "Aller en arriver krijgen être (je suis allé), net als een paar andere. De meeste werkwoorden krijgen avoir.":
        "Aller et arriver vont avec être (je suis allé), comme quelques autres. La plupart des verbes vont avec "
        "avoir.",
    "Na avoir of être komt het deelwoord: bij -er wordt het -é (parler → parlé).":
        "Après avoir ou être vient le participe passé: pour les verbes en -er, c'est -é (parler → parlé).",
    "Alleen voor een klinker of h wordt je: j'. Hier blijft het je.":
        "Je devient j' seulement devant une voyelle ou un h. Ici, on garde je.",
    "Na avoir of être komt het deelwoord, niet het hele werkwoord of een vorm van nu.":
        "Après avoir ou être vient le participe passé, pas l'infinitif ni le présent.",
    "Dat is de nabije toekomst (aller + …). Na ‘Hier’ hoort de passé composé: avoir of être + het deelwoord.":
        "Ça, c'est le futur proche (aller + …). Après ‘Hier’, on met le passé composé: avoir ou être + le "
        "participe passé.",
    "Dat is de passé composé (avoir of être + …). Na ‘Demain’ hoort de nabije toekomst: aller + het hele werkwoord.":
        "Ça, c'est le passé composé (avoir ou être + …). Après ‘Demain’, on met le futur proche: aller + "
        "l'infinitif.",
    "Dit werkwoord heeft een eigen deelwoord, niet op -é. Kijk in de tips.":
        "Ce verbe a son propre participe passé, pas en -é. Regarde les indices.",
    "Bijna! Met être past het deelwoord zich aan het onderwerp aan (elle → -e, ils → -s).":
        "Presque! Avec être, le participe passé change avec le sujet (elle → -e, ils → -s).",
    "Bijna! Met avoir verandert het deelwoord niet: geen -e of -s erbij.":
        "Presque! Avec avoir, le participe passé ne change pas: pas de -e ni de -s.",
    "Na aller staat hier een plaats, geen werkwoord: dat is gewoon nu (ik ga naar school).":
        "Ici, après aller, il y a un lieu, pas un verbe: c'est le présent (je vais à l'école).",
    "Kijk naar de werkwoorden: aller + infinitief = toekomst, avoir of être + deelwoord = passé composé.":
        "Regarde les verbes: aller + infinitif = futur proche, avoir ou être + participe passé = passé composé.",

    # ---- getallen ----
    "In het Frans zeg je eerst het tiental, dan de eenheid: 47 = quarante-sept (veertig-zeven).":
        "En français, on dit d'abord la dizaine, puis l'unité: 47 = quarante-sept.",
    "Let op: -ze is een getal van 11 tot 16 (quatorze); -ante of -ente is een tiental (quarante).":
        "Attention: -ze, c'est un nombre de 11 à 16 (quatorze); -ante ou -ente, c'est une dizaine (quarante).",
    "Bijna! Alleen 21, 31, 41, 51, 61 en 71 krijgen et: vingt et un. De andere krijgen een streepje.":
        "Presque! Seuls 21, 31, 41, 51, 61 et 71 prennent et: vingt et un. Les autres prennent un trait d'union.",
    "Bijna! Alleen 80 krijgt een s: quatre-vingts. Vanaf 81 niet meer: quatre-vingt-un.":
        "Presque! Seul 80 prend un s: quatre-vingts. À partir de 81, plus de s: quatre-vingt-un.",

    # ---- van buiten leren ----
    "Bijna! Kijk naar de accenten (é è ê à ç).": "Presque! Regarde les accents (é è ê à ç).",
    "Dat woord staat er vlak naast. Zeg de zin zacht op.": "Ce mot est juste à côté. Dis la phrase tout bas.",
    "Dat woord staat elders in de tekst. Welk hoort hier?":
        "Ce mot est ailleurs dans le texte. Lequel va ici?",
    "Bijna! Eén letter klopt niet.": "Presque! Une lettre ne va pas.",
    "Zeg de tekst zacht op, van het begin tot aan het gat [?].":
        "Dis le texte tout bas, du début jusqu'au trou [?].",
    "Kijk naar de woorden rond [?]. Welk woord maakt de zin af?":
        "Regarde les mots autour de [?]. Quel mot termine la phrase?",

    # ---- woordenschat ----
    "Bijna! Schrijf het lidwoord erbij: le, la, l' of les.": "Presque! Écris aussi l'article: le, la, l' ou les.",
    "Bijna! Het woord is juist, het lidwoord niet. Is het woord mannelijk of vrouwelijk?":
        "Presque! Le mot est juste, mais pas l'article. Le mot est masculin ou féminin?",
    "Bijna! Begint het woord met een klinker of een h? Dan wordt le of la: l'.":
        "Presque! Le mot commence par une voyelle ou un h? Alors le ou la devient l'.",
    "Gevraagd is de of het: schrijf le, la, l' of les (niet un, une of des).":
        "On demande le, la, l' ou les (pas un, une ou des).",
    "Lees de hele zin: waar gaat hij over? Welk woord past op de plaats van ___?":
        "Lis toute la phrase: de quoi est-ce qu'elle parle? Quel mot va à la place de ___?",
    "Kijk naar de woordjes voor het gat (le, la, un, une, mon …): die passen bij het woord.":
        "Regarde les petits mots avant le trou (le, la, un, une, mon …): ils vont avec le mot.",
    "Dat lijkt op een Nederlands woord, maar het betekent iets anders. Lees de zin nog eens.":
        "Ça ressemble à un mot néerlandais, mais ça veut dire autre chose. Relis la phrase.",
    "Bijna! Dank je en dank u schrijf je los. Dankjewel mag wel aan elkaar.":
        "Presque! Dank je et dank u s'écrivent en deux mots. Dankjewel peut s'écrire en un mot.",
    # de tips (woordenschat.TIPS)
    "Lees de hele zin: waar gaat hij over?": "Lis toute la phrase: elle parle de quoi?",
    "Lijkt het woord op een woord dat je kent? Kijk ook naar de woorden rond het woord.":
        "Le mot ressemble à un mot que tu connais? Regarde aussi les mots autour.",
    "Lees de zin: waar gaat hij over? Welk Frans woord past daarbij?":
        "Lis la phrase: elle parle de quoi? Quel mot français va avec?",
    "Welke woorden ken je al? Die kun je wegstrepen.": "Quels mots est-ce que tu connais déjà? Tu peux les barrer.",
    "Een zelfstandig naamwoord schrijf je met le, la, l' of les. é typ je met e' (of klik).":
        "Un nom s'écrit avec le, la, l' ou les. Pour é, tape e' (ou clique).",
    "é typ je met e', è met e`, ç met c, (of klik op de letter onder het vak).":
        "Pour é, tape e'; pour è, e`; pour ç, c, (ou clique sur la lettre sous la case).",

    # ---- lezen en vertalen ----
    "Dat staat wel in de tekst, maar het antwoordt niet op de vraag. Lees de vraag nog eens.":
        "C'est bien dans le texte, mais ça ne répond pas à la question. Relis la question.",
    "Dat staat niet in de tekst. Zoek het antwoord in de Franse tekst zelf.":
        "Ce n'est pas dans le texte. Cherche la réponse dans le texte lui-même.",
    "Kijk goed: staat er ne … pas (n' … pas)? Dan is het juist niet zo.":
        "Regarde bien: il y a ne … pas (n' … pas)? Alors c'est justement le contraire.",
    "Lees het getal nog eens goed. Twijfel je? Kijk bij de getallen in je woordenlijst.":
        "Relis bien le nombre. Tu hésites? Regarde les nombres dans ta liste de mots.",
    "Kijk nog eens naar de dag, het uur of het moment: lundi, le matin, d'abord, hier, demain …":
        "Regarde encore le jour, l'heure ou le moment: lundi, le matin, d'abord, hier, demain …",
    "Over wie gaat het? Kijk naar de naam of naar je, tu, il, elle, nous.":
        "On parle de qui? Regarde le prénom ou je, tu, il, elle, nous.",
    "Dat is maar een stukje. Kijk naar het geheel: alles samen, of de hele tekst.":
        "Ce n'est qu'un morceau. Regarde l'ensemble: toute la phrase ou tout le texte.",
    "Dat staat er niet. Lees de zin nog eens: wat staat er echt?":
        "Ce n'est pas écrit. Relis la phrase: qu'est-ce qui est vraiment écrit?",
    "In die zin staat wel een woord uit de vraag, maar staat het antwoord er ook in? Zoek verder.":
        "Dans cette phrase, il y a un mot de la question, mais la réponse y est aussi? Cherche encore.",
    "Zoek de Franse woorden die bij de vraag passen, en lees die zin nog eens goed.":
        "Cherche les mots qui vont avec la question, et relis bien cette phrase.",
    "Woord voor woord werkt hier niet: in het Frans en het Nederlands zeg je dit anders.":
        "Mot à mot, ça ne marche pas ici: en français et en néerlandais, on le dit autrement.",
    "Eén woord klopt niet. Kijk elk woord nog eens na: wat betekent het?":
        "Un mot ne va pas. Vérifie chaque mot: qu'est-ce qu'il veut dire?",
    "Kijk naar het werkwoord: j'ai, tu as, il a = hebben; je suis, tu es, il est = zijn.":
        "Regarde le verbe: j'ai, tu as, il a = avoir; je suis, tu es, il est = être.",
    "Kijk naar het vraagwoord: où = waar, quand = wanneer, qui = wie, comment = hoe.":
        "Regarde le mot interrogatif: où (le lieu), quand (le moment), qui (la personne), comment (de quelle façon).",
    "Kijk naar het woordje tussen de twee delen: parce que = omdat, mais = maar, et = en.":
        "Regarde le petit mot entre les deux parties: parce que, mais, et.",
    "De woorden kloppen, de volgorde niet. Denk aan: un vélo rouge (de kleur na het woord).":
        "Les mots sont justes, mais pas l'ordre. Pense à: un vélo rouge (la couleur après le mot).",
    "Een sport spelen is jouer à. Denk eraan: à + le wordt au.":
        "Pour un sport, on dit jouer à. N'oublie pas: à + le devient au.",
    "Bij je leeftijd zeg je ook het woord ans (jaar) erbij.": "Pour ton âge, on ajoute aussi le mot ans.",
    "Het lijkt er een beetje op, maar lees de hele zin: past dat woord daar?":
        "Ça ressemble un peu, mais lis toute la phrase: ce mot va bien là?",
    "Lees de hele zin nog eens. Welke betekenis past daar echt?":
        "Relis toute la phrase. Quel sens va vraiment là?",
    "Opgelet, een valse vriend: het lijkt op een Nederlands woord, maar betekent iets anders.":
        "Attention, un faux ami: il ressemble à un mot néerlandais, mais il veut dire autre chose.",
    "Mon of ma? Kijk of het woord mannelijk (le frère) of vrouwelijk (la sœur) is.":
        "Mon ou ma? Regarde si le mot est masculin (le frère) ou féminin (la sœur).",
}


# ---- patronen: hulp die per vraag gemaakt wordt ("le chien: mannelijk, dus mon.") -----------------------------------
# (een reguliere uitdrukking op de hele Nederlandse regel, een functie die de Franse regel maakt)
_G = {"mannelijk": "masculin", "vrouwelijk": "féminin", "meervoud": "pluriel", "één ding": "une seule chose",
      "een mannelijk woord": "un mot masculin", "een vrouwelijk woord": "un mot féminin",
      "het werkwoord begint met een klinker of h": "le verbe commence par une voyelle ou un h",
      "mannelijk, en het begint met een klinker of h": "masculin, et il commence par une voyelle ou un h"}
_GROEP = {"één jongen of man: il": "un garçon ou un homme: il",
          "één meisje of vrouw: elle": "une fille ou une femme: elle",
          "moi (ik) hoort erbij: nous": "il y a ‘moi’: nous",
          "toi (jij) hoort erbij: vous": "il y a ‘toi’: vous",
          "meer dan één, en er is een jongen of een mannelijk woord bij: ils":
              "plusieurs, avec un garçon ou un mot masculin: ils",
          "meer dan één, met minstens één jongen of man: ils": "plusieurs, avec au moins un garçon ou un homme: ils",
          "meer dan één, alleen meisjes of vrouwen: elles": "plusieurs, seulement des filles ou des femmes: elles"}


_VRAAGWOORD = {"Où": "Où: le lieu.", "Quand": "Quand: le moment.", "Comment": "Comment: de quelle façon?",
               "Qui": "Qui: la personne.", "Combien": "Combien: le nombre.", "Pourquoi": "Pourquoi: la raison."}
_VOEGWOORD = {"et": "et: on ajoute quelque chose.", "mais": "mais: le contraire de ce qu'on attend.",
              "ou": "ou: on choisit entre deux choses.", "parce que": "parce que: on dit pourquoi.",
              "parce qu'": "parce qu': on dit pourquoi.", "alors": "alors: ce qui arrive à cause de ça.",
              "quand": "quand: le moment.", "si": "si: une condition.", "s'": "s': une condition (si)."}


# Woordenschat: getallen, woordveld en de noten bij een woord (België en Frankrijk)
HULP_FR.update({
    "80 krijgt een s: quatre-vingts (ook in Frankrijk).": "80 prend un s: quatre-vingts (en France aussi).",
    "Wat betekenen de woorden? Zeg ze in het Nederlands.":
        "Que veut dire chaque mot? Pense à la traduction en néerlandais.",
    "Welke drie woorden horen samen (dieren, kleren …)? Het vierde hoort er niet bij.":
        "Quels trois mots vont ensemble (les animaux, les vêtements …)? Le quatrième est l'intrus.",
    "In België zeg je ook le déjeuner. In Frankrijk is dat het middagmaal.":
        "En Belgique, le déjeuner, c'est le repas du matin. En France, c'est le repas de midi.",
    "In België: le diner = 's middags. In Frankrijk zeggen ze le déjeuner.":
        "En Belgique: le diner = à midi. En France, on dit le déjeuner.",
    "In België: le souper = 's avonds. In Frankrijk zeggen ze le diner.":
        "En Belgique: le souper = le soir. En France, on dit le diner.",
    "Tegen jij: s'il te plait (alsjeblieft). Tegen u: s'il vous plait (alstublieft).":
        "Avec tu: s'il te plait. Avec vous: s'il vous plait.",
    "Allo zeg je alleen aan de telefoon. Iemand groeten: bonjour of salut.":
        "On dit allo seulement au téléphone. Pour saluer: bonjour ou salut.",
    "Un portable is een laptop, maar ook een gsm of een smartphone.":
        "Un portable, c'est un ordinateur, mais aussi un GSM.",
    "Voor het werkwoord staat ne of n', erna personne.":
        "Devant le verbe: ne ou n'. Après le verbe: personne.",
    "Voor het werkwoord staat ne of n', erna rien.":
        "Devant le verbe: ne ou n'. Après le verbe: rien.",
})

# De groepen van Wat hoort er niet bij? (inhoud/frans/woordveld.json: naam en andere_naam)
GROEP_FR = {"dagen van de week": "les jours de la semaine", "de natuur": "la nature",
            "delen van het lichaam": "les parties du corps", "dieren": "les animaux",
            "dingen in je pennenzak of boekentas": "les choses du plumier ou du cartable", "drankjes": "les boissons",
            "eten": "la nourriture", "familieleden": "la famille", "fruit": "les fruits", "het weer": "le temps qu'il fait",
            "kamers van een huis": "les pièces de la maison", "kleren": "les vêtements", "kleuren": "les couleurs",
            "maanden": "les mois", "meubels": "les meubles", "seizoenen": "les saisons",
            "vervoermiddelen": "les moyens de transport"}


# Werkwoorden en tijden: vaste zinnen uit de tips en de uitleg
HULP_FR.update({
    "Na avoir staat hier geen deelwoord: dat is gewoon de tegenwoordige tijd van avoir.":
        "Après avoir, il n'y a pas de participe ici: c'est le présent d'avoir.",
    "-ons hoort bij nous, -ez bij vous, -ent bij ils of elles.": "-ons va avec nous, -ez avec vous, -ent avec ils ou elles.",
    "Kijk naar de uitgang van het werkwoord: bij wie hoort ze?": "Regarde la terminaison du verbe: elle va avec qui?",
    "Lees de Nederlandse zin. Maar let op: een leeftijd, honger, dorst en koud hébben in het Frans.":
        "Attention: en français, on a un âge, faim, soif et froid (avoir).",
    "Tel de werkwoorden: één vervoegd werkwoord is meestal nu.":
        "Compte les verbes: un seul verbe conjugué, c'est souvent le présent.",
    "Wie doet het? Neem de stam (het werkwoord zonder -er) en zet de uitgang erachter.":
        "Qui fait l'action? Prends le radical (le verbe sans -er) et ajoute la terminaison.",
    "Compter: de p hoor je niet.": "Compter: on n'entend pas le p.",
    "Eén werkwoord, vervoegd: de tegenwoordige tijd.": "Un seul verbe, conjugué: le présent.",
    "In België is le souper het avondmaal. In Frankrijk zeggen ze le diner.":
        "En Belgique, le souper, c'est le repas du soir. En France, on dit le diner.",
    "In het Frans héb je een leeftijd, honger, dorst of koud: avoir.":
        "En français, on a un âge, faim, soif ou froid: avoir.",
    "avoir zonder deelwoord: de tegenwoordige tijd (hebben).": "avoir sans participe: le présent.",
    "De nabije toekomst = een vorm van aller + het hele werkwoord (de infinitief).":
        "Le futur proche = une forme d'aller + l'infinitif.",
    "De passé composé = avoir + het deelwoord.": "Le passé composé = avoir + le participe passé.",
    "De passé composé = être + het deelwoord.": "Le passé composé = être + le participe passé.",
    "aller + infinitief = de nabije toekomst · avoir/être + deelwoord (-é) = de passé composé.":
        "aller + infinitif = le futur proche · avoir/être + participe (-é) = le passé composé.",
    "In België is diner 's middags eten. In Frankrijk is diner 's avonds eten.":
        "En Belgique, le diner, c'est le repas de midi. En France, c'est le repas du soir.",
    "In België is le diner het middagmaal. In Frankrijk is diner 's avonds eten.":
        "En Belgique, le diner, c'est le repas de midi. En France, c'est le repas du soir.",
    "In België: en cinquième primaire. In Frankrijk zeggen ze: en CM2.":
        "En Belgique: en cinquième primaire. En France, on dit: en CM2.",
    "In België: en sixième primaire. In Frankrijk zit je dan al in het middelbaar: en sixième.":
        "En Belgique: en sixième primaire. En France, on est déjà au collège: en sixième.",
    "In België: septante. In Frankrijk: soixante-dix.": "En Belgique: septante. En France: soixante-dix.",
    "aller + een plaats: de tegenwoordige tijd van aller (je vais = ik ga).":
        "aller + un lieu: le présent d'aller (je vais à l'école).",
})


def _j(m):
    return ("Devant une voyelle ou un h, je devient j'." if m["x"] == "j'"
            else f"Devant une voyelle ou un h, je devient j': {m['x']}.")


# De werkwoordmachine: de tips, de uitleg en de meldingen van de stappen (kern/frans/werkwoorden.py en tijden.py)
HULP_FR.update({
    "-ons hoort bij nous. Kijk wie het doet.": "-ons va avec nous. Regarde qui fait l'action.",
    "Dat is een vorm van être (zijn). Hier hoort avoir.": "C'est une forme d'être. Ici, il faut avoir.",
    "Dat is het hele werkwoord. Haal -er eraf.": "C'est l'infinitif. Enlève -er.",
    "Lees de Nederlandse zin nog eens: staat er zijn of hebben?":
        "Relis la phrase en néerlandais: zijn (être) ou hebben (avoir)?",
    "Begint het werkwoord met a, e, i, o, u of h?": "Le verbe commence par a, e, i, o, u ou h?",
    "Begint het woord met a, e, i, o, u of h?": "Le mot commence par a, e, i, o, u ou h?",
    "Dan valt de e van je weg: j'.": "Alors le e de je disparait: j'.",
    "Denk aan het Nederlands: ik ga eten, niet ik ga eet.":
        "Après aller, le verbe reste entier: je vais manger, pas je vais mange.",
    "Een naam: il of elle. Twee namen of meer: ils of elles. ‘Ma sœur et moi’ = nous.":
        "Un nom: il ou elle. Deux noms ou plus: ils ou elles. ‘Ma sœur et moi’ = nous.",
    "Het hele werkwoord eindigt op -er, -ir of -re.": "L'infinitif se termine par -er, -ir ou -re.",
    "Let op: een leeftijd, honger, dorst en koud hébben in het Frans (j'ai dix ans).":
        "Attention: en français, on a un âge, faim, soif et froid (j'ai dix ans).",
    "Wat staat er in de Nederlandse zin: zijn of hebben?":
        "Dans la phrase en néerlandais, il y a zijn (être) ou hebben (avoir)?",
    "Zeg het rijtje hardop: je parle, tu parles, il parle …":
        "Dis la conjugaison à voix haute: je parle, tu parles, il parle …",
    "Zoek het onderwerp vlak voor het gat.": "Cherche le sujet juste avant le trou.",
    "De stam is het werkwoord zonder -er.": "Le radical, c'est le verbe sans -er.",
    "Aller en arriver krijgen être.": "Aller et arriver prennent être.",
    "De meeste werkwoorden krijgen avoir.": "La plupart des verbes prennent avoir.",
    "Aller en arriver krijgen être: je suis allé, je suis arrivé.":
        "Aller et arriver prennent être: je suis allé, je suis arrivé.",
    "Eigen deelwoorden: été (être), eu (avoir), fait (faire), allé (aller).":
        "Participes spéciaux: été (être), eu (avoir), fait (faire), allé (aller).",
    "Nog niet juist. Probeer nog eens (F1 = tip).": "Pas encore juste. Essaie encore (F1 = indice).",
    "Meteen juist!": "Juste du premier coup!",
    # De -e en de -s (1.14.0)
    "Zo is het juist:": "Voici la bonne réponse:",
    "Kijk naar de laatste letter van elk woord dat je aanduidde.":
        "Regarde la dernière lettre de chaque mot que tu as marqué.",
    "Bij een van je woorden hoort die letter bij het woord zelf. Haal ze weg: wat blijft er over?":
        "Dans un de tes mots, cette lettre fait partie du mot. Enlève-la: que reste-t-il?",
    "Een van je woorden is een werkwoord: die letter is de uitgang van het werkwoord.":
        "Un de tes mots est un verbe: cette lettre est la terminaison du verbe.",
    "Je mist er nog een. Kijk ook naar de kleine woorden vooraan.":
        "Il en manque encore. Regarde aussi les petits mots au début.",
    "Zoek eerst alle woorden die op een -e eindigen.": "Cherche d'abord tous les mots qui finissent par -e.",
    "Haal de -e weg. Blijft er een goed mannelijk woord over (grande → grand)? Dan is het een markeerder.":
        "Enlève le -e. Il reste un bon mot masculin (grande → grand)? Alors c'est un marqueur.",
    "Zoek eerst alle woorden die op een -s eindigen.": "Cherche d'abord tous les mots qui finissent par -s.",
    "Staat die -s er omdat er meer dan één is? Dan is het een markeerder. Kijk ook naar les, des en mes.":
        "Le -s est là parce qu'il y en a plus d'un? Alors c'est un marqueur. Regarde aussi les, des et mes.",
    "Zo kan het:": "Voilà comment:",
    # de vakken en de kop na het nakijken (kern/werkwijze.py: kop_goed, kop_fout; terminal/oefenscherm.py)
    "F1 = de leerstof": "F1 = la leçon", "Goed!": "Bien!", "Wat ging er mis?": "Où est l'erreur?", "Uitleg": "Explication",
    "Opgelet: het lijkt op een Nederlands woord, maar is het dat ook?":
        "Attention: le mot ressemble à un mot néerlandais. Mais est-ce qu'il veut dire la même chose?",
    "Lees de hele zin: welke betekenis past daar echt?": "Lis toute la phrase: quel sens va vraiment ici?",
    "je le vois = ik zie hem; je la mange = ik eet ze (la soupe = de soep).":
        "le chien → je le vois; la soupe → je la mange.",
    "niet = ne … pas, niet meer = ne … plus, nooit = ne … jamais.":
        "ne … pas: non. ne … plus: plus maintenant. ne … jamais: pas une seule fois.",
    "Plus en jamais staan op de plaats van pas.": "Plus et jamais vont à la place de pas.",
    "Lees het Nederlands: als, wanneer, toen?": "Quand ou si? Pense au sens de la phrase.",
    "Si voor il wordt s'il.": "Si devant il devient s'il.",
    "Eigen deelwoorden: être → été, avoir → eu, faire → fait, aller → allé.":
        "Participes spéciaux: être → été, avoir → eu, faire → fait, aller → allé.",
    "Le, la en les blijven staan: je n'aime pas le chocolat.":
        "Le, la et les restent: je n'aime pas le chocolat.",
    "Na pas worden un, une, des, du en de la: de (pas de chien).":
        "Après ‘pas’, un, une, des, du et de la deviennent de (pas de chien).",
    "Na pas: de in plaats van un, une, des (pas de viande).": "Après ‘pas’: de, et non un, une, des (pas de viande).",
    "Le, la en les blijven na pas gewoon staan.": "Après ‘pas’, le, la et les restent.",
    "Zo vind je de vorm:": "Voilà comment trouver la forme:",
})


def _van(w):
    """de of d' (de avoir → d'avoir)."""
    return f"d'{w}" if w[:1] in "aeiouéèêh" else f"de {w}"


LOF_FR = {"Goed zo!": "Bravo!", "Super!": "Super!", "Knap gedaan!": "Bien joué!", "Prima!": "Parfait!",
          "Helemaal juist!": "Tout juste!", "Top!": "Génial!"}   # kern/werkwijze.py: LOF
_EXTRA = r"(?P<t>  \([^)]*\))?(?:  \+(?P<p>\d+) punten)?"   # de tijd en de punten achter de kop


def _extra(m):
    return (m["t"] or "") + (f"  +{m['p']} point{'s' if m['p'] != '1' else ''}" if m["p"] else "")


def _klein(w):
    """Een voornaamwoord midden in de zin met een kleine letter (Avec elle), een naam niet (Avec Léa)."""
    return w.lower() if w.lower() in ("je", "tu", "il", "elle", "on", "nous", "vous", "ils", "elles") else w


def _p(patroon):
    return re.compile("^" + patroon + "$")


PATRONEN = [
    # tips met een voorbeeld: het voorbeeld is nooit het antwoord, dus het wisselt (1.57.2)
    (_p(r"Lees het woord in stukken: eerst het tiental, dan de eenheid \((?P<x>.+)\)\."),
     lambda m: f"Lis le mot en morceaux: d'abord la dizaine, puis l'unité ({m['x']})."),
    (_p(r"-ze is 11 tot 16 \((?P<x>.+)\); -ante of -ente is een tiental \((?P<y>.+)\)\."),
     lambda m: f"-ze, c'est de 11 à 16 ({m['x']}); -ante ou -ente, c'est une dizaine ({m['y']})."),
    (_p(r"Eerst het tiental, dan de eenheid, met een streepje: (?P<x>.+)\."),
     lambda m: f"D'abord la dizaine, puis l'unité, avec un trait d'union: {m['x']}."),
    (_p(r"21, 31 … 71 krijgen et: (?P<x>.+)"), lambda m: f"21, 31 … 71 prennent et: {m['x']}"),
    (_p(r"Het gat begint met je\. Voor een klinker of h wordt je: j' \((?P<x>.+)\)\."),
     lambda m: f"Le trou commence par je. Devant une voyelle ou un h, je devient j' ({m['x']})."),
    (_p(r"De meeste werkwoorden krijgen avoir: (?P<x>.+)\."), lambda m: f"La plupart des verbes prennent avoir: {m['x']}."),
    # voornaamwoorden: de reden onder "Zo kan het"
    (_p(r"(?P<a>.+?): (?P<g>mannelijk|vrouwelijk|meervoud|één ding|mannelijk, en het begint met een klinker of h), "
        r"dus (?P<j>\S+)\."), lambda m: f"{m['a']}: {_G[m['g']]}, donc {m['j']}."),
    (_p(r"(?P<a>.+?): (?P<g1>mannelijk|vrouwelijk): meervoud, (?P<g>mannelijk|vrouwelijk), dus (?P<j>\S+)\."),
     lambda m: f"{m['a']}: pluriel, {_G[m['g']]}, donc {m['j']}."),
    (_p(r"(?P<a>.+?): (?P<g>een mannelijk woord|een vrouwelijk woord|meervoud|"
        r"het werkwoord begint met een klinker of h)\."), lambda m: f"{m['a']}: {_G[m['g']]}."),
    (_p(r"(?P<a>.+?): (?P<r>" + "|".join(re.escape(x) for x in _GROEP) + r")\."),
     lambda m: f"{m['a']}: {_GROEP[m['r']]}."),
    (_p(r"(?P<a>.+?): (?P<n>meervoud|één ding), (?P<g>mannelijk|vrouwelijk): (?P<j>\S+)\."),
     lambda m: f"{m['a']}: {_G[m['n']]}, {_G[m['g']]}: {m['j']}."),
    # woordenschat: de melding na een fout woord ("chat betekent ‘kat’." zegt op Moeilijk geen Nederlands)
    (_p(r"(?P<fr>.+) betekent ‘(?P<nl>.+)’\. Kijk nog eens naar de zin\."),
     lambda m: f"‘{m['fr']}’ ne va pas ici. Relis la phrase."),
    (_p(r"‘(?P<nl>.+)’ is (?P<fr>.+) in het Frans\. Kijk nog eens naar de zin\."),
     lambda m: f"‘{m['fr']}’ ne va pas ici. Relis la phrase."),
    (_p(r"Ook goed: (?P<x>.+)"), lambda m: f"C'est juste aussi: {m['x']}"),
    # getallen
    (_p(r"Eerst het tiental \((?P<t>[^)]+)\), dan de eenheid \((?P<e>[^)]+)\)\."),
     lambda m: f"D'abord la dizaine ({m['t']}), puis l'unité ({m['e']})."),
    (_p(r"In Frankrijk zeggen ze (?P<x>.+)\."), lambda m: f"En France, on dit {m['x']}."),
    (_p(r"Zo zeggen ze het in Frankrijk\. In België zeg je (?P<x>.+)\."),
     lambda m: f"C'est comme ça en France. En Belgique, on dit {m['x']}."),
    (_p(r"Let op de streepjes: (?P<x>.+)\."), lambda m: f"Attention aux traits d'union: {m['x']}."),
    # woordveld
    (_p(r"(?P<w>.+) hoort bij een andere groep: (?P<g>" + "|".join(re.escape(x) for x in GROEP_FR) + r")\."),
     lambda m: f"{m['w']} fait partie d'un autre groupe: {GROEP_FR[m['g']]}."),
    (_p(r"(?P<w>.+): (?P<g>" + "|".join(re.escape(x) for x in GROEP_FR) + r")\."),
     lambda m: f"{m['w']}: {GROEP_FR[m['g']]}."),
    # werkwoorden en tijden
    (_p(r"Met (?P<w>.+) wordt het (?P<j>‘.+’), niet (?P<f>‘.+’)\."), lambda m: f"Avec {_klein(m['w'])}, c'est {m['j']}, et non {m['f']}."),
    (_p(r"(?P<v>‘.+’) is de vorm bij (?P<w>.+)\. Wie doet het hier\?"),
     lambda m: f"{m['v']} va avec {m['w'].replace('/', ', ')}. Qui fait l'action ici?"),
    (_p(r"(?P<v>‘.+’) hoort bij (?P<w>.+)\."), lambda m: f"{m['v']} va avec {m['w']}."),
    (_p(r"Het begint zo: (?P<x>.+)"), lambda m: f"Ça commence comme ça: {m['x']}"),
    (_p(r"Het rijtje begint zo: (?P<x>.+)"), lambda m: f"La conjugaison commence comme ça: {m['x']}"),
    (_p(r"Met être past het deelwoord zich aan: (?P<x>.+)\."), lambda m: f"Avec être, le participe s'accorde: {m['x']}."),
    (_p(r"Voor een klinker of h wordt je: (?P<x>.+)\."), _j),
    (_p(r"(?P<v>‘.+’) is onregelmatig: zeg het rijtje hardop tot je bij (?P<w>.+) komt\."),
     lambda m: f"{m['v']} est irrégulier: dis la conjugaison à voix haute jusqu'à {m['w']}."),
    (_p(r"(?P<v>‘.+’) is onregelmatig: zeg het rijtje hardop\."),
     lambda m: f"{m['v']} est irrégulier: dis la conjugaison à voix haute."),
    (_p(r"Bij nous: (?P<x>.+)\. De e houdt de g zacht\."), lambda m: f"Avec nous: {m['x']}. Le e garde le g doux."),
    (_p(r"(?P<d>De nabije toekomst: )?aller \((?P<a>[^)]+)\) \+ het hele werkwoord \((?P<b>[^)]+)\)\."),
     lambda m: f"{'Le futur proche: ' if m['d'] else ''}aller ({m['a']}) + l'infinitif ({m['b']})."),
    (_p(r"(?P<d>De passé composé: )?(?P<h>avoir|être) \((?P<a>[^)]+)\) \+ het deelwoord \((?P<b>[^)]+)\)\."),
     lambda m: f"{'Le passé composé: ' if m['d'] else ''}{m['h']} ({m['a']}) + le participe passé ({m['b']})."),
    (_p(r"Zoek de stam: (?P<v>\S+) zonder -er\."), lambda m: f"Trouve le radical: {m['v']} sans -er."),
    (_p(r"(?P<i>\S+) → de stam (?P<s>\S+) \+ (?P<x>.+)"), lambda m: f"{m['i']} → le radical {m['s']} + {m['x']}"),
    (_p(r"De stam (?P<s>\S+) \+ (?P<x>.+)"), lambda m: f"Le radical {m['s']} + {m['x']}"),
    (_p(r"(?P<a>‘[^’]+’) is (?P<b>[^ .]+)\."), lambda m: f"{m['a']}, c'est {m['b']}."),
    (_p(r"(?P<z>‘.+’) = (?P<t>nu|de nabije toekomst|de verleden tijd) \((?P<fr>[^)]+)\)\."),
     lambda m: f"{m['z']} = le {m['fr']}."),
    # de stappen van de werkwoordmachine
    (_p(r"Zeg het rijtje van (?P<w>\S+) hardop\."), lambda m: f"Dis la conjugaison {_van(m['w'])} à voix haute."),
    (_p(r"Bij (?P<p>\S+): (?P<u>-\w+)(?P<e> \(en een e voor -ons: de g blijft zacht\))?\."),
     lambda m: f"Avec {m['p']}: {m['u']}{' (et un e avant -ons: le g reste doux)' if m['e'] else ''}."),
    (_p(r"De stam van (?P<v>‘[^’]+’) is (?P<s>‘[^’]+’): zonder -er\."),
     lambda m: f"Le radical du verbe {m['v']}, c'est {m['s']}: sans -er."),
    (_p(r"Het deelwoord van (?P<v>‘[^’]+’): (?P<d>.+)\."), lambda m: f"Le participe passé du verbe {m['v']}: {m['d']}."),
    (_p(r"Het onderwerp is (?P<o>‘[^’]+’): dat is (?P<p>\S+)\."), lambda m: f"Le sujet, c'est {m['o']}: donc {m['p']}."),
    (_p(r"Het onderwerp is (?P<o>‘[^’]+’)\."), lambda m: f"Le sujet, c'est {m['o']}."),
    (_p(r"In de zin komt (?P<x>‘.+’)\."), lambda m: f"Dans la phrase: {m['x']}."),
    (_p(r"Na aller komt het hele werkwoord: (?P<x>.+)\."), lambda m: f"Après aller vient l'infinitif: {m['x']}."),
    (_p(r"(?P<h>aller|avoir|être) bij (?P<p>\S+): (?P<x>.+)\."), lambda m: f"{m['h']} avec {m['p']}: {m['x']}."),
    (_p(r"(?P<z>‘.+’): (?P<w>hebben|zijn) = (?P<f>avoir|être)\."), lambda m: f"{m['z']}: {m['w']}, c'est {m['f']}."),
    # zinnen: wat jij zegt in een gesprekje
    (_p(r"Jij: (?P<x>.+)"), lambda m: f"Toi: {m['x']}"),
    # de kop na het nakijken: "✔ Super!  (7 s)  +3 punten", "✘ Niet juist. Het juiste antwoord is b) un."
    (_p(r"(?P<l>" + "|".join(re.escape(x) for x in LOF_FR) + r")" + _EXTRA),
     lambda m: LOF_FR[m["l"]] + _extra(m)),
    (_p(r"Niet juist\.(?: Het juiste antwoord is (?P<x>.+?))?" + _EXTRA),
     lambda m: "Pas juste." + (f" La bonne réponse: {m['x']}" if m["x"] else "") + _extra(m)),
    (_p(r"(?P<t>  \([^)]*\))?  \+(?P<p>\d+) punten"), _extra),
    # het vak Tip vóór F1: welke tip er komt
    (_p(r"F1 = (?:een )?tip(?: (?P<n>\d+) van (?P<m>\d+))?(?P<d>, daarna de leerstof)?(?P<p>\.)?"),
     lambda m: "F1 = " + (f"indice {m['n']} sur {m['m']}" if m["n"] else "un indice")
     + (", puis la leçon" if m["d"] else "") + (m["p"] or "")),
    # van buiten leren
    (_p(r"Zo staat het in de tekst: (?P<x>‘.*’)"), lambda m: f"Dans le texte, c'est: {m['x']}"),
    # zinnen: het vraagwoord en het voegwoord met hun betekenis
    (_p(r"(?P<w>Où|Quand|Comment|Qui|Combien|Pourquoi) = [^.:]+\."), lambda m: _VRAAGWOORD[m["w"]]),
    (_p(r"(?P<w>(?i:et|mais|ou|parce que|parce qu'|alors|quand|si|s')) = [^.]+\."),
     lambda m: _VOEGWOORD[m["w"].lower()]),
    (_p(r"Zijn (?P<nl>.+) of haar (?P=nl): in het Frans allebei (?P<fr>.+)\."),
     lambda m: f"À lui ou à elle: en français, c'est toujours {m['fr']}."),
    # Korte teksten: waar het antwoord staat (de tweede tip, kern/taal/lezen.py)
    (_p(r"Het staat in alinea (?P<n>\d+)\. Lees die alinea nog eens goed\."),
     lambda m: f"C'est dans le paragraphe {m['n']}. Relis bien ce paragraphe."),
    (_p(r"Het staat onder de tussentitel (?P<k>‘.*’)\. Lees dat stuk nog eens goed\."),
     lambda m: f"C'est sous le titre {m['k']}. Relis bien ce passage."),
    (_p(r"Het antwoord staat in de zin (?P<x>.+)"), lambda m: f"La réponse est dans la phrase {m['x']}"),
]
HULP_FR.update({
    "Het staat in het lijstje. Kijk daar nog eens goed.": "C'est dans la liste. Regarde-la encore bien.",
    "Het staat in de tabel. Kijk daar nog eens goed.": "C'est dans le tableau. Regarde-le encore bien.",
    "Het staat in de regels onder elkaar. Kijk daar nog eens goed.":
        "C'est dans les lignes l'une sous l'autre. Regarde-les encore bien.",
    "Het staat in een tussentitel. Lees de vette titels in de tekst.":
        "C'est dans un titre. Lis les titres en gras dans le texte.",
    "Lees de vraag en de tekst nog eens rustig.": "Relis calmement la question et le texte.",
    "Waar staat dat in de tekst? Dat zoek je in de volgende vraag.":
        "Où est-ce dans le texte? Tu le cherches à la question suivante.",
})


def volgens_patroon(tekst):
    """De Franse vorm van een hulpregel die per vraag gemaakt wordt, of None."""
    for patroon, maak in PATRONEN:
        m = patroon.match(tekst)
        if m:
            return maak(m)
    return None

# ---- 1.17: Uit het geheugen, Vul de tekst aan (#168) ----
HULP_FR.update({
    "Lees de zin twee keer, zeg hem zacht en tel de woorden. Begin dan pas te typen.":
        "Lis la phrase deux fois, dis-la tout bas et compte les mots. Commence à écrire après.",
    "Onthoud wat de zin betekent. Kijk ook naar de accenten en de letters die je niet hoort.":
        "Retiens ce que la phrase veut dire. Regarde aussi les accents et les lettres qu'on n'entend pas.",
    "Er ontbreekt een woord. Lees de zin nog eens en tel de woorden.":
        "Il manque un mot. Relis la phrase et compte les mots.",
    "Eén woord is anders geschreven. Kijk goed naar elke letter.":
        "Un mot est écrit autrement. Regarde bien chaque lettre.",
    "Dat woord hoort op een andere plaats. Lees de zin met jouw woord erin.":
        "Ce mot va à une autre place. Lis la phrase avec ton mot.",
    "Lees eerst het hele bericht. Waarover gaat het?": "Lis d'abord tout le message. De quoi parle-t-il?",
    "Welk soort woord past op het gat: iets dat je doet, een ding, of hoe iets is?":
        "Quel mot va dans le trou: une action, une chose, ou comment est quelque chose?",
})

# ---- 1.68.0: het geheugensteuntje en de meldingen als de leerstof vervaagt (kern/frans/lessen.py, kern/vervagen.py) ----
HULP_FR.update({
    "Dit kan je al goed. De leerstof gaat een stukje dicht.": "Tu sais déjà bien le faire. La leçon se ferme un peu.",
    "Hier is de leerstof terug.": "Voici de nouveau la leçon.",
    "Dit is even geleden. De leerstof staat weer een stukje open.": "Ça fait un moment. La leçon est de nouveau un peu ouverte.",
    "Nog lastig? In het menu Leerstof kan je dit rustig bekijken en proberen.":
        "Encore difficile? Dans le menu Leerstof, tu peux regarder et essayer sans te presser.",
    "Dicht: je kan het al zelf. Toch nodig? F1 geeft eerst een tip, en dan de leerstof.":
        "Fermé: tu sais déjà le faire. Besoin d'aide? F1 donne d'abord un indice, puis la leçon.",
    # lidwoorden en naamwoorden
    "Is het woord mannelijk, vrouwelijk of meervoud? En wat is de eerste letter?":
        "Le mot est masculin, féminin ou pluriel? Et quelle est la première lettre?",
    "Is het woord mannelijk of vrouwelijk? Is het er één, of meer?": "Le mot est masculin ou féminin? Il y en a un, ou plusieurs?",
    "Welk lidwoord hoort bij het woord: le, la, l' of les? Welk woord maak je er dan van?":
        "Quel article va avec le mot: le, la, l' ou les? Et que devient cet article?",
    "Staat er pas of een hoeveelheid? Wat blijft er dan over van het lidwoord?": "Tu vois pas ou une quantité? Que reste-t-il de l'article?",
    "Gaat het over een deel, of over iets in het algemeen?": "On parle d'une partie, ou d'une chose en général?",
    "Welk lidwoord hoort bij het woord? Welke 2 smelten samen met à?": "Quel article va avec le mot? Quels sont les 2 qui se collent à ‘à’?",
    "Welk lidwoord hoort bij het woord? Welke 2 smelten samen met de?": "Quel article va avec le mot? Quels sont les 2 qui se collent à ‘de’?",
    "Is het woord mannelijk of vrouwelijk? Is het er één, of meer? Welke letter komt er dan bij?":
        "Le mot est masculin ou féminin? Un ou plusieurs? Quelle lettre faut-il ajouter?",
    "Is het een van de 5 korte woorden, of een ander, zoals een kleur?": "C'est un des 5 petits mots, ou un autre, comme une couleur?",
    "Zit je óp iets, of ín iets?": "Tu es sur quelque chose, ou dans quelque chose?",
    "Is het een seizoen, een maand, een uur of een deel van de dag?": "C'est une saison, un mois, une heure ou une partie du jour?",
    "Bén je het in het Frans, of héb je het? En wie?": "En français, c'est avec être ou avec avoir? Et qui?",
    "Zeg je hoe het weer is, wat er is, of hoe laat het is?": "Tu dis quel temps il fait, ce qu'il y a, ou quelle heure il est?",
    "Is het een stad, een land of een vaste uitdrukking?": "C'est une ville, un pays ou une expression?",
    "Haal de -e weg. Blijft er een goed mannelijk woord over?": "Enlève le -e. Est-ce qu'il reste un bon mot masculin?",
    "Staat de -s er omdat er meer dan één is?": "Le -s est là parce qu'il y en a plusieurs?",
    # voornaamwoorden
    "Is het er één, of meer? En is het mannelijk of vrouwelijk?": "Il y en a un, ou plusieurs? Et c'est masculin ou féminin?",
    "Is het er één, of meer? En is het mannelijk of vrouwelijk? Telt de hele groep mee?":
        "Il y en a un, ou plusieurs? Et c'est masculin ou féminin? Regarde tout le groupe.",
    "Wie hoort er bij de groep: ik of jij?": "Qui est dans le groupe: moi ou toi?",
    "Over wie gaat het? Welke sterke vorm hoort daarbij?": "On parle de qui? Quelle est la forme forte?",
    "Van wie is het? En is het woord mannelijk, vrouwelijk of meervoud?": "C'est à qui? Et le mot est masculin, féminin ou pluriel?",
    "Kijk naar het woord, niet naar wie het heeft. Is het mannelijk, vrouwelijk of meervoud?":
        "Regarde le mot, pas la personne. Il est masculin, féminin ou pluriel?",
    "Van wie is het? Is het er één, of zijn het er meer?": "C'est à qui? Il y en a un, ou plusieurs?",
    "Is het woord mannelijk, vrouwelijk of meervoud? Begint een mannelijk woord met een klinker?":
        "Le mot est masculin, féminin ou pluriel? Un mot masculin commence par une voyelle?",
    "Bij welk woord hoort het? Is dat mannelijk of vrouwelijk, één of meer?": "Ça va avec quel mot? Il est masculin ou féminin, un ou plusieurs?",
    "Welk woord vervang je? En met welke letter begint het werkwoord?": "Quel mot est-ce que tu remplaces? Et le verbe commence par quelle lettre?",
    "Waar staat het kleine woord in het Frans: voor of na het werkwoord?": "En français, où va le petit mot: devant ou après le verbe?",
    # zinnen
    "Waar staat het werkwoord? Wat komt er vlak voor, en wat vlak na?": "Où est le verbe? Qu'est-ce qui va juste devant, et juste après?",
    "Welk lidwoord staat er in de zin? Verandert het na pas?": "Quel article y a-t-il dans la phrase? Est-ce qu'il change après pas?",
    "Is het niet, niet meer of nooit?": "C'est ne … pas, ne … plus ou ne … jamais?",
    "Waarover gaat het antwoord: een plaats, een tijd, een persoon, een getal, een reden?":
        "De quoi parle la réponse: un lieu, un moment, une personne, un nombre, une raison?",
    "Waar zet je est-ce que? Verandert de rest van de zin?": "Où mets-tu est-ce que? Le reste de la phrase change?",
    "Is het antwoord ja of nee, of is het een ding?": "La réponse, c'est oui ou non, ou c'est une chose?",
    "Is het ja of nee? En over wie gaat het antwoord?": "C'est oui ou non? Et la réponse parle de qui?",
    "Welk vraagwoord staat er? Waarover gaat het dus?": "Quel est le mot de la question? On parle donc de quoi?",
    "Wat zei de andere net? Wat zeg jij dan?": "Qu'est-ce que l'autre vient de dire? Et toi, que dis-tu?",
    "Hoe hangen de twee delen samen: en, maar, of, omdat of dus?":
        "Quel est le lien entre les deux parties: une chose en plus, le contraire, un choix, une raison ou un résultat?",
    "Wie doet het? Wat is het werkwoord? En dan de rest.": "Qui fait l'action? Quel est le verbe? Et puis le reste.",
    "Waarmee begint een vraag? Wat komt er dan?": "Une question commence par quoi? Et après?",
    "Uit welke 2 delen bestaat de zin? Wat staat ertussen?": "Quelles sont les deux parties de la phrase? Qu'est-ce qu'il y a entre les deux?",
    "Gaat het over een tijd, of over een voorwaarde?": "On parle d'un moment, ou d'une condition?",
})
