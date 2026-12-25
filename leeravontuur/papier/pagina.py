"""Een blad als HTML voor A4 (werk/afdrukken.md): zwart-wit, zonder internet of extra programma's. De browser drukt af of maakt er een
pdf van. Alle tekst gaat door _t(): daar wordt ze veilig voor HTML, en komen de lijnen om te schrijven en de breuken erin."""

import re
from html import escape
from itertools import groupby

from .. import MAKER, NAAM, WEBADRES
from ..kern import blad as B
from ..kern import laars
from ..kern import bladvorm as BV
from ..kern import leerjaren
from ..kern import logo as LG
from ..kern.modellen import LETTERS, Figuur, Getallenlijn, Honderdveld, Meetschaal, Wijzerklok
from . import tekenen

TOETS, SLEUTEL, ALLEBEI = "toets", "sleutel", "toets-en-sleutel"       # wat je van een toets afdrukt
PUNTEN = 17                        # zo breed (mm) is de plaats voor de punten naast een vraag
WIE = "".join(f"<span>{wat}: <i></i></span>" for wat in ("Naam", "Voornaam", "Datum", "Klas"))       # wat het kind zelf invult
# plaats om te schrijven, in mm: een kind schrijft groter dan de druk
TEKEN, HAND = 2.5, 5.5             # zo breed is een gedrukt teken, en een geschreven teken
KOLOM = 74                         # zo breed is een halve kolom, zonder het nummer
GROOT = 1.25                       # zoveel breder zijn grote letters
GAT_MINST = {BV.KORT: 32, BV.LANG: 55}
GAT_TOETS = 22                     # naast de punten van een toets: korter, zodat er 2 sommen naast elkaar passen
GAT_MEEST = 165                    # een hele regel
RUIMTE = {"+": 45, "-": 45, "×": 65, ":": 75}       # om te cijferen, volgens de bewerking
BLAD = 180                         # zo breed is wat er op een blad staat
DRIL_TEKEN, DRIL_HAND, DRIL_NUMMER, DRIL_TUSSEN = 2.25, 4, 7.5, 1     # korte sommen: kleiner gedrukt, een smalle lijn
OPTIE_KORT = 16      # keuzes naast elkaar in plaats van onder elkaar

