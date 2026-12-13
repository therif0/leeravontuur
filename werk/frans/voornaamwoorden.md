# Frans: voornaamwoorden (je, moi, ce, mon, quel, le/la/les)

**Status:** gebouwd in F5 · 0.70.0 (13/12/2026, Claude autonoom; de vader kijkt na).
**Vak › domein:** Frans (nieuw) · **Leerjaren:** L5–L6 · **Op.stap:** Frans › Inzicht in grammaticale structuren ›
Voornaamwoorden · **Minimumdoel:** 6-10.7.6 (persoonlijke voornaamwoorden als onderwerp, beklemtoond, als lijdend
voorwerp 3de persoon; bijvoeglijk gebruikte aanwijzende, bezittelijke en vragende voornaamwoorden)

## Waarom
Na de lidwoorden en werkwoorden: de woordjes die bij een naamwoord of in de plaats ervan staan. Op.stap: L5
onderwerp (*je, tu, il*), beklemtoond (*moi, toi*), aanwijzend (*ce, cette, ces*), bezittelijk (*mon, ma, mes*),
vragend (*quel, quelle*); L6 het lijdend voorwerp in de 3de persoon (*je le vois*).

## Wat het kind moet kennen en kunnen
| Leerjaar | Kunnen |
|---|---|
| L5 | je, tu, il, elle, on, nous, vous, ils, elles; moi, toi, lui, elle, nous, vous, eux, elles; ce/cet, cette, ces; mon, ma, mes, ton, ta, tes, son, sa, ses, notre, nos, votre, vos, leur, leurs; quel, quelle, quels, quelles; het voornaamwoord laten overeenkomen met waar het naar verwijst |
| L6 | + le, la, l', les als lijdend voorwerp (*Je le mange.*) |

## Oefeningen (voorstel)
| Oefening | Voorbeeld |
|---|---|
| Onderwerp | *Marie et Sophie* → ▢ (elles) |
| Beklemtoond | *▢, je m'appelle Tom.* (Moi) |
| Bezittelijk | *(mijn) ▢ sœur* (ma) · *(zijn) ▢ maison* (sa) |
| Aanwijzend | *▢ livre* (ce) · *▢ école* (cette) |
| Vragend | *▢ heure est-il?* (Quelle) |
| Lijdend voorwerp (L6) | *Tu vois le chat? Oui, je ▢ vois.* (le) |

## Leerstof
- **Bezittelijk** volgt het **bezit**, niet de bezitter: *sa maison* = zijn óf haar huis (maison is vrouwelijk).
- **ce** voor mannelijk, **cet** voor een klinker (*cet ami*), **cette** vrouwelijk, **ces** meervoud.
- **Le/la/les** staan **voor** het werkwoord: *je le vois*.

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `fr_sa_son` | *son maison* voor "haar huis" | "Kijk naar maison: vrouwelijk, dus sa." |
| `fr_lv_plaats` | *je vois le* | "Le staat voor het werkwoord: je le vois." |

## Gekozen (Claude, autonoom, 13/12/2026; de vader kijkt na)

