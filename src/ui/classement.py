import tkinter as tk

FOND = "#0d1117cc"
FOND_OPAQUE = "#0d1117"
BORD = "#a08855"
TEXTE_ENTETE = "#8899aa"
TEXTE_VALEUR = "#f0e2b7"
COULEUR_OR = "#f0c040"
COULEUR_JOUEUR_TAG = "#f0e2b7"

LARGEUR = 320
LIGNE_H = 22
ENTETE_H = 28
MARGE = 10


class Classement(tk.Canvas):
    """Panneau de classement affiché en haut à gauche de la carte.

    Colonnes : # | Joueur | Possédé% | Or | Pop max
    Affiche les 5 premiers pays par surface.
    """

    NB_LIGNES = 5

    def __init__(self, master):
        hauteur = ENTETE_H + self.NB_LIGNES * LIGNE_H + MARGE * 2
        super().__init__(
            master,
            width=LARGEUR,
            height=hauteur,
            bg=FOND_OPAQUE,
            highlightthickness=1,
            highlightbackground=BORD,
        )
        self.place(x=10, y=10)

        self._construire_entete()
        self._lignes = []
        for i in range(self.NB_LIGNES):
            self._lignes.append(self._creer_ligne(i))

    def _construire_entete(self):
        y = ENTETE_H // 2
        cols = self._colonnes_x()
        self.create_text(
            cols[0],
            y,
            text="#",
            fill=TEXTE_ENTETE,
            font=("Courier", 8, "bold"),
            anchor="w",
        )
        self.create_text(
            cols[1],
            y,
            text="Joueur",
            fill=TEXTE_ENTETE,
            font=("Courier", 8, "bold"),
            anchor="w",
        )
        self.create_text(
            cols[2],
            y,
            text="Possédé%",
            fill=TEXTE_ENTETE,
            font=("Courier", 8, "bold"),
            anchor="e",
        )
        self.create_text(
            cols[3],
            y,
            text="Or",
            fill=TEXTE_ENTETE,
            font=("Courier", 8, "bold"),
            anchor="e",
        )
        self.create_text(
            cols[4],
            y,
            text="Pop max",
            fill=TEXTE_ENTETE,
            font=("Courier", 8, "bold"),
            anchor="e",
        )
        self.create_line(MARGE, ENTETE_H, LARGEUR - MARGE, ENTETE_H, fill=BORD, width=1)

    def _colonnes_x(self):
        return [MARGE, MARGE + 22, LARGEUR - 140, LARGEUR - 80, LARGEUR - MARGE]

    def _creer_ligne(self, index):
        y = ENTETE_H + MARGE + index * LIGNE_H + LIGNE_H // 2
        cols = self._colonnes_x()
        ids = {
            "rang": self.create_text(
                cols[0], y, text="", fill=TEXTE_VALEUR, font=("Courier", 8), anchor="w"
            ),
            "nom": self.create_text(
                cols[1],
                y,
                text="",
                fill=TEXTE_VALEUR,
                font=("Courier", 8, "bold"),
                anchor="w",
            ),
            "pct": self.create_text(
                cols[2], y, text="", fill=TEXTE_VALEUR, font=("Courier", 8), anchor="e"
            ),
            "or": self.create_text(
                cols[3], y, text="", fill=COULEUR_OR, font=("Courier", 8), anchor="e"
            ),
            "pop": self.create_text(
                cols[4], y, text="", fill=TEXTE_VALEUR, font=("Courier", 8), anchor="e"
            ),
        }
        return ids

    def mettre_a_jour(
        self, noms, surfaces, ors, populations, surface_totale, index_joueur
    ):
        """Met à jour le tableau de classement.

        Args:
            noms: Liste des noms de pays (list[str]).
            surfaces: Tableau numpy du nombre de cases possédées par chaque pays.
            ors: Tableau numpy des ressources or de chaque pays.
            populations: Tableau numpy des troupes de chaque pays.
            surface_totale: Nombre total de cases de terre (int).
            index_joueur: Index du joueur humain dans la liste (mis en surbrillance).
        """
        nb = len(noms)
        # Tri par surface décroissante
        ordre = sorted(range(nb), key=lambda i: surfaces[i], reverse=True)
        top = ordre[: self.NB_LIGNES]

        for rang, (ids, idx) in enumerate(zip(self._lignes, top)):
            pct = surfaces[idx] / max(surface_totale, 1) * 100
            couleur_nom = "#ffe060" if idx == index_joueur else TEXTE_VALEUR
            self.itemconfig(ids["rang"], text=str(rang + 1))
            self.itemconfig(ids["nom"], text=noms[idx][:14], fill=couleur_nom)
            self.itemconfig(ids["pct"], text=f"{pct:.1f}%")
            self.itemconfig(ids["or"], text=self._formater_or(ors[idx]))
            self.itemconfig(
                ids["pop"], text=self._formater_population(populations[idx])
            )

        # Vider les lignes non utilisées
        for ids in self._lignes[len(top) :]:
            for item in ids.values():
                self.itemconfig(item, text="")

    @staticmethod
    def _formater_or(nombre):
        """Formate un montant d'or pour l'affichage compact.

        Exemples : 1500 -> '1K', 2500000 -> '2.50M'.

        Args:
            nombre: Valeur numérique à formater.

        Returns:
            Chaîne de caractères formatée.
        """
        nombre = int(nombre)
        if nombre >= 1_000_000:
            return f"{nombre / 1_000_000:.2f}M"
        if nombre >= 1_000:
            return f"{nombre // 1_000}K"
        return str(nombre)

    @staticmethod
    def _formater_population(nombre):
        """Formate un nombre de troupes pour l'affichage compact.

        Exemples : 1500 -> '1K', 2500000 -> '2.5M'.

        Args:
            nombre: Valeur numérique à formater.

        Returns:
            Chaîne de caractères formatée.
        """
        nombre = int(nombre)
        if nombre >= 1_000_000:
            return f"{nombre / 1_000_000:.1f}M"
        if nombre >= 1_000:
            return f"{nombre // 1_000}K"
        return str(nombre)
