"""Vult de automatische stukken van de handleiding in (docs/handleiding/**/*.md).

Een automatisch stuk staat tussen twee markeringen; de tekst ertussen wordt telkens opnieuw gemaakt:
    <!-- auto:leerlijn wiskunde.breuken.herkennen -->   wat er per leerjaar aan bod komt (uit de leerlijn)
    <!-- auto:denkfouten wiskunde.breuken.herkennen --> de denkfouten die het programma herkent
    <!-- auto:spiekbrief wiskunde.breuken.herkennen --> de spiekbrief zoals in het programma
    <!-- auto:argumenten -->                            alle startargumenten
    <!-- /auto -->

Gebruik:
    python3 docs/tools/handleiding.py               bijwerken
    python3 docs/tools/handleiding.py --controleer  alleen controleren (geeft 1 als iets niet bijgewerkt is)
"""

import re
import sys
from pathlib import Path

WORTEL = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(WORTEL))
MAP = WORTEL / "docs" / "handleiding"

from leeravontuur.__main__ import maak_parser  # noqa: E402
from leeravontuur.kern import catalogus, leerjaren, leerlijnen  # noqa: E402,F401  (catalogus: alle onderwerpen laden)
from leeravontuur.kern.onderwerp import ONDERWERPEN  # noqa: E402
from leeravontuur.kern.wiskunde import eenheden as E  # noqa: E402
from leeravontuur.kern.wiskunde.getallen import NAAM as PLAATSNAAM  # noqa: E402

# ---- leesbare namen ----------------------------------------------------------------------------------------

