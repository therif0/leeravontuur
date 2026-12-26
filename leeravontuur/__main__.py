"""Zevenmijl starten: python3 leeravontuur.py (of python3 -m leeravontuur)."""

import argparse
import os
import shutil
import sys
from pathlib import Path

os.environ.setdefault("ESCDELAY", "25")  # Esc meteen laten reageren (moet vóór curses starten)

from . import LICENTIE, MAILADRES, MAKER, MOTTO, NAAM, NAAM_TOETSEN, VERSIE, WEBADRES  # noqa: E402


def maak_parser():
    p = argparse.ArgumentParser(
        prog="leeravontuur.py",
        description=f"{NAAM}: {MOTTO} Een leerprogramma van {MAKER}.")
    p.add_argument("--kleurenblind", nargs="?", const="rood-groen", choices=["rood-groen", "blauw-geel"],
                   help="kleuren voor kleurenblindheid (standaard: rood-groen)")
    p.add_argument("--contrast", action="store_true", help="hoog contrast (zwart-wit)")
    p.add_argument("--geen-kleur", action="store_true", help="geen kleuren gebruiken")
    p.add_argument("--ascii", action="store_true", help="alleen eenvoudige tekens (voor oude terminals)")
    p.add_argument("--venster", choices=["120x30", "120x40"], help="zo groot start het venster, als de terminal luistert")
    p.add_argument("--geen-muis", action="store_true", help="muis uitzetten (tekst selecteren werkt dan gewoon)")
    p.add_argument("--zonder-klokvenster", action="store_true",
                   help="de wijzerklok in de terminal tekenen, niet in een eigen venster")
    p.add_argument("--ouder", action="store_true", help="meteen naar het deel ouder/leraar (rapporten, kinderen, Stoppen op slot openen)")
    p.add_argument("--toets", action="store_true",
                   help="de toetsen, los van het oefenen: een toets maken met een ID, of als leraar toetsen klaarzetten")
    p.add_argument("--toetsid", metavar="ID", help="meteen de toets met dit ID openen (bv. K7M4P)")
    p.add_argument("--demo", action="store_true",
                   help="de demo: alles is open en er wordt niets bewaard (met een demokind of een democlas om te tonen)")
    p.add_argument("--wachtwoord-vergeten", action="store_true",
                   help="het wachtwoord van ouder/leraar ontgrendelen met een code van Solve It Now")
    p.add_argument("--wachtwoord-wissen", metavar="MAP", help=argparse.SUPPRESS)   # van het startvenster (kern/beheerder.py)
    p.add_argument("--licentie", metavar="BESTAND",
                   help="een licentiesleutel uit dit bestand invoeren en tonen of ze geldig is")
    p.add_argument("--snelkoppeling", action="store_true", help=f"snelkoppelingen in het menu maken: {NAAM} en {NAAM_TOETSEN} (Linux)")
    p.add_argument("--fouten", action="store_true", help="de laatste fouten uit het foutenlogboek tonen")
    p.add_argument("--debug", action="store_true", help="bij een fout meteen stoppen met de volledige melding")
    p.add_argument("--test", action="store_true", help="de automatische tests uitvoeren")
    p.add_argument("--versie", action="store_true", help="versie tonen")
    return p


def lees_argumenten(argv):
    return maak_parser().parse_args(argv)


def snelkoppeling():
    if not sys.platform.startswith("linux"):
        print("Een menu-snelkoppeling maken kan voorlopig alleen op Linux.")
        return 1
    starter = Path(__file__).resolve().parent.parent / "zevenmijl-linux.sh"   # niet leeravontuur.py: dit haalt eerst de nieuwste versie op (#340)
    map_ = Path.home() / ".local" / "share" / "applications"
    map_.mkdir(parents=True, exist_ok=True)
    oud = map_ / "eenheden-oefenen.desktop"
    if oud.exists():
        oud.unlink()
    konsole = shutil.which("konsole")
    icoon = Path(__file__).resolve().parent / "inhoud" / "icoon" / "zevenmijl.png"
    # de bestanden houden hun oude naam: zo vervangt de nieuwe snelkoppeling de oude, en staan er geen 2 in het menu
    for bestand, naam, argument in (("leeravontuur", NAAM, ""),
                                    ("leeravontuur-toetsen", NAAM_TOETSEN, " --toets")):
        opdracht = f'sh "{starter}"{argument}'
        (map_ / f"{bestand}.desktop").write_text(
            f"[Desktop Entry]\nType=Application\nName={naam}\n"
            f"Comment=Leerprogramma van {MAKER}\n"
            f"Exec={'konsole --hide-menubar -e ' if konsole else ''}{opdracht}\nTerminal={'false' if konsole else 'true'}\n"
            f"Icon={icoon}\nCategories=Education;\n", encoding="utf-8")
        print(f"Snelkoppeling gemaakt: {map_ / bestand}.desktop")
    print(f"Je vindt '{NAAM}' en '{NAAM_TOETSEN}' nu in het startmenu (bij Onderwijs/Education).")
    return 0


