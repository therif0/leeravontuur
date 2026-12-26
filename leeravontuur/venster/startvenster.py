"""Het startvenster op Linux (werk/startvenster.md): zoals Zevenmijl.exe op Windows. Een gewoon venster met tkinter, dat op elk bureaublad werkt.
Is tkinter er niet, dan dezelfde keuzes als tekst in de terminal. Wie het met sudo opent, krijgt alleen het stuk over het wachtwoord.

Wat er te kiezen valt, staat in inhoud/startvenster.json; de logica in kern/startkeuze.py."""

import os
import subprocess
import webbrowser
import sys

from .. import MAKER, NAAM, VERSIE
from ..kern import beheerder
from ..kern.startkeuze import KLEIN, Start, accounts
from . import linux

# het ontwerp: werk/startvenster.md; Windows gebruikt dezelfde kleuren en maten (startvenster/Zevenmijl.cs)
ACHTER, VAK, VAK_OP, TEKST, ZACHT, GOUD, GOUD_OP, RAND, RING = (
    "#1e1e1e", "#303030", "#454545", "#f0f0f0", "#c8c8c8", "#ffd700", "#ffe97a", "#8a8a8a", "#ffffff")
LINKS, RECHTS, MARGE, ONDER = 440, 430, 28, 12            # in beeldpunten bij 100 %
BLOK = 4                                                  # zo groot is een blokje van het beeld bovenaan
RINGDIK, SPLEET = 3, 2                                    # de ring om wat gekozen is, en de donkere spleet ernaast
START, KNOP, LIJST, LINK, WOORD = 54, 38, 32, 19, 76              # hoe hoog; WOORD = hoe breed het woord voor een lijst is
GROOT, GEWOON, FIJN = 21, 15, 13                          # letters
DICHT, OPEN = "  ›", "  ‹"                                 # waar Geavanceerd heen gaat
PROGRAMMA = str(linux.PAKKET.parent / "leeravontuur.py")


def _knopnaam(tekst):
    """'&Start' → ('Start', 0): de letter met een streepje eronder werkt met Alt."""
    plaats = tekst.find("&")
    return tekst.replace("&", "", 1), plaats