PARAMETERS = {  # parameter → wat het betekent (vaardigheid.parameter gaat voor)
    "soorten": "soorten vragen",
    "relaties": "getallenrelaties met (stuk, stuk, tot)",
    "lezen_typen": "een getal in woorden typen",
    "foutenjager": "deel Foutenjager-vragen",
    "kaal": "zonder verhaal",
    "zonder_verhaal": "deel vragen zonder verhaal",
    "grootte_jaar": "grootteorde: vragen tot het leerjaar",
    "stippen": "aantal schatten: stippen (van, tot)",
    "figuren": "figuurpatronen",
    "schuif_twee": "verschuiven: ook schuin (naar rechts én naar onder)",
    "tafels": "tafels",
    "max_factor": "tafel tot",
    "delen": "ook deeltafels",
    "veelvoud": "ook met tientallen (7 × 80)",
    "negatief": "ook negatieve getallen",
    "max": "getallen tot",
    "wiskunde.hoofdrekenen.plusmin.max": "som en verschil: getallen tot",
    "sommen": "getallen in de sommen",
    "decimalen": "hoogstens cijfers na de komma",
    "machten": "× en : met",
    "max_cijfers": "hoogstens cijfers",
    "plaatsen": "afronden op",
    "delers": "deelbaar door",
    "cijfers": "hoogstens cijfers",
    "cijfers_a": "cijfers van het eerste getal",
    "cijfers_b": "cijfers van het tweede getal",
    "termen": "hoogstens getallen onder elkaar",
    "deler_cijfers": "cijfers van de deler",
    "rest": "ook met een rest",
    "noemers": "noemers",
    "muur": "stukken op de breukenmuur",
    "beide": "soms beide balken snijden",
    "noemer_max": "noemers tot",
    "factor_max": "vermenigvuldigen met hoogstens",
    "kgv": "gelijknamig maken met het kgv",
    "vereenvoudigd": "uitkomst vereenvoudigen",
    "stambreuk": "alleen stambreuken (1/n)",
    "vijfvouden": "alleen vijfvouden",
    "procenten": "procenten",
    "wiskunde.eenheden.omzetten.soorten": "soorten eenheden",
    "max_stap": "komma hoogstens zoveel eenheden verschuiven",
    "wiskunde.hoofdrekenen.splitsen.groot": "× met getallen tot",
    "deler_max": "delen door hoogstens",
    "deeltal_max": "delen: getallen tot",
    "compenseer": "compenseren met",
    "wiskunde.hoofdrekenen.splitsen.komma": "ook kommagetallen (2,4 × 6)",
    "wiskunde.eenheden.omzetten.cijfers": "cijfers in het getal (van–tot)",
    "dec_getal": "cijfers na de komma in de vraag",
    "dec_antw": "cijfers na de komma in het antwoord",
    "max_getal": "getal in de vraag kleiner dan",
    "max_antw": "antwoord kleiner dan",
    "stap": "minuten in stappen van",
    "omrekenen": "omrekenen tussen",
    "max_duur": "tijdsduur hoogstens (minuten)",
    "max_cent": "bedragen tot (cent)",
    "tijden": "tijden (minuten)",
    "vormen": "figuren",
    "rijen": "rijen",
    "kolommen": "kolommen",
    "wiskunde.meetkunde.rooster.rijen": "rooster: rijen",
    "wiskunde.meetkunde.rooster.kolommen": "rooster: kolommen",
    "wiskunde.meetkunde.coordinaten.kolommen": "schatkaart: kolommen",
    "wiskunde.meetkunde.coordinaten.rijen": "schatkaart: rijen",
    "assen": "assenstelsel van −n tot n",
    "wiskunde.meetkunde.formules.max": "afmetingen tot (cm)",
    "komma": "ook afmetingen met ,5",
    "hoeken": "soorten hoeken",
    "schalen": "schalen",
    "wiskunde.vraagstukken.oplossen.structuren": "soorten vraagstukken",
    "wiskunde.vraagstukken.oplossen.max": "getallen tot",
    "factor": "groepjes, stuks of keer: hoogstens",
    "geld": "prijzen in stappen van (€)",
    "gram": "gewichten in stappen van (g)",
    "wiskunde.vraagstukken.oplossen.procenten": "procent korting",
    "overbodig": "kans op een overbodig gegeven",
    "wiskunde.eenheden.klok.stap": "minuten (lezen) in stappen van",
    "wiskunde.eenheden.klok.max_duur": "later/vroeger: hoogstens (minuten)",
    "middernacht": "ook over middernacht",
    "fouten": "soorten klad",
    "wiskunde.vraagstukken.speurneus.structuren": "soorten vraagstukken",
    "wiskunde.vraagstukken.schatten.structuren": "soorten vraagstukken",
    "wiskunde.vraagstukken.speurneus.max": "getallen tot",
    "wiskunde.vraagstukken.schatten.max": "getallen tot",
    "wiskunde.vraagstukken.speurneus.procenten": "procent korting",
    "wiskunde.vraagstukken.schatten.procenten": "procent korting",
    "intro": "kans op een inleidende zin",
    # Taal (PDCA 3): "taal.x" geldt voor elk Taal-onderwerp, "taal.spelling.x" voor elk onderwerp van Spelling …
    "taal.max_leerjaar": "woorden en zinnen tot leerjaar",
    "taal.stap_voor_stap": "stap voor stap",
    "taal.spelling.vormen": "soorten vragen",
    "taal.spelling.foutenjager_op_tien": "foutenjagers op 10 vragen",
    "taal.tijden": "tijden",
    "taal.max_woorden": "hoogstens zoveel woorden",
    "taal.min_woorden": "minstens zoveel woorden",
    "taal.zinsbouw": "zinsbouw",
    "taal.zonder_lv": "ook zinnen zonder lv",
    "taal.nagekeken": "ook nagekeken zinnen van leerjaar",
    "taal.nagekeken_op_tien": "nagekeken zinnen op 10",
    "taal.twee_pv": "zinnen met twee pv's",
    "taal.twee_op_tien": "zinnen met twee pv's op 10",
    "taal.zinsontleding.delen": "zinsdelen",
    "taal.zinsontleding.verdelen": "eerst de zin in zinsdelen verdelen",
    "taal.zinsontleding.bouwen.ordenen": "zinnen om te ordenen",
    "taal.werkwoordspelling.niveaus": "werkwoorden van niveau",
    "taal.werkwoordspelling.stammen": "stammen",
    "taal.werkwoordspelling.personen": "personen",
    "taal.werkwoordspelling.patronen": "zinnen",
    "taal.werkwoordspelling.onregelmatig": "ook zijn, hebben, kunnen …",
    "taal.werkwoordspelling.homofoon": "ook pv en voltooid deelwoord die hetzelfde klinken",
    "taal.werkwoordspelling.sterk": "sterke werkwoorden van niveau",
    "taal.werkwoordspelling.zonder_ge": "ook werkwoorden zonder ge- (verteld)",
    "taal.lezen.leerjaren": "teksten van leerjaar",
    "taal.woordenschat.woordenboek.gelijk": "zoveel gelijke beginletters",
    # Frans (PDCA 4): de niveaus heten zoals in "Hoe moeilijk?" (begin Frans, 5de leerjaar …)
    "frans.max_leerjaar": "woorden en zinnen tot",
    "frans.vormen": "soorten vragen",
    "frans.werkwoorden": "werkwoorden",
    "frans.stap_voor_stap": "stap voor stap",
    "frans.werkwoorden.omzetten.van": "omzetten van",
    "frans.werkwoorden.omzetten.naar": "omzetten naar",
    "frans.akkoord_streng": "het akkoord na être telt mee (elle est allée)",
    "frans.werkwoorden.tabel.gegeven": "vormen al ingevuld in de tabel",
    "frans.werkwoorden.welke_tijd.tijden": "tijden",
    "frans.woordenschat.getallen.tot": "getallen tot",
    "frans.woordenschat.getallen.ook": "en ook al",
    "frans.woordenschat.getallen.nieuw_vanaf": "vaker gevraagd: boven",
    "frans.uit_het_hoofd.stap": "wat er wegvalt",
    "frans.lezen.teksten.leerjaren": "teksten van",
}

