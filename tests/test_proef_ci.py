import unittest


class TestProef(unittest.TestCase):
    def test_faalt_met_opzet(self):
        self.fail("proef: CI klaar moet rood worden")