class Venster:
    def __init__(self, tk, start, bericht=""):
        from tkinter import font, ttk
        self.tk, self.ttk, self.start = tk, ttk, start
        self.doe = None                 # waarmee het venster sloot: de extra argumenten, of None
        self.wortel = w = tk.Tk(className=NAAM)
        w.withdraw()
        self.schaal = max(1.0, w.winfo_fpixels("1i") / 96)
        familie = font.nametofont("TkDefaultFont", root=w).actual("family")
        self.letters = {n: font.Font(root=w, family=familie, size=-self.px(n), weight="bold" if n == GROOT else "normal") for n in (GROOT, GEWOON, FIJN)}
        w.title(NAAM)
        w.configure(bg=ACHTER)
        w.resizable(False, False)
        w.iconphoto(True, tk.PhotoImage(master=w, file=str(linux.PAKKET / "inhoud" / "icoon" / "zevenmijl.png")))
        self._stijl()
        self._beeld()
        self.links, self.rechts = self._kolom(0, LINKS - 2 * MARGE), self._kolom(1, RECHTS - MARGE - self.ruim)
        self.lijsten = {}
        self._links(bericht)
        self._rechts()
        self._link()
        w.bind("<Escape>", lambda e: w.destroy())
        self._op_het_scherm(midden=True)
        w.deiconify()

    def px(self, n):
        return round(n * self.schaal)

    def scherm(self):
        return self.wortel.winfo_screenwidth() / self.schaal, self.wortel.winfo_screenheight() / self.schaal

    def _stijl(self):
        s = self.ttk.Style(self.wortel)
        s.theme_use("clam")
        s.configure("TCombobox", fieldbackground=VAK, background=VAK, foreground=TEKST, arrowcolor=TEKST, bordercolor=RAND, lightcolor=VAK, darkcolor=VAK,
                    selectbackground=VAK, selectforeground=TEKST, padding=self.px(5), arrowsize=self.px(18))
        s.map("TCombobox", fieldbackground=[("readonly", VAK)], foreground=[("readonly", TEKST)], background=[("active", VAK_OP)])
        for wat, kleur in (("background", VAK), ("foreground", TEKST), ("selectBackground", GOUD), ("selectForeground", ACHTER)):
            self.wortel.option_add(f"*TCombobox*Listbox.{wat}", kleur)
        self.wortel.option_add("*TCombobox*Listbox.font", self.letters[GEWOON])

    def _beeld(self):
        """Hele blokjes, bij elke vergroting. Het beeld is breed genoeg voor het open venster, en wordt rechts afgeknipt."""
        pad, lucht = self.start.beeld()
        klein = self.tk.PhotoImage(master=self.wortel, file=str(pad))
        b, h = klein.width(), klein.height()
        self.wortel.tk.call(klein, "copy", klein, "-from", b - 1, 0, b, h, "-to", b, 0, b + 30, h)       # bij 110 of 130 % is het net te smal
        self.beeld = klein.zoom(round(BLOK * self.schaal))
        kop = self.tk.Canvas(self.wortel, width=1, height=self.beeld.height(), bg=lucht, highlightthickness=0, bd=0)
        kop.create_image(0, 0, image=self.beeld, anchor="nw")
        kop.grid(row=0, column=0, columnspan=2, sticky="ew")

    ruim = RINGDIK + SPLEET             # de plaats voor de ring is er altijd: zo verspringt er niets

    def _kolom(self, nr, breed):
        k = self.tk.Frame(self.wortel, bg=ACHTER)
        rand = self.px(MARGE - self.ruim)
        k.grid(row=1, column=nr, sticky="n", padx=(0 if nr else rand, rand), pady=self.px(ONDER))
        k.breed = breed + 2 * self.ruim
        return k

    def ring(self, waar, breed, hoog, maak):
        """Een vak met de ring om wat maak(ouder) geeft."""
        ring = self.tk.Frame(waar, bg=ACHTER, width=self.px(breed), height=self.px(hoog) + 2 * self.px(RINGDIK) + 2 * self.px(SPLEET))
        ring.pack_propagate(False)
        spleet = self.tk.Frame(ring, bg=ACHTER)
        spleet.pack(fill="both", expand=True, padx=self.px(RINGDIK), pady=self.px(RINGDIK))
        ding, buiten = maak(spleet)
        buiten.pack(fill="both", expand=True, padx=self.px(SPLEET), pady=self.px(SPLEET))
        ding.bind("<FocusIn>", lambda e: ring.configure(bg=RING), add="+")
        ding.bind("<FocusOut>", lambda e: ring.configure(bg=ACHTER), add="+")
        return ring, ding

    def knop(self, waar, sleutel, breed, klik, groot=False, achteraan=""):
        tekst, plaats = _knopnaam(self.start.teksten[sleutel])
        voor, achter, op = (ACHTER, GOUD, GOUD_OP) if groot else (TEKST, VAK, VAK_OP)

        def maak(ouder):
            rand = self.tk.Frame(ouder, bg=GOUD if groot else RAND)
            b = self.tk.Button(rand, text=tekst + achteraan, underline=plaats, command=klik, font=self.letters[GROOT if groot else GEWOON], fg=voor, bg=achter,
                               activeforeground=voor, activebackground=op, relief="flat", bd=0, highlightthickness=0)
            b.pack(fill="both", expand=True, padx=self.px(1), pady=self.px(1))
            return b, rand
        ring, b = self.ring(waar, breed, START if groot else KNOP, maak)
        b.bind("<Return>", lambda e: b.invoke() and None)
        self.wortel.bind(f"<Alt-{tekst[plaats].lower()}>", lambda e: b.winfo_ismapped() and b.invoke())
        return ring, b

    def regel(self, waar, tekst, letter, kleur):
        return self.tk.Label(waar, text=tekst, font=self.letters[letter], fg=kleur, bg=ACHTER, justify="left", wraplength=self.px(LINKS - 2 * MARGE), padx=0, pady=0, bd=0)

    def _lijst(self, i, waar):
        rij = self.tk.Frame(waar, bg=ACHTER)
        rij.pack(fill="x")
        self.regel(rij, i["naam"], GEWOON, TEKST).place(x=self.px(self.ruim), rely=.5, anchor="w")

        def maak(ouder):
            c = self.ttk.Combobox(ouder, values=[k["naam"] for k in i["keuzes"]], state="readonly", font=self.letters[GEWOON])
            return c, c
        ring, c = self.ring(rij, waar.breed - WOORD, LIJST, maak)
        ring.pack(side="right")

        def gekozen(_):
            self.start.kies(i["id"], i["keuzes"][c.current()])
            c.selection_clear()
        c.bind("<<ComboboxSelected>>", gekozen)
        self.lijsten[i["id"]] = c
        self._toon(i)

    def _toon(self, i):
        self.lijsten[i["id"]].current(i["keuzes"].index(self.start.gekozen[i["id"]]))

    def _links(self, bericht):
        k, t = self.links, self.start.teksten
        tussen, rand = self.px(4), self.px(self.ruim)
        self.regel(k, t["motto"], GEWOON, ZACHT).pack(anchor="w", padx=rand, pady=(0, 2 * tussen))
        ring, start = self.knop(k, "start", k.breed, lambda: self.klaar(), groot=True)
        ring.pack(pady=(0, tussen))
        start.focus_set()
        rij = self.tk.Frame(k, bg=ACHTER)
        rij.pack(fill="x", pady=(0, tussen))
        for sleutel, extra, kant in (("toetsen", "--toets", "left"), ("ouder", "--ouder", "right")):
            self.knop(rij, sleutel, k.breed / 2, lambda e=extra: self.klaar(e))[0].pack(side=kant)
        for i in self.start.instellingen:
            if not i["geavanceerd"]:
                self._lijst(i, k)
        ring, self.meer = self.knop(k, "geavanceerd", k.breed, self.wissel, achteraan=DICHT)
        ring.pack(pady=(tussen, 0))
        if bericht:
            self.regel(k, bericht, FIJN, TEKST).pack(anchor="w", padx=rand, pady=(tussen, 0))
        self.regel(k, f"{VERSIE} · © {MAKER}", FIJN, ZACHT).pack(anchor="w", padx=rand, pady=(self.px(7), 0))

    def _rechts(self):
        for i in self.start.instellingen:
            if i["geavanceerd"]:
                self._lijst(i, self.rechts)
        self.knop(self.rechts, "standaard", self.rechts.breed, self._alles_aanbevolen)[0].pack(pady=(self.px(6), 0))
        self.rechts.grid_remove()

    def _link(self):
        """Rechtsonder in de linkerkolom, maar als laatste gemaakt: dan komt Tab er ook als laatste."""
        tekst, _ = _knopnaam(self.start.teksten["voorwaarden"])
        letter = self.letters[FIJN].copy()
        letter.configure(underline=True)

        def maak(ouder):
            b = self.tk.Button(ouder, text=tekst, command=self.open_voorwaarden, font=letter, fg=TEKST, bg=ACHTER, activeforeground=RING, activebackground=ACHTER,
                               cursor="hand2", relief="flat", bd=0, highlightthickness=0, padx=0, pady=0)
            return b, b
        ring, self.voorwaarden = self.ring(self.wortel, letter.measure(tekst) / self.schaal + 2 * self.ruim + 4, LINK, maak)
        ring.place(in_=self.links, relx=1, rely=1, y=self.px(self.ruim), anchor="se")
        self.voorwaarden.bind("<Return>", lambda e: self.voorwaarden.invoke() and None)
        self.wortel.bind("<Alt-v>", lambda e: self.voorwaarden.invoke())

    def open_voorwaarden(self):
        if not webbrowser.open(self.start.adres_voorwaarden):
            self.voorwaarden.configure(text=self.start.adres_voorwaarden.split("//")[1])      # geen browser: dan toch het adres

    def wissel(self):
        """Geavanceerd gaat naar rechts open: naar onder past het niet op een kleine laptop."""
        open_ = not self.rechts.winfo_ismapped()
        if open_:
            self.rechts.grid()
        else:
            self.rechts.grid_remove()
            self.meer.focus_set()
        self.meer.configure(text=_knopnaam(self.start.teksten["geavanceerd"])[0] + (OPEN if open_ else DICHT))
        self._op_het_scherm()

    def _op_het_scherm(self, midden=False):
        w = self.wortel
        w.update_idletasks()
        over_x, over_y = w.winfo_screenwidth() - w.winfo_reqwidth(), w.winfo_screenheight() - w.winfo_reqheight()
        if midden:
            w.geometry(f"+{max(0, over_x // 2)}+{max(0, over_y // 3)}")
        elif w.winfo_x() > over_x:      # het open venster zou rechts van het scherm vallen
            w.geometry(f"+{max(0, over_x)}+{w.winfo_y()}")

    def _alles_aanbevolen(self):
        self.start.standaard()
        self.start.bewaar()
        for i in self.start.instellingen:
            self._toon(i)

    def klaar(self, *extra):
        self.doe = (self.start.maat(self.scherm()), extra)
        self.wortel.destroy()