SOORTEN = {  # de interne namen van soorten vragen → leesbaar
    # 0.54
    "maal_raster": "breuk × breuk op het rooster", "maken": "zelf een staafdiagram maken",
    "figuur": "figuurpatroon (figuur 4 kleuren)", "verschuiven": "verschuiven", "experiment": "kans-simulatie (turven)",
    "toren": "toren", "hoek": "hoek", "trap": "trap", "vierkant": "vierkant",
    # 0.53
    "stap": "3 T vóór of na een getal", "dubbel": "het dubbel", "helft": "de helft", "voud": "drievoud tot tienvoud",
    "van_helft": "… is de helft van …", "van_voud": "… is het drievoud van …",
    "relatie": "getallenrelatie (7 500 is … keer 2 500)", "spin": "de spin (één getal, 4 omschrijvingen)",
    "aanzicht_rechts": "aanzicht van rechts",
    "wiskunde.vraagstukken.schatten.grootte": "grootteorde",
    "wiskunde.vraagstukken.schatten.aantal": "aantal stippen schatten",
    "wiskunde.vraagstukken.schatten.bewerking": "een bewerking schatten",
    "wiskunde.vraagstukken.schatten.genoeg": "genoeg geld?",
    # hoofdrekenen, getallen
    "maal_splitsen": "× met splitsen (14 × 7)", "deel_splitsen": ": met splitsen (91 : 7)",
    "maal_compenseren": "× met compenseren (99 × 6)",
    "deelbaar": "deelbaar door …?", "delers": "alle delers", "ggd": "ggd", "kgv": "kgv", "priem": "priemgetal?",
    "aflezen": "aflezen", "aanduiden": "aanduiden", "sprong": "sprongen", "temperatuur": "thermometer",
    # breuken
    "arceren": "arceren", "aanvullen": "aanvullen (3/4 = ?/8)", "balk": "op de breukbalk",
    "muur": "de breukenmuur", "snijden": "een balk snijden", "som": "snijden om op te tellen of af te trekken",
    "waarom": "waarom?",
    "vereenvoudigen": "vereenvoudigen", "gelijknamig": "gelijknamig", "ongelijknamig": "ongelijknamig",
    "gelijke_teller": "gelijke teller", "gemengd": "gemengde getallen", "negatief": "met negatieve uitkomst",
    "van": "breuk van een getal", "maal_nat": "breuk × getal", "deel_nat": "breuk : getal",
    "maal_breuk": "breuk × breuk", "deel_breuk": "breuk : breuk", "naar_breuk": "kommagetal → breuk",
    "naar_komma": "breuk → kommagetal",
    # procenten
    "kleuren": "kleuren", "kleuren_breuk": "breuk kleuren", "breuk_naar_procent": "breuk → %",
    "komma_naar_procent": "kommagetal → %", "procent_naar_breuk": "% → breuk", "procent_naar_komma": "% → kommagetal",
    "welk_procent": "hoeveel %?", "korting": "korting", "btw": "btw", "stijging": "stijging", "daling": "daling",
    # eenheden
    "massa": "massa", "lengte": "lengte", "inhoud": "inhoud", "oppervlakte": "oppervlakte", "volume": "volume",
    # tijd, geld, snelheid
    "omrekenen": "omrekenen (u, min, s …)", "gemengd_naar": "2 u 15 min = ? min", "naar_gemengd": "135 min = ? u ? min",
    "duur": "tijdsduur", "eindtijd": "aankomstuur", "euro_naar_cent": "euro → cent", "cent_naar_euro": "cent → euro",
    "wisselgeld": "wisselgeld", "samen": "samen betalen", "afstand": "afstand", "tijd": "tijd", "snelheid": "snelheid",
    "omzetten": "km/u ↔ m/s",
    # meetkunde
    "omtrek": "omtrek", "rechthoek": "rechthoek", "L": "L-vorm", "trap": "trap", "driehoek": "driehoek",
    "rechthoek_opp": "opp. rechthoek", "rechthoek_omtrek": "omtrek rechthoek", "vierkant_opp": "opp. vierkant",
    "vierkant_omtrek": "omtrek vierkant", "driehoek_opp": "opp. driehoek", "parallellogram_opp": "opp. parallellogram",
    "trapezium_opp": "opp. trapezium", "cirkel_omtrek": "omtrek cirkel", "cirkel_opp": "opp. cirkel",
    "balk_volume": "volume balk", "kubus_volume": "volume kubus", "ruit_opp": "opp. ruit",
    "veelhoek_omtrek": "omtrek regelmatige veelhoek", "formule_woorden": "de formule in woorden",
    "balk_opp": "opp. balk", "kubus_opp": "opp. kubus", "cilinder_volume": "volume cilinder",
    "nat_deel": "getal : breuk", "welke_manier": "welke manier?", "voor_na": "net voor of na",
    "maal_handig": "handig vermenigvuldigen", "assen_route": "route in het assenstelsel", "tekening": "bij een tekening",
    "graden": "bij een aantal graden", "nevenhoek": "nevenhoeken", "assen_aflezen": "assenstelsel: aflezen",
    "assen_aanduiden": "assenstelsel: aanduiden", "naar_echt": "kaart → echt", "naar_kaart": "echt → kaart",
    "schaal_zoeken": "de schaal zoeken",
    # vraagstukken (structuur/variant)
    "samen/samen": "samen (+)", "samen/deel": "het ontbrekende deel (−)",
    "samen/rest": "wat overblijft na twee delen (+ −)", "verschil/meer": "hoeveel meer? (−)",
    "verschil/erbij": "zoveel meer: hoeveel? (+)", "verschil/minder": "'minder dan' maar optellen (valkuil)",
    "groepen/totaal": "groepjes: hoeveel in totaal? (×)", "groepen/per": "eerlijk verdelen (:)",
    "groepen/aantal": "hoeveel groepjes? (:)", "rest/volle": "hoeveel volle? (: met rest)",
    "rest/over": "wat blijft er over? (de rest)", "rest/nodig": "hoeveel nodig? (naar boven afronden)",
    "samen_delen/gewoon": "samen en dan verdelen (+ :)", "wisselgeld/een": "wisselgeld (−)",
    "wisselgeld/meer": "wisselgeld bij meer stuks (× −)", "twee_soorten/gewoon": "twee soorten kopen (× × +)",
    "twee_soorten/wissel": "twee soorten en wisselgeld (4 stappen)", "per_kg/gewoon": "prijs per kg (omzetten, ×)",
    "per_kg/wissel": "prijs per kg en wisselgeld (3 stappen)", "korting/gewoon": "prijs met korting (% −)",
    "korting/alleen": "hoeveel korting? (%)", "sparen/gewoon": "sparen: hoeveel weken? (− : naar boven)",
    "recept/gewoon": "recept voor meer of minder personen (: ×)", "breuk_van/gewoon": "een breuk van een aantal (: ×)",
    "breuk_van/niet": "het andere deel (: × −)", "omtrek/gewoon": "omtrek: een hek rondom (+ ×)",
    "omtrek/prijs": "omtrek en prijs (+ × ×)",
    "gemiddelde/drie": "gemiddelde van 3 (+ :)", "gemiddelde/vier": "gemiddelde van 4 (+ :)",
    "snelheid/afstand": "snelheid: hoe ver? (×)", "snelheid/tijd": "snelheid: hoe lang? (:)",
    "snelheid/minuten": "snelheid met minuten (omzetten, ×)", "tegels/tegels": "tegels: oppervlakte (× ×)",
    "tegels/prijs": "tegels: prijs per m² (× ×)", "schaal/echt": "schaal: kaart → echt (×, omzetten)",
    "lint/stukken": "in stukken knippen (omzetten, :)", "lint/over": "wat blijft er over? (omzetten, rest)",
    "per_stuk/een": "de prijs van één (:)", "per_stuk/drie": "regel van drie (: ×)",
    "alles_juist": "alles juist", "rekenfout": "met een rekenfout", "denkfout": "met een denkfout",
    "ongeveer": "ongeveer hoeveel?", "kan": "kan dat kloppen?",
    "tijdsduur/duur": "tijdsduur: hoe lang? (−)", "tijdsduur/eind": "aankomstuur (+)",
    "tijdsduur/begin": "vertrekuur: terugtellen (−)", "tijdsduur/twee": "aankomstuur in 2 stukken (+ +)",
    # de klok
    "lezen": "de wijzerklok lezen", "woorden_naar": "woorden → cijfers", "naar_woorden": "cijfers → woorden",
    "zetten": "de wijzers zetten", "24uur": "24 uur", "later": "later", "vroeger": "vroeger",
    # waar dezelfde naam iets anders betekent (vaardigheid.soort gaat voor)
    "wiskunde.procenten.van.van": "procent van een getal",
    "wiskunde.meetkunde.hoeken.driehoek": "de derde hoek van een driehoek",
    "wiskunde.meetkunde.hoeken.vergelijk": "hoeken vergelijken",
    "wiskunde.data.grafieken.staaf": "staafdiagram", "wiskunde.data.grafieken.tabel": "tabel",
    "wiskunde.data.grafieken.lijn": "lijndiagram", "wiskunde.data.kans.zeker": "zeker, mogelijk of onmogelijk",
    "wiskunde.data.kans.vergelijk": "de grootste kans", "wiskunde.data.kans.breuk": "de kans als breuk",
    "wiskunde.data.logica.venn": "Venndiagram", "wiskunde.data.logica.buitenbeentje": "welk getal hoort er niet bij?",
    "wiskunde.meetkunde.spiegelen.spiegel_v": "spiegelen (verticale as)",
    "wiskunde.meetkunde.spiegelen.spiegel_h": "spiegelen (horizontale as)",
    "wiskunde.meetkunde.spiegelen.symmetrisch": "symmetrisch?", "wiskunde.meetkunde.spiegelen.assen": "symmetrieassen",
    "wiskunde.meetkunde.figuren.benoemen": "welke figuur?", "wiskunde.meetkunde.figuren.ruimte": "ruimtefiguren",
    "wiskunde.meetkunde.figuren.wie": "wie ben ik?", "wiskunde.meetkunde.figuren.lijnen": "evenwijdig of loodrecht",
    "wiskunde.meten.echt.referentie": "hoe groot is het?", "wiskunde.meten.echt.eenheid_kiezen": "de eenheid kiezen",
    "wiskunde.meten.echt.bruto_netto": "bruto, netto en tarra",
    "wiskunde.vraagstukken.verhoudingen.tabel": "verhoudingstabel",
    "wiskunde.vraagstukken.verhoudingen.regel_van_drie": "regel van drie",
    "wiskunde.vraagstukken.verhoudingen.soort_evenredig": "recht of omgekeerd evenredig",
    "wiskunde.vraagstukken.verhoudingen.gelijke_verhouding": "gelijke verhoudingen",
    "wiskunde.vraagstukken.verhoudingen.relatief": "wie doet het beter?",
    # Taal (PDCA 3)
    "taal.spelling.typ": "het woord typen", "taal.spelling.gat": "de letters op het gat typen",
    "taal.spelling.kies": "de juiste schrijfwijze kiezen", "taal.spelling.foutenjager": "foutenjager",
    "taal.spelling.hoofdletters": "hoofdletters aanduiden", "taal.spelling.leesteken": "het leesteken kiezen",
    "taal.tt": "tegenwoordige tijd", "taal.vt": "verleden tijd",
    "taal.werkwoordspelling.gewoon": "gewoon", "taal.werkwoordspelling.d": "op d (ik word)",
    "taal.werkwoordspelling.t": "op t (ik zet)", "taal.werkwoordspelling.vz": "v of z (leven, reizen)",
    "taal.werkwoordspelling.ik": "ik", "taal.werkwoordspelling.jij": "jij", "taal.werkwoordspelling.hij": "hij/zij",
    "taal.werkwoordspelling.mv": "meervoud", "taal.werkwoordspelling.jij_inv": "jij erachter (werk jij?)",
    "taal.werkwoordspelling.inversie": "inversie (Morgen werkt hij.)", "taal.werkwoordspelling.vraag": "vraag",
    "taal.werkwoordspelling.alle_tijden.welke_tijd": "welke tijd?",
    "taal.werkwoordspelling.alle_tijden.hulp": "hebben of zijn?",
    "taal.werkwoordspelling.alle_tijden.zet": "zet in een andere tijd",
    "taal.werkwoordspelling.alle_tijden.bevel": "een bevel (gebiedende wijs)",
    "taal.werkwoordspelling.bijzonder.pv": "scheidbaar in de zin (ruimt … op)",
    "taal.werkwoordspelling.bijzonder.vt": "scheidbaar in de verleden tijd",
    "taal.werkwoordspelling.bijzonder.vd": "scheidbaar voltooid deelwoord (opgeruimd)",
    "taal.werkwoordspelling.bijzonder.te": "met te (op te ruimen)",
    "taal.werkwoordspelling.bijzonder.bijv": "het deelwoord vóór een naamwoord",
    "taal.zinsontleding.soorten.soort": "mededelend, vragend, uitroepend of gebiedend",
    "taal.zinsontleding.soorten.enkel": "enkelvoudig of samengesteld",
    "taal.zinsontleding.soorten.ontkennend": "bevestigend of ontkennend",
    "taal.zinsontleding.soorten.gebiedend": "een bevel maken",
    "taal.zinsontleding.bouwen.ordenen": "de stukken ordenen", "taal.zinsontleding.bouwen.verplaatsen": "verplaatsen",
    "taal.zinsontleding.verbinden.voegwoord": "het voegwoord", "taal.zinsontleding.verbinden.signaal": "het signaalwoord",
    "taal.zinsontleding.verbinden.plakken": "twee zinnen tot één", "taal.zinsontleding.verbinden.functie": "wat zegt het signaalwoord?",
    "taal.woordsoorten.aanduiden.zn": "zelfstandig naamwoord", "taal.woordsoorten.aanduiden.lidw": "lidwoord",
    "taal.woordsoorten.aanduiden.bn": "bijvoeglijk naamwoord", "taal.woordsoorten.aanduiden.ww": "werkwoord",
    "taal.woordsoorten.aanduiden.telw": "telwoord", "taal.woordsoorten.aanduiden.vz": "voorzetsel",
    "taal.woordsoorten.aanduiden.vw": "voegwoord", "taal.woordsoorten.aanduiden.bijw": "bijwoord",
    "taal.woordsoorten.aanduiden.vnw": "voornaamwoord",
    "taal.twee_en": "… en …", "taal.twee_samen": "twee pv's met één onderwerp", "taal.twee_dat": "… dat …",
    "taal.twee_terwijl": "… terwijl …", "taal.twee_terwijl_voor": "Terwijl … vooraan", "taal.twee_lijst": "nagekeken zinnen",
    "taal.woordenschat.synoniemen.synoniem": "synoniem", "taal.woordenschat.synoniemen.tegenstelling": "tegenstelling",
    "taal.woordenschat.synoniemen.overkoepelend": "het overkoepelende woord",
    "taal.woordenschat.synoniemen.trappen": "trappen van vergelijking",
    "taal.woordenschat.synoniemen.past_niet": "welk woord hoort er niet bij?",
    "taal.woordenschat.synoniemen.context": "de betekenis uit de zin", "taal.woordenschat.synoniemen.nuance": "de nuance",
    "taal.woordenschat.woorden_maken.plak": "samenstelling plakken", "taal.woordenschat.woorden_maken.kern": "wat is het? (het laatste deel)",
    "taal.woordenschat.woorden_maken.betekenis": "betekenis van een afleiding",
    "taal.woordenschat.woorden_maken.deel": "grondwoord, voor- en achtervoegsel",
    "taal.woordenschat.woorden_maken.maak": "een woord maken", "taal.woordenschat.woorden_maken.tussen": "tussenletter (-s-, -e-, -en-)",
    "taal.woordenschat.uitdrukkingen.betekenis": "betekenis", "taal.woordenschat.uitdrukkingen.letterlijk": "letterlijk of figuurlijk",
    "taal.woordenschat.uitdrukkingen.vergelijking": "vaste vergelijking", "taal.woordenschat.uitdrukkingen.kies": "welke uitdrukking past?",
    "taal.woordenschat.uitdrukkingen.spreekwoord": "spreekwoord", "taal.woordenschat.uitdrukkingen.aanvullen": "spreekwoord afmaken",
    "taal.woordenschat.taal_en_mensen.formeel": "formeel of informeel", "taal.woordenschat.taal_en_mensen.communicatie": "zender en ontvanger",
    "taal.woordenschat.taal_en_mensen.taalsoort": "soorten taal",
    "taal.woordenschat.taal_en_mensen.beleefd": "beleefd vragen", "taal.woordenschat.taal_en_mensen.lichaamstaal": "lichaamstaal",
    "taal.woordenschat.taal_en_mensen.taalfamilie": "taalfamilie", "taal.woordenschat.taal_en_mensen.taalwereld": "taal in de wereld",
    "taal.woordenschat.woordenboek.orden": "alfabetisch ordenen", "taal.woordenschat.woordenboek.tussen": "tussen welke trefwoorden?",
    "taal.woordenschat.woordenboek.trefwoord": "het trefwoord",
    "taal.lezen.ordenen.volgorde": "de zinnen in volgorde", "taal.lezen.ordenen.bms": "begin, midden of slot",
    "taal.lezen.ordenen.kernidee": "wat vat het samen?", "taal.lezen.ordenen.verbeteren": "wat kan er beter?",
    "taal.lezen.ordenen.beter": "welke versie is het best?",
    # Frans (PDCA 4)
    "frans.kies": "kiezen", "frans.typ": "typen",
    "frans.woordenschat.lees_kies": "lezen en kiezen", "frans.woordenschat.lees_typ": "lezen en typen",
    "frans.woordenschat.schrijf_kies": "schrijven en kiezen", "frans.woordenschat.schrijf_typ": "schrijven en typen",
    "frans.woordenschat.woordveld.woordveld": "welk woord hoort er niet bij?",
    "frans.werkwoorden.er": "-er", "frans.werkwoorden.zijn_of_hebben": "zijn of hebben? (être of avoir)",
    "frans.lidwoorden.lidwoord.bepaald": "le, la, l', les", "frans.lidwoorden.lidwoord.onbepaald": "un, une, des",
    "frans.lidwoorden.deel.deel": "du, de la, de l', des", "frans.lidwoorden.deel.pas_de": "na pas en een hoeveelheid: de",
    "frans.lidwoorden.deel.aimer": "na aimer: le, la, les", "frans.lidwoorden.samen.a": "à + le … (au, aux)",
    "frans.lidwoorden.samen.de": "de + le … (du, des)", "frans.lidwoorden.bijvoeglijk.plaats": "vóór of na het naamwoord",
    "frans.lidwoorden.markeerders.vrouwelijk": "de -e van het vrouwelijk",
    "frans.lidwoorden.markeerders.meervoud": "de -s van het meervoud",
    "frans.lidwoorden.structuren.vervoer": "vervoer", "frans.lidwoorden.structuren.tijd": "tijd",
    "frans.lidwoorden.structuren.avoir": "met avoir", "frans.lidwoorden.structuren.weer": "het weer en het uur",
    "frans.lidwoorden.structuren.plaats": "plaats",
    "frans.voornaamwoorden.onderwerp.mensen": "mensen (il, elle)", "frans.voornaamwoorden.onderwerp.groepen": "groepen (ils, elles)",
    "frans.voornaamwoorden.onderwerp.dingen": "dingen", "frans.voornaamwoorden.onderwerp.nous_vous": "nous en vous",
    "frans.voornaamwoorden.beklemtoond.moi_toi": "moi, toi", "frans.voornaamwoorden.beklemtoond.lui_elle": "lui, elle",
    "frans.voornaamwoorden.beklemtoond.meervoud": "nous, vous, eux, elles",
    "frans.voornaamwoorden.bezittelijk.mijn": "mon, ma, mes", "frans.voornaamwoorden.bezittelijk.jouw": "ton, ta, tes",
    "frans.voornaamwoorden.bezittelijk.zijn_haar": "son, sa, ses (zijn of haar?)",
    "frans.voornaamwoorden.bezittelijk.ons_hun": "notre, votre, leur",
    "frans.voornaamwoorden.aanwijzend.enkelvoud": "ce, cette", "frans.voornaamwoorden.aanwijzend.cet": "cet (vóór een klinker)",
    "frans.voornaamwoorden.aanwijzend.meervoud": "ces",
    "frans.voornaamwoorden.vragend.enkelvoud": "quel, quelle", "frans.voornaamwoorden.vragend.meervoud": "quels, quelles",
    "frans.voornaamwoorden.lijdend.vorm": "le, la of les?", "frans.voornaamwoorden.lijdend.plaats": "de plaats in de zin",
    "frans.zinnen.bouwen.zin": "een gewone zin", "frans.zinnen.bouwen.ontkennend": "met ne … pas",
    "frans.zinnen.bouwen.vraag": "een vraag", "frans.zinnen.bouwen.lang": "een langere zin",
    "frans.zinnen.ontkennen.ne_pas": "ne … pas", "frans.zinnen.ontkennen.lidwoord": "na pas: de",
    "frans.zinnen.ontkennen.plus_jamais": "ne … plus, ne … jamais",
    "frans.zinnen.vragen.vraagwoord": "vraagwoorden (où, quand …)", "frans.zinnen.vragen.est_ce_que": "est-ce que",
    "frans.zinnen.vragen.quest_ce_que": "qu'est-ce que",
    "frans.zinnen.antwoorden.ja_nee": "oui of non", "frans.zinnen.antwoorden.vraag_antwoord": "het antwoord op een vraag",
    "frans.zinnen.antwoorden.gesprek": "een gesprekje",
    "frans.zinnen.verbinden.voegwoord": "et, mais, parce que", "frans.zinnen.verbinden.meer": "+ quand, si",
    "frans.lezen.naar_nl.kort": "een woordgroep", "frans.lezen.naar_nl.zin": "een zin", "frans.lezen.naar_nl.lang": "een langere zin",
    "frans.lezen.naar_fr.typ_lang": "een langere zin typen",
    "frans.lezen.raden.doorzichtig": "woorden die op Nederlands of Engels lijken", "frans.lezen.raden.context": "raden uit de zin",
    "frans.lezen.raden.valse_vriend": "valse vrienden",
    "frans.lezen.geheugen.kort": "3 tot 5 woorden", "frans.lezen.geheugen.lang": "5 tot 7 woorden",
    "frans.lezen.aanvullen.bericht": "een bericht met vier gaten",
}
FRANS_TIJD = {"p": "présent", "f": "futur proche", "c": "passé composé"}
FRANS_STAP = {1: "om de 5 woorden een gat", 2: "om de 3 woorden", 3: "om de 2 woorden",
              4: "van elk woord alleen de eerste letter", 5: "alles: de hele tekst uit het hoofd"}
