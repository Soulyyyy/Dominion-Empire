"""
Catalogue centralisé de tous les bâtiments achetables.
Chaque entrée définit : clé interne, nom affiché, description, coût en or.
"""

CATALOGUE = [
    {
        "cle":         "ville",
        "nom":         "Ville",
        "description": "Augmente la population maximale",
        "cout":        1_000,
    },
    {
        "cle":         "usine",
        "nom":         "Usine",
        "description": "Crée des chemins de fer et fait apparaître des trains",
        "cout":        1_000,
    },
    {
        "cle":         "port",
        "nom":         "Port",
        "description": "Envoie des navires commerciaux pour produire de l'or",
        "cout":        1_000,
    },
    {
        "cle":         "poste_defense",
        "nom":         "Poste de défense",
        "description": "Augmente les défenses des frontières proches",
        "cout":        50_000,
    },
    {
        "cle":         "silo_missiles",
        "nom":         "Silo à missiles",
        "description": "Utilisé pour lancer des bombes nucléaires",
        "cout":        1_000_000,
    },
    {
        "cle":         "lanceur_sam",
        "nom":         "Lanceur de SAM",
        "description": "Protège contre les bombes nucléaires",
        "cout":        3_000_000,
    },
    {
        "cle":         "bombe_atomique",
        "nom":         "Bombe atomique",
        "description": "Petite explosion",
        "cout":        750_000,
    },
    {
        "cle":         "bombe_hydrogene",
        "nom":         "Bombe à hydrogène",
        "description": "Grosse explosion",
        "cout":        5_000_000,
    },
    {
        "cle":         "mirv",
        "nom":         "MIRV",
        "description": "Énorme explosion, cible uniquement le joueur sélectionné",
        "cout":        55_000_000,
    },
]

# Accès rapide par clé
PAR_CLE = {b["cle"]: b for b in CATALOGUE}
