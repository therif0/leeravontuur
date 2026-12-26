"""De eerste start (kern/onboarding.py): welkom, ouder of leraar, het wachtwoord, de kinderen; en voor een nieuw kind
één keer *Wat heb je nog niet geleerd?* en *Wat vind je moeilijk?*. Overal mag je overslaan."""

from ... import NAAM as HOOFD
from ...kern import niet_geleerd as NG
from ...kern import onboarding as OB
from .. import curriculum as CU
from ..scherm import ENTER, ESC

KR = [HOOFD, "Welkom"]


def _lees(app, kr, regels, knoppen, toetsen):
    return app.s.lezer(kr, regels, knoppen, toetsen)


def eerste_start(app):
    """De eerste start: voor een nieuwe installatie en voor een bestaande die ze nog niet deed. Geeft True als ze
    helemaal doorlopen werd; False = later (Esc, of het wachtwoord niet gekend): bij de volgende start komt ze terug."""
    from .kinderen import nieuw_kind, vol
    from .ouder import Ouderdeel
    opslag = app.opslag
    bestaand = opslag.kinderen()
    heeft_ww = bool(opslag.ouder_wachtwoord())
    stappen = ([("  1. wie je bent (ouder of leraar),", ""),
                ("  2. het wachtwoord van ouder/leraar " + ("(dat je al hebt)," if heeft_ww else "kiezen,"), ""),
                ("  3. de kinderen die oefenen.", "")])
    regels = [(f"Welkom bij {HOOFD}!", "bold"), ("", ""),
              ("Wiskunde, Taal en Frans, van het 3de tot het 6de leerjaar.", ""),
              ("Rustig oefenen, zonder reclame en zonder internet.", ""), ("", ""),
              ("Eerst stelt een ouder of leraar het programma in (± 2 minuten):", ""), *stappen, ("", ""),
              ("Esc = later: dit komt dan bij de volgende start terug.", "dim")]
    toetsen = {**{k: True for k in ENTER}, ("ok",): True, ESC: False, ("terug",): False}
    if not _lees(app, KR, regels, [("Enter", "instellen", ("ok",)), ("Esc", "later", ("terug",))], toetsen):
        return False
    deel = Ouderdeel(app)
    if heeft_ww and not deel.toegang():  # een bestaande installatie: eerst het wachtwoord (geen kind)
        return False
    k = app.s.menu(KR + ["Wie ben je?"], f"Wie stelt {HOOFD} in?",
                   [("Een ouder", "voor mijn kind(eren) thuis"), ("Een leraar", "voor mijn leerlingen")])
    if k is None:
        return False
    OB.zet_rol(opslag, OB.ROLLEN[k])
    w = OB.woorden(opslag)
    if not heeft_ww and not deel.nieuw_wachtwoord(eerste=True):
        return False
    namen = [kind.naam for kind in bestaand]
    while True:
        if namen:
            m = vol(app, opslag.kinderen())
            nog = app.s.menu(KR + ["Kinderen"], f"Wie oefent: {', '.join(namen)}.",
                             [(w["nog"], ""), ("Klaar", "naar Wie ben jij?")], start=1, grijs={0: m} if m else None)
            if nog != 0:
                break
        kind = nieuw_kind(app, door_volwassene=True)
        if kind is None:
            if namen:
                continue
            break
        namen.append(kind.naam)
    OB.klaar(opslag)
    regels = [(f"✔ {HOOFD} is ingesteld.", "goed"), ("", "")]
    if namen:
        regels.append((f"Wie oefent: {', '.join(namen)}.", ""))
    regels += [("", ""),
               ("Elk kind krijgt bij zijn eerste keer twee vragen: wat het nog niet leerde, en wat het moeilijk vindt.", ""),
               ("Rapporten en instellingen: bij Wie ben jij? › Ouder/leraar.", ""),
               ("Met F12 kan iedereen overal iets melden.", "dim")]
    _lees(app, KR + ["Klaar"], regels, [("Enter", "verder", ("ok",))], {k: None for k in (*ENTER, ESC, ("ok",))})
    return True


def _vink(app, kruimel, titel, vraag, lijst, aan):
    """Domeinen aanvinken; niets aanvinken mag. Geeft de ids, of None bij Esc. lijst = zoals curriculum.gemengd_themas."""
    from .gemengd import themas
    items, koppen, _, _ = themas(lijst)
    return app.s.afvink([*kruimel, titel], vraag, [(t, label, "") for t, label in items], aan, koppen, ok="klaar", leeg=None)


def _bedankt(app, kruimel, titel, niet, moeilijk):
    """Wat het programma met de antwoorden doet (niets aangevinkt = niets te zeggen)."""
    regels = []
    if niet:
        regels += [("Wat je nog niet leerde, vragen we nog niet. In het menu kan je het altijd eens proberen.", "")]
    if moeilijk:
        regels += [("Wat je moeilijk vindt, oefen je extra in Herhalen › Gemengd oefenen.", "")]
    if regels:
        app.s.lezer([*kruimel, titel], [("✔ Bedankt!", "goed"), *regels, ("Je ouder of leraar ziet het ook.", "dim")],
                    [("Enter", "verder", ("ok",))], {x: None for x in (*ENTER, ESC, ("ok",))})