OMREKENEN = ["u ↔ min", "min ↔ s", "dag ↔ u", "week ↔ dagen", "jaar ↔ maanden"]  # kern/wiskunde/grootheden.OMREKENEN


def getal(x):
    """1000000 → '1 000 000', 0.1 → '0,1'."""
    if isinstance(x, float):
        return str(x).replace(".", ",")
    if isinstance(x, int) and abs(x) >= 10000:
        return f"{x:,}".replace(",", " ")
    tekst = str(x)
    return tekst.replace(".", ",") if re.fullmatch(r"-?\d+\.\d+", tekst) else tekst


def waarde(vaardigheid, naam, w):
    if w is None:
        return ""
    if vaardigheid.startswith("frans."):
        if naam == "max_leerjaar":
            return ONDERWERPEN[vaardigheid].jaar_naam(str(w))
        if naam == "leerjaren":
            return ", ".join(ONDERWERPEN[vaardigheid].jaar_naam(str(j)) for j in w)
        if naam == "stap":
            return FRANS_STAP.get(w, str(w))
        if naam in ("naar", "van", "tijden"):
            return ", ".join(FRANS_TIJD[c] for c in w)
        if w == []:
            return "—"
        if isinstance(w, list):
            w = list(dict.fromkeys(w))  # een soort mag meer keer in de lijst (vaker gekozen): één keer tonen
    if isinstance(w, bool):
        return "ja" if w else "nee"
    if naam == "plaatsen":
        return ", ".join(PLAATSNAAM.get(k, str(k)) for k in w)
    if naam == "omrekenen":
        return ", ".join(OMREKENEN[:w])
    if naam == "cijfers" and vaardigheid == "wiskunde.eenheden.omzetten":
        return f"{w[0]}–{w[1]}"
    if naam == "sommen":   # [[35, 1000, 10, 0], …] → 70 % geheel (tot 10 000), 15 % met 1 cijfer na de komma …
        heel = [v for v in w if not v[3]]
        deel = [f"{sum(v[0] for v in heel)} % gehele getallen (tot {getal(max(v[1] * v[2] for v in heel))})"]
        return ", ".join(deel + [f"{v[0]} % met {v[3]} cijfer{'s' if v[3] > 1 else ''} na de komma" for v in w if v[3]])
    if naam == "machten":
        return ", ".join(getal(m) for m in w)
    if naam == "assen":
        return f"−{w} … {w}" if w else "nee (schatkaart)"
    if w in ([], 0) and naam in ("procenten", "gram", "noemers", "compenseer"):
        return "—"  # (komt in dat leerjaar niet voor)
    if w == [] and vaardigheid.startswith("taal."):
        return "geen"  # (nog geen zinnen met twee pv's, geen sterke werkwoorden …)
    if naam in ("overbodig", "intro"):
        return f"{round(w * 100)} %"
    if naam == "schalen":
        return ", ".join(f"1 : {getal(s)}" for s in w)
    if isinstance(w, list):
        if naam in ("zinsbouw", "ordenen") and vaardigheid.startswith("taal."):  # o_pv_lv → o + pv + lv
            return ", ".join(x.replace("vraag_", "vraag: ").replace("_aan_", " + aan + ").replace("_", " + ") for x in w)
        if naam == "twee_pv":  # een soort mag meer keer in de lijst (vaker gekozen): één keer tonen
            w = list(dict.fromkeys(w))
        return ", ".join(zoek(SOORTEN, vaardigheid, x) if isinstance(x, str) else
                         "(" + ", ".join(getal(y) for y in x) + ")" if isinstance(x, list) else getal(x)
                         for x in w)
    return getal(w)