def wachtwoord_vergeten(invoer=input):
    """Het wachtwoord van ouder/leraar ontgrendelen via Solve It Now: een vraagcode tonen, een ontgrendelcode vragen
    (kern/herstel.py). Een kind kan het wachtwoord zo niet zelf wissen."""
    from .kern import herstel
    from .kern.opslag import Opslag
    opslag = Opslag.open()
    try:
        if not opslag.ouder_wachtwoord():
            print("Er is nog geen wachtwoord voor ouder/leraar ingesteld.")
            return 0
        if not herstel.mogelijk():
            print(f"Ontgrendelen kan niet in deze versie. Mail naar {MAILADRES}.")
            return 1
        vraag = herstel.vraag(opslag)
        print("Wachtwoord van ouder/leraar vergeten?")
        print()
        print(f"Mail deze vraagcode naar {MAILADRES}:")
        print()
        print(f"    {vraag}")
        print()
        print("Je krijgt een ontgrendelcode terug (ze begint met HO1).")
        print("De vraagcode blijft dezelfde tot het wachtwoord ontgrendeld is:")
        print("je mag dit venster nu sluiten en later opnieuw starten.")
        print()
        try:
            code = invoer("Ontgrendelcode (of Enter om te stoppen): ")
        except (EOFError, KeyboardInterrupt):
            code = ""
        if not code.strip():
            print("Er is niets veranderd.")
            return 1
        if not herstel.ontgrendel(opslag, code):
            print("✘ Die ontgrendelcode hoort niet bij deze vraagcode. Er is niets veranderd.")
            return 1
        print("✔ Het wachtwoord is gewist. De gegevens van de kinderen zijn bewaard.")
        print("  De volgende keer in het deel ouder/leraar kies je een nieuw wachtwoord.")
        return 0
    finally:
        opslag.sluit()


def wachtwoord_wissen(map_):
    """Als beheerder het wachtwoord van ouder/leraar wissen. Het startvenster toont wat hier geprint wordt."""
    from .kern import beheerder
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    os.environ["LEERAVONTUUR_DATA"] = map_   # een beheerder is soms een andere gebruiker: het gaat om de gegevens van het gezin
    code = beheerder.wis_wachtwoord()
    print(beheerder.TEKST[code])
    return code


def licentie_invoeren(bestand):
    from .kern import licentie
    from .kern.opslag import Opslag
    try:
        tekst = Path(bestand).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        print(f"Kan {bestand} niet lezen: {e}")
        return 1
    opslag = Opslag.open()
    lic = licentie.bewaar(opslag, tekst)
    opslag.sluit()
    print(("✔ " if lic.geldig else "✘ ") + licentie.uitleg(lic))
    if lic.geldig and not licentie.actief():
        print("(De licenties staan nog uit: het programma is helemaal open.)")
    return 0 if lic.geldig else 1


def toon_fouten():
    from .kern import foutlog
    meldingen = foutlog.meldingen()
    if not meldingen:
        print("Er staan geen fouten in het logboek. Prima!")
        return 0
    for m in meldingen[-3:]:
        print(m)
        print()
    print(f"{len(meldingen)} {'melding' if len(meldingen) == 1 else 'meldingen'} in {foutlog.pad()}")
    print("Je kunt dit bestand doorsturen als er iets misloopt.")
    return 0


def draai_tests():
    import unittest
    map_ = Path(__file__).resolve().parent.parent / "tests"
    if not map_.is_dir():
        print("De testmap is niet meegeleverd.")
        return 1
    suite = unittest.defaultTestLoader.discover(str(map_), top_level_dir=str(map_.parent))
    res = unittest.TextTestRunner(verbosity=1).run(suite)
    return 0 if res.wasSuccessful() else 1


