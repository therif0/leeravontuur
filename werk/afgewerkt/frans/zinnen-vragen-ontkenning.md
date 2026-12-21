# Frans: zinnen bouwen, vragen stellen, ontkennen

**Status:** afgewerkt: gebouwd in F6 · 0.71.0 (therif0/leeravontuur#167).
**Vak › domein:** Frans (nieuw) · **Leerjaren:** L5–L6 · **Op.stap:** Frans › Inzicht in grammaticale structuren ›
Zinsstructuur; Mondeling interageren; Spreken (zinnen vormen en omvormen) · **Minimumdoelen:** 6-10.3.3–10.3.5,
6-10.4.1–10.4.6, 6-10.7.6 (syntaxis)

## Waarom
Op.stap: een zin bouwen (onderwerp + pv), **mededelende en vragende zinnen, bevestigend en ontkennend** (L5), vragen
met **intonatie, est-ce que en inversie** (alleen vaste vormen zoals *Comment vas-tu?*), vragen met een **vraagwoord**
(*où, quand, qui, combien*), en in L6 **eenvoudig samengestelde zinnen** (*et, mais, parce que*). Interactie (een
gesprek) kan een programma als **dialoog met keuzes** oefenen.

## Wat het kind moet kennen en kunnen
| Leerjaar | Kunnen |
|---|---|
| L5 | enkelvoudige zinnen bouwen; bevestigend ↔ ontkennend (*ne … pas*, lidwoord na de ontkenning); ja-neevragen (intonatie, *est-ce que*); vragen met een vraagwoord; op een ja-neevraag bevestigend met een zin en ontkennend met *non* antwoorden; zinnen vormen met opgegeven woorden (genus, getal, persoonsvorm aanpassen) |
| L6 | + eenvoudig samengestelde zinnen; deelnemen aan een gesprek |

## Oefeningen (voorstel)
| Oefening | Voorbeeld |
|---|---|
| Zin bouwen | *mange · une · Paul · pomme* → *Paul mange une pomme.* |
| Maak ontkennend | *J'aime le foot.* → *Je n'aime pas le foot.* |
| Maak een vraag | *Tu as un chien.* → *Est-ce que tu as un chien?* |
| Vraagwoord kiezen | *▢ habites-tu? → À Gand.* (Où) |
| Passend antwoord | *Tu as faim? → Oui, ▢* / *Non, ▢* |
| Dialoog | een gesprek in de bakkerij met 3 keuzes per beurt |
| Samengestelde zin (L6) | *Je reste à la maison ▢ il pleut.* (parce qu') |

## Leerstof
- **Ontkennen:** *ne* voor de pv, *pas* erna (*je ne mange pas*); *ne* → *n'* voor een klinker.
- **Ja-neevraag:** met de toon (*Tu viens?*) of met *est-ce que* (*Est-ce que tu viens?*).
- **Vraagwoorden:** qui (wie), que/quoi (wat), où (waar), quand (wanneer), comment (hoe), combien (hoeveel),
  pourquoi (waarom) · *parce que* (omdat).

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `fr_ne_vergeten` | *Je mange pas.* | "In het geschreven Frans: ne … pas. Je ne mange pas." |
| `fr_pas_plaats` | *Je ne pas mange.* | "Pas staat na de persoonsvorm." |

## Gekozen (Claude, autonoom, 13/12/2026; de ontwikkelaar kijkt na)

**Vooraf: wat is de beste ervaring voor een kind van 10–12?**
- Een zin bouwen is **stukken ordenen**, niet typen: het kind ziet de stukken in een kolom (zoals Zin bouwen in
  Taal, T7) en zet ze met ↑↓ of de muis op hun plaats. Het **Nederlands** staat erbij: het kind vertaalt niet, het
  bouwt de Franse volgorde (wie → werkwoord → de rest, *ne* … *pas* rond het werkwoord).
- Ontkennen, vragen, antwoorden en verbinden zijn **kiezen** (één klik): elke foute keuze is een echte valkuil
  (*je mange pas*, *je ne pas mange*, *pas un chien*, *pas de chocolat* bij *le*, *est-ce que il*) met een eigen
  melding die het antwoord niet zegt.
- **Een gesprekje** (6de): de laatste drie beurten staan boven de vraag (*À la boulangerie*), het kind kiest zijn
  zin. Zo oefent een programma "mondeling interageren" zonder geluid.
- **Belgisch:** *septante*, *Bruxelles*, *Gand*, de frituur, *le gsm*; Franse buren alleen in de Leerstof.
- De titels botsen niet met Taal: *Zinnen maken* en *Et, mais, parce que* (Taal heeft al *Zin bouwen* en *Zinnen
  verbinden*; één titel = één spiekbrief).

**5 onderwerpen** (domein Zinnen en vragen, dat al in het menu stond; ids nieuw):
| Onderwerp | id | Voorbeeld | Niveaus |
|---|---|---|---|
| Zinnen maken | `frans.zinnen.bouwen` | *mange · une · Je · pomme.* → *Je mange une pomme.* (orden) | begin: zinnen · 5de: + ontkennend, vragen · 6de: + lange zinnen (mais, parce que) |
| Ne … pas | `frans.zinnen.ontkennen` | *J'aime le foot.* → *Je n'aime pas le foot.* | begin: ne … pas, n' · 5de: + het lidwoord na pas · Heel moeilijk: + ne … plus, ne … jamais |
| Vragen stellen | `frans.zinnen.vragen` | *___ habites-tu? — J'habite à Gand.* → Où | begin: vraagwoorden · 5de: + est-ce que · 6de: + qu'est-ce que |
| Antwoorden | `frans.zinnen.antwoorden` | *Tu as faim? — Non, …* → *je n'ai pas faim.* | begin: oui/non · 5de: + het antwoord bij een vraagwoord · 6de: + een gesprekje |
| Et, mais, parce que | `frans.zinnen.verbinden` | *Je reste à la maison ___ il pleut.* → parce qu' | 6de: et, mais, ou, parce que, alors · Heel moeilijk: + quand, si |

**Denkfouten** (23; melding ≤ 2 regels, zegt het antwoord niet): de volgorde, *ne* vergeten, *pas* op de verkeerde
plaats, *ne*/*n'*, *pas un* → *pas de*, *pas le* blijft, *pas*/*plus*/*jamais*, het vraagwoord, *est-ce que* +
omgekeerde volgorde, *que*/*qu'* (*si*/*s'*), *est-ce que*/*qu'est-ce que*, *oui* + ontkenning, *tu* → *je*, een
antwoord dat niet bij het vraagwoord past, een zin die niet in het gesprek past, en per voegwoord een eigen melding
(*et* = en, *mais* = maar …). De lijst staat in `kern/frans/zinnen.py`.

**De lijsten** (`inhoud/frans/{bouwen,ontkennen,vragen,antwoorden,verbinden}.json`, 169 kaartjes, met de hand
geschreven in een script): de woorden komen uit de woordenlijst van F1 en de werkwoorden uit F3 (tegenwoordige tijd);
de passé composé en de futur proche blijven weg. Een tweede lezer (reviewer-agent) keek alles na.

**Spiekbrief** per onderwerp: de volgorde (wie → werkwoord → rest; kleur na het woord, *petit* ervoor), ne … pas en
na pas: de, de vraagwoorden en est-ce que, oui/non met een zin, de voegwoorden.

### Tweede lezer (reviewer-agent) — verwerkt
1. *Ta sœur joue du piano?*: een foute keuze met *pas du piano* is juist Frans (bespelen = *jouer de*, dat blijft na
   pas): die keuze is vervangen door *elle ne joue pas.*
2. De meldingen bij *pas de* en de plaats van *pas* noemen ook *plus* en *jamais* (Heel moeilijk).
3. *père*: het Nederlands zei *papa*; *fatigué*: het Nederlands paste niet; *Quand est-ce que tu rentres?*: een
   natuurlijker volgorde; *quand j'étais petit* (imparfait) is te moeilijk en ging weg.
4. Kleinere punten: *Ce soir.* bij *Quand arrives-tu?*, *mon vélo est cassé*, geen komma voor *omdat*, het
   Nederlands bij tennis, *trois euros* in de frituur, een derde keuze bij *J'habite à Gand*, een kaartje *Léa est
   fatiguée*, de vertaling bij de gesprekjes.

### /code-review (medium) — verwerkt
1. *Tu habites à Gand? — Non, j'habite à Liège.* had geen ne … pas, maar de uitleg zei "Non: de zin ontkennend" → het
   kaartje is nu *Non, je n'habite pas à Gand.*
2. De melding bij de verkeerde persoon zei alleen "tu → je, vous → nous", ook bij *Tes parents …?* (daar is het
   *ils*) → "Over wie gaat de vraag? Tu → je, vous (jullie) → nous; over je zus of je ouders: elle, ils …"; de tip en
   de uitleg zeggen het ook.
3. De tip bij een lange zin rekende op een woordje ertussen; *Je ne vais pas à l'école, je suis malade* heeft een
   komma → de tip noemt beide; *Après l'école, je joue au foot* is een gewone zin.
4. Kleiner: een testklasse stond na `unittest.main()`; de voorbeelden in de changelog komen nu uit de lijst.
5. "De ontwikkelaar beslist over namen": valt onder het goedgekeurde zelfstandige plan (#141); de namen staan onder Keuzes.

## Open vragen
1. Een zinnenmachine (zinnen uit de woordenlijst laten maken) blijft voor later; nu een nagekeken lijst.

## Fasen
- [x] F6 · 0.71.0: de 5 onderwerpen, de lijsten, de leerlijnen, tests, het menu.