CSS = """
@page{size:A4;margin:0}*{box-sizing:border-box}
body{margin:0;font:12pt/1.4 "DejaVu Sans",Verdana,Arial,sans-serif;color:#000;background:#fff}
body.groot{font-size:15pt}
table.blad{width:210mm;table-layout:fixed;margin:0 auto;border-collapse:collapse}table.blad>*>tr>td{padding:0 15mm}
.boven{height:12mm}.onder{height:17mm}
.overzicht{width:100%;border-collapse:collapse;margin:4mm 0}.overzicht td,.overzicht th{border:.2mm solid #000;padding:1.5mm 2mm;text-align:left;vertical-align:top}.overzicht td:first-child,.overzicht td:last-child{white-space:nowrap}
footer span+span{float:right}footer{position:fixed;left:50%;margin-left:-90mm;width:180mm;bottom:7mm;
 font-size:8.5pt;border-top:.2mm solid #888;padding-top:1.5mm;background:#fff}.laars{height:1.15em;vertical-align:-.2em}
header{border-bottom:.6mm solid #000;padding-bottom:2.5mm}
h1{font-size:1.45em;line-height:1.2;margin:0}header p{margin:.5mm 0 0;font-size:.85em;display:flex;justify-content:space-between;gap:6mm}header p span+span{white-space:nowrap}
.kop{display:flex;gap:8mm;font-size:11pt;margin-bottom:4mm}.wie{flex:1;display:grid;grid-template-columns:1.25fr 1fr;gap:0 6mm;height:20mm}
.wie span{display:flex;gap:2mm;align-items:flex-end}.wie i{flex:1;border-bottom:.3mm solid #000}
.logo{width:""" + f"{LG.BREED}mm;height:{LG.HOOG}mm" + """;display:flex;align-items:center}.logo img{max-width:100%;max-height:100%}
.logo.leeg{border:.2mm dashed #888;border-radius:1mm;color:#888;font-size:8.5pt;justify-content:center}
h2 span{font-weight:normal}h2{font-size:1em;line-height:1.3;margin:5mm 0 2.5mm;break-inside:avoid;break-after:avoid}
.g>*+*,.g+.g{margin-top:4.5mm}.g2{display:grid;gap:4.5mm 9mm;grid-template-columns:1fr 1fr}.g2>*{margin:0!important;min-width:0}.g3{grid-template-columns:1fr 1fr 1fr;gap:6mm 4mm}
.dril{display:grid;gap:.4mm 1mm;font-size:10.5pt}.dril>*{margin:0!important}.dril .v{height:7.9mm;gap:2mm;white-space:nowrap}.dril .v>b{font-size:8pt;font-weight:normal;min-width:5.5mm}
.dril .gat{height:6.5mm}.dril.wijd .v{height:14mm}.groot .dril{font-size:13pt}
svg.tek{display:block;max-width:100%;height:auto;margin:1.5mm 0 0}.antwoorden svg.tek{margin:1mm 0}
.v{display:flex;gap:2.5mm;break-inside:avoid;align-items:baseline}.v.met-tek{align-items:flex-start}.v.breed{grid-column:1/-1}.v>b{min-width:1.6em;text-align:right}.v>div{flex:1;min-width:0}
.v.op-maat{display:block}.v.op-maat>b{margin-right:2.5mm}.v.op-maat>div{display:inline}
.pt{flex:none!important;width:15mm;text-align:right;font-size:.85em;white-space:nowrap}.v.op-maat .pt{float:right}
.kop2{display:flex;gap:8mm;align-items:center}.kop2>div:first-child{flex:1}.score{border:.5mm solid #000;border-radius:1mm;width:36mm;height:14mm;display:flex;align-items:flex-end;justify-content:flex-end;padding:1.5mm 3mm;font-size:1.15em}
.tekenen{margin-top:14mm;break-inside:avoid}.tekenen i{display:inline-block;width:80mm;border-bottom:.3mm solid #000}
.gat{display:inline-block;border-bottom:.3mm solid #000;height:9mm;width:var(--gat,32mm);max-width:100%;vertical-align:baseline}
.heel{display:inline-flex;align-items:baseline;max-width:100%;white-space:pre}.heel .gat{min-width:0}.klein{width:18mm!important}.kies .gat,.lees .gat,.vb .gat{height:1.3em;width:24mm}
.regel{display:block;border-bottom:.3mm solid #000;height:12mm}.ruimte{height:45mm}
ul{list-style:none;margin:1mm 0 0;padding:0}li{padding:.5mm 0}ul.naast{display:flex;flex-wrap:wrap;gap:0 10mm}
pre{font:.95em/1.25 "DejaVu Sans Mono",Consolas,monospace;margin:1.5mm 0}
.zin{letter-spacing:.02em;line-height:1.7}.ruim{word-spacing:1.3em;line-height:18mm;margin-top:-5mm;padding-bottom:4mm}
.stuk{display:inline-block;border:.25mm solid #000;border-radius:1mm;padding:.3mm 2.5mm;margin:1mm 2mm 1mm 0}
.hok{display:inline-block;width:1em;height:1em;border:.3mm solid #000;vertical-align:-.15em}
.vak{display:inline-block;width:9mm;height:9mm;border:.3mm solid #000;margin:.6mm 3mm .6mm 0;vertical-align:middle}
table.t{border-collapse:collapse;margin:1.5mm 0 0}table.t td,table.t th{border:.25mm solid #000;padding:1mm 3mm;min-width:20mm;
 height:11mm;text-align:center;font-weight:normal}table.t th{text-align:left;background:#eee;font-weight:bold}
.tekst{border:.3mm solid #000;border-radius:1.5mm;padding:2mm 5mm;margin:0 0 3mm;break-inside:avoid;break-after:avoid}.g>.v+.tekst{margin-top:7mm}.tekst h3{margin:1mm 0;font-size:1.05em}
.tekst p{margin:1.5mm 0}.tekst u{text-underline-offset:.8mm}
.b{display:inline-block;text-align:center;vertical-align:middle;line-height:1.05;margin:0 .15em}
.b i{display:block;font-style:normal;padding:0 .15em}.b i+i{border-top:.3mm solid #000}
table.woorden td{min-width:70mm}
.vb{border:.3mm dashed #000;border-radius:1.5mm;padding:2mm 4mm;margin:0 0 3mm;break-inside:avoid;break-after:avoid}.vb p{margin:0}
table.blad+table.blad{break-before:page}.antwoorden{font-size:10.5pt}.antwoorden .dril .v{height:auto}.antwoorden .g{gap:2mm 9mm}.antwoorden .v{line-height:1.35}.antwoorden strong{font-size:1.05em}
.antwoorden small{display:block;font-size:.88em;line-height:1.35;color:#222}
.scherm{text-align:center;padding:5mm;background:#eee;margin-bottom:6mm}.scherm button{font:inherit;padding:2mm 6mm}
@media print{.scherm{display:none}}
@media screen{footer{position:static;margin:0 auto 8mm}}
"""
GAT_EENHEID = re.compile(re.escape(BV.GAT) + r"( [^\s_]{1,3}(?=\s|$)| [^\s_]{4,12}$)?")      # de eenheid blijft naast haar lijn staan
BREUK = re.compile(r"(\d[\d\u00a0\u202f ]*|\?)/(\d[\d\u00a0\u202f ]*\d|\d|\?)")