def main(argv=None):
    args = lees_argumenten(sys.argv[1:] if argv is None else argv)
    if args.versie:
        print(f"{NAAM} {VERSIE} · een leerprogramma van {MAKER} · {LICENTIE} · {WEBADRES}")
        return 0
    if args.test:
        return draai_tests()
    if args.snelkoppeling:
        return snelkoppeling()
    if args.wachtwoord_vergeten:
        return wachtwoord_vergeten()
    if args.wachtwoord_wissen:
        return wachtwoord_wissen(args.wachtwoord_wissen)
    if args.licentie:
        return licentie_invoeren(args.licentie)
    if args.fouten:
        return toon_fouten()
    if args.debug:
        os.environ["LEERAVONTUUR_DEBUG"] = "1"
    if os.environ.get("LEERAVONTUUR_ZAAD"):  # altijd dezelfde vragen (voor de schermafdrukken in de handleiding)
        import random
        random.seed(os.environ["LEERAVONTUUR_ZAAD"])

    import locale

    from .kern import demo as DM
    from .kern import slot
    from .kern.opslag import Opslag
    from .terminal import venstermaat

    # argumenten gaan voor op de bewaarde instellingen (maar worden niet bewaard)
    voorrang = {}
    if args.kleurenblind:
        voorrang["thema"] = args.kleurenblind
    if args.contrast:
        voorrang["thema"] = "contrast"
    if args.geen_kleur:
        voorrang["thema"] = "geen-kleur"
    if args.ascii:
        voorrang["ascii"] = True
    if args.geen_muis:
        voorrang["muis"] = False
    if args.zonder_klokvenster:
        voorrang["klokvenster"] = False

    try:
        locale.setlocale(locale.LC_ALL, "")
    except locale.Error:  # een onbekende taalinstelling: dan gewoon zonder
        pass
    venstermaat.vraag(doel=tuple(map(int, args.venster.split("x"))) if args.venster else None)  # te klein? Dan vraagt het programma zelf een groter venster
    demo = args.demo
    if not demo:
        if not alleen_open():
            return 0
        try:
            code, demo = speel(Opslag.open(), voorrang, args)
        finally:
            slot.geef_vrij()
    if demo:
        with DM.zonder_sporen():
            code, _ = speel(Opslag(), voorrang, args, demo=True)
    print(f"{NAAM} · een leerprogramma van {MAKER}")
    return code


def alleen_open():
    """Neemt het slot (kern/slot.py). False als het programma al open is en de gebruiker niet toch wil starten."""
    from .kern import slot
    if slot.neem():
        return True
    print(f"{NAAM} staat al open ({slot.bezet() or 'al een tijdje'}).")
    if slot.met_toets():
        print("Er loopt een toets. Maak die eerst af.")
        return False
    print("Twee keer tegelijk openen kan antwoorden doen verloren gaan.")
    try:
        antwoord = input("Toch starten? Typ j en Enter (anders stopt het): ") if sys.stdin.isatty() else "j"
    except EOFError:
        antwoord = ""
    return antwoord.strip().lower() in ("j", "ja")


def speel(opslag, voorrang, args, demo=False):
    """Het programma met deze opslag, tot het sluit. Geeft (exitcode, wil de gebruiker de demo?)."""
    import curses

    from .kern import foutlog
    from .terminal import achtergrond, thema
    from .terminal.app import App
    houder = {}
    thema.eigen_achtergrond = not achtergrond.is_donker(achtergrond.vraag())   # vóór curses: dan zijn de toetsen van ons

    def draai(win):
        houder["app"] = app = App(win, opslag, voorrang, demo=demo)
        houder["demo"] = app.start(ouder=args.ouder, toets=args.toetsid or ("" if args.toets else None))

    mislukt = None
    try:
        curses.wrapper(draai)
    except (KeyboardInterrupt, SystemExit):
        pass
    except Exception as e:  # laatste vangnet: geen Python-melding voor het kind, wel een logboek
        if args.debug:
            raise
        foutlog.schrijf("buiten het menu", e)
        mislukt = e
    app = houder.get("app")
    if app:
        app.zet_klokvenster(False)
    if houder.get("demo"):
        opslag.sluit()
        return 0, True
    groet = "Tot de volgende keer!"
    if app and app.kind:
        groet = f"Tot de volgende keer, {app.kind.naam}!"
        n, j = app.vandaag()
        if n:
            groet += f" Vandaag: {j} van {n} juist."
    opslag.sluit()
    print(groet)
    if mislukt is not None:
        print("Oei, er ging iets mis en het programma moest stoppen." + ("" if demo or opslag.iets_kwijt else " Je antwoorden zijn bewaard."))
        if not demo:
            print(f"De fout staat in {foutlog.pad()} (bekijk ze met --fouten).")
    if opslag.probleem:
        print(opslag.probleem)
    return (1 if mislukt is not None else 0), False


if __name__ == "__main__":
    sys.exit(main())
