# Hoofdletters en leestekens

**Status:** afgewerkt: gebouwd in T4 · 0.58.0 (therif0/leeravontuur#140). Uit het leerplan Op.stap; de keuzes staan in
`docs/taal.md` en op [de kaart van Taal](../../taal/README.md).
**Vak › domein:** Taal › Spelling (grijs) · **Leerjaren:** L1–L6 · **Op.stap:** Schrijven › Correct schrijven › woorden
met een hoofdletter; zinnen en teksten schrijven (interpunctie); Taalsysteem › Spelling (leestekens) ·
**Minimumdoelen:** 4-1.2.5 en 4-1.4.8 (hoofdletters; punt, vraagteken, uitroepteken, komma, dubbele punt), 6-1.2.4
en 6-1.4.5 (aanhalingstekens, haakjes, trema, koppelteken, apostrof, accent)

## Waarom
Elk jaar komt er een groep hoofdletters en een paar leestekens bij. In de app gebruikt Werkwoordspelling al zinnen;
een oefening op hoofdletters en leestekens ontbreekt.

## Wat het kind moet kennen en kunnen
| Leerjaar | Hoofdletters | Leestekens |
|---|---|---|
| L1 | – | punt, vraagteken, uitroepteken, spatie: wat ze doen |
| L2 | eerste woord van de zin, namen van personen, bekende plaatsen | komma, dubbele punt |
| L3 | aardrijkskundige namen, feestdagen | (in zinnen en teksten) |
| L4 | titels van boeken en films, talen en taalvariëteiten (*het Frans, het West-Vlaams*) | – |
| L5 | afleidingen van aardrijkskundige namen (*Belgisch, Fransen*), windstreken (*het Noorden* als gebied), historische gebeurtenissen (*de Tweede Wereldoorlog*) | aanhalingstekens, haakjes, apostrof, accent; komma en dubbele punt in samengestelde zinnen |
| L6 | bedrijven, gebouwen, merken (*het Atomium, een Volvo*) | trema, koppelteken, afkortingen |

## Oefeningen (voorstel)
| Oefening | Voorbeeld |
|---|---|
| Zet de hoofdletters | *op vrijdag gaan lisa en ik naar antwerpen.* (klik de letters aan) |
| Welk leesteken? | *Kom je morgen ▢* (? · . · !) |
| Zet de komma's | *Ik koop appels peren en bananen.* |
| Aanhalingstekens | *Mama zei ▢ Ruim je kamer op ▢* |
| Foutenjager | 3 fouten in een zin |

## Leerstof
- **Hoofdletter:** begin van de zin, namen (personen, plaatsen, landen, straten, feestdagen, boeken, merken),
  afleidingen van landen (*Belgisch, Fransen*), historische gebeurtenissen.
- **Geen hoofdletter:** dagen en maanden (*maandag, mei*), windrichtingen als richting (*naar het noorden*).
- **Komma** tussen dingen in een opsomming (niet voor *en*), en tussen 2 zinnen. **Dubbele punt** voor een opsomming
  of iemands woorden.

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `hl_dag_maand` | *Maandag, Mei* | "Dagen en maanden schrijf je klein." |
| `hl_afleiding` | *belgische* | "Een afleiding van een land krijgt een hoofdletter: Belgische." |
| `lt_komma_en` | *appels, peren, en bananen* | "Voor *en* staat in een opsomming geen komma." |

## Gekozen
- (de ontwikkelaar 12/12/2026) hoofdletters = de woorden aanduiden (←→ en Spatie, of een klik); het leesteken kiezen; de foutenjager.

## Open vragen
1. **De voorbeelden in de L5-rij** moeten nagekeken worden tegen de Woordenlijst (windstreken: *het Noorden* als
   gebied, *het noorden* als richting). **Aanbeveling:** de ontwikkelaar of Claude kijkt elk voorbeeld na voor het bouwen.
2. **Invoer:** letters aanklikken om er een hoofdletter van te maken (zoals woorden aanduiden in Zinsdelen).
   **Aanbeveling:** ja, het invoer-object van Zinsdelen hergebruiken.

## Fasen
Pas als alles gekozen is.
