import tkinter as tk
from PIL import Image, ImageDraw, ImageFont, ImageTk


class PopupDefaite:
    """Popup affiché quand le joueur perd tous ses territoires."""

    LARGEUR = 480
    HAUTEUR = 220
    COULEUR_FOND = "#0d1117"
    COULEUR_BORDURE = "#a04040"
    COULEUR_TITRE = "#e05050"
    COULEUR_TEXTE = "#f0e2b7"
    COULEUR_BOUTON_BG = "#1e0a0a"
    COULEUR_BOUTON_HOVER = "#3a1010"
    COULEUR_BOUTON_TEXTE = "#f0e2b7"

    def __init__(self, canvas, canvas_largeur, canvas_hauteur, on_retour_menu):
        """
        Args:
            canvas         : le tk.Canvas de la carte
            canvas_largeur : largeur du canvas en pixels
            canvas_hauteur : hauteur du canvas en pixels
            on_retour_menu : callable appelé quand le joueur clique sur « Menu »
        """
        self._canvas = canvas
        self._on_retour = on_retour_menu

        cx = canvas_largeur // 2
        cy = canvas_hauteur // 2
        x0 = cx - self.LARGEUR // 2
        y0 = cy - self.HAUTEUR // 2
        x1 = x0 + self.LARGEUR
        y1 = y0 + self.HAUTEUR

        # Fond semi-transparent
        self._overlay = canvas.create_rectangle(
            0,
            0,
            canvas_largeur,
            canvas_hauteur,
            fill="#000000",
            stipple="gray50",
            outline="",
        )

        # Boîte principale
        self._boite = canvas.create_rectangle(
            x0,
            y0,
            x1,
            y1,
            fill=self.COULEUR_FOND,
            outline=self.COULEUR_BORDURE,
            width=3,
        )

        # Titre
        self._titre = canvas.create_text(
            cx,
            y0 + 45,
            text="DÉFAITE",
            fill=self.COULEUR_TITRE,
            font=("Courier", 28, "bold"),
            anchor="center",
        )

        # Sous-titre
        self._sous_titre = canvas.create_text(
            cx,
            y0 + 90,
            text="Vous avez perdu tous vos territoires.",
            fill=self.COULEUR_TEXTE,
            font=("Courier", 12),
            anchor="center",
        )

        # Bouton « Retour au menu »
        bx0 = cx - 130
        bx1 = cx + 130
        by0 = y0 + 130
        by1 = y0 + 175
        self._btn_rect = canvas.create_rectangle(
            bx0,
            by0,
            bx1,
            by1,
            fill=self.COULEUR_BOUTON_BG,
            outline=self.COULEUR_BORDURE,
            width=2,
        )
        self._btn_texte = canvas.create_text(
            cx,
            (by0 + by1) // 2,
            text="Retour au menu",
            fill=self.COULEUR_BOUTON_TEXTE,
            font=("Courier", 13, "bold"),
            anchor="center",
        )

        # Interactions bouton
        for item in (self._btn_rect, self._btn_texte):
            canvas.tag_bind(
                item,
                "<Enter>",
                lambda e: canvas.itemconfig(
                    self._btn_rect, fill=self.COULEUR_BOUTON_HOVER
                ),
            )
            canvas.tag_bind(
                item,
                "<Leave>",
                lambda e: canvas.itemconfig(
                    self._btn_rect, fill=self.COULEUR_BOUTON_BG
                ),
            )
            canvas.tag_bind(item, "<Button-1>", self._clic_retour)

    def _clic_retour(self, event=None):
        """Appelle le callback de retour au menu fourni lors de la construction."""
        self._on_retour()

    def detruire(self):
        """Supprime tous les éléments canvas du popup."""
        for item in (
            self._overlay,
            self._boite,
            self._titre,
            self._sous_titre,
            self._btn_rect,
            self._btn_texte,
        ):
            self._canvas.delete(item)