NIET, MOEILIJK = "Nog niet geleerd", "Wat vind je moeilijk?"


def eerste_vragen(app, kruimel=(HOOFD,)):
    """Elk kind één keer: eerst wat het nog niet leerde in de klas, dan wat het van de rest moeilijk vindt. Esc = die vraag
    overslaan. Wie vroeger al iets moeilijk noemde, krijgt alleen de vraag wat het daarvan nog niet leerde."""
    if OB.geleerd_vragen(app.inst):
        lijst = [x for x in CU.gemengd_themas() if x[1].id in app.inst.moeilijk]
        k = _vink(app, kruimel, NIET, f"{app.inst.naam}, dit vond je moeilijk. Wat heb je nog niet geleerd in de klas?",
                  lijst, []) if lijst else []
        app.bewaar_velden(**OB.zet_niet_geleerd(app.inst, k or [], CU.te_leren()))
        _bedankt(app, kruimel, NIET, k, None)
        return
    if not OB.moeilijk_vragen(app.inst):
        return
    if not app.inst.niet_geleerd_klaar:  # anders zei ouder/leraar het al
        k = _vink(app, kruimel, NIET, f"Hallo {app.inst.naam}! Wat heb je nog niet geleerd in de klas? Vink aan "
                  "(alles al geleerd = Enter).", CU.gemengd_themas(), [])
        app.bewaar_velden(**OB.zet_niet_geleerd(app.inst, k or [], CU.te_leren()))
    niet = NG.hele_domeinen(app.inst.niet_geleerd, CU.te_leren())
    rest = [x for x in CU.gemengd_themas() if x[1].id not in niet]
    k = _vink(app, kruimel, MOEILIJK, "En wat vind je nog moeilijk? Vink aan (niets = Enter).", rest, []) if rest else []
    app.bewaar_velden(**OB.zet_moeilijk(app.inst, k or [], [d.id for _, d, _ in rest]))
    _bedankt(app, kruimel, MOEILIJK, niet, k)


def intussen_geleerd(app, kruimel=(HOOFD,)):
    """Om de 4 weken, vóór het hoofdmenu: heeft het kind dit intussen geleerd? Hoogstens 3 regels tegelijk."""
    inst = app.inst
    regels = NG.te_vragen(inst.niet_geleerd, inst.niet_geleerd_gevraagd, CU.te_leren())
    if not regels:
        return
    namen = {d: naam for (d, _), (naam, _) in zip(CU.te_leren(), CU.geleerd_namen())}
    namen |= {o: f"{naam} › {label}" for naam, lijst in CU.geleerd_namen() for o, label in lijst}
    k = app.s.afvink([*kruimel, "Intussen geleerd?"], f"{inst.naam}, dit leerde je nog niet. Nu wel? Vink aan (nog niet = Enter).",
                     [(i, namen[i], "") for i, _ in regels], [], ok="klaar", leeg=None)
    ids = [o for _, onderwerpen in regels for o in onderwerpen]
    wel = [o for i, onderwerpen in regels if i in (k or []) for o in onderwerpen]
    niet = NG.zet(inst.niet_geleerd, weg=wel)
    app.bewaar_velden(niet_geleerd=niet, niet_geleerd_gevraagd=NG.na_vraag(niet, inst.niet_geleerd_gevraagd, ids))


def vraag_moeilijk(app, kruimel):
    """Bij Voor jou: aanpassen wat het kind moeilijk vindt. Wat het nog niet leerde, staat er niet bij. Esc verandert niets."""
    lijst = app.geleerd() or CU.gemengd_themas()
    k = _vink(app, kruimel, MOEILIJK, "Wat vind je nog moeilijk? Vink aan (niets = alles uit).", lijst, app.inst.moeilijk)
    if k is not None:
        app.bewaar_velden(**OB.zet_moeilijk(app.inst, k, [d.id for _, d, _ in lijst]))
        _bedankt(app, kruimel, MOEILIJK, None, k)


def vraag_geleerd(app, kruimel):
    """Bij Voor jou: aanpassen wat het kind nog niet leerde. Esc verandert niets."""
    domeinen = CU.te_leren()
    k = _vink(app, kruimel, NIET, "Wat heb je nog niet geleerd in de klas? Uitvinken = nu wel geleerd.", CU.gemengd_themas(),
              NG.hele_domeinen(app.inst.niet_geleerd, domeinen))
    if k is not None:
        app.bewaar_velden(**OB.zet_niet_geleerd(app.inst, k, domeinen))
        _bedankt(app, kruimel, NIET, k, None)
