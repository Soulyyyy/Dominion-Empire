"""Exercise both map loaders and the first game ticks under a virtual display."""
import random
import tkinter as tk
import unittest

import numpy as np

from screens.jeu import Jeu


class MapTests(unittest.TestCase):
    def check_map(self, kind):
        random.seed(14)
        root = tk.Tk()
        self.addCleanup(root.destroy)
        root.W, root.H = 1024, 574
        game = Jeu(root, kind, "assets/img/world_map.jpg", 4)
        game.pack()
        root.update_idletasks()
        board = game.map
        land = np.argwhere((board.terrain_np > 0) & (board.proprietaire == -1))
        self.assertGreater(len(land), 1)
        game._on_clic_placement(*map(int, land[len(land) // 2]))
        self.assertGreater(game.joueur.surface(board.proprietaire), 0)
        game._on_clic_conquete(*map(int, land[0]))
        game._boucle_tous_les_bots()
        game._boucle_population()
        game._boucle_rendu()
        self.assertEqual(board.proprietaire.shape, (400, 800))
        self.assertEqual(board.image_rgb_affichage is not None, kind == "reelle")

    def test_generated(self):
        self.check_map("imaginaire")

    def test_world(self):
        self.check_map("reelle")


if __name__ == "__main__":
    unittest.main()