def zoek(tabel, vaardigheid, naam, anders=None):
    """tabel["taal.spelling.meervoud.x"], dan "taal.spelling.x", dan "taal.x", dan "x" (Taal, PDCA 3): zo hoeft een
    naam die voor een heel domein of vak geldt maar één keer in de tabel."""
    delen = vaardigheid.split(".")
    for k in range(len(delen), 0, -1):
        sleutel = ".".join(delen[:k]) + "." + naam
        if sleutel in tabel:
            return tabel[sleutel]
    return tabel.get(naam, naam if anders is None else anders)


def _set(lijst):
    """Een lijst als verzameling, ook met lijsten erin (bv. de structuren van de getallenrelaties)."""
    return {tuple(x) if isinstance(x, list) else x for x in lijst}


def verborgen(vaardigheid, naam, data=None):
    """Een parameter die bij dit onderwerp niets doet, staat niet in de tabel: bij Spelling werkt stap voor stap
    alleen bij de lettergreep en de eindletters (kern/taal/spelling.met_stap). Bij Frans: een onderwerp met maar
    één soort vragen (België, Wist je dat? …) krijgt geen rij "soorten vragen"."""
    if naam == "soorten" and data and vaardigheid.startswith("frans."):
        return len({x for p in data["leerlijn"].values() if p for x in p.get("soorten", [])}) <= 1
    return naam == "stap_voor_stap" and vaardigheid.startswith("taal.spelling.") \
        and vaardigheid not in ("taal.spelling.lettergreep", "taal.spelling.eindletters")


