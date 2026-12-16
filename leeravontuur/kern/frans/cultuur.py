"""Frans › Cultuur (F8, 0.73; werk/afgewerkt/frans/cultuur.md). Zonder curses.

Drie onderwerpen uit één nagekeken lijst (inhoud/frans/cultuur.json), elk een meerkeuze in het Nederlands:
- Waar spreekt men Frans? (`cw`): Frankrijk, Zwitserland, Québec, Monaco, Afrika, la francophonie;
- België (`cb`): de drie landstalen, Brussel tweetalig, Wallonië, de Duitstalige Gemeenschap, Belgisch Frans
  (septante, le dîner, un GSM); wat de Fransen anders zeggen, komt erbij als weetje;
- Wist je dat? (`cv`): personen, plaatsen, eten en tradities uit België, Frankrijk en de Franstalige wereld.
Na elk antwoord, ook een juist, staat het weetje (`uitleg` van het kaartje): dat is het leuke en het leerrijke.

Frans in het Frans (#180, 0.99.11): elk kaartje heeft ook `vraag_fr`, `keuzes_fr` ({keuze: in het Frans}; een
keuze die er niet in staat, blijft zoals ze is: Lyon, Genève, Anvers) en `uitleg_fr`. Normaal: de vraag en de keuzes in
het Frans (`keuzes_fr_normaal: false` = daar de keuzes nog in het Nederlands), het weetje in het Nederlands. Moeilijk:
alles in het Frans. F4 toont het Nederlands.
"""

from . import taalniveau as T
from .kaartjes import FransKaartjes

DENKFOUTEN = {
    "cu_meer_talen": "kiest een land met meer dan één officiële taal",
    "cu_vlaams": "denkt dat Vlaams een aparte landstaal is",
    "cu_engels": "denkt dat Engels een officiële taal is in België",
    "cu_brussel": "denkt dat Brussel maar één taal heeft",
    "cu_vlaanderen": "zoekt het Frans in Vlaanderen",
    "cu_frankrijk": "kiest de vorm van Frankrijk in plaats van die van België",
    "cu_belgie": "kiest de vorm van België als de vraag over Frankrijk gaat",
    "cu_honderd": "verwart zeventig of negentig met zevenhonderd of negenhonderd",
    "cu_cijfers": "zegt een getal cijfer per cijfer",
}
TEKST = {
    "cu_meer_talen": "Daar spreken ze Frans, maar ook nog een andere officiële taal. Waar alleen Frans?",
    "cu_vlaams": "Vlaams is geen aparte landstaal: in Vlaanderen spreek je Nederlands, met Vlaamse woorden.",
    "cu_engels": "Engels hoor je veel, maar het is geen officiële taal in België.",
    "cu_brussel": "In Brussel staan de straatnaambordjes in twee talen. Welke?",
    "cu_vlaanderen": "In Vlaanderen spreken de mensen Nederlands. Het Franstalige deel ligt in het zuiden.",
    "cu_frankrijk": "Zo zeggen ze het in Frankrijk. In België zeg je het anders.",
    "cu_belgie": "Zo zeg je het in België. Een Fransman zegt het anders.",
    "cu_honderd": "Opgelet: cent = honderd. Sept cents = 700 en neuf cents = 900.",
    "cu_cijfers": "Een getal zeg je niet cijfer per cijfer: 99 is niet ‘negen-negen’.",
}
TEKST_FR = {
    "cu_meer_talen": "Là, on parle français, mais aussi une autre langue officielle. Où parle-t-on seulement "
                     "français?",
    "cu_vlaams": "Le flamand n'est pas une langue nationale à part: en Flandre, on parle néerlandais, avec des mots "
                 "flamands.",
    "cu_engels": "On entend souvent l'anglais, mais ce n'est pas une langue officielle en Belgique.",
    "cu_brussel": "À Bruxelles, les plaques de rue sont en deux langues. Lesquelles?",
    "cu_vlaanderen": "En Flandre, les gens parlent néerlandais. La partie francophone est au sud.",
    "cu_frankrijk": "C'est comme ça qu'on dit en France. En Belgique, on dit autrement.",
    "cu_belgie": "C'est comme ça qu'on dit en Belgique. Un Français dit autrement.",
    "cu_honderd": "Attention: cent = 100. Sept cents = 700 et neuf cents = 900.",
    "cu_cijfers": "On ne dit pas un nombre chiffre par chiffre: 99, ce n'est pas ‘neuf-neuf’.",
}
T.registreer(TEKST, TEKST_FR)