**Vooraf: wat is de beste ervaring voor een kind van 10–12?**
- Een voornaamwoord kiezen hangt af van **twee dingen**: over wie of wat het gaat (de persoon, het Nederlands) en het
  woord erna (mannelijk/vrouwelijk, enkelvoud/meervoud, een klinker). Het kind moet het geslacht **nooit raden**: het
  lidwoord staat tussen haakjes (*(la sœur)*; bij *l'* het onbepaalde: *(une école)*). Het geslacht zelf oefent het
  in Lidwoorden (F2); hier oefent het de regel.
- **De grote valkuilen** (Op.stap, leerkrachten): *sa maison* = zijn óf haar huis (het bezit beslist, niet de
  bezitter); *mon école* (ma wordt mon voor een klinker); *cet ami*; *la table → elle* (ook dingen zijn il of elle);
  *Léa et Lucas → ils* (een gemengde groep); *je le mange* (le vóór het werkwoord). Elke valkuil krijgt een eigen
  melding.
- Altijd **kiezen** met één klik (zoals F2): de vormen klinken vaak hetzelfde (*quel, quelle, quels, quelles*); het
  gaat om de regel, niet om het typen. Elke foute keuze heeft een eigen melding die het antwoord niet zegt.
- Het **Nederlands** staat erbij waar de keuze ervan afhangt (*(mijn zus)*, *(met hem)*, *(deze school)*).

**6 onderwerpen** (domein Voornaamwoorden, dat al in het menu stond; ids nieuw):
| Onderwerp | id | Voorbeeld | Niveaus |
|---|---|---|---|
| Il, elle, ils, elles | `frans.voornaamwoorden.onderwerp` | *Léa et Lucas jouent.* → ___ jouent. (ils) · *La voiture est rouge.* → ___ est rouge. (elle) | begin: mensen · 5de: + dingen, groepjes · 6de: + *Ma sœur et moi* → nous, *Toi et Léa* → vous |
| Moi, toi, lui | `frans.voornaamwoorden.beklemtoond` | *Je joue avec ___. (met hem)* → lui | begin: moi, toi · 5de: + lui, elle · 6de: + nous, vous, eux, elles |
| Mon, ma, mes | `frans.voornaamwoorden.bezittelijk` | *___ sœur (mijn zus; la sœur)* → ma | begin: mon, ma, mes · 5de: + ton/ta/tes, son/sa/ses, mon voor een klinker · 6de: + notre, votre, leur |
| Ce, cet, cette, ces | `frans.voornaamwoorden.aanwijzend` | *___ arbre (deze boom; un arbre)* → cet | begin: ce, cette · 5de: + ces, cet |
| Quel, quelle | `frans.voornaamwoorden.vragend` | *___ heure est-il?* → Quelle | 5de: quel, quelle (2 keuzes) · 6de: + quels, quelles (ook als foute keuze bij een woord in het enkelvoud) |
| Le, la, les | `frans.voornaamwoorden.lijdend` | *Tu manges la pomme? Oui, je ___ mange.* → la | 6de: le, la, l', les · Moeilijk: + waar staat het? (*je la mange*) |

**Denkfouten** (melding ≤ 2 regels, zegt het antwoord niet):
| Code | Het kind doet | Melding |
|---|---|---|
| `fr_vnw_ding` | *il* bij *la voiture* | Ook een ding is il of elle: kijk naar het lidwoord (le → il, la → elle). |
| `fr_vnw_gemengd` | *elles* bij *Léa et Lucas* | Is er één jongen (of één mannelijk woord) bij? Dan is het ils. |
| `fr_vnw_geslacht` | *il* bij *Léa* | Is het een jongen of een meisje? |
| `fr_vnw_getal` | *il* bij *Les chiens* | Is het één of zijn het er meer? |
| `fr_vnw_moi` | *je* in *avec ___* | Na avec, pour, chez of alleen: moi, toi, lui … (niet je, tu, il). |
| `fr_vnw_persoon` | *toi* bij *(met hem)* | Lees het Nederlands: over wie gaat het? |
| `fr_vnw_eux` | *ils* in *avec ___* | Na een voorzetsel wordt ils: eux. |
| `fr_bez_geslacht` | *ma* bij *(le vélo)* | Kijk naar het woord tussen haakjes: is het mannelijk of vrouwelijk? |
| `fr_sa_son` | *son* bij *haar maison* | Son en sa kijken naar het woord, niet naar de bezitter: sa maison = zijn én haar huis. |
| `fr_bez_klinker` | *ma école* | Voor een klinker of h wordt ma: mon (mon amie). |
| `fr_bez_getal` | *mon* bij *livres* | Is het één ding of zijn het er meer? |
| `fr_bez_persoon` | *ton* bij *(mijn)* | Lees het Nederlands: van wie is het? |
| `fr_ce_geslacht` | *cette* bij *(le livre)* | Kijk naar het lidwoord: mannelijk (ce) of vrouwelijk (cette)? |
| `fr_cet` | *ce arbre* | Voor een mannelijk woord met een klinker of h: cet. |
| `fr_cet_vrouwelijk` | *cet école* | Cet is alleen voor een mannelijk woord; vrouwelijk blijft cette. |
| `fr_ce_getal` | *ce* bij *livres* | Meervoud: ces (ook bij een vrouwelijk woord). |
| `fr_quel_geslacht` | *quel heure* | Quel past zich aan het woord aan: vrouwelijk krijgt -le (zoals cette). |
| `fr_quel_getal` | *quel* bij *livres* | Meervoud: een -s erbij. |
| `fr_lv_geslacht` | *le* bij *la pomme* | Le vervangt een mannelijk woord, la een vrouwelijk. |
| `fr_lv_klinker` | *le aime* | Voor een klinker of h wordt le en la: l'. |
| `fr_lv_getal` | *la* bij *les photos* | Meervoud: les. |
| `fr_lv_onderwerp` | *elle* bij *la pomme* | Elle is een onderwerp (wie het doet). Wat je eet of ziet: le, la, les. |
| `fr_lv_plaats` | *je mange la* | Le, la, les staan vóór het werkwoord: je le vois. |

**De lijsten** (`inhoud/frans/*.json`, gemaakt met een script uit de woordenlijst van F1, zoals F2): de woorden en
hun geslacht komen uit de woordenlijst; de zinnen bij Moi/toi, Quel en Le/la/les met de hand. Een tweede lezer
(reviewer-agent) kijkt alles na.

**Spiekbrief** per onderwerp: de tabel van de vormen (mon/ton/son … met man./vrouw./meerv. en "voor een klinker"),
ce/cet/cette/ces, quel/quelle/quels/quelles, moi/toi …, il/elle/ils/elles met de dingen, le/la/l'/les vóór het
werkwoord.

**Keuzes:**
- Het lidwoord tussen haakjes: het geslacht oefent F2; hier de regel.
- *on* niet bij Il, elle, ils, elles (*on* = *we*, zit in Werkwoorden).
- *lui/leur* als meewerkend voorwerp (*je lui parle*) niet: niet in de minimumdoelen.
- *Le, la, les* alleen in het 6de (minimumdoel L6); begin en 5de vallen terug op het 6de.
- *je, tu* niet apart: die zitten in elke werkwoordoefening van F3 en F4.
- Quel in het 5de heeft maar 2 keuzes (quel, quelle): quels en quelles zijn pas leerstof in het 6de. Vanaf het 6de
  krijgt elk kaartje 4 keuzes (de haak `voor_niveau` in `kern/kaartjes.py`).
- Bij zijn/haar toont de uitleg: "Zijn huis of haar huis: in het Frans allebei sa maison."

**Nagekeken door een tweede lezer** (reviewer-agent, 13/12) en verbeterd:
- foute keuzes met *j'* voor een werkwoord met een klinker (*je l'aime*, niet *je aime l'*);
- *ils* bij een gemengde groep heeft een eigen melding; *lui* ↔ *elle* = geslacht; *elles* in *pour ___* = gemengd;
- *chez lui*: "Je joue chez ___."; *Elle danse* vervangen door *C'est elle*; bij *nous aussi* de afleider *Eux*;
- de soort bij Moi, toi, lui volgt uit het antwoord (dus het juiste niveau);
- Vlaams Nederlands: de huistaken, het speeltje, het T-shirt, de appelsien; *voisin* in het meervoud;
- *île* weg (te moeilijk); ons/jullie/hun alleen bij dingen die je samen hebt; geen *mes* bij woorden zonder
  meervoud; geen aanwijzend bij familie (*cette mère*); *ce mois* in een echte zin; *ce pays* → *ce dessin animé*;
- Le, la, les: *ta robe*, *ton pull*, *tes lunettes*, *tes devoirs*; *aimer ton chien / ta grand-mère*.

**Code-review (medium, 13/12)** en verbeterd:
- Quel in het meervoud (*___ maisons?*) en Il/elle bij *l'* of *les* (*L'arbre*, *Les crayons*) toonden het geslacht
  niet: nu staat het erbij (*les maisons: vrouwelijk*, *(mannelijk)*); een test bewaakt het.
- De spiekbrieven van Mon, ma, mes (de rij zijn/haar) en Il, elle stonden scheef: nu in rechte kolommen.
- Bij mensen en groepen zonder *et* zei de uitleg niet waarom: nu "Les filles: meer dan één, alleen meisjes of
  vrouwen: elles."
- De melding bij een ding: "mannelijk (le, un) → il, vrouwelijk (la, une) → elle" (ook bruikbaar bij *l'*).

## Open vragen
1. **Samen met Lidwoorden** in één onderwerp "Woordjes bij het naamwoord"? **Gekozen:** nee, apart (een eigen
   domein met 6 onderwerpen): het onderwerp en de bezitter zijn een eigen denkstap.

## Fasen
- [x] F5 · 0.70.0: de 6 onderwerpen, de lijsten (553 kaartjes), de leerlijnen, de tests (`tests/test_f5_frans.py`).
