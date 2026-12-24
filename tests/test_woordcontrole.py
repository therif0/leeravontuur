"""Elk woord van de inhoud is met een woordenboek nagekeken (tools/woordcontrole.py). Hier is geen woordenboek nodig: verandert een
woord, dan klopt de vingerafdruk van dat bestand niet meer."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tools import woordcontrole as W


class Woordcontrole(unittest.TestCase):
    def test_alle_inhoud_is_nagekeken(self):
        uitkomst = json.loads(W.UITKOMST.read_text(encoding="utf-8"))
        nu = {naam: W.vingerafdruk(W.woorden(pad)) for naam, pad in W.bestanden().items()}
        self.assertGreater(len(nu), 50)
        self.assertEqual({naam: x["vingerafdruk"] for naam, x in uitkomst.items()}, nu,
                         "De inhoud is veranderd: draai tools/woordcontrole.py (uitleg bovenaan dat bestand).")

    def test_woorden_van_een_bestand(self):
        """Het juiste stuk van een gat, zonder ids en zonder woorden die met opzet fout zijn."""
        with tempfile.TemporaryDirectory() as map_, mock.patch.object(W, "INHOUD", Path(map_)):
            pad = Path(map_) / "x.json"
            pad.write_text(json.dumps({"uitleg": "voor makers", "lijst": [
                {"id": "zonn", "zin": "Een prett[ig|ug] feest voor {naam}, ts01.", "extra": ["prettich"], "_noot": "nee"}]}),
                encoding="utf-8")
            self.assertEqual(set(W.woorden(pad)), {"Een", "prettig", "feest", "voor"})

    def test_teksten_in_de_code(self):
        """Ook labels van één woord en f-strings; geen docstrings, tags, ids of css."""
        with tempfile.TemporaryDirectory() as map_:
            pad = Path(map_) / "x.py"
            pad.write_text('''"""Uitleg voor makers."""\nA = ["Klaar", "een_id", "<b>Goed</b> zo", "p{color:red;top:1mm}"]\nB = f"Nog {A}en {A} vragen"\n''',
                           encoding="utf-8")
            self.assertEqual(set(W.woorden(pad)), {"Klaar", "Goed", "zo", "Nog", "vragen"})

    def test_een_onbekend_woord_houdt_de_test_rood(self):
        """Een fout woord krijgt geen vingerafdruk, tot het verbeterd of goedgekeurd is."""
        with tempfile.TemporaryDirectory() as map_, mock.patch.object(W, "INHOUD", Path(map_) / "in"), \
                mock.patch.object(W, "PROGRAMMA", Path(map_) / "geen"), \
                mock.patch.object(W, "UITKOMST", Path(map_) / "uit.json"), mock.patch("builtins.print"), \
                mock.patch.object(W, "onbekend", lambda woorden, _: {"leerlinkje"} & set(woorden)):
            W.INHOUD.mkdir()
            (W.INHOUD / "x.json").write_text('["leerling", "leerlinkje"]', encoding="utf-8")
            boeken = ["--nl", "a", "--fr", "b"]
            self.assertEqual(W.main(boeken), 1)
            self.assertEqual(json.loads(W.UITKOMST.read_text(encoding="utf-8"))["x.json"]["vingerafdruk"], "")
            self.assertEqual(W.main([*boeken, "--goed", "x.json", "leerlinkje"]), 0)
            self.assertEqual(W.main(boeken), 0)  # onthouden


if __name__ == "__main__":
    unittest.main()
