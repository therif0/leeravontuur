# Frans: lidwoorden, zelfstandige en bijvoeglijke naamwoorden (mannelijk, vrouwelijk, meervoud)

**Status:** afgewerkt: gebouwd in F2 · 0.67.0 (therif0/leeravontuur#163). De markeerders aanduiden met de muis:
geparkeerd in therif0/leeravontuur#179.
**Vak › domein:** Frans (nieuw) · **Leerjaren:** L5–L6 · **Op.stap:** Frans › Inzicht in grammaticale structuren ›
Lidwoorden, zelfstandige naamwoorden en bijvoeglijke naamwoorden; Schrijven (markeerders voor vrouwelijk en meervoud)
· **Minimumdoelen:** 6-10.5.1, 6-10.7.2–10.7.3, 6-10.7.6

## Waarom
Het eerste grote grammaticablok van Op.stap, al in L5: **genus en getal**, de **bepaalde en onbepaalde** lidwoorden,
het **deelaanduidend** lidwoord (*du pain*), het **samengetrokken** lidwoord (*au, du*), het lidwoord **na een
hoeveelheid en een ontkenning** (*beaucoup de, pas de*), en de **overeenkomst** van het bijvoeglijk naamwoord
(*une petite maison*).

## Wat het kind moet kennen en kunnen
| Leerjaar | Kunnen |
|---|---|
| L5 | le, la, l', les; un, une, des; du, de la, de l', des; au, aux, du, des (à/de + le/les); de na een hoeveelheid (*beaucoup de*) en na een ontkenning (*pas de*); mannelijk/vrouwelijk en enkelvoud/meervoud bij zn en bn; overeenkomst lidwoord–zn en bn–zn; de markeerders (-e, -s) aanduiden en schrijven |
| L6 | idem, ook in langere zinnen en teksten |
| Termen (in het Nederlands) | lidwoord, zelfstandig naamwoord, bijvoeglijk naamwoord, enkelvoud, meervoud, mannelijk, vrouwelijk |

## Oefeningen (voorstel)
| Oefening | Voorbeeld |
|---|---|
| Le, la, l', les | ▢ *école* (l') · ▢ *enfants* (les) |
| Un, une, des | *J'ai ▢ sœur.* (une) |
| Du, de la, des | *Je mange ▢ pain.* (du) |
| Samentrekking | *Je vais à + le parc* → *au parc* |
| Na een ontkenning | *Je n'ai pas ▢ chien.* (de) |
| Overeenkomst | *une maison (petit)* → *une ▢ maison* (petite) |
| Duid de markeerders aan | *Les petites filles sont contentes.* (klik de -e's en -s'en) |

## Leerstof
| | mannelijk | vrouwelijk | meervoud |
|---|---|---|---|
| bepaald | le (l') | la (l') | les |
| onbepaald | un | une | des |
| deelaanduidend | du (de l') | de la (de l') | des |
- **à + le = au**, **à + les = aux**, **de + le = du**, **de + les = des**.
- **Na een ontkenning of een hoeveelheid: de** (*pas de pain, beaucoup de livres*).
- **Bijvoeglijk naamwoord:** vrouwelijk + e, meervoud + s (*petit, petite, petits, petites*).

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `fr_a_le` | *à le parc* | "à + le wordt au." |
| `fr_pas_du` | *Je n'ai pas du pain.* | "Na pas wordt het de: pas de pain." |
| `fr_bn_overeenkomst` | *une petit maison* | "Maison is vrouwelijk: petite." |

## Gekozen (Claude, autonoom, 13/12/2026; de ontwikkelaar kijkt na)
Een domein **Lidwoorden en naamwoorden** met 6 onderwerpen. Alles met woorden uit de woordenlijst (F1), met hun
lidwoord: nooit het geslacht van een onbekend woord raden. Kiezen (één klik, zoals in een schrift met ▢) en op
Moeilijk ook typen. Elke foute keuze heeft haar eigen denkfout.
| Onderwerp | Vraag | Leerjaren |
|---|---|---|
| Le, la, l' of les? | ▢ *école* (de school) → l' | begin 5de: le/la; 5de: + l', les |
| Un, une of des? | *Voici ▢ chien.* → un | begin 5de, 5de |
| Du, de la, des (en pas de) | *Je mange ▢ pain.* → du · *Je ne mange pas ▢ pain.* → de | 5de: du/de la/de l'/des; 6de: + pas de, beaucoup de |
| Au, aux, du, des | *Je vais ▢ cinéma.* → au · *Je reviens ▢ école.* → de l' | 5de, 6de |
| Petit of petite? | *une ▢ maison (petit)* → petite · *des chats ▢ (noir)* → noirs | 5de: -e, -s; 6de: + blanche, belle, beaux |
| À vélo, en été | *Je vais à l'école ▢ vélo.* → à · *▢ été, il fait chaud.* → En | 5de, 6de |
- **Denkfouten:** `fr_lidwoord` (le/la), `fr_lidwoord_l` (le/la voor een klinker), `fr_meervoud` (les/des of -s
  vergeten of te veel), `fr_onbepaald` (le waar un hoort), `fr_a_le` (à le → au), `fr_de_le` (de le → du),
  `fr_pas_du` (na pas: de), `fr_bn_vrouwelijk` (petit bij een vrouwelijk woord), `fr_bn_meervoud`.
- **Leerstof:** de tabel hierboven (bepaald, onbepaald, deelaanduidend), à + le = au …, pas de, -e en -s.
- **Niet nu:** de markeerders aanduiden met de muis (de woordmarkering van T4 kan het, maar eerst de rest; een issue).

## Open vragen
1. **Genus raden of kennen?** **Aanbeveling:** alleen woorden uit de woordenlijst, met hun lidwoord; nooit "raad het
   geslacht" bij onbekende woorden.

## Fasen
- [x] F2 · 0.67.0: de 5 onderwerpen hierboven (Le, la, un, une en Un, une, des werden één onderwerp), kaartjes uit de woordenlijst, nagekeken.