class _Cultuur(FransKaartjes):
    lijst_pad = "frans/cultuur.json"
    leerstof_tijdens_vraag = False   # de Leerstof noemt de landen en de talen: ze zou het antwoord verklappen
    denkfouten = DENKFOUTEN
    DENKFOUT_TEKST = TEKST
    soort = ""
    KOP = {"waar": "WAAR SPREEKT MEN FRANS?", "belgie": "BELGIË EN ZIJN TALEN", "weetje": "WIST JE DAT?"}
    SPIEKBRIEF = [
        ("Frans: de taal en de mensen", "accent"), ("", ""),
        ("WAAR SPREEKT MEN FRANS?", "accent"),
        ("  in Frankrijk, in België (Wallonië en Brussel),", ""),
        ("  in Zwitserland, Luxemburg en Monaco,", ""),
        ("  in Canada (Québec) en in veel landen van Afrika", ""),
        ("", ""),
        ("BELGIË EN ZIJN TALEN", "accent"),
        ("  drie landstalen: Nederlands, Frans en Duits", ""),
        ("  Vlaanderen: Nederlands · Wallonië: Frans", ""),
        ("  Brussel: Frans en Nederlands · Eupen: Duits", ""),
        ("  België: septante, nonante · Frankrijk: anders", ""),
        ("", ""),
        ("WIST JE DAT?", "accent"),
        ("  Lees bij elk antwoord het weetje: zo leer je", ""),
        ("  de Franstalige wereld kennen.", ""),
    ]

    def kaartjes(self, p):
        return [k for k in super().kaartjes(p) if k["soort"] == self.soort]

    def tips(self, v):
        return list(self.TIPS)

    def frans(self, k, v, taal):
        """De vraag in het Frans, met de keuzes in het Frans (op Normaal niet als keuzes_fr_normaal false is)."""
        if not k.get("vraag_fr"):
            return None
        if taal == T.NORMAAL and k.get("keuzes_fr_normaal") is False:
            return k["vraag_fr"]
        return {"tekst": k["vraag_fr"], **T.opties_in(v, k.get("keuzes_fr", {}))}

    def diagnose(self, v, getal):
        """Een Franse keuze is dezelfde denkfout als de Nederlandse (de lijst fout heeft de Nederlandse keuzes)."""
        terug = {fr: nl for nl, fr in self.k(v).get("keuzes_fr", {}).items()}
        return super().diagnose(v, terug.get(getal, getal))

    def uitleg(self, v):
        """Het weetje: op Moeilijk in het Frans (uitleg_fr), F4 toont het Nederlands."""
        k = self.k(v)
        return [T.tweetalig(k["uitleg"], k.get("uitleg_fr", ""))] if k.get("uitleg") else super().uitleg(v)

    def bij_juist(self, v, getal):
        """Het weetje, ook na een juist antwoord (bij een fout antwoord staat het in de uitleg)."""
        return self.uitleg(v)


class WaarFrans(_Cultuur):
    id = "frans.cultuur.waar"
    naam = "Waar spreekt men Frans?"
    omschrijving = "de Franstalige wereld: Frankrijk, Zwitserland, Québec, Afrika"
    prefix = "cw"
    soort = "waar"
    TIPS = ["Denk aan een kaart van Europa en van de wereld. Waar ligt dat land?",
            "Twijfel je tussen twee? Welk land of welke stad ken je van Franse namen?"]
    TIPS_FR = ["Pense à une carte de l'Europe et du monde. Où est ce pays?",
               "Tu hésites entre deux? Quel pays ou quelle ville connais-tu avec un nom français?"]


class Belgie(_Cultuur):
    id = "frans.cultuur.belgie"
    naam = "België"
    omschrijving = "de drie landstalen, Brussel en Wallonië, Belgisch Frans"
    prefix = "cb"
    soort = "belgie"
    TIPS = ["België heeft drie landstalen. Welke spreek je in het noorden, het zuiden en het oosten?",
            "Belgisch Frans is soms anders dan het Frans van Frankrijk (septante, le dîner)."]
    TIPS_FR = ["La Belgique a trois langues nationales. Laquelle parle-t-on au nord, au sud et à l'est?",
               "Le français de Belgique est parfois différent du français de France (septante, le dîner)."]


class WistJeDat(_Cultuur):
    id = "frans.cultuur.weetjes"
    naam = "Wist je dat?"
    omschrijving = "personen, plaatsen, eten en feesten uit België, Frankrijk en de Franstalige wereld"
    prefix = "cv"
    soort = "weetje"
    TIPS = ["Lees de vraag rustig. Heb je dat al eens gezien of gehoord (een strip, de tv, op reis)?",
            "Weet je het niet? Kies wat je het best lijkt: na je antwoord leer je het weetje."]
    TIPS_FR = ["Lis la question calmement. Tu l'as déjà vu ou entendu (une BD, la télé, en voyage)?",
               "Tu ne sais pas? Choisis ce qui te semble le mieux: après ta réponse, tu apprends quelque chose de "
               "nouveau."]


WAAR, BELGIE, WEETJES = WaarFrans(), Belgie(), WistJeDat()
ONDERWERPEN = (WAAR, BELGIE, WEETJES)
for _o in ONDERWERPEN:   # de tips in het Frans (op Moeilijk; taalniveau.toon)
    T.registreer(dict(enumerate(_o.TIPS)), dict(enumerate(_o.TIPS_FR)))
