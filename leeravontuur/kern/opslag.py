"""De databank (SQLite): kinderen, instellingen per kind, sessies en antwoorden.

Afspraken:
- Alles wat bewaard wordt, gaat via deze klasse.
- Antwoorden worden alleen toegevoegd, nooit aangepast (een trigger bewaakt dat).
- Elk record heeft een UUID en tijdstempels; het schema groeit via MIGRATIES.
- Lukt bewaren of lezen niet, dan werkt het programma gewoon verder (en meldt het één keer een probleem).
- Elke dag een reservekopie (map 'reserve', ververst bij het afsluiten), en altijd een kopie vóór een migratie. Is het bestand beschadigd, leeg of weg,
  dan komt de nieuwste goede kopie terug (een beschadigd bestand gaat opzij).
- Een kopie komt pas in de plaats van de vorige als ze nagekeken is, en nooit van een databank zonder kinderen. Elke kopie heeft een volgnummer: de
  klok van de computer kan fout staan.
"""

import json
import os
import shutil
import sqlite3
import uuid
from contextlib import contextmanager
from dataclasses import asdict, dataclass, replace
from datetime import datetime
from pathlib import Path

from . import instellingen as inst_mod
from . import klok
from .instellingen import Instellingen
from .paden import data_map

BESTAND = "leeravontuur.db"
RESERVE = "reserve"   # map naast de databank met reservekopieën
BEZIG = "bezig.tmp"   # een kopie die nog niet nagekeken is
DAGKOPIEEN = 7        # zoveel dagelijkse kopieën blijven bewaard
MIGRATIEKOPIEEN = 3   # en zoveel kopieën van vóór een migratie

MIGRATIES = [
    # versie 1: kinderen, instellingen, sessies, antwoorden
    """
    CREATE TABLE algemeen (
        sleutel TEXT PRIMARY KEY,
        waarde  TEXT
    );
    CREATE TABLE kinderen (
        id         TEXT PRIMARY KEY,
        naam       TEXT NOT NULL,
        leerjaar   TEXT NOT NULL,
        aangemaakt TEXT NOT NULL,
        gewijzigd  TEXT NOT NULL
    );
    CREATE TABLE instellingen (
        kind_id   TEXT PRIMARY KEY REFERENCES kinderen(id) ON DELETE CASCADE,
        data      TEXT NOT NULL,
        gewijzigd TEXT NOT NULL
    );
    CREATE TABLE sessies (
        id          TEXT PRIMARY KEY,
        kind_id     TEXT NOT NULL REFERENCES kinderen(id) ON DELETE CASCADE,
        modus       TEXT NOT NULL,
        vaardigheid TEXT NOT NULL,
        leerjaar    TEXT NOT NULL,
        start       TEXT NOT NULL,
        einde       TEXT
    );
    CREATE TABLE antwoorden (
        id          TEXT PRIMARY KEY,
        sessie_id   TEXT NOT NULL REFERENCES sessies(id) ON DELETE CASCADE,
        kind_id     TEXT NOT NULL REFERENCES kinderen(id) ON DELETE CASCADE,
        tijdstip    TEXT NOT NULL,
        dag         TEXT NOT NULL,
        vaardigheid TEXT NOT NULL,
        leerjaar    TEXT NOT NULL,
        modus       TEXT NOT NULL,
        sleutel     TEXT NOT NULL,
        vraag       TEXT NOT NULL,
        gegeven     TEXT NOT NULL,
        juist       INTEGER NOT NULL,
        diagnose    TEXT,
        tijd_ms     INTEGER NOT NULL,
        hulp        INTEGER NOT NULL DEFAULT 0,
        extra       TEXT
    );
    CREATE INDEX antwoorden_kind_dag ON antwoorden(kind_id, dag);
    CREATE INDEX antwoorden_kind_sleutel ON antwoorden(kind_id, sleutel);
    CREATE TRIGGER antwoorden_alleen_toevoegen BEFORE UPDATE ON antwoorden
    BEGIN
        SELECT RAISE(ABORT, 'antwoorden worden alleen toegevoegd, niet aangepast');
    END;
    """,
    # versie 2: optionele pincode per kind, het juiste antwoord bij elke vraag (voor rapporten)
    """
    ALTER TABLE kinderen ADD COLUMN pincode TEXT;
    ALTER TABLE antwoorden ADD COLUMN verwacht TEXT;
    """,
    # versie 3: de herhaalbak (Leitner): foute onderwerpen komen op latere dagen terug
    """
    CREATE TABLE herhaalbak (
        id          TEXT PRIMARY KEY,
        kind_id     TEXT NOT NULL REFERENCES kinderen(id) ON DELETE CASCADE,
        vaardigheid TEXT NOT NULL,
        onderwerp   TEXT NOT NULL,
        data        TEXT NOT NULL,
        bak         INTEGER NOT NULL,
        volgende    TEXT NOT NULL,
        toegevoegd  TEXT NOT NULL,
        gewijzigd   TEXT NOT NULL,
        UNIQUE (kind_id, vaardigheid, onderwerp)
    );
    CREATE INDEX herhaalbak_kind_volgende ON herhaalbak(kind_id, volgende);
    """,
    # versie 4: punten (logboek: elke wijziging met reden) en de avatar per kind
    """
    CREATE TABLE punten (
        id       TEXT PRIMARY KEY,
        kind_id  TEXT NOT NULL REFERENCES kinderen(id) ON DELETE CASCADE,
        tijdstip TEXT NOT NULL,
        dag      TEXT NOT NULL,
        punten   INTEGER NOT NULL,
        reden    TEXT NOT NULL,
        sleutel  TEXT
    );
    CREATE INDEX punten_kind ON punten(kind_id, tijdstip);
    CREATE TABLE avatar (
        kind_id   TEXT PRIMARY KEY REFERENCES kinderen(id) ON DELETE CASCADE,
        config    TEXT NOT NULL,
        gewijzigd TEXT NOT NULL
    );
    """,
    # versie 5: de winkel (wat het kind bezit, en pakjes die nog onderweg zijn) en opgeslagen combinaties
    """
    CREATE TABLE bezit (
        kind_id         TEXT NOT NULL REFERENCES kinderen(id) ON DELETE CASCADE,
        laag            TEXT NOT NULL,
        sleutel         TEXT NOT NULL,
        gekocht         TEXT NOT NULL,
        prijs           INTEGER NOT NULL,
        geleverd        INTEGER NOT NULL,
        levering        TEXT,
        challenge_juist INTEGER,
        PRIMARY KEY (kind_id, laag, sleutel)
    );
    CREATE TABLE outfits (
        id         TEXT PRIMARY KEY,
        kind_id    TEXT NOT NULL REFERENCES kinderen(id) ON DELETE CASCADE,
        naam       TEXT NOT NULL,
        config     TEXT NOT NULL,
        aangemaakt TEXT NOT NULL
    );
    """,
    # versie 6: opmerkingen met context (F12 en Zeg het ons; ouder/leraar beslist of ze verstuurd worden)
    """
    CREATE TABLE opmerkingen (
        id       TEXT PRIMARY KEY,
        tijdstip TEXT NOT NULL,
        kind_id  TEXT REFERENCES kinderen(id) ON DELETE SET NULL,
        naam     TEXT NOT NULL,
        bron     TEXT NOT NULL,
        tekst    TEXT NOT NULL,
        context  TEXT NOT NULL,
        versie   TEXT NOT NULL,
        status   TEXT NOT NULL DEFAULT 'nieuw',
        notitie  TEXT NOT NULL DEFAULT ''
    );
    CREATE INDEX opmerkingen_tijdstip ON opmerkingen(tijdstip);
    """,
]

