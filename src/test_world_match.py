"""Optional accelerated match. Run from src with a display or xvfb-run."""
import random
import tkinter as tk
from unittest.mock import patch

import numpy as np

from screens.jeu import Jeu


def run():
    random.seed(14)
    root = tk.Tk()
    root.W, root.H = 1024, 574
    try:
        # Replay a fixed spawn without changing any territory or combat rules.
        rng = np.random.default_rng(54)
        with patch.object(np.random, "default_rng", return_value=rng):
            game = Jeu(root, "reelle", "assets/img/world_map.jpg", 4)
        game.pack()
        root.update_idletasks()
        board = game.map
        land = board.terrain_np > 0
        # Choose an inland start alongside a bot to avoid isolated islands.
        owned = board.proprietaire >= 0
        nearby = owned.copy()
        for _ in range(1):
            nearby[1:] |= nearby[:-1]
            nearby[:-1] |= nearby[1:]
            nearby[:, 1:] |= nearby[:, :-1]
            nearby[:, :-1] |= nearby[:, 1:]
            nearby &= land
        candidates = np.argwhere(nearby & ~owned)

        def surrounding_land(point):
            y, x = point
            area = np.s_[max(y-30, 0):y+31, max(x-30, 0):x+31]
            return int(land[area].sum())

        y, x = map(int, max(candidates, key=surrounding_land))
        # Drive scheduled callbacks directly, skipping wall-clock waits.
        with patch.object(game, "after"):
            game._on_clic_placement(y, x)
            assert game.joueur.surface(board.proprietaire) > 0
            target = np.argwhere(board.proprietaire == 0)[0]
            game._on_clic_conquete(*map(int, target))
            for tick in range(1, 6001):
                if game._joueur_actif:
                    game._boucle_joueur()
                game._boucle_tous_les_bots()
                if tick % 20 == 0:
                    game._boucle_population()
                    game._boucle_rendu()
                    root.update_idletasks()
                    if tick % 500 == 0:
                        print(tick, [p.surface(board.proprietaire) for p in game.pays], flush=True)
                    if game._game_over:
                        assert game.joueur.surface(board.proprietaire) == 0
                        print(f"World map defeat at tick {tick}")
                        return
        raise AssertionError("Match still in progress after 6000 ticks")
    finally:
        root.destroy()


if __name__ == "__main__":
    run()