def _t(tekst, v=None):
    """Tekst veilig in HTML: GAT wordt een lijn, en een breuk staat zoals op papier als de vraag dat zo wil."""
    uit = escape(tekst)
    if v is not None and v.gestapeld:
        uit = BREUK.sub(_breuk, uit)
    klein = " klein" if v is not None and v.invoer in ("vergelijk", "janee") else ""
    uit = uit.replace("▢", '<span class="hok"></span>')
    return GAT_EENHEID.sub(lambda m: f'<span class="gat{klein}"></span>' if not m[1] else f'<span class="heel"><span class="gat{klein}"></span>{m[1]}</span>', uit)


def _breuk(m):
    """Bij 2 3/4 hoort de 2 niet bij de teller."""
    heel, _, teller = m[1].rstrip().rpartition(" ")
    return f'{heel + " " if heel else ""}<span class="b"><i>{teller}</i><i>{m[2]}</i></span>'


# ---- één vraag -------------------------------------------------------------------------------------------------

def _opties(opties, v=None):
    naast = ' class="naast"' if all(len(o) <= OPTIE_KORT for o in opties) else ""
    return f"<ul{naast}>" + "".join(f"<li>{LETTERS[i]}) {_t(o, v)}</li>" for i, o in enumerate(opties)) + "</ul>"


def _tabel(koppen, rijen, bovenaan=False, woorden=False):
    def cel(c):
        return "<td></td>" if c is None else f"<td>{_t(str(c))}</td>"
    if bovenaan:
        kop = "<tr>" + "".join(f"<th>{_t(k)}</th>" for k in koppen) + "</tr>"
        return f'<table class="t">{kop}' + "".join("<tr>" + "".join(map(cel, r)) + "</tr>" for r in rijen) + "</table>"
    return f'<table class="t{" woorden" if woorden else ""}">' + "".join(f"<tr><th>{_t(k)}</th>" + "".join(map(cel, r)) + "</tr>" for k, r in zip(koppen, rijen)) + "</table>"


def _werk(item):
    """Wat het kind ziet en waar het schrijft, zonder nummer."""
    v, f = item.vraag, item.vorm
    x, tekst = f.extra, _t(f.tekst, v)
    if "tekening" in x:
        tekst += tekenen.svg(x["tekening"])
        if f.soort != BV.KIES:
            return tekst + _t(x.get("onder", ""), v)
    if f.soort in (BV.KORT, BV.LANG):
        return (_tabel(x["tabel"].koppen, x["tabel"].rijen, True) if "tabel" in x else "") + tekst
    if f.soort == BV.KIES:
        return tekst + (f"<pre>{escape(chr(10).join(x['boven']))}</pre>" if x["boven"] else "") + _opties(x["opties"], v)
    if f.soort == BV.LEES:
        return tekst + (_opties(x["opties"]) if x["opties"] else "")
    if f.soort == BV.CIJFER:
        return f'{tekst}<div class="ruimte" style="height:{_ruimte(f.tekst)}mm"></div>'
    if f.soort == BV.VERHAAL:
        return f'{tekst}<div class="ruimte"></div>{_t(x["antwoordzin"])}'
    if f.soort == BV.SPEUR:
        regels = "".join(f"<li>{i}. {_t(r)}</li>" for i, r in enumerate(x["regels"], 1))
        return (f'{tekst}<br>Zo loste {_t(x["wie"])} het op:<ul>{regels}</ul>De fout zit in regel <span class="gat klein"></span>'
                + _opties(x["opties"]))
    if f.soort == BV.ZIN:
        return f'<div class="zin{" ruim" if x.get("ruim") else ""}">{tekst}</div>' + ('<span class="regel"></span>' if x.get("schrijf") else "")
    if f.soort == BV.TABEL:
        return tekst + _tabel(x["koppen"], x["rijen"], woorden=v.invoer == "frans_tabel")
    if f.soort == BV.NUMMER:
        return tekst + "<ul>" + "".join(f'<li><span class="vak"></span>{_t(i)}</li>' for i in x["items"]) + "</ul>"
    return f'{tekst}{_stukken(x["items"])}' + (f"<div>{_t(x['lijnen'])}</div>" if x["lijnen"] else '<span class="regel"></span>')