# deze velden van Instellingen staan in de tabel kinderen, de rest in instellingen.data
_IN_KINDEREN = ("naam", "leerjaar")


class OpslagFout(Exception):
    pass


@dataclass(frozen=True)
class Kind:
    id: str
    naam: str
    leerjaar: str


ONLEESBAAR = (sqlite3.Error, UnicodeDecodeError)   # zit de schade in een naam in de databank, dan geeft Python de fout, niet SQLite


def _beschadigd(fout):
    """Is dit een beschadigd bestand (en niet bv. een vergrendelde databank)?"""
    if not isinstance(fout, sqlite3.Error):
        return True
    if isinstance(fout, sqlite3.OperationalError):
        return False
    tekst = str(fout).lower()
    return "not a database" in tekst or "malformed" in tekst or "corrupt" in tekst


def _goed(pad):
    """Is dit een databank die heel is en waar iets in staat (minstens één kind)? Dan is ze het bewaren en terugzetten waard."""
    try:
        if not pad.stat().st_size:
            return False
        con = sqlite3.connect(str(pad))
        try:
            return con.execute("PRAGMA quick_check").fetchone()[0] == "ok" and \
                con.execute("SELECT versie FROM schema").fetchone()[0] <= len(MIGRATIES) and \
                con.execute("SELECT 1 FROM kinderen LIMIT 1").fetchone() is not None
        finally:
            con.close()
    except (OSError, TypeError, *ONLEESBAAR):
        return False


def _nummer(pad):
    """Het volgnummer van een reservekopie (de user_version, bytes 60-63 van een SQLite-bestand); 0 = van vóór 1.37.4, of onleesbaar."""
    try:
        with open(pad, "rb") as f:
            return int.from_bytes(f.read(64)[60:], "big")
    except OSError:
        return 0


def _oud_naar_nieuw(map_, patroon="leeravontuur-*.db"):
    return sorted(map_.glob(patroon), key=lambda k: (_nummer(k), k.stat().st_mtime))


def _ruim_op(map_, patroon, bewaar):
    """Houd alleen de nieuwste `bewaar` bestanden die op het patroon passen."""
    try:
        for oud in _oud_naar_nieuw(map_, patroon)[:-bewaar]:
            oud.unlink()
    except OSError:
        pass


def _wis_opdrachten(con, kind_id):
    """[(opdracht, waarden)] die alles van dit kind wissen, in elke versie van de databank: elke tabel met een kind_id, en in `algemeen` elke
    sleutel met zijn id. Zo is ook wat er later bij komt, vanzelf mee gewist."""
    tabellen = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type = 'table'")]
    uit = [(f"DELETE FROM {t} WHERE kind_id = ?", (kind_id,)) for t in tabellen
           if any(k[1] == "kind_id" for k in con.execute(f"PRAGMA table_info({t})"))]
    uit.sort(key=lambda o: "antwoorden" not in o[0])   # antwoorden verwijzen naar sessies
    if "algemeen" in tabellen:
        uit.append(("DELETE FROM algemeen WHERE instr(sleutel, ?) OR (sleutel = 'laatste_kind' AND waarde = ?)", (kind_id, kind_id)))
    return [*uit, ("DELETE FROM kinderen WHERE id = ?", (kind_id,))]


def _wis_in_kopie(pad, kind_id):
    """Wist dit kind uit een reservekopie. De kopie blijft even oud (volgnummer en tijdstip). False als het niet lukte."""
    try:
        tijden = pad.stat()
        con = sqlite3.connect(str(pad), timeout=5)
        try:
            con.execute("PRAGMA foreign_keys = ON")
            if con.execute("SELECT 1 FROM kinderen WHERE id = ?", (kind_id,)).fetchone():
                with con:
                    for opdracht, waarden in _wis_opdrachten(con, kind_id):
                        con.execute(opdracht, waarden)
            con.execute("VACUUM")   # ook als het kind er al uit was: een vorige keer lukte dit misschien niet
        finally:
            con.close()
        os.utime(pad, (tijden.st_atime, tijden.st_mtime))
        return True
    except (OSError, sqlite3.Error):
        return not pad.exists() or not pad.stat().st_size


def _json(tekst, standaard):
    """JSON uit de databank lezen; is het beschadigd, dan de standaardwaarde (geen crash)."""
    try:
        return json.loads(tekst)
    except (TypeError, ValueError):
        return standaard


def _nieuw_id():
    return str(uuid.uuid4())


