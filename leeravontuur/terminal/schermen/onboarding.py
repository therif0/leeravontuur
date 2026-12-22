"""De eerste start (kern/onboarding.py): welkom, ouder of leraar, het wachtwoord, de kinderen; en voor een nieuw kind
één keer *Wat vind je moeilijk?*. Overal mag je overslaan."""

from dataclasses import replace

from ...kern import onboarding as OB
from ..scherm import ENTER, ESC

KR = ["Leeravontuur", "Welkom"]


def _lees(app, kr, regels, knoppen, toetsen):
    return app.s.lezer(kr, regels, knoppen, toetsen, scroll_uitleg="")


def eerste_start(app):
    """De eerste start: voor een nieuwe installatie en voor een bestaande die ze nog niet deed. Geeft True als ze
    helemaal doorlopen werd; False = later (Esc, of het wachtwoord niet gekend): bij de volgende start komt ze terug."""
    from .kinderen import nieuw_kind
    from .ouder import Ouderdeel
    opslag = app.opslag
    bestaand = opslag.kinderen()
    heeft_ww = bool(opslag.ouder_wachtwoord())
    stappen = ([("  1. wie je bent (ouder of leraar),", ""),
                ("  2. het wachtwoord van ouder/leraar " + ("(dat je al hebt)," if heeft_ww else "kiezen,"), ""),
                ("  3. de kinderen die oefenen.", "")])
    regels = [("Welkom bij Leeravontuur!", "bold"), ("", ""),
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
    k = app.s.menu(KR + ["Wie ben je?"], "Wie stelt Leeravontuur in?",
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
            nog = app.s.menu(KR + ["Kinderen"], f"Wie oefent: {', '.join(namen)}.",
                             [(w["nog"], ""), ("Klaar", "naar Wie ben jij?")], start=1)
            if nog != 0:
                break
        kind = nieuw_kind(app, door_volwassene=True)
        if kind is None:
            if namen:
                continue
            break
        namen.append(kind.naam)
    OB.klaar(opslag)
    regels = [("✔ Leeravontuur is ingesteld.", "goed"), ("", "")]
    if namen:
        regels.append((f"Wie oefent: {', '.join(namen)}.", ""))
    regels += [("", ""),
               ("Elk kind krijgt bij zijn eerste keer de vraag: Wat vind je moeilijk?", ""),
               ("Rapporten en instellingen: bij Wie ben jij? › Ouder/leraar.", ""),
               ("Met F12 kan iedereen overal iets melden.", "dim")]
    _lees(app, KR + ["Klaar"], regels, [("Enter", "verder", ("ok",))], {k: None for k in (*ENTER, ESC, ("ok",))})
    return True


def vraag_moeilijk(app, kruimel=("Leeravontuur",), zelf=False):
    """Elk kind (ook een bestaand): één keer *Wat vind je moeilijk?*. Esc = overslaan (dan vraagt het niet opnieuw).
    zelf = het kind koos dit bij Voor jou: met wat het eerder aanvinkte, en Esc verandert niets."""
    if not zelf and not OB.moeilijk_vragen(app.inst):
        return
    from .gemengd import themas
    items, koppen, _, _ = themas(alleen_demo=getattr(app, "demo", False))
    alle = [t for t, _ in items]
    lijst = [(t, label, "") for t, label in items]
    k = app.s.afvink([*kruimel, "Wat vind je moeilijk?"],
                     f"Hallo {app.inst.naam}! Wat vind je nog moeilijk? Vink aan (Esc = overslaan).", lijst,
                     [t for t in alle if zelf and t in app.inst.moeilijk],
                     koppen, ok="klaar", leeg="Vink iets aan, of druk Esc als je niets moeilijk vindt.")
    if zelf and k is None:
        return
    app.inst = replace(app.inst, **OB.zet_moeilijk(app.inst, k or [], alle))
    app.basis = replace(app.basis, moeilijk=app.inst.moeilijk, moeilijk_klaar=True,
                        gemengd_themas=app.inst.gemengd_themas)
    app.bewaar()
    if k:
        app.s.lezer([*kruimel, "Wat vind je moeilijk?"],
                    [("✔ Bedankt! Daar oefen je extra op in Herhalen › Gemengd oefenen.", "goed"),
                     ("Je ouder of leraar ziet het ook.", "dim")],
                    [("Enter", "verder", ("ok",))], {x: None for x in (*ENTER, ESC, ("ok",))}, scroll_uitleg="")