def leerlijn_tabel(vaardigheid):
    """Een tabel: per leerjaar een kolom, per parameter een rij. Bij een lijst staat na het eerste leerjaar
    alleen wat erbij komt ("+ …"), of "idem" als er niets verandert."""
    data = leerlijnen.laad(vaardigheid)
    jaren = [j for j in leerjaren.LEERJAREN if j in data["leerlijn"]]
    naam_jaar = ONDERWERPEN[vaardigheid].jaar_naam if vaardigheid in ONDERWERPEN else leerjaren.NAMEN.get
    kop = ["", *(naam_jaar(j) for j in jaren)]
    regels = ["| " + " | ".join(kop) + " |", "|" + "---|" * len(kop)]
    for naam in data["parameters"]:
        if verborgen(vaardigheid, naam, data):
            continue
        label = zoek(PARAMETERS, vaardigheid, naam)
        cellen, vorige = [], None
        for j in jaren:
            p = data["leerlijn"].get(j)
            w = None if p is None else p.get(naam)
            if isinstance(w, list) and vaardigheid.startswith("frans."):  # een soort meer keer = vaker gevraagd
                w = list(dict.fromkeys(w))
                if isinstance(vorige, list) and _set(w) == _set(vorige):
                    w = vorige
            if p is None:
                cellen.append("—")
            elif w == vorige:
                cellen.append("idem")
            elif isinstance(w, list) and isinstance(vorige, list) and vorige and naam not in ("plaatsen", "cijfers") \
                    and _set(vorige) < _set(w):
                cellen.append("+ " + waarde(vaardigheid, naam, [x for x in w if x not in vorige]))
            else:
                cellen.append(waarde(vaardigheid, naam, w))
            vorige = w if p is not None else vorige
        regels.append(f"| **{label}** | " + " | ".join(cellen) + " |")
    niet = [naam_jaar(j) for j in jaren if data["leerlijn"].get(j) is None]
    if niet:
        lijst = niet[0] if len(niet) == 1 else ", ".join(niet[:-1]) + " en " + niet[-1]
        regels += ["", f"— = komt niet aan bod in het {lijst}: dat niveau kun je dan niet kiezen."]
    return regels