class Opslag:
    def __init__(self, pad=":memory:"):
        self.pad = str(pad)
        self.probleem = None  # tekst als er iets niet bewaard kon worden
        self.bewaart = True        # lukte de laatste keer bewaren? (de waarschuwing bovenaan elk scherm)
        self.leest = True          # lukte de laatste leesopdracht? (niets gevonden is iets anders dan niet kunnen lezen)
        self.net_mislukt = False   # mislukte er iets sinds de laatste toets? (dan zegt het scherm geen "✔ bewaard"; terminal/scherm.py)
        self.iets_kwijt = False    # mislukte er in deze sessie ooit iets?
        self._nood = False         # de databank ging niet open: alles staat alleen in het geheugen
        self._stand = 0   # con.total_changes bij de vorige keer bewaren
        self._samen, self._mislukt = 0, False   # samen(): hoe diep, en ging er al iets mis?
        self.con = sqlite3.connect(self.pad, timeout=5)  # wacht even als een ander programma schrijft
        try:
            self.con.row_factory = sqlite3.Row
            self.con.execute("PRAGMA foreign_keys = ON")
            self._migreer()
        except Exception:
            self.con.close()  # anders blijft het bestand vergrendeld (Windows)
            raise

    @classmethod
    def open(cls, pad=None):
        """Opent de databank in de datamap en maakt (één keer per dag) een reservekopie.

        Is het bestand beschadigd, leeg of weg, dan komt de nieuwste goede reservekopie terug.
        Lukt openen helemaal niet: een databank in het geheugen + een melding."""
        pad = Path(pad) if pad else data_map() / BESTAND
        try:
            pad.parent.mkdir(parents=True, exist_ok=True)
            try:
                if not pad.exists() or not pad.stat().st_size:
                    opslag = cls._herstel(pad, "weg")
                else:
                    opslag = cls(pad)
                    opslag.controleer()
            except ONLEESBAAR as e:
                if not _beschadigd(e):
                    raise
                opslag = cls._herstel(pad)
        except (OSError, sqlite3.Error, OpslagFout) as e:
            opslag = cls(":memory:")
            opslag.probleem = f"Je vooruitgang wordt nu niet bewaard ({e})."
            opslag._nood = opslag.iets_kwijt = True
            opslag.bewaart = False
            return opslag
        opslag.dagkopie()
        opslag.zet_om_uit_json(inst_mod.pad())
        return opslag

    def controleer(self):
        """Geeft een sqlite3.DatabaseError als het bestand beschadigd is."""
        try:
            uitslag = self.con.execute("PRAGMA quick_check").fetchone()[0]
        except ONLEESBAAR:
            self.con.close()
            raise
        if uitslag != "ok":
            self.con.close()
            raise sqlite3.DatabaseError(f"database disk image is malformed ({uitslag})")

    # ---- reservekopieën ---------------------------------------------------------

    def reserve_map(self):
        return Path(self.pad).parent / RESERVE

    def _kopie(self, naam):
        """Een veilige kopie (sqlite-backup, ook terwijl de databank open is), of None. Mag nooit crashen. De vorige kopie met deze naam verdwijnt
        pas als de nieuwe er heel staat."""
        if self.pad == ":memory:":
            return None
        try:
            map_ = self.reserve_map()
            map_.mkdir(parents=True, exist_ok=True)
            doel, bezig = map_ / naam, map_ / BEZIG
            bezig.unlink(missing_ok=True)
            kopie = sqlite3.connect(str(bezig))
            try:
                self.con.backup(kopie)
                kopie.execute(f"PRAGMA user_version = {max(map(_nummer, map_.glob('leeravontuur-*.db')), default=0) + 1}")
            finally:
                kopie.close()
            if not _goed(bezig):   # ook: nog geen enkel kind
                bezig.unlink()
                return None
            bezig.replace(doel)
            return doel
        except (OSError, sqlite3.Error):
            self._ruim_bezig()
            return None

    def _ruim_bezig(self):
        """Een halve kopie (volle schijf) niet laten staan."""
        try:
            (self.reserve_map() / BEZIG).unlink(missing_ok=True)
        except OSError:
            pass

    def dagkopie(self):
        """Eén reservekopie per dag; de oudste verdwijnen (er blijven er DAGKOPIEEN)."""
        if self.pad == ":memory:":
            return
        if not _goed(self.reserve_map() / f"leeravontuur-{klok.dag()}.db"):
            self._kopie(f"leeravontuur-{klok.dag()}.db")
        _ruim_op(self.reserve_map(), "leeravontuur-????-??-??.db", DAGKOPIEEN)

    @classmethod
    def _herstel(cls, pad, wat="beschadigd"):
        """Het bestand is beschadigd of weg: zet de nieuwste goede reservekopie terug. Een beschadigd bestand blijft opzij bewaard."""
        kopie = next((k for k in reversed(_oud_naar_nieuw(pad.parent / RESERVE)) if _goed(k)), None)
        klaar = pad.with_name(BEZIG)
        if kopie:   # eerst de kopie klaarzetten: lukt dat niet (volle schijf), dan is er nog niets veranderd
            shutil.copy2(kopie, klaar)
        opzij = None
        if wat == "beschadigd":
            opzij = pad.with_name(f"{pad.name}.beschadigd-{klok.nu():%Y%m%d-%H%M%S}")
            pad.replace(opzij)
        pad.with_name(f"{pad.name}-journal").unlink(missing_ok=True)   # hoort bij het oude bestand
        if kopie:
            klaar.replace(pad)
        opslag = cls(pad)
        bewaard = f" (het beschadigde bestand: {opzij.name})" if opzij else ""
        if kopie:
            opslag.probleem = (f"De databank was {wat}. De reservekopie van {klok.van_bestand(kopie):%d/%m/%Y %H:%M} is teruggezet{bewaard}.")
        elif opzij:
            opslag.probleem = f"De databank was beschadigd en er was geen reservekopie. Er is een nieuwe gestart{bewaard}."
        return opslag

    # ---- schema --------------------------------------------------------------

    @property
    def versie(self):
        return self.con.execute("SELECT versie FROM schema").fetchone()[0]

    def _migreer(self):
        c = self.con
        c.execute("CREATE TABLE IF NOT EXISTS schema (versie INTEGER NOT NULL)")
        if c.execute("SELECT versie FROM schema").fetchone() is None:
            c.execute("INSERT INTO schema VALUES (0)")
            c.commit()
        huidig = self.versie
        if not isinstance(huidig, int) or (not huidig and c.execute("SELECT 1 FROM sqlite_master WHERE name = 'kinderen'").fetchone()):
            raise sqlite3.DatabaseError("malformed (de versie)")   # er staan gegevens in, maar niet van welke versie
        if huidig > len(MIGRATIES):
            raise OpslagFout("de databank is van een nieuwere versie van het programma")
        if 0 < huidig < len(MIGRATIES):  # een bestaande databank wordt omgezet: eerst een kopie
            if self.con.execute("SELECT 1 FROM kinderen LIMIT 1").fetchone() and \
                    self.pad != ":memory:" and not self._kopie(f"leeravontuur-voor-v{len(MIGRATIES)}.db"):
                self.controleer()   # beschadigd? Dan zet open() een reservekopie terug
                raise OpslagFout("een reservekopie maken lukte niet; er is niets veranderd")
            _ruim_op(self.reserve_map(), "leeravontuur-voor-v*.db", MIGRATIEKOPIEEN)
        for nr in range(huidig + 1, len(MIGRATIES) + 1):
            try:
                c.executescript(f"BEGIN;\n{MIGRATIES[nr - 1]}\nUPDATE schema SET versie = {nr};\nCOMMIT;")
            except sqlite3.Error:
                try:
                    c.execute("ROLLBACK")
                except sqlite3.Error:
                    pass
                raise

    def _schrijf(self, sql, waarden=()):
        """Een schrijfopdracht die het programma nooit laat crashen."""
        if self._mislukt:   # in samen(): een eerdere opdracht lukte niet, dan ook deze niet
            return False
        try:
            self.con.execute(sql, waarden)
            if not self._samen:
                self._leg_vast()
            return True
        except sqlite3.IntegrityError as e:
            if self.iets_kwijt and "FOREIGN KEY" in str(e):   # hoort bij iets dat eerder niet bewaard raakte (een sessie, een kind)
                self._niet_bewaard(e)
                self._mislukt = self._samen > 0
                return False
            self.con.rollback()
            raise
        except sqlite3.Error as e:
            self._niet_bewaard(e)
            self._mislukt = self._samen > 0
            return False

    def _leg_vast(self):
        """Wat er klaarstaat, komt nu echt in het bestand."""
        iets, self._stand = self.con.total_changes != self._stand, self.con.total_changes
        self.con.commit()
        if iets:   # een opdracht die niets verandert, zegt niet of de schijf vol is
            self.bewaart = not self._nood
            self.net_mislukt = self.net_mislukt or self._nood

    def _niet_bewaard(self, fout):
        self.con.rollback()
        self._stand = self.con.total_changes
        self.probleem = f"Bewaren lukte niet ({fout})."
        self.bewaart, self.net_mislukt, self.iets_kwijt = False, True, True

    @contextmanager
    def samen(self):
        """Alles wat in dit blok geschreven wordt, komt samen in de databank of helemaal niet (bv. een antwoord, zijn
        punten en de stand van de reeks), ook als de computer net dan uitvalt. Mag in elkaar zitten."""
        self._samen += 1
        try:
            yield
        except BaseException:
            self.con.rollback()
            self._mislukt = self._samen > 1   # ook wat er in het buitenste blok nog volgt
            raise
        finally:
            self._samen -= 1
            if not self._samen:
                mislukt, self._mislukt = self._mislukt, False
                try:
                    if mislukt:
                        self.con.rollback()
                    else:
                        self._leg_vast()
                except sqlite3.Error as e:
                    self._niet_bewaard(e)

    def _lees(self, sql, waarden=()):
        """De rijen van een leesopdracht. Lukt lezen niet (bv. de databank is vergrendeld of beschadigd), dan een
        lege lijst en een melding: het programma mag daardoor nooit crashen."""
        self.leest = True
        try:
            return self.con.execute(sql, waarden).fetchall()
        except (sqlite3.Error, UnicodeDecodeError) as e:
            self.leest = False
            self.probleem = f"Lezen uit de databank lukte niet ({e})."
            return []

    def _een(self, sql, waarden=(), standaard=None):
        rijen = self._lees(sql, waarden)
        return rijen[0] if rijen else standaard

    def sluit(self):
        """Sluit de databank en ververst de reservekopie van vandaag (zo is een teruggezette kopie zo recent
        mogelijk: van de laatste keer dat het programma gewoon afgesloten werd)."""
        try:
            self._kopie(f"leeravontuur-{klok.dag()}.db")
        finally:
            self.con.close()

    # ---- algemeen --------------------------------------------------------------

    def algemeen(self, sleutel, standaard=None):
        rij = self._een("SELECT waarde FROM algemeen WHERE sleutel = ?", (sleutel,))
        return rij[0] if rij else standaard

    def zet_algemeen(self, sleutel, waarde, nieuw=True):
        """nieuw=False: alleen als het er nog staat. Wat een 2de venster intussen wegdeed, komt dan niet terug."""
        if not nieuw:
            self._schrijf("UPDATE algemeen SET waarde = ? WHERE sleutel = ?", (waarde, sleutel))
            return
        self._schrijf("INSERT INTO algemeen (sleutel, waarde) VALUES (?, ?) "
                      "ON CONFLICT(sleutel) DO UPDATE SET waarde = excluded.waarde", (sleutel, waarde))

    def verwijder_algemeen(self, sleutel):
        """True als er echt iets weg is (False: het was er al niet meer, bv. door een 2de venster, of het lukte niet)."""
        voor = self.con.total_changes
        return self._schrijf("DELETE FROM algemeen WHERE sleutel = ?", (sleutel,)) and self.con.total_changes > voor

    def algemeen_met(self, begin):
        """[(sleutel, waarde)] van alles waarvan de sleutel zo begint."""
        rijen = self._lees("SELECT sleutel, waarde FROM algemeen WHERE substr(sleutel, 1, ?) = ? ORDER BY sleutel",
                           (len(begin), begin))
        return [(r[0], r[1]) for r in rijen]

    # ---- kinderen en instellingen ---------------------------------------------

    def kinderen(self):
        """De kinderen met een account op deze computer."""
        gasten = self._gasten()
        return [k for k in self._alle_kinderen() if k.id not in gasten]

    def _alle_kinderen(self):
        rijen = self._lees("SELECT id, naam, leerjaar FROM kinderen ORDER BY naam COLLATE NOCASE, aangemaakt")
        return [Kind(r["id"], r["naam"], r["leerjaar"]) for r in rijen]

    # Een gast maakt hier alleen een toets (kern/toetsen/toetsmap.py): `gast:<kind>` = "hier", of "elders" = het werk
    # komt van een andere computer. Hij staat niet bij de kinderen, in geen rapport en in geen keuzelijst.

    def _gasten(self):
        return {sleutel.split(":", 1)[1]: waar for sleutel, waar in self.algemeen_met("gast:")}

    def gasten(self):
        gasten = self._gasten()
        return [k for k in self._alle_kinderen() if gasten.get(k.id) == "hier"]

    def is_gast(self, kind_id):
        return self.algemeen(f"gast:{kind_id}") is not None

    def van_elders(self, kind_id):
        return self.algemeen(f"gast:{kind_id}") == "elders"

    def gast(self, naam, leerjaar, kind_id=None):
        """Een nieuwe gast. kind_id = zijn id op de andere computer waar hij werkt."""
        kind, nu = Kind(kind_id or _nieuw_id(), naam, leerjaar), klok.iso()
        with self.samen():
            self._schrijf("INSERT INTO kinderen (id, naam, leerjaar, aangemaakt, gewijzigd) VALUES (?, ?, ?, ?, ?)",
                          (kind.id, naam, leerjaar, nu, nu))
            self.zet_algemeen(f"gast:{kind.id}", "elders" if kind_id else "hier")
        return self.kind(kind.id)   # None als bewaren niet lukte

    def kind(self, kind_id):
        r = self._een("SELECT id, naam, leerjaar FROM kinderen WHERE id = ?", (kind_id,))
        return Kind(r["id"], r["naam"], r["leerjaar"]) if r else None

    def nieuw_kind(self, naam, leerjaar, inst=None):
        inst = replace(inst or Instellingen(), naam=naam, leerjaar=leerjaar).gecontroleerd()
        kind_id, nu = _nieuw_id(), klok.iso()
        with self.samen():
            self._schrijf("INSERT INTO kinderen (id, naam, leerjaar, aangemaakt, gewijzigd) VALUES (?, ?, ?, ?, ?)",
                          (kind_id, inst.naam, inst.leerjaar, nu, nu))
            self._schrijf("INSERT INTO instellingen (kind_id, data, gewijzigd) VALUES (?, ?, ?)",
                          (kind_id, self._data(inst), nu))
        return self.kind(kind_id)   # None als bewaren niet lukte

    @staticmethod
    def _data(inst):
        return json.dumps({k: v for k, v in asdict(inst).items() if k not in _IN_KINDEREN}, ensure_ascii=False)

    def instellingen_van(self, kind_id):
        kind = self.kind(kind_id)
        if kind is None:
            raise OpslagFout(f"onbekend kind {kind_id}")
        rij = self._een("SELECT data FROM instellingen WHERE kind_id = ?", (kind_id,))
        data = _json(rij[0], {}) if rij else {}
        if not isinstance(data, dict):
            data = {}
        velden = {f for f in Instellingen.__dataclass_fields__ if f not in _IN_KINDEREN}
        inst = Instellingen(**{k: v for k, v in data.items() if k in velden})
        inst.naam, inst.leerjaar = kind.naam, kind.leerjaar
        return inst.gecontroleerd()

    def bewaar_instellingen(self, kind_id, inst):
        inst = replace(inst).gecontroleerd()
        nu = klok.iso()
        self._schrijf("UPDATE kinderen SET naam = ?, leerjaar = ?, gewijzigd = ? WHERE id = ?",
                      (inst.naam, inst.leerjaar, nu, kind_id))
        self._schrijf("INSERT INTO instellingen (kind_id, data, gewijzigd) VALUES (?, ?, ?) "
                      "ON CONFLICT(kind_id) DO UPDATE SET data = excluded.data, gewijzigd = excluded.gewijzigd",
                      (kind_id, self._data(inst), nu))

    def zet_om_uit_json(self, pad):
        """Fase 1 bewaarde instellingen in een JSON-bestand: maak daar één kind van (eenmalig)."""
        pad = Path(pad)
        if not pad.exists() or self.kinderen():
            return None
        oud = inst_mod.laad_json(pad)
        kind = self.nieuw_kind(oud.naam or "Mij", oud.leerjaar, oud)
        self.zet_algemeen("laatste_kind", kind.id)
        try:
            pad.replace(pad.with_name(pad.name + ".oud"))
        except OSError:
            pass
        return kind

    # ---- sessies en antwoorden -----------------------------------------------

    def start_sessie(self, kind_id, modus, vaardigheid, leerjaar, uur=None):
        """uur = wanneer ze begon (ISO), als dat niet nu is: een toets telt pas mee na het vrijgeven."""
        sessie_id = _nieuw_id()
        self._schrijf("INSERT INTO sessies (id, kind_id, modus, vaardigheid, leerjaar, start) VALUES (?, ?, ?, ?, ?, ?)",
                      (sessie_id, kind_id, modus, vaardigheid, leerjaar, uur or klok.iso()))
        return sessie_id

    def heeft_sessie(self, sessie_id):
        return self._een("SELECT 1 FROM sessies WHERE id = ?", (sessie_id,)) is not None

    def sluit_sessie(self, sessie_id, uur=None):
        self._schrijf("UPDATE sessies SET einde = ? WHERE id = ? AND einde IS NULL", (uur or klok.iso(), sessie_id))

    def bewaar_antwoord(self, sessie_id, kind_id, vaardigheid, leerjaar, modus, sleutel, vraag, gegeven, juist,
                        diagnose=None, tijd_ms=0, hulp=False, extra=None, verwacht=None, uur=None):
        """uur = wanneer het kind antwoordde (ISO), als dat niet nu is."""
        t = datetime.fromisoformat(uur) if uur else klok.nu()
        return self._schrijf(
            "INSERT INTO antwoorden (id, sessie_id, kind_id, tijdstip, dag, vaardigheid, leerjaar, modus, sleutel, "
            "vraag, gegeven, juist, diagnose, tijd_ms, hulp, extra, verwacht) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (_nieuw_id(), sessie_id, kind_id, klok.iso(t), klok.dag(t), vaardigheid, leerjaar, modus, sleutel,
             vraag, gegeven, int(bool(juist)), diagnose, max(0, int(tijd_ms)), int(bool(hulp)),
             json.dumps(extra, ensure_ascii=False) if extra is not None else None, verwacht))

    def telling(self, kind_id, van, tot=None):
        """(aantal, juist) voor een kind tussen twee dagen (JJJJ-MM-DD of date, beide inbegrepen)."""
        van = str(van)
        tot = str(tot) if tot is not None else van
        r = self._een("SELECT COUNT(*), COALESCE(SUM(juist), 0) FROM antwoorden "
                      "WHERE kind_id = ? AND dag BETWEEN ? AND ?", (kind_id, van, tot), (0, 0))
        return r[0], r[1]

    def antwoorden(self, kind_id, van=None, tot=None):
        """Alle antwoorden van een kind, eventueel tussen twee dagen (beide inbegrepen), oudste eerst."""
        if van is None:
            rijen = self._lees("SELECT * FROM antwoorden WHERE kind_id = ? ORDER BY tijdstip, rowid",
                               (kind_id,))
        else:
            rijen = self._lees("SELECT * FROM antwoorden WHERE kind_id = ? AND dag BETWEEN ? AND ? "
                               "ORDER BY tijdstip, rowid", (kind_id, str(van), str(tot or van)))
        return [dict(r) for r in rijen]

    def laatste_antwoorden(self, kind_id, aantal=50):
        """De laatste antwoorden van een kind, nieuwste eerst (het logboek voor de ouder, #24)."""
        rijen = self._lees("SELECT * FROM antwoorden WHERE kind_id = ? ORDER BY tijdstip DESC, rowid DESC LIMIT ?",
                           (kind_id, aantal))
        return [dict(r) for r in rijen]

    def antwoord_met_sleutel(self, kind_id, sleutel, tot):
        """Het laatste antwoord op deze vraag tot en met dit tijdstip (bv. bij een punt in het logboek), of None."""
        r = self._een("SELECT * FROM antwoorden WHERE kind_id = ? AND sleutel = ? AND tijdstip <= ? "
                      "ORDER BY tijdstip DESC, rowid DESC LIMIT 1", (kind_id, sleutel, tot))
        return dict(r) if r else None

    def sessie_overzicht(self, kind_id, modus, vaardigheid):
        """Afgesloten sessies van één soort: [{start, aantal, juist, tijd_ms}], oudste eerst."""
        rijen = self._lees(
                           "SELECT s.id, s.start, COUNT(a.id) AS aantal, COALESCE(SUM(a.juist), 0) AS juist, "
                           "COALESCE(SUM(a.tijd_ms), 0) AS tijd_ms FROM sessies s LEFT JOIN antwoorden a ON a.sessie_id = s.id "
                           "WHERE s.kind_id = ? AND s.modus = ? AND s.vaardigheid = ? AND s.einde IS NOT NULL "
                           "GROUP BY s.id ORDER BY s.start, s.rowid", (kind_id, modus, vaardigheid))
        return [dict(r) for r in rijen]

    def gezien_sleutels(self, kind_id, vaardigheid, sinds):
        """Vraagsleutels die dit kind sinds die dag al kreeg (om herhaling te vermijden)."""
        rijen = self._lees("SELECT DISTINCT sleutel FROM antwoorden WHERE kind_id = ? AND vaardigheid = ? "
                           "AND dag >= ?", (kind_id, vaardigheid, str(sinds)))
        return {r[0] for r in rijen}

    def laatst_gezien(self, kind_id, vaardigheid):
        """{vraagsleutel: de laatste dag dat dit kind ze kreeg}, over de hele geschiedenis (welke tekst las het al?)."""
        return dict(tuple(r) for r in self._lees("SELECT sleutel, MAX(dag) FROM antwoorden WHERE kind_id = ? AND "
                                                 "vaardigheid = ? GROUP BY sleutel", (kind_id, vaardigheid)))

    def recente_antwoorden(self, kind_id, vaardigheid, aantal=200, zonder_modi=()):
        zonder = f" AND modus NOT IN ({', '.join('?' * len(zonder_modi))})" if zonder_modi else ""
        rijen = self._lees(f"SELECT * FROM antwoorden WHERE kind_id = ? AND vaardigheid = ?{zonder} "
                           "ORDER BY tijdstip DESC, rowid DESC LIMIT ?", (kind_id, vaardigheid, *zonder_modi, aantal))
        return [dict(r) for r in rijen]

    def recente_antwoorden_van_sessies(self, kind_id, sessie_vaardigheid, aantal=200):
        """De nieuwste antwoorden uit sessies met deze vaardigheid (bv. snelrekenen.tafels), wat de vragen ook waren."""
        rijen = self._lees("SELECT a.* FROM antwoorden a JOIN sessies s ON s.id = a.sessie_id "
                           "WHERE a.kind_id = ? AND s.vaardigheid = ? ORDER BY a.tijdstip DESC, a.rowid DESC LIMIT ?",
                           (kind_id, sessie_vaardigheid, aantal))
        return [dict(r) for r in rijen]

    def al_juist(self, kind_id, sleutel):
        """Had dit kind deze exacte vraag ooit al juist? (dan levert ze geen punten meer op). Niet in een reeks die
        het liet vallen: daar kreeg het geen punten voor (sessie_vervalt)."""
        begin = f"vervallen:{kind_id}:"
        r = self._een("SELECT 1 FROM antwoorden WHERE kind_id = ? AND sleutel = ? AND juist = 1 AND sessie_id NOT IN "
                      "(SELECT substr(sleutel, ?) FROM algemeen WHERE substr(sleutel, 1, ?) = ?) LIMIT 1",
                      (kind_id, sleutel, len(begin) + 1, len(begin), begin))
        return r is not None

    def sessie_vervalt(self, kind_id, sessie_id):
        """De punten van deze sessie zijn niet uitbetaald: het kind liet de reeks vallen (kern/lopend.py)."""
        self.zet_algemeen(f"vervallen:{kind_id}:{sessie_id}", klok.dag())

    # ---- punten en avatar --------------------------------------------------------------

    def punten_bij(self, kind_id, punten, reden, sleutel=None):
        if not punten:
            return
        t = klok.nu()
        self._schrijf("INSERT INTO punten (id, kind_id, tijdstip, dag, punten, reden, sleutel) "
                      "VALUES (?, ?, ?, ?, ?, ?, ?)",
                      (_nieuw_id(), kind_id, klok.iso(t), klok.dag(t), int(punten), reden, sleutel))

    def punten_dagen(self, kind_id, begin, van, tot):
        """De dagen (JJJJ-MM-DD) met een regel in het logboek waarvan de sleutel zo begint (kern/regelmaat.py)."""
        return {r[0] for r in self._lees("SELECT DISTINCT dag FROM punten WHERE kind_id = ? AND substr(sleutel, 1, ?) = ? "
                                         "AND dag BETWEEN ? AND ?", (kind_id, len(begin), begin, van, tot))}

    def oefentijd(self, kind_id, van, tot, hoogstens):
        """{dag: milliseconden geoefend}; één antwoord telt hoogstens `hoogstens` mee."""
        return dict(tuple(r) for r in self._lees(
            "SELECT dag, SUM(MIN(MAX(tijd_ms, 0), ?)) FROM antwoorden WHERE kind_id = ? AND dag BETWEEN ? AND ? GROUP BY dag",
            (hoogstens, kind_id, van, tot)))

    def vorige_oefendag(self, kind_id, dag):
        """De laatste dag vóór `dag` waarop dit kind oefende, of None."""
        return self._een("SELECT MAX(dag) FROM antwoorden WHERE kind_id = ? AND dag < ?", (kind_id, dag), (None,))[0]

    # ---- badges (kern/badges.py) ------------------------------------------------

    def volle_sessies(self, kind_id, minstens):
        """Zoveel sessies met een reeks van minstens zoveel antwoorden."""
        return self._een("SELECT COUNT(*) FROM (SELECT sessie_id FROM antwoorden WHERE kind_id = ? AND modus IN "
                         "('reeks', 'gemengd', 'tabel') GROUP BY sessie_id HAVING COUNT(*) >= ?)", (kind_id, minstens), (0,))[0]

    def juist_in_modus(self, kind_id, modus):
        return self._een("SELECT COUNT(*) FROM antwoorden WHERE kind_id = ? AND modus = ? AND juist = 1",
                         (kind_id, modus), (0,))[0]

    def ooit_rechtgezet(self, kind_id):
        """Had het kind ooit een vraag juist die eerder fout was?"""
        return self._een("SELECT 1 FROM antwoorden f JOIN antwoorden g ON g.kind_id = f.kind_id AND g.sleutel = f.sleutel "
                         "WHERE f.kind_id = ? AND f.juist = 0 AND g.juist = 1 AND g.rowid > f.rowid LIMIT 1",
                         (kind_id,)) is not None

    # ---- opmerkingen (kern/feedback.py) ----------------------------------------

    def opmerking_toevoegen(self, kind_id, naam, bron, tekst, context, versie):
        """Een opmerking (van het kind of van ouder/leraar) met haar context (een dict). Geeft het id, of None als het niet
        bewaard kon worden."""
        nieuw = _nieuw_id()
        gelukt = self._schrijf("INSERT INTO opmerkingen (id, tijdstip, kind_id, naam, bron, tekst, context, versie) "
                               "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                               (nieuw, klok.iso(), kind_id, naam, bron, tekst,
                                json.dumps(context, ensure_ascii=False, sort_keys=True), versie))
        return nieuw if gelukt else None

    def opmerkingen(self, status=None):
        """De opmerkingen, nieuwste eerst; de context terug als dict."""
        sql, waarden = "SELECT * FROM opmerkingen", ()
        if status:
            sql, waarden = sql + " WHERE status = ?", (status,)
        uit = []
        for r in self._lees(sql + " ORDER BY tijdstip DESC, rowid DESC", waarden):
            d = dict(r)
            try:
                d["context"] = json.loads(d["context"])
            except (TypeError, ValueError):
                d["context"] = {}
            uit.append(d)
        return uit

    def zet_opmerking(self, opmerking_id, status=None, notitie=None):
        """De status ('nieuw', 'verstuurd', 'niet') of de notitie van ouder/leraar aanpassen."""
        if status is not None:
            self._schrijf("UPDATE opmerkingen SET status = ? WHERE id = ?", (status, opmerking_id))
        if notitie is not None:
            self._schrijf("UPDATE opmerkingen SET notitie = ? WHERE id = ?", (notitie, opmerking_id))

    def telling_per_vaardigheid(self, kind_id, sinds_dag):
        """{vaardigheid: (aantal, juist)} van de antwoorden van dit kind vanaf deze dag (kern/voor_jou.py)."""
        rijen = self._lees("SELECT vaardigheid, COUNT(*) AS n, COALESCE(SUM(juist), 0) AS j FROM antwoorden "
                           "WHERE kind_id = ? AND dag >= ? GROUP BY vaardigheid", (kind_id, sinds_dag))
        return {r["vaardigheid"]: (r["n"], r["j"]) for r in rijen}

    def telling_per_leerjaar(self, kind_id, sinds_dag):
        """{(vaardigheid, leerjaar): (aantal, juist)} van de antwoorden van dit kind vanaf deze dag, zonder de
        instaptoets (kern/voorstel.py)."""
        rijen = self._lees("SELECT vaardigheid, leerjaar, COUNT(*) AS n, COALESCE(SUM(juist), 0) AS j FROM antwoorden "
                           "WHERE kind_id = ? AND dag >= ? AND modus != 'instap' GROUP BY vaardigheid, leerjaar",
                           (kind_id, sinds_dag))
        return {(r["vaardigheid"], r["leerjaar"]): (r["n"], r["j"]) for r in rijen}

    def punten_saldo(self, kind_id):
        return self._een("SELECT COALESCE(SUM(punten), 0) FROM punten WHERE kind_id = ?", (kind_id,), (0,))[0]

    def punten_log(self, kind_id, aantal=20):
        rijen = self._lees("SELECT * FROM punten WHERE kind_id = ? ORDER BY tijdstip DESC, rowid DESC LIMIT ?",
                           (kind_id, aantal))
        return [dict(r) for r in rijen]

    def avatar(self, kind_id):
        r = self._een("SELECT config FROM avatar WHERE kind_id = ?", (kind_id,))
        return _json(r[0], None) if r else None

    def bewaar_avatar(self, kind_id, config):
        self._schrijf("INSERT INTO avatar (kind_id, config, gewijzigd) VALUES (?, ?, ?) "
                      "ON CONFLICT(kind_id) DO UPDATE SET config = excluded.config, gewijzigd = excluded.gewijzigd",
                      (kind_id, json.dumps(config, ensure_ascii=False), klok.iso()))

    # ---- winkel --------------------------------------------------------------------

    def bezit(self, kind_id):
        rijen = self._lees("SELECT * FROM bezit WHERE kind_id = ? ORDER BY gekocht", (kind_id,))
        uit = []
        for r in rijen:
            d = dict(r)
            d["levering"] = _json(d["levering"], None) if d["levering"] else None
            uit.append(d)
        return uit

    def zet_bezit(self, kind_id, laag, sleutel, prijs, geleverd, levering=None, challenge_juist=None):
        self._schrijf("INSERT INTO bezit (kind_id, laag, sleutel, gekocht, prijs, geleverd, levering, challenge_juist) "
                      "VALUES (?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT(kind_id, laag, sleutel) DO UPDATE SET "
                      "geleverd = excluded.geleverd",
                      (kind_id, laag, sleutel, klok.iso(), int(prijs), int(bool(geleverd)),
                       json.dumps(levering) if levering else None,
                       None if challenge_juist is None else int(bool(challenge_juist))))

    def zet_gekocht(self, kind_id, laag, sleutel, tijdstip):
        self._schrijf("UPDATE bezit SET gekocht = ? WHERE kind_id = ? AND laag = ? AND sleutel = ?", (tijdstip, kind_id, laag, sleutel))

    def lever(self, kind_id, laag, sleutel):
        self._schrijf("UPDATE bezit SET geleverd = 1 WHERE kind_id = ? AND laag = ? AND sleutel = ?",
                      (kind_id, laag, sleutel))

    def sinds(self, kind_id, tijdstip):
        """(juiste antwoorden, totale antwoordtijd in ms) sinds een tijdstip."""
        r = self._een("SELECT COALESCE(SUM(juist), 0), COALESCE(SUM(tijd_ms), 0) FROM antwoorden "
                      "WHERE kind_id = ? AND tijdstip >= ?", (kind_id, tijdstip), (0, 0))
        return r[0], r[1]

    def outfits(self, kind_id):
        rijen = self._lees("SELECT * FROM outfits WHERE kind_id = ? ORDER BY aangemaakt", (kind_id,))
        return [dict(r, config=_json(r["config"], {})) for r in rijen]

    def bewaar_outfit(self, kind_id, naam, config):
        self._schrijf("INSERT INTO outfits (id, kind_id, naam, config, aangemaakt) VALUES (?, ?, ?, ?, ?)",
                      (_nieuw_id(), kind_id, naam, json.dumps(config, ensure_ascii=False), klok.iso()))

    def verwijder_outfit(self, outfit_id):
        self._schrijf("DELETE FROM outfits WHERE id = ?", (outfit_id,))

    # ---- herhaalbak ----------------------------------------------------------------

    def herhaal_zet(self, kind_id, vaardigheid, onderwerp, data, bak, volgende):
        nu = klok.iso()
        self._schrijf("INSERT INTO herhaalbak (id, kind_id, vaardigheid, onderwerp, data, bak, volgende, toegevoegd, "
                      "gewijzigd) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) "
                      "ON CONFLICT(kind_id, vaardigheid, onderwerp) DO UPDATE SET data = excluded.data, "
                      "bak = excluded.bak, volgende = excluded.volgende, gewijzigd = excluded.gewijzigd",
                      (_nieuw_id(), kind_id, vaardigheid, onderwerp, json.dumps(data, ensure_ascii=False), bak,
                       str(volgende), nu, nu))

    def herhaal_weg(self, kind_id, vaardigheid, onderwerp):
        self._schrijf("DELETE FROM herhaalbak WHERE kind_id = ? AND vaardigheid = ? AND onderwerp = ?",
                      (kind_id, vaardigheid, onderwerp))

    def herhaalbak(self, kind_id, tot_dag=None):
        """Items in de herhaalbak (alleen die tot en met tot_dag aan de beurt zijn, als die gegeven is)."""
        if tot_dag is None:
            rijen = self._lees("SELECT * FROM herhaalbak WHERE kind_id = ? ORDER BY volgende, bak",
                               (kind_id,))
        else:
            rijen = self._lees("SELECT * FROM herhaalbak WHERE kind_id = ? AND volgende <= ? "
                               "ORDER BY volgende, bak", (kind_id, str(tot_dag)))
        uit = []
        for r in rijen:
            d = dict(r)
            d["data"] = _json(d["data"], {})
            uit.append(d)
        return uit

    # ---- ouder, pincodes, wissen ------------------------------------------------

    def ouder_wachtwoord(self):
        return self.algemeen("ouder_wachtwoord")

    def zet_ouder_wachtwoord(self, opgeslagen):
        if opgeslagen is None:
            self._schrijf("DELETE FROM algemeen WHERE sleutel = 'ouder_wachtwoord'")
        else:
            self.zet_algemeen("ouder_wachtwoord", opgeslagen)

    def ouder_pin(self):
        """De ouderpin (4 cijfers, gehasht): opent het slot op Stoppen (kern/stopslot.py)."""
        return self.algemeen("ouder_pin")

    def zet_ouder_pin(self, opgeslagen):
        if opgeslagen is None:
            self._schrijf("DELETE FROM algemeen WHERE sleutel = 'ouder_pin'")
        else:
            self.zet_algemeen("ouder_pin", opgeslagen)

    def pincode(self, kind_id):
        r = self._een("SELECT pincode FROM kinderen WHERE id = ?", (kind_id,))
        return r[0] if r else None

    def zet_pincode(self, kind_id, opgeslagen):
        self._schrijf("UPDATE kinderen SET pincode = ?, gewijzigd = ? WHERE id = ?", (opgeslagen, klok.iso(), kind_id))

    def verwijder_kind(self, kind_id):
        """Wist een kind met al zijn gegevens, ook uit elke reservekopie, en echt uit de bestanden (VACUUM: anders blijven de letters staan tot de
        ruimte weer nodig is). Geeft de bestanden waar het niet lukte, of None als er niets gewist is (bewaren lukt nu niet)."""
        with self.samen():
            for opdracht, waarden in _wis_opdrachten(self.con, kind_id):
                self._schrijf(opdracht, waarden)
        if self.kind(kind_id):
            return None
        if self.pad == ":memory:":
            return []
        pad, blijft = Path(self.pad), []
        try:
            self.con.execute("VACUUM")
        except sqlite3.Error:
            blijft.append(pad)
        for kopie in sorted(self.reserve_map().glob("leeravontuur-*.db")):
            if not _wis_in_kopie(kopie, kind_id):
                blijft.append(kopie)
        return blijft + sorted(pad.parent.glob(f"{pad.name}.beschadigd-*"))   # onleesbaar: daar kan het programma niets in wissen

    def sessies(self, kind_id):
        rijen = self._lees("SELECT * FROM sessies WHERE kind_id = ? ORDER BY start", (kind_id,))
        return [dict(r) for r in rijen]
