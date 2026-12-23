# Frans: onze woorden naast de officiële woordenlijst

**Status:** afgewerkt in 1.36.0 (23/12/2026), volgens de 5 aanbevelingen hieronder; de 3 fasen in één versie. Issue: therif0/leeravontuur#161.
**Bron:** Bijlage 1 – Woordenlijst (Katholiek Onderwijs Vlaanderen, 23/2/2026). Alleen gebruikt om te vergelijken; het document zelf komt niet in de repo.

## Waarom
De lijst is een **minimumdoel**: op het einde van het 6de kan een kind deze woorden actief en in een zin gebruiken. *Woordenschat* (380 woorden) is
in F1 gemaakt zonder die lijst.

## Wat we vonden
Vergeleken met een script en daarna zelf nagekeken. De lijst heeft ongeveer 670 regels (sommige woorden staan er twee keer in).

| | Aantal regels | Wat |
|---|---|---|
| In *Woordenschat* | ongeveer 300 | lidwoord en vertaling kloppen overal |
| Ergens anders in Frans | ongeveer 270 | een deel wordt echt geoefend (getallen, *être, avoir, aller, faire*, voornaamwoorden, vraagwoorden), een deel staat alleen in een tekst of zin |
| Nergens | ongeveer 110 | zie A |
| Van ons, niet in de lijst | 105 van de 380 | zie C |

Het leerjaar kunnen we niet nakijken: de lijst zegt alleen "einde 6de".

### A. Staat nergens in het programma
- **Mensen:** *un fils, une dame, mademoiselle, un copain, une copine, un directeur, une directrice, un agent (de police)*
- **Gegevens:** *un numéro (de téléphone), un e-mail, une avenue, avoir … ans, avoir les cheveux / les yeux …, un cheveu*
- **Gevoel en mening:** *malheureux, amoureux, chouette, formidable, intéressant, avoir envie de*
- **Huis:** *un étage, un living, un banc*
- **Dagelijks:** *se laver, s'habiller, prendre une douche, mettre la table*
- **Tijd:** *une date, une seconde, le nouvel an, les vacances de Noël / de Pâques, enfin*
- **Hoeveel:** *assez (de), un litre, demi, trente-et-un, deux-cents, deux-mille*
- **Kleuren:** *mauve, roux*
- **Werkwoorden:** *vouloir, pouvoir, finir, continuer, passer, (s')arrêter, entendre, attendre, sortir, entrer, fermer, neiger, connaitre, penser (à),
  s'amuser, surfer, chatter, faire attention (à)*
- **Vrije tijd:** *la gym, une balle, un ballon de foot, faire du sport, un CD, un DVD, l'Internet*
- **Op weg:** *un autobus, une moto, un carrefour, un rond-point, des feux, une sortie, on y va*
- **Winkel:** *faire des courses, la caisse, un centime, une botte*
- **Eten:** *une tasse, un restaurant, un champignon, un kiwi, la charcuterie, des spaghettis, un jus de fruits, le vin, une bière*
- **Zinnetjes:** *excusez-moi, d'accord, merci bien, bonne chance, joyeux Noël, à table, c'est bon, passe-moi …, allo, un appareil, une faute*
- **Kleine woorden:** *ne … personne, ne … rien, quel! quelle!*

### B. Staat alleen in een tekst of een zin, niet als woord om te leren
- **Zelfstandige naamwoorden:** *une personne, une chose, un coin, un mètre, un kilomètre, une minute, une journée, un kilo, un gramme, un téléphone, un GSM,
  un portable, un mobile, une place, une douche, un fauteuil, une radio, la nature, un bois, un coq, le travail, le basket, le tennis, un match, une promenade, un piano, une
  chanson, un film, un voyage, une valise, une photo, une entrée, un métro, un feu, la santé, un supermarché, un prix, l'argent, une carte, un vêtement,
  un jean, un pyjama, un menu, une baguette, un croissant, la mayonnaise, une pizza, une sauce, un dessert, un coca, une limonade, un café, un docteur,
  un médicament, un hôpital, un texte, un message, une histoire, un parapluie, l'anglais*
- **Bijvoeglijke naamwoorden:** *court, long, blond, joli, fort, mauvais, méchant, heureux, ouvert, fermé, même, dernier*
- **Werkwoorden:** *montrer, voir, dormir, gagner, partir, tomber, venir, rester, rentrer, trouver, donner, prendre, mettre, vendre, payer, téléphoner, savoir,
  dire, raconter, demander, commencer, devoir, il faut, avoir peur de*
- **Plaats, tijd en verbinden:** *derrière, contre, entre, à côté de, près de, loin de, là, ici, d'abord, puis, pendant, jusqu'à, déjà, presque, tout de
  suite, peut-être, quelques, tout le monde, sans, donc, moins, mieux*

### C. Van ons, maar niet in de lijst (105)
Vooral dieren (*l'ours, le singe, la tortue*), school (*la trousse, la règle, le cartable*), huis (*le toit, la cave*) en natuur (*la lune, le nuage*).
De lijst waarschuwt: veel extra woorden maken van Frans "woordjes leren".

### D. De spelling
De lijst volgt de spelling van 1990: *aout, diner, plait, connaitre*. Bij *Woordenschat* werd dat fout gerekend. **Opgelost in 1.35.1:** beide spellingen zijn
overal juist. Sinds 1.36.0 tonen wij ook de nieuwe (vraag 4).

## Vragen (de ontwikkelaar volgde de 5 aanbevelingen, 23/12)
1. **Alles uit A en B toevoegen?** *Aanbeveling: ja.* Het is het minimumdoel. Samen ongeveer 220 woorden, elk met een zin en nagekeken.
   *Le vin* en *une bière* ook: ze staan in de lijst.
2. **Welk leerjaar?** *Aanbeveling:* gewone dingen en zinnetjes in het 5de, werkwoorden en kleine woorden in het 6de.
3. **Wat met de 105 woorden van ons?** *Aanbeveling:* houden (de ids zijn bewaard), maar pas aan de beurt als de woorden van de lijst goed gaan.
4. **Welke spelling tonen we?** *Aanbeveling:* die van de lijst (*aout, diner*), zoals de school ze leert. De oude blijft juist.
5. **Waar komen ze?** *Aanbeveling:* in de 8 thema's die er zijn. Een nieuw thema *Kleine woorden* kan niet: het menu heeft al 10 items, het maximum. Woorden van
   tijd gaan bij *De dag, de week en het jaar*, woorden van plaats en verbinden bij *Vrije tijd en op weg* en *Op school*.

## Wat er gebouwd is
240 woorden erbij (samen 620), 95 van onze eigen woorden kregen `"extra"`. De keuzes die hier niet staan, staan in de pull request.

## Fasen
1. **Spelling en 5de leerjaar:** vraag 4, en de dingen en zinnetjes uit A en B.
2. **6de leerjaar:** werkwoorden, bijvoeglijke naamwoorden en de kleine woorden (plaats, tijd en verbinden).
3. **Volgorde:** eerst de woorden van de lijst, dan die van ons.
Elke fase met een test die bewaakt dat elk woord van de lijst geoefend kan worden (een eigen lijstje met woorden in `tests/`, niet het document).