def _opdracht(start, maat, extra):
    return [sys.executable, PROGRAMMA, *start.argumenten(maat, extra)]


def _in_dit_venster(opdracht):
    os.execv(opdracht[0], opdracht)


def _meld(tk, tekst):
    if sys.stdin and sys.stdin.isatty():
        print(tekst)
    elif tk:
        from tkinter import messagebox
        wortel = tk.Tk(className=NAAM)
        wortel.withdraw()
        messagebox.showinfo(NAAM, tekst, parent=wortel)
        wortel.destroy()
    return 1


def _start(tk, start, maat, extra):
    """In een nieuw venster van de juiste maat; lukt dat niet, dan in de terminal waar we al in zitten."""
    opdracht = _opdracht(start, maat, extra)
    if linux.open_terminal(maat, opdracht, linux.PAKKET.parent):
        return 0
    if sys.stdin and sys.stdin.isatty():
        _in_dit_venster(opdracht)
    return _meld(tk, start.teksten["geen_terminal"])


def _tkinter():
    """tkinter, als het er is en er een bureaublad is om het op te tonen."""
    if not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        return None
    try:
        import tkinter as tk
        from tkinter import font
        w = tk.Tk()
        try:
            font.nametofont("TkDefaultFont", root=w).actual("family")    # zonder één lettertype op de computer kan er geen venster komen
        finally:
            w.destroy()
        return tk
    except Exception:  # noqa: BLE001 (niet geïnstalleerd, of het scherm wil niet: dan de tekst)
        return None


