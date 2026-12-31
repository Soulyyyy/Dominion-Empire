# Dominion Empire

A real-time strategy prototype built by Soulaimane Jad Bajilali, Eliot Dessaux and Timothée Lechler for an INSA Lyon course.

Pick a map, place your starting territory and click to send part of your population toward a target. Expand on an **800 × 400 grid** against up to **40 bots**. Lose all your territory and the game ends.

## Run from source

Use Python 3.10+ with Tkinter installed. From the repository root, in a virtual environment, run

```sh
python -m pip install -r requirements.txt
cd src
python main.py
```

The desktop game needs a graphical display. Keep the original data and asset paths intact.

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

These check data loading, simulation state, display formatting and bot targeting. They do not test rendering, audio or frame rate.

## Prototype limitations

The bots currently share a targeting policy. Country labels may drift on some display aspect ratios. The 40-bot limit is a configuration option, not a performance benchmark.