def _stukken(items):
    return "<div>" + "".join(f'<span class="stuk">{_t(i)}</span>' for i in items) + "</div>"


def _ruimte(som):
    """Zo hoog (mm) is de plaats om te cijferen."""
    return max((h for teken, h in RUIMTE.items() if f" {teken} " in som.replace("−", "-")), default=65)


def _gat(items):
    """Zo breed (mm) zijn de lijnen in deze groep: genoeg voor het langste antwoord. Alle lijnen zijn even breed, dus de lijn verraadt
    niets."""
    def een(i):
        return len(BV.antwoord(i.vraag)) * HAND / max(1, _tekst_van(i.vorm).count(BV.GAT)) + 5
    minst = GAT_TOETS if items[0].punten and items[0].vorm.soort == BV.KORT else GAT_MINST[items[0].vorm.soort]
    return round(min(GAT_MEEST, max(minst, *map(een, items))))


def _tekst_van(vorm):
    """Alle tekst waar het kind in schrijft, ook die onder een tekening."""
    return vorm.tekst + vorm.extra.get("onder", "")


def _kolommen(items, gat, groot):
    """De klasse voor 1, 2 of 3 kolommen. Klokken, honderdvelden en meetschalen staan met 3 naast elkaar, andere tekeningen met 2 als ze passen."""
    modellen = [i.vorm.extra.get("tekening") for i in items]
    kolom = KOLOM - (PUNTEN if items[0].punten else 0)
    if len(items) > 1 and {type(m) for m in modellen} <= {Wijzerklok, Honderdveld, Meetschaal}:
        return " g2" if groot or items[0].punten else " g2 g3"
    if len(items) > 1 and all(m and (isinstance(m, Figuur) or tekenen.breedte(m) <= kolom) for m in modellen):
        return " g2"
    return " g2" if _smal(items, gat, groot) else ""


def _smal(items, gat, groot=False):
    """Passen deze vragen in 2 kolommen?"""
    def breed(i):
        f = i.vorm
        letters = len(f.tekst.replace(BV.GAT, "")) * TEKEN * (GROOT if groot else 1)
        if f.soort == BV.CIJFER:
            return letters
        if f.soort in (BV.KORT, BV.LANG) and not {"tabel", "tekening"} & set(f.extra):
            return letters + gat * f.tekst.count(BV.GAT)
        return KOLOM + 1
    return len(items) > 1 and all(breed(i) <= KOLOM - (PUNTEN if i.punten else 0) for i in items)


def _tekstvak(items, eerste):
    """De leestekst, met een lijn onder de zinnen waar een vraag over gaat (het nummer van de vraag staat erachter)."""
    m, bij = eerste.vorm.extra["tekst"], {}
    for i in items:
        for z in i.vorm.extra["tekst"].licht if BV.zelfde_tekst(i.vorm.extra["tekst"], m) else ():
            bij.setdefault(z, []).append(str(i.nr))
    uit, nr = [f"<h3>{_t(m.titel)}</h3>"], 0
    for lijst, zinnen in m.alineas:
        stukken = []
        for zin in zinnen:
            t = f"<b>{_t(zin)}</b>" if nr in m.koppen else _t(zin)
            stukken.append(f"<u>{t}</u><sup>{', '.join(bij[nr])}</sup>" if nr in bij else t)
            nr += 1
        uit.append("<p>" + ("<br>" if lijst else " ").join(stukken) + "</p>")
    return f'<div class="tekst">{"".join(uit)}</div>'