# ---- als tekst in de terminal -------------------------------------------------------------
def _nummer(vraag, aantal):
    """Het gekozen nummer vanaf 1, of None bij Enter, een ander teken of Ctrl+C."""
    try:
        antwoord = input(vraag).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return None
    return int(antwoord) if antwoord.isdecimal() and 1 <= int(antwoord) <= aantal else None


def _lijst(titel, regels):
    print(f"\n{titel}\n")
    for n, r in enumerate(regels, 1):
        print(f"  {n}. {r}")
    print()


def als_tekst(start, bericht=""):
    """Dezelfde keuzes als het venster. Geeft de extra argumenten om mee te starten, of None."""
    t = {k: _knopnaam(v)[0] for k, v in start.teksten.items()}
    if bericht:
        print(f"\n{bericht}")
    while True:
        _lijst(f"{NAAM}: {t['motto']}", [t["start"], t["toetsen"], t["ouder"], *(f"{i['naam']}: {start.gekozen[i['id']]['naam']}" for i in start.instellingen),
                                         t["standaard"], t["sluiten"]])
        n = _nummer(t["kies"], len(start.instellingen) + 5)
        if n in (1, 2, 3):
            return ((), ("--toets",), ("--ouder",))[n - 1]
        if n is None or n == len(start.instellingen) + 5:
            return None
        if n == len(start.instellingen) + 4:
            start.standaard()
            start.bewaar()
            continue
        i = start.instellingen[n - 4]
        _lijst(i["naam"], [*(k["naam"] for k in i["keuzes"]), t["terug"]])
        keuze = _nummer(t["kies"], len(i["keuzes"]))
        if keuze:
            start.kies(i["id"], i["keuzes"][keuze - 1])


def als_beheerder(start):
    """Alleen het wachtwoord: als beheerder oefenen zou de gegevens van een andere gebruiker openen."""
    t = {k: _knopnaam(v)[0] for k, v in start.teksten.items()}
    wie = accounts()
    print(f"\n{t['beheerder_titel']}\n\n{t['beheerder_uitleg'] if wie else t['geen_gegevens']}")
    if not wie:
        return 1
    _lijst(t["account"], [*(f"{naam}: {t['wis'].lower()}" for naam, _ in wie), t["sluiten"]])
    n = _nummer(t["kies"], len(wie))
    if n is None:
        print(t["niets_veranderd"])
        return 1
    code = subprocess.run([sys.executable, PROGRAMMA, "--wachtwoord-wissen", str(wie[n - 1][1])]).returncode     # het programma wist zelf, en zegt zelf wat er gebeurde
    print(f"\n{t['beheerder_tip']}")
    return code


def main(extra=()):
    """extra = meteen starten met deze argumenten (bv. --toets), zonder iets te vragen."""
    start = Start()
    if beheerder.is_beheerder():
        return als_beheerder(start)
    tk = _tkinter()
    if extra:
        return _start(tk, start, start.maat(_scherm(tk)), extra)
    bericht = start.teksten["in_menu"] if linux.in_menu_bij_start() else ""
    if tk:
        venster = Venster(tk, start, bericht)
        venster.wortel.mainloop()
        return _start(tk, start, *venster.doe) if venster.doe else 0
    if not (sys.stdin and sys.stdin.isatty()):        # vanuit het menu, zonder tkinter: de keuzes in een terminal
        return 0 if linux.open_terminal(KLEIN, [sys.executable, PROGRAMMA, "--startvenster"], linux.PAKKET.parent) else 1
    doe = als_tekst(start, bericht)
    if doe is not None:
        _in_dit_venster(_opdracht(start, start.maat(), doe))
    return 0


def _scherm(tk):
    if not tk:
        return None
    wortel = tk.Tk()
    wortel.withdraw()
    schaal = max(1.0, wortel.winfo_fpixels("1i") / 96)
    maat = wortel.winfo_screenwidth() / schaal, wortel.winfo_screenheight() / schaal
    wortel.destroy()
    return maat
