import os
import tkinter as tk
from PIL import Image, ImageDraw, ImageFont, ImageTk
from ui.arriere_plan import ArrierePlan
from ui.bouton import Bouton
from ui.animations import FadeIn
from ui.selecteur_nombre import SelecteurNombre

# Chemin vers le fichier image de la carte réelle (doit exister pour jouer en mode réel)
CHEMIN_CARTE_REELLE = "assets/img/world_map.jpg"

# Paramètres du sélecteur de bots
NB_BOTS_DEFAUT = 8
NB_BOTS_MIN    = 1
NB_BOTS_MAX    = 80


class MenuChoixMap(tk.Frame):
    """L'écran de sélection du type de carte : imaginaire ou réelle."""

    def __init__(self, parent, cliquer_imaginaire, cliquer_reelle, cliquer_retour):
        super().__init__(parent)

        W, H = parent.W, parent.H
        self.sx, self.sy = W / 1600, H / 800

        self.canvas = tk.Canvas(self, width=W, height=H)
        self.canvas.place(x=0, y=0)

        self.arriere_plan = ArrierePlan(self.canvas, W, H)

        # Le sélecteur est créé en premier pour être référençable dans les lambdas des boutons
        self.selecteur_bots = SelecteurNombre(
            self.canvas, cx=round(800 * self.sx), cy=round(265 * self.sy),
            min_val=NB_BOTS_MIN, max_val=NB_BOTS_MAX,
            valeur_initiale=NB_BOTS_DEFAUT,
            delai_apparition_ms=400
        )

        # Les textes sont dessinés avant les boutons pour qu'ils soient en dessous (z-order)
        self.dessiner_textes()

        # Les boutons de jeu transmettent le nombre de bots choisi via le sélecteur
        self.btn_imaginaire = Bouton(
            self.canvas, round(650 * self.sx), round(360 * self.sy), "Imaginaire",
            lambda e: cliquer_imaginaire(e, self.selecteur_bots.valeur),
            image="./assets/img/button_interaction.png", w=300,
            text_dx=5, text_color="#282828"
        )
        self.btn_reelle = Bouton(
            self.canvas, round(650 * self.sx), round(490 * self.sy), "Réelle",
            lambda e: cliquer_reelle(e, self.selecteur_bots.valeur),
            image="./assets/img/button_interaction.png", w=300,
            text_dx=5, text_color="#181818"
        )
        self.btn_retour = Bouton(
            self.canvas, round(650 * self.sx), round(650 * self.sy), "Retour", cliquer_retour,
            image="./assets/img/button_credits.png", w=300,
            text_dx=5, text_dy=10, text_color="#282828"
        )

        # Cascade d'animations : chaque bouton apparaît légèrement après le précédent
        FadeIn(self.canvas, self.btn_imaginaire.appliquer_alpha, delai_ms=600)
        FadeIn(self.canvas, self.btn_reelle.appliquer_alpha,     delai_ms=900)
        FadeIn(self.canvas, self.btn_retour.appliquer_alpha,     delai_ms=1200)

    def dessiner_textes(self):
        """Dessine le titre, le label du sélecteur et la note sur la carte réelle."""
        police_titre = ImageFont.truetype("./assets/fonts/press_start.ttf", 22)
        police_label = ImageFont.truetype("./assets/fonts/press_start.ttf", 11)
        police_note  = ImageFont.truetype("./assets/fonts/press_start.ttf", 9)

        def creer_image_texte(texte, police, couleur):
            """Crée une image RGBA transparente avec le texte dessiné dessus."""
            # On mesure d'abord la taille du texte avec une image temporaire d'1x1 pixel
            dessin_temporaire = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
            boite_englobante = dessin_temporaire.textbbox((0, 0), texte, font=police)
            largeur_texte = boite_englobante[2] - boite_englobante[0]
            hauteur_texte = boite_englobante[3] - boite_englobante[1]
            # On ajoute 6 pixels de marge pour que le texte ne soit pas trop serré
            image_texte = Image.new("RGBA", (int(largeur_texte) + 6, int(hauteur_texte) + 6), (0, 0, 0, 0))
            ImageDraw.Draw(image_texte).text((3, 3), texte, fill=couleur, font=police)
            return ImageTk.PhotoImage(image_texte)

        # Titre principal centré en haut
        self.tk_titre = creer_image_texte("Type de carte", police_titre, (240, 226, 183, 255))
        self.canvas.create_image(round(800 * self.sx), round(140 * self.sy), anchor="center", image=self.tk_titre)

        # Label au-dessus du sélecteur de bots
        self.tk_label_bots = creer_image_texte("Nombre de bots", police_label, (200, 190, 160, 220))
        self.canvas.create_image(round(800 * self.sx), round(213 * self.sy), anchor="center", image=self.tk_label_bots)

        # Note indiquant si le fichier de carte réelle est présent ou non
        if os.path.isfile(CHEMIN_CARTE_REELLE):
            texte_note = f"{CHEMIN_CARTE_REELLE} trouvé"
            couleur_note = (140, 210, 140, 210)   # vert = tout va bien
        else:
            texte_note = f"Requis : {CHEMIN_CARTE_REELLE}"
            couleur_note = (220, 160, 90, 220)    # orange = fichier manquant

        self.tk_note = creer_image_texte(texte_note, police_note, couleur_note)
        self.canvas.create_image(round(800 * self.sx), round(592 * self.sy), anchor="center", image=self.tk_note)
