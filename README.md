# Dominion Empire

**Projet d'ISN — INSA Lyon - Soulaimane Jad BAJILALI, Eliot DESSAUX, Timothée LECHLER**

## Présentation

Dominion Empire est un jeu de stratégie en temps réel où des nations s'affrontent pour la domination territoriale. Le joueur choisit une carte (imaginaire ou monde réel), le nombre de bots adversaires, et observe l'expansion des empires case par case. La partie se termine lorsque vous perdez tout votre territoire face à des adversaires.

**Fonctionnalités principales :**
- Carte imaginaire générée procéduralement ou carte du monde réel
- Jusqu'à 40 bots avec des stratégies d'expansion différentes
- Système de terrain influençant la difficulté de conquête
- Classement en direct des nations
- Musique d'ambiance par écran

## Lancer le jeu

### Option 1 — Exécutable (recommandé)

Double-cliquer sur le raccourci **Dominion Empire**. C'est tout. Nous avons déjà compilé le jeu pour vous. 😁 <br>
Aucune installation de Python ou de bibliothèque n'est nécessaire.

### Option 2 — Depuis le code source

**Prérequis :** Python 3.10+ (de préférence la version la plus récente possible)

1. Installer les dépendances :
   ```bash
   pip install pillow numpy
   ```

2. Lancer le jeu depuis le dossier `src/` :
   ```bash
   cd src
   python main.py
   ```

## Structure du projet

```
src/
├── main.py              # Point d'entrée
├── assets/              # Images, sons, polices
├── data/                # Fichiers CSV (bots, terrains)
├── models/              # Logique du jeu (carte, bots, moteurs)
├── screens/             # Vues (menu, jeu, crédits...)
└── ui/                  # Contrôleurs visuels (HUD, carte, musique...)
```

### Remarque: Le jeu a été design pour un ratio 9:16. Il se peut que les étiquettes des pays soient mal alignées si le ratio largeur/hauteur est différent.