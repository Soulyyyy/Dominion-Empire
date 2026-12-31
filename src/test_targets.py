"""Deterministic checks of the active targeting method, without the GUI."""
import unittest
from unittest.mock import patch
import numpy as np
from models.pays import Bot

class TargetTests(unittest.TestCase):
    def setUp(self):
        self.bot = Bot(index=0, nom="Blue", couleur=(10, 30, 200))
        self.owner = np.full((41, 41), -1, dtype=int)
        self.land = np.zeros_like(self.owner)

    def choose(self):
        self.bot.choisir_cible(self.owner, self.land)
        return self.bot.cible

    def test_eliminated_bot(self):
        self.assertIsNone(self.choose())

    def test_border_does_not_wrap(self):
        self.owner[0, 0] = 0
        self.owner[-1, 0] = 1
        self.land[-1, 0] = 1
        self.assertIsNone(self.choose())

    def test_enemy_fallback_ignores_water_and_diagonals(self):
        self.owner[20, 20] = 0
        self.owner[20, 21] = self.owner[21, 21] = self.owner[20, 19] = 1
        self.land[20, 21] = self.land[21, 21] = 1
        self.assertEqual(self.choose(), (20, 21))

    def test_neutral_target_preferred(self):
        self.owner[20, 20] = 0
        self.owner[20, 19] = 1
        self.land[20, 19] = self.land[20, 35] = 1
        with patch("models.pays.random.uniform", return_value=0), \
             patch("models.pays.random.randint", return_value=15):
            self.assertEqual(self.choose(), (20, 35))

if __name__ == "__main__":
    unittest.main()