# ---- het blad --------------------------------------------------------------------------------------------------------

def _voorbeeld(item):
    stappen = "".join(f"<p>{_t(s, item.vraag)}</p>" for s in item.stappen)
    f = item.vorm
    vraag = _t(f.tekst.removesuffix(BV.GAT).replace(BV.GAT, "…"), item.vraag)
    if "tekening" in f.extra and f.soort != BV.KIES:
        vraag = vraag or _t(f.extra["onder"].replace(BV.GAT, "…"))
        vraag += "" if f.soort == BV.TEKEN else tekenen.svg(f.extra["tekening"])            # getekend door het kind: zie het antwoord
    elif f.soort in (BV.KIES, BV.TABEL, BV.NUMMER, BV.SPEUR) or "tabel" in f.extra:       # hier hoort meer bij dan een zin
        vraag = _werk(item)
    elif f.soort == BV.ORDEN:
        vraag += _stukken(f.extra["items"])
    antwoord = _t(BV.antwoord(item.vraag), item.vraag)
    return f'<div class="vb"><div><b>Voorbeeld</b> &nbsp; {vraag}</div>{stappen}<p>Antwoord: <b>{antwoord}</b></p>{_opgelost(item)}</div>'


def _opgelost(item):
    model = BV.opgelost(item.vraag) if item.vorm.soort == BV.TEKEN else None
    return tekenen.svg(model, 0.6) if model else ""


def _groep(g, met_naam, groot, dril=False):
    opdracht, _, uitleg = g.opdracht.partition("\n")
    uit = [f'<h2>{_t(g.naam) + (" " if g.naam.endswith("?") else ": ") if met_naam else ""}{_t(opdracht)}{f"<br><span>{_t(uitleg)}</span>" if uitleg else ""}</h2>']
    if g.voorbeeld:
        uit.append(_voorbeeld(g.voorbeeld))
    if dril:
        return "".join(uit) + _dril(g.items, groot)
    gat = _gat(g.items) if g.items[0].vorm.soort in GAT_MINST else 32 if BV.GAT in _tekst_van(g.items[0].vorm) else 0
    stijl = f' style="--gat:{gat}mm"' if gat else ""
    for _, stuk in groupby(g.items, lambda i: "tekening" in i.vorm.extra):
        items = list(stuk)
        uit.append(f'<div class="g{_kolommen(items, gat, groot)}"{stijl}>{_vragen(items)}</div>')
    return "".join(uit)


