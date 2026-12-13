# Frans: werkwoorden (présent, futur proche, passé composé)

**Status:** F3 · 0.68.0 en F4 · 0.69.0 gebouwd (de tegenwoordige tijd, de nabije toekomst, de passé composé).
Claude koos zelfstandig (werk/autonoom.md); de vader kijkt na.
**Vak › domein:** Frans (nieuw) · **Leerjaren:** L5–L6 · **Op.stap:** Frans › Inzicht in grammaticale structuren ›
Werkwoorden; Spreken (zinnen omvormen qua tijden); Schrijven (uitgangen) · **Minimumdoelen:** 6-10.3.6, 6-10.5.1,
6-10.7.4, 6-10.7.6

## Waarom
Werkwoorden zijn het tweede grote blok: **tegenwoordige tijd** en **nabije toekomst** (*je vais manger*) in L5, de
**passé composé** (*j'ai mangé*) in L6, telkens met **overeenkomst** tussen onderwerp en persoonsvorm. De stappen
lijken op de Werkwoordspelling die al bestaat (stam, uitgang, persoon).

## Wat het kind moet kennen en kunnen
| Leerjaar | Kunnen |
|---|---|
| L5 | présent: de -er-werkwoorden (*parler*) en de frequente onregelmatige uit de woordenlijst (*être, avoir, aller, faire*, *je voudrais* als vaste vorm); futur proche (*aller* + infinitief); onderwerp en pv laten overeenkomen; uitgangen aanduiden en schrijven; zinnen omvormen naar de nabije toekomst |
| L6 | + passé composé met *avoir* (en *être* bij de frequente werkwoorden); zinnen omvormen tussen de 3 tijden |
| Termen (Nederlands) | stam, uitgang, persoon, persoonsvorm, infinitief, tijd, tegenwoordige tijd, verleden tijd, nabije toekomst, vervoegen, overeenkomst |

## Oefeningen (voorstel)
| Oefening | Voorbeeld |
|---|---|
| Vervoeg | *nous (parler)* → *nous parlons* |
| Être en avoir | *Tu ▢ dix ans.* (as) · *Elle ▢ contente.* (est) |
| Nabije toekomst | *Je mange.* → *Je ▢ manger.* (vais) |
| Passé composé (L6) | *J'▢ mangé.* (ai) · *Je suis ▢ à Paris.* (allé) |
| Welke tijd? | *Nous allons jouer.* → futur proche |
| Duid de uitgang aan | *Ils parl**ent***. |

## Leerstof
| | parler | être | avoir | aller | faire |
|---|---|---|---|---|---|
| je | parle | suis | ai | vais | fais |
| tu | parles | es | as | vas | fais |
| il/elle/on | parle | est | a | va | fait |
| nous | parlons | sommes | avons | allons | faisons |
| vous | parlez | êtes | avez | allez | faites |
| ils/elles | parlent | sont | ont | vont | font |
- **Futur proche** = *aller* (présent) + infinitief: *je vais jouer*.
- **Passé composé** = *avoir* (of *être*) + voltooid deelwoord: *j'ai joué, je suis allé*. -er → -é.

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `fr_ent_uitspraak` | *ils parlont* | "Bij ils/elles is de uitgang -ent (je hoort ze niet)." |
| `fr_futur_infinitief` | *je vais mange* | "Na aller komt de infinitief: manger." |
| `fr_pc_hulpww` | *je mangé* | "Passé composé: j'ai mangé (met avoir)." |

## Gekozen (Claude, autonoom, 13/12/2026; de vader kijkt na)
F3 · 0.68.0 is de **tegenwoordige tijd**; de nabije toekomst en de passé composé volgen in F4 · 0.69.0.

**De lijst** (`inhoud/frans/werkwoorden.json`, gemaakt met een script en nagekeken door een tweede lezer):
- 19 werkwoorden op -er (de 14 uit de woordenlijst van F1 + *parler, travailler, arriver, chercher, aider,
  préparer, dîner*) en de 4 onregelmatige: *être, avoir, aller, faire*. Elke vorm staat uitgeschreven, ook bij -er.
- Geen werkwoorden die hun stam veranderen (*acheter, répéter, se lever*): die komen pas als ze nodig zijn.
  *manger* en *nager* (nous mangeons) in het 6de leerjaar.
- **België:** *dîner* = 's middags eten (met een noot over Frankrijk), *le souper*, *septante ans*,
  *en cinquième primaire* (met een noot: in Frankrijk *en CM2*); steden *Bruxelles, Gand, Liège, Namur*.
- Onderwerpen: *je, tu, il, elle, nous, vous, ils, elles*; vanaf het 5de ook *on*, namen (*Léa = elle*) en
  groepjes (*Léa et Emma = elles*); in het 6de *Ma sœur et moi = nous*.
- Zinnen met een vrij onderwerp (zonder bijvoeglijk naamwoord, zodat ze bij elk onderwerp kloppen) en vaste zinnen
  (met een Nederlandse zin, voor "zijn of hebben?").

**5 onderwerpen** (domein Werkwoorden, ids nieuw):
| Onderwerp | id | Wat | Niveaus |
|---|---|---|---|
| Être en avoir | `frans.werkwoorden.etre_avoir` | het gat in een zin | begin: kies de vorm · 5de: typ, met stappen · 6de: *zijn of hebben?* (de Nederlandse zin staat erbij: *Ik ben elf jaar = J'ai onze ans*) |
| Werkwoorden op -er | `frans.werkwoorden.er` | het gat in een zin, stap voor stap | begin: 4 werkwoorden, de voornaamwoorden · 5de: + namen, *on* · 6de: + *manger* · Moeilijk: meteen typen |
| Aller en faire | `frans.werkwoorden.aller_faire` | het gat in een zin | 5de: aller en faire · 6de en Moeilijk: met être en avoir door elkaar |
| Wie doet het? | `frans.werkwoorden.wie` | kies het onderwerp bij een vorm (*___ jouons* → *Nous*) | begin tot Moeilijk |
| Vervoegen in een tabel | `frans.werkwoorden.tabel` | de 6 vormen van één werkwoord | begin: 3 gegeven · 5de: 2 gegeven · 6de en Moeilijk: alles zelf |

**De stappen** (dezelfde stappenhulp als Werkwoordspelling, Tab = meteen typen):
1. *Wie doet het?* je · tu · il, elle, on · nous · vous · ils, elles (een naam: il of elle).
2. -er: *de stam* (typ: parler → parl) en *de uitgang* (kies: -e, -es, -ons, -ez, -ent).
3. Bij *je* voor een klinker of h: *je of j'?* (de zin toont dan *je + aimer*).
4. Onregelmatig: na *wie* meteen de vorm (tip 2 = het rijtje); bij *zijn of hebben?* eerst die keuze.
5. *Typ de vorm* (met de letterbalk é è ê … en de snelcodes van F1).

**Denkfouten** (de melding zegt het antwoord niet):
| Code | Het kind doet | Melding |
|---|---|---|
| `fr_ent_uitspraak` | *ils parlont* | Bij ils en elles is de uitgang -ent. Alleen ils ont, sont, vont en font eindigen op -ont. |
| `fr_ww_stil` | *tu parle*, *ils parle* | Het klinkt juist, maar je schrijft een stille uitgang. Kijk naar het onderwerp. |
| `fr_ww_persoon` | *nous parlez* | Dat is de vorm bij vous. Wie doet het hier? |
| `fr_ww_nl_t` | *il parlet* | In het Frans komt er geen t zoals in het Nederlands (hij werkt). Kijk naar de uitgang. |
| `fr_ww_infinitief` | *je parler* | Dat is het hele werkwoord (de infinitief). Vervoeg het: de stam + de uitgang. |
| `fr_je_elisie` | *je aime* | Voor een klinker of een h wordt je: j'. |
| `fr_on` | *on parlons* | On hoort bij il en elle: dezelfde vorm. |
| `fr_etre_avoir` | *tu as contente* | Dat is een vorm van avoir (hebben). Hier hoort être (zijn). (en omgekeerd) |
| `fr_avoir` (van F2) | *je suis onze ans* | In het Frans héb je een leeftijd, honger, dorst of koud: dan gebruik je avoir. |
| `fr_je_vergeten` | *suis* (het gat begint met je) | Bijna! Het gat begint met je: typ je en dan de vorm. |
| `fr_ww_onregelmatig` | *ils allent*, *vous faisez* | Dit werkwoord is onregelmatig: het volgt de regel van -er niet. Ken je het rijtje? |
| `fr_ww_geons` | *nous mangons* | Bijna! Bij manger en nager blijft er een e voor -ons: anders klinkt de g hard. |
| `fr_accent` | *etes* | (van F1) Bijna! Let op het accent. |

**Keuzes:**
- De tabel is de invultabel (B4) met letters in plaats van getallen (nieuw: tekstcellen, letterbalk, snelcodes).
- *on* = *we* in de Nederlandse uitleg; *vous* = *jullie* of *u*.
- Geen tijdwoorden vooraan (*Le samedi, …*): dan klopt niet elke zin (geen school op zaterdag). Later, als het
  nodig is.
- *je voudrais* (een vaste vorm) komt bij F6 (vragen en antwoorden: *Je voudrais un croissant*).
- **De Leerstof** staat niet open naast een vraag (het rijtje van être verklapt het antwoord): pas na de tips (F1) en
  na het antwoord, zoals bij Woordenschat.
- Een tweede lezer (reviewer-agent) keek de lijst na: verwerkt (zie de pull request).


### F4 · 0.69.0: de nabije toekomst en de passé composé (Claude, autonoom, 13/12/2026; de vader kijkt na)

**Vooraf: wat is de beste ervaring voor een kind van 10–12?**
- Een tijd is **twee woorden** (*je vais jouer*, *j'ai joué*). Het kind leert eerst het **eerste** woord (een vorm
  van aller/avoir/être: dat kent het uit F3), dan het **tweede** (infinitief of deelwoord). De stappen volgen dat.
- **Het Nederlands helpt**: *ik ga spelen* = *je vais jouer* (ook in het Nederlands de infinitief); *ik heb
  gespeeld* = *j'ai joué*; *ik ben gegaan* = *je suis allé*. Een melding gebruikt die brug.
- **Raden mag niet lonen** bij *Welke tijd?*: geen tijdwoord in de zin (*Demain* verklapt de tijd), en valkuilen
  die echt voorkomen: *Je vais à l'école* (aller + een plaats = tegenwoordige tijd), *J'ai un chien* (avoir +
  iets = tegenwoordige tijd). Zonder *chercher*: *je vais chercher* kan ook *ik ga halen* zijn.
- **Een fout leert iets**: elke melding zegt welk woord niet klopt (het eerste of het tweede) en waarom, zonder het
  antwoord.

**De lijst** (`inhoud/frans/werkwoorden.json` uitgebreid; het script van F3):
- per werkwoord `deelwoord` (*-er → -é*; *être → été, avoir → eu, faire → fait*) en `hulp` (*avoir*; *être* bij
  *aller* en *arriver*).
- per vrije zin `tijden`: in welke tijden de zin klopt (standaard alle drie; *habiter à Gand* alleen nu, …). De
  tweede lezer kijkt dat na.
- tijdwoorden: *Demain,* (nabije toekomst) en *Hier,* (passé composé) vooraan, met een hoofdletter erna weg
  (*Demain, je vais …*). Bij *Welke tijd?* nooit een tijdwoord.

**4 onderwerpen** (domein Werkwoorden: 5 + 4 = 9 items):
| Onderwerp | id | Wat | Niveaus |
|---|---|---|---|
| De nabije toekomst | `frans.werkwoorden.futur_proche` | *Demain, nous ___ (jouer) au foot.* → allons jouer | 5de: kiezen (*Welke vorm past?*) en typen met de stappen · 6de: typen met de stappen · Moeilijk: meteen typen |
| De passé composé | `frans.werkwoorden.passe_compose` | *Hier, j'___ (manger) une pomme.* → ai mangé · *Hier, Léa ___ (aller) à Namur.* → est allée | 5de: valt terug op het 6de · 6de: -er met avoir, aller en arriver met être; kiezen en typen · Moeilijk: + être, avoir, faire (été, eu, fait), meteen typen, het akkoord streng |
| Welke tijd? | `frans.werkwoorden.welke_tijd` | *Nous allons jouer.* → de nabije toekomst | 5de: nu of nabije toekomst · 6de en Moeilijk: + passé composé, met de valkuilen |
| Omzetten | `frans.werkwoorden.omzetten` | *Je mange une pomme.* → *Demain, je ___ une pomme.* (vais manger) | 5de: nu → nabije toekomst · 6de: → nabije toekomst of passé composé · Moeilijk: tussen de 3 tijden |

**De stappen** (dezelfde stappenhulp, Tab = meteen typen):
- Nabije toekomst: 1. *Wie doet het?* 2. *Welke vorm van aller?* (typ: vais) 3. *Welk tweede woord?* (kies:
  *jouer · joue · joué*) 4. typ alles (*allons jouer*).
- Passé composé: 1. *Wie doet het?* 2. *Avoir of être?* (kies; tip: *aller* en *arriver* krijgen être) 3. *De vorm
  van avoir/être* (typ) 4. *Het deelwoord* (typ: *-er → -é*) 5. typ alles.
- Omzetten: de bronzin staat erboven (*Zet om: Je mange une pomme.*); dan dezelfde stappen.
- Bij *je* in de nabije toekomst staat *je* in de zin (*Demain, je ___*: altijd *je vais*). In de passé composé neemt
  het gat *je* mee (*Hier, ___ le chat. (je + chercher)* → *j'ai cherché*), zoals *j'aime* in F3: anders verklapt
  *j'* of *je* in de zin al avoir of être (de code-review). Bij *j'ai* komt er een stap *je of j'?*.

**Akkoord bij être** (*elle est allée*): in het 6de juist met een opmerking ("Nog mooier: met être krijgt het
deelwoord een -e bij elle: allée."); op Moeilijk "Bijna!" en een tweede kans. Bij *je, nous, vous, on* is elke vorm
(*allé, allée, allés, allées*) juist: je weet niet of het een jongen of een meisje is.

**Denkfouten** (de melding zegt het antwoord niet; een voorbeeld gebruikt een ander werkwoord):
| Code | Het kind doet | Melding |
|---|---|---|
| `fr_futur_infinitief` | *vais mange*, *vais mangé* | Na aller komt het hele werkwoord, net als in het Nederlands: ik ga eten. |
| `fr_futur_zonder_aller` | *mange*, *manger* | De nabije toekomst heeft twee woorden: een vorm van aller + het hele werkwoord. |
| `fr_futur_aller` | *va manger* bij nous | (de F3-melding voor de vorm van aller: "‘va’ is de vorm bij il …") |
| `fr_pc_hulpww` | *mangé* | De passé composé heeft twee woorden: avoir (of être) + het deelwoord (ik heb gespeeld). |
| `fr_pc_avoir_etre` | *suis mangé*, *ai allé* | Aller en arriver krijgen être (je suis allé). De andere werkwoorden krijgen avoir. |
| `fr_pc_deelwoord` | *ai manger*, *ai mange* | Na avoir komt het deelwoord: bij -er wordt het -é (parler → parlé). |
| `fr_pc_onregelmatig` | *ai faisé*, *ai êté* | Dit werkwoord heeft een eigen deelwoord, niet op -é. Kijk in de tips. |
| `fr_pc_akkoord` | *elle est allé* (Moeilijk) | Bijna! Met être past het deelwoord zich aan: bij elle komt er een -e bij. |
| `fr_tijd_aller_plaats` | *Je vais à l'école* = toekomst | Na aller staat hier een plaats, geen werkwoord: dat is gewoon nu (ik ga naar school). |
| `fr_tijd_geen_deelwoord` | *J'ai un chien*, *Je suis en retard* = passé composé | Na avoir (of être) staat hier geen deelwoord: dat is gewoon nu (ik heb een hond). |
| `fr_tijd_kijk` | een andere verkeerde tijd, of de vorm in de verkeerde tijd (*va aller* bij de passé composé) | Kijk naar de werkwoorden: aller + infinitief = toekomst, avoir of être + deelwoord = passé composé. |
- Ook F3: `fr_accent`, `fr_ww_persoon`/`fr_ww_stil` (voor het eerste woord), `fr_ww_onregelmatig`.

**Spiekbrief:** DE NABIJE TOEKOMST (aller + infinitief, het rijtje van aller) · DE PASSÉ COMPOSÉ (avoir + deelwoord;
être bij aller en arriver; -er → -é; été, eu, fait) · WELKE TIJD? (de twee valkuilen).
**Leerstof:** dicht naast de vraag (het rijtje verklapt het), zoals in F3.

**Keuzes:**
- Alleen *aller* en *arriver* met être: de frequente uit de woordenlijst; *rester, partir, venir* zijn niet nodig.
- Geen wederkerende werkwoorden (*je me suis levé*): niet in de minimumdoelen van het 6de.
- *on* + être: *allé* en *allés* zijn beide juist.
- *Welke tijd?* noemt de tijden in het Nederlands met het Frans erbij: *nu (présent)*, *de nabije toekomst (futur
  proche)*, *de verleden tijd (passé composé)*.
- **Spelling 1990:** *diner* en *diné* (zonder î) zijn ook juist, zoals op school mag.
- **Een melding bij de verkeerde tijd:** typt het kind *va aller* bij de passé composé of *avons mangé* bij de nabije
  toekomst, dan zegt de melding welke tijd er gevraagd is (en niet "fout").
- **Het deelwoord zonder accent** (*cherche*) is "Bijna!" (`fr_accent`), niet de -er-regel.
- **De code-review** vond 5 echte fouten, alle opgelost: het typvak was te kort voor *allons travailler*; bij *Wat
  komt er na aller?* stond het juiste antwoord altijd op 1 (nu vast per zin geschud); *j'* in de zin verklapte avoir
  (nu neemt het gat je mee); het onderwerp mee typen in de stap van het eerste woord was fout zonder uitleg (nu
  juist); Welke tijd? herhaalde de foute tijd niet (de sleutel).
- *Avoir of être?* is meestal avoir (alleen aller en arriver krijgen être), zoals in het echte Frans: raden lukt dus
  vaak, maar de stap leert de regel en de melding zegt waarom.
- Een tweede lezer (reviewer-agent) keek de lijst na: de grammatica klopt; verwerkt: minder tijden bij zinnen die
  niet in elke tijd kloppen (*habiter*, *avoir un chat*, *porter des lunettes*), minder vreemde koppels (*Le prof va
  chez grand-mère*), *diner/diné*, en *chercher* niet bij *Welke tijd?*.

## Open vragen
1. **Dezelfde stappenhulp** als bij Werkwoordspelling (persoon → stam → uitgang)? **Aanbeveling:** ja; het kind kent
   die manier al.
2. **Welke onregelmatige werkwoorden?** **Aanbeveling:** alleen die uit de woordenlijst, met een veld "groep" in de
   lijst.

## Fasen
- [x] F3 · 0.68.0: de tegenwoordige tijd (5 onderwerpen)
- [x] F4 · 0.69.0: futur proche, passé composé, welke tijd?, omzetten
