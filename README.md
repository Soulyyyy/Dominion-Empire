# Dominion Empire

A real-time strategy prototype built by Soulaimane Jad Bajilali, Eliot Dessaux and Timothée Lechler for an INSA Lyon course.

Pick a map, place your starting territory and click to send part of your population toward a target. Expand on an **800 × 400 grid** against up to **40 bots**. Defeat comes when you lose your last tile and run out of troops.

![Gameplay with the leaderboard and territory controls](docs/Gameplay.png)

### A border dispute in 20 seconds

![Green and red territories expanding along a shared border](docs/expansion.gif)

Green is the player. Red is a bot. This silent, accelerated replay uses the game’s map renderer and scripted moves on a generated map. The desktop controls and overlays are hidden.

[Main menu](docs/Menu.png) · [World map](docs/World.png)

## Run from source

Use Python 3.10+ with Tkinter installed. From the repository root, in a virtual environment, run

```sh
python -m pip install -r requirements.txt
cd src
python main.py
```

The desktop game needs a graphical display. Keep the original data and asset paths intact. The optional music files are excluded, so the game starts silently.

Choose a generated map or the world map and set the bot count. Click unoccupied land to start. Each click on land then sends a quarter of your available troops toward that tile. Drag to pan and use the mouse wheel to zoom.

Press Start 2P is distributed under the [SIL Open Font License 1.1](src/assets/fonts/OFL.txt).

## How the bots decide

Each bot tries up to eight random directions and distances from its territory’s center. If it finds neutral land, that tile guides expansion. Otherwise, four shifted NumPy masks identify adjacent enemy land without wrapping across map edges. The bot then picks a target from those cells when available.

- [Target selection](src/models/pays.py)
- [Frontier scoring and conquest](src/models/moteurs/moteur_expansion.py)
- [Game loop](src/screens/jeu.py)

## Run the headless checks

From `src/`, run both commands.

```sh
python test.py
python test_targets.py
```

These check data loading, simulation state, display formatting and bot targeting. For a separate check of map loading and the opening turns, run `python test_maps.py` with a display or `xvfb-run -a python test_maps.py` on Linux.

## Prototype limitations

All bots currently use the same decision-making logic, regardless of their assigned strategy. Country labels may drift on some display aspect ratios. The 40-bot limit is a configuration option, not a performance benchmark.

**Menu background:** [Valley of the Sky Castle](https://www.newgrounds.com/art/view/arferguson/valley-of-the-sky-castle-pixel-day-2022) by Adam Ferguson (@arferguson), licensed under [CC BY-NC-ND 3.0](https://creativecommons.org/licenses/by-nc-nd/3.0/).