def _dril(items, groot):
    """Korte sommen naast elkaar: 4 kolommen, of minder als de getallen te groot zijn."""
    maat = GROOT if groot else 1
    gat = round(max(len(BV.antwoord(i.vraag)) for i in items) * DRIL_HAND + 2)
    som = max(len(i.vorm.tekst.replace(BV.GAT, "").rstrip()) for i in items) * DRIL_TEKEN * maat + gat + DRIL_NUMMER
    kolommen = max(1, min(4, int((BLAD + DRIL_TUSSEN) // (som + DRIL_TUSSEN))))
    ruim = " wijd" if len(items) <= min(B.DRIL) else ""
    return f'<div class="g dril{ruim}" style="--gat:{gat}mm;grid-template-columns:repeat({kolommen},1fr)">{_vragen(items)}</div>'


def _vragen(items):
    delen, vorige = [], None
    for i in items:
        if i.vorm.soort == BV.LEES and not (vorige and BV.zelfde_tekst(vorige.vorm.extra["tekst"], i.vorm.extra["tekst"])):
            delen.append(_tekstvak(items, i))
        tekening = i.vorm.extra.get("tekening")
        klasse = " op-maat" if isinstance(tekening, Figuur) else " met-tek" if tekening else ""
        delen.append(f'<div class="v {i.vorm.soort}{klasse}">{_punten(i) if klasse == " op-maat" else ""}<b>{i.nr}</b><div>{_werk(i)}</div>{"" if klasse == " op-maat" else _punten(i)}</div>')
        vorige = i
    return "".join(delen)


def _met_eenheid(punten):
    return f"{punten} punt{'' if punten == 1 else 'en'}"


def _punten(item):
    return f'<span class="pt">…… / {item.punten}</span>' if item.punten else ""


def _antwoorden(items, titel, stappen, dril=False):
    """Het antwoordblad, of de verbetersleutel van een toets. titel = de HTML bovenaan."""
    def een(i):
        hoe = "".join(f"<small>{_t(s, i.vraag)}</small>" for s in i.stappen) if stappen else ""
        punten = f'<span class="pt">{_met_eenheid(i.punten)}</span>' if i.punten else ""
        breed = " breed" if isinstance(BV.opgelost(i.vraag), Getallenlijn) else ""
        return f'<div class="v{breed}"><b>{i.nr}</b><div><strong>{_t(BV.antwoord(i.vraag), i.vraag)}</strong>{_opgelost(i)}{hoe}</div>{punten}</div>'
    kolommen = 'dril" style="margin-top:4mm;grid-template-columns:repeat(5,1fr)' if dril else 'g2" style="margin-top:4mm'
    return f'<section class="antwoorden"><header>{titel}</header><div class="g {kolommen}">{"".join(map(een, items))}</div></section>'


def _kop(logo):
    """Bovenaan elk blad: het logo van de school (logo.Logo; past altijd in zijn vak, nooit uitgerekt) of een leeg vak, en wat het kind invult."""
    if logo is None:
        vak = '<div class="logo leeg">Logo</div>'
    else:       # zo groot als kan: de zijde die eerst vol is, bepaalt de maat
        maat = f"width:{LG.BREED}mm" if logo.breed * LG.HOOG >= logo.hoog * LG.BREED else f"height:{LG.HOOG}mm"
        vak = f'<div class="logo"><img src="{logo.adres}" alt="Logo" style="{maat}"></div>'
    return f'<div class="kop">{vak}<div class="wie">{WIE}</div></div>'


def _titel(blad, titel, *meer):
    """De titel, met eronder het leerjaar, de verfijning en de code: zo hoort een antwoordblad altijd bij zijn blad."""
    wat = " · ".join(filter(None, (leerjaren.NAMEN[blad.keuze.leerjaar], blad.verfijning, *meer)))
    return f"<h1>{_t(titel)}</h1><p><span>{_t(wat)}</span><span>Code {blad.code}</span></p>"


def _met_rand(inhoud):
    """Op een nieuwe bladzijde, met boven en onder elke bladzijde een lege rand: de browser herhaalt de kop en de voet van een tabel."""
    return ('<table class="blad"><thead><tr><td><div class="boven"></div></td></tr></thead><tfoot><tr><td><div class="onder"></div></td></tr>'
            f'</tfoot><tbody><tr><td>{inhoud}</td></tr></tbody></table>')


def _document(naam, bladen, onderaan, groot):
    """Het hele bestand. bladen = stukken HTML die elk op een nieuwe bladzijde beginnen."""
    return ('<!doctype html><html lang="nl"><head><meta charset="utf-8">'
            f'<title>{_t(naam)}</title><style>{CSS}</style></head><body{" class=groot" if groot else ""}>'
            '<div class="scherm"><button onclick="print()">Afdrukken</button> &nbsp; Papier: A4. Of kies in het afdrukvenster '
            '<i>Opslaan als pdf</i>.</div>'
            f'{"".join(map(_met_rand, bladen))}<footer>{onderaan}</footer></body></html>')


def onderaan():
    """Wat onderaan elke bladzijde staat."""
    return f"{laars.svg()} {NAAM} · {MAKER} · {WEBADRES}"


def html(blad, antwoordblad=B.STAPPEN, groot=False, logo=None):
    """Een oefenblad (kern/blad.py)."""
    namen, k = len({g.naam for g in blad.groepen}) > 1, blad.keuze
    bladen = [f'<header>{_kop(logo)}{_titel(blad, blad.titel)}</header>{"".join(_groep(g, namen, groot, k.drillen) for g in blad.groepen)}']
    if antwoordblad != B.GEEN:
        bladen.append(_antwoorden([i for g in blad.groepen for i in g.items], _titel(blad, "Antwoorden: " + blad.titel, leerjaren.NIVEAUS[k.niveau][0]),
                                  antwoordblad == B.STAPPEN and not k.drillen, k.drillen))
    return _document(f"{blad.titel} {blad.code}", bladen, onderaan(), groot)


# ---- de noodmap (kern/noodmap.py) -----------------------------------------------------------------------------------------

def _nood_titel(n, voor=""):
    return f"<h1>{voor}Dag {n.dag} · {_t(n.vaknaam)}</h1><p><span>{_t(leerjaren.NAMEN[n.blad.keuze.leerjaar])} · {_t(n.wat)}</span><span>Code {n.blad.code}</span></p>"


def noodmap(bladen, groot=False, logo=None):
    """De bladen voor de kinderen, zonder antwoorden: elk op een nieuwe bladzijde."""
    return _document(f"Noodmap {leerjaren.NAMEN[bladen[0].blad.keuze.leerjaar]}: bladen", [
        f'<header>{_kop(logo)}{_nood_titel(n)}</header>{"".join(_groep(g, len({x.naam for x in n.blad.groepen}) > 1, groot) for g in n.blad.groepen)}'
        for n in bladen], onderaan(), groot)


def noodmap_antwoorden(bladen, datum):
    """Vooraan een overzicht van de 5 dagen, dan van elk blad de antwoorden met alle stappen."""
    jaar = leerjaren.NAMEN[bladen[0].blad.keuze.leerjaar]
    rijen = "".join(f"<tr><td>{f'Dag {n.dag}' if not i or bladen[i - 1].dag != n.dag else ''}</td><td>{_t(n.vaknaam)}</td><td>{_t(n.wat)}</td><td>{n.blad.code}</td></tr>"
                    for i, n in enumerate(bladen))
    voor = (f'<header><h1>De noodmap: overzicht</h1><p><span>{_t(jaar)} · gemaakt op {datum}</span><span>Alleen voor de leraar</span></p></header>'
            f'<table class="overzicht"><tr><th></th><th>Blad</th><th>Leerstof</th><th>Code</th></tr>{rijen}</table>'
            f"<p>Kopieer de bladen zonder deze antwoorden. Een blad kwijt? Typ de code in {NAAM} bij <i>Afdrukken › Een blad opnieuw</i>.</p>")
    return _document(f"Noodmap {jaar}: antwoorden", [voor, *(
        _antwoorden([i for g in n.blad.groepen for i in g.items], _nood_titel(n, "Antwoorden: "), True)
        for n in bladen)], f"<span>{onderaan()}</span><span>Alleen voor de leraar</span>", False)


# ---- een toets (kern/toetsen/papier.py) ------------------------------------------------------------------------------------

def toets(papier, wat=TOETS, groot=False, logo=None):
    """De toets, de verbetersleutel, of allebei."""
    bladen = [] if wat == SLEUTEL else _toetsbladen(papier, groot, logo)
    if wat != TOETS:
        kop = f"<h1>Verbetersleutel: {_t(papier.titel)}</h1><p><span>{_over(papier)} · {_met_eenheid(papier.punten)}</span><span>Alleen voor ouder of leraar</span></p>"
        bladen.append(_antwoorden([i for d in papier.delen for i in d.items], kop, True))
    voet = f"<span>{onderaan()}</span><span>{_t(papier.titel)} · ID {papier.id}</span>"      # op elke bladzijde: bladen raken los
    return _document(f"{papier.titel} {papier.id}", bladen, voet, groot)


def _over(papier):
    tijd = f"{papier.minuten} minuten" if papier.minuten else ""
    return _t(" · ".join(filter(None, (leerjaren.NAMEN[papier.leerjaar], tijd, f"ID {papier.id}"))))


def _toetsbladen(papier, groot, logo):
    """Elk deel van een examen begint op een nieuwe bladzijde, met zijn eigen punten."""
    uit = []
    for n, deel in enumerate(papier.delen, 1):
        kop = "" if len(papier.delen) == 1 else f"<h1>Deel {n} van {len(papier.delen)}</h1><p><span>{_met_eenheid(deel.punten)}</span></p>"
        if n == 1:
            kop = (f'{_kop(logo)}<div class="kop2"><div><h1>{_t(papier.titel)}</h1><p><span>{_over(papier)}</span></p></div>'
                   f'<div class="score">/ {papier.punten}</div></div>{kop and "<p><span>" + f"Deel {n} van {len(papier.delen)} · {_met_eenheid(deel.punten)}" + "</span></p>"}')
        uit.append(f'<header>{kop}</header>{"".join(_groep(g, False, groot) for g in deel.groepen)}')
    if papier.handtekening:
        uit[-1] += '<p class="tekenen">Handtekening van een ouder: <i></i></p>'
    return uit