SPELLING_DENKFOUTEN = {  # Spelling deelt één lijst denkfouten: per onderwerp de codes die erbij horen (PDCA 3)
    "taal.spelling.meervoud": ("mv",), "taal.spelling.verkleinwoord": ("vk",),
    "taal.spelling.lettergreep": ("lg", "sp_splits"), "taal.spelling.eindletters": ("el", "sp_verleng"),
    "taal.spelling.ei_au": ("ei",), "taal.spelling.doffe_klank": ("dk",),
    "taal.spelling.tekens": ("ap", "ac", "tr", "kt", "af"), "taal.spelling.leenwoorden": ("lw",),
    "taal.spelling.hoofdletters": ("hl", "lt"),
}
SPELLING_ALTIJD = ("sp_ander", "sp_woord")  # bij elk onderwerp van Spelling


def denkfouten(vaardigheid, gezien=None):
    """De herkende denkfouten. gezien (per pagina): een lijst die al op de pagina staat, komt er niet nog eens
    (Werkwoordspelling en Begrijpend lezen delen één lijst): dan een verwijzing naar het eerste onderwerp."""
    lijst = E.DENKFOUTEN if vaardigheid == E.OMZETTEN.id else ONDERWERPEN[vaardigheid].denkfouten
    if vaardigheid in SPELLING_DENKFOUTEN:
        lijst = {k: v for k, v in lijst.items() if k.startswith(SPELLING_DENKFOUTEN[vaardigheid] + SPELLING_ALTIJD)}
    if not lijst:
        return ["*(geen speciale denkfouten: het kind krijgt altijd het juiste antwoord met uitleg)*"]
    if gezien is not None:
        sleutel = tuple(lijst)
        if sleutel in gezien:
            return [f"*(dezelfde als bij {gezien[sleutel]} hierboven)*"]
        gezien[sleutel] = ONDERWERPEN[vaardigheid].naam if vaardigheid in ONDERWERPEN else vaardigheid
    return [f"- {tekst}" for tekst in lijst.values()]


def spiekbrief(vaardigheid):
    regels = E.spiekbrief() if vaardigheid == E.OMZETTEN.id else ONDERWERPEN[vaardigheid].spiekbrief()
    if not regels:
        return ["*(geen aparte spiekbrief)*"]
    return ["```text", *(t.rstrip() for t, _ in regels), "```"]


def argumenten():
    regels = ["| Argument | Wat het doet |", "|---|---|"]
    for a in maak_parser()._actions:
        if not a.option_strings or a.dest == "help":
            continue
        naam = ", ".join(a.option_strings) + (" [" + " of ".join(a.choices) + "]" if a.choices else "")
        regels.append(f"| `{naam}` | {a.help} |")
    return regels


def beeld(naam):
    """Een schermafdruk in de pagina zelf (de snelgids is één bestand, zonder andere bestanden of internet)."""
    return (MAP / "beelden" / f"{naam}.svg").read_text(encoding="utf-8").splitlines()


MAKERS = {"beeld": beeld, "leerlijn": leerlijn_tabel, "denkfouten": denkfouten, "spiekbrief": spiekbrief,
          "argumenten": lambda _: argumenten()}
BLOK = re.compile(r"(<!-- auto:(\w+)\s*([\w.-]*) -->\n)(.*?)(<!-- /auto -->)", re.S)


def vul_in(tekst):
    gezien = {}  # de lijsten denkfouten die al op deze pagina staan

    def maak(m):
        soort, arg = m.group(2), m.group(3)
        if soort not in MAKERS:
            raise ValueError(f"onbekend automatisch stuk: {soort}")
        regels = denkfouten(arg, gezien) if soort == "denkfouten" else MAKERS[soort](arg)
        return m.group(1) + "\n".join(regels) + "\n" + m.group(5)
    return BLOK.sub(maak, tekst)


def pagina_s():
    return sorted([*MAP.rglob("*.md"), MAP / "snelgids.html"])


def main(argv):
    controleer = "--controleer" in argv
    verouderd = []
    for pad in pagina_s():
        oud = pad.read_text(encoding="utf-8")
        nieuw = vul_in(oud)
        if nieuw != oud:
            verouderd.append(pad.relative_to(WORTEL))
            if not controleer:
                pad.write_text(nieuw, encoding="utf-8")
    for pad in verouderd:
        print(("niet bijgewerkt: " if controleer else "bijgewerkt: ") + str(pad))
    return 1 if controleer and verouderd else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
