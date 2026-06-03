import os
import tkinter as tk
from PIL import Image, ImageDraw, ImageFont, ImageTk
from ui.menu.arriere_plan import ArrierePlan
from ui.menu.bouton import Bouton
from ui.menu.animations import FadeIn
from ui.menu.selecteur_nombre import SelecteurNombre
from ui.menu.selecteur_couleur import SelecteurCouleur

# Chemin vers le fichier image de la carte réelle (doit exister pour jouer en mode réel)
CHEMIN_CARTE_REELLE = "assets/img/world_map.jpg"

# Paramètres du sélecteur de bots
NB_BOTS_DEFAUT = 40
NB_BOTS_MIN = 1
NB_BOTS_MAX = 40


class MenuChoixMap(tk.Frame):
    """L'écran de sélection du type de carte : imaginaire ou réelle."""

    def __init__(self, parent, cliquer_imaginaire, cliquer_reelle, cliquer_retour):
        """
        Args:
            parent             : fenêtre parente (App)
            cliquer_imaginaire : callback appelé avec (event, nb_bots) pour la carte imaginaire
            cliquer_reelle     : callback appelé avec (event, nb_bots) pour la carte réelle
            cliquer_retour     : callback appelé pour revenir au menu principal
        """
        super().__init__(parent)

        self.W, self.H = parent.W, parent.H
        self.unit_x, self.unit_y = self.W / 1600, self.H / 800

        self.canvas = tk.Canvas(self, width=self.W, height=self.H)
        self.canvas.place(x=0, y=0)

        self.arriere_plan = ArrierePlan(self.canvas, self.W, self.H)

        self.gestionnaire_selections()

        # Les textes sont dessinés avant les boutons pour qu'ils soient en dessous (z-order)
        self.dessiner_textes()

        # Les boutons de jeu transmettent le nombre de bots choisi via le sélecteur
        self.gestionnaire_boutons(cliquer_imaginaire, cliquer_reelle, cliquer_retour)

    def gestionnaire_selections(self):
        """Crée les sélecteurs de bots, de nom et de couleur du joueur."""
        # Le sélecteur est créé en premier pour être référençable dans les lambdas des boutons
        self.selecteur_bots = SelecteurNombre(
            self.canvas,
            cx=round(800 * self.unit_x),
            cy=round(265 * self.unit_y),
            min_val=NB_BOTS_MIN,
            max_val=NB_BOTS_MAX,
            valeur_initiale=NB_BOTS_DEFAUT,
            delai_apparition_ms=400,
        )

        # Sélecteur de nom : champ de saisie du nom du joueur, aligné à gauche des bots
        cx_nom = round(350 * self.unit_x)
        cy_nom = round(265 * self.unit_y)
        lw = round(202 * self.unit_x)  # même largeur que SelecteurNombre
        lh = round(46 * self.unit_y)  # même hauteur que SelecteurNombre

        self._rect_nom = self.canvas.create_rectangle(
            cx_nom - lw // 2,
            cy_nom - lh // 2,
            cx_nom + lw // 2,
            cy_nom + lh // 2,
            fill="#1a1e2e",
            outline="#a08855",
            width=2,
            state="hidden",
        )

        self.selecteur_nom = tk.Entry(
            self.canvas,
            font=("Courier", max(8, round(14 * self.unit_y))),
            bg="#1a1e2e",
            fg="#ffffff",
            insertbackground="#ffffff",
            relief="flat",
            width=12,
        )

        self.selecteur_nom.insert(0, "Votre Empire")

        self._win_nom = self.canvas.create_window(
            cx_nom,
            cy_nom,
            window=self.selecteur_nom,
            width=lw - 4,
            height=lh - 4,
            state="hidden",
        )  # Le champ de saisie est placé par-dessus le rectangle pour que le contour soit visible (impossible de le faire directement avec Canvas et Entry)

        self.canvas.after(
            400,
            lambda: [
                self.canvas.itemconfig(self._rect_nom, state="normal"),
                self.canvas.itemconfig(self._win_nom, state="normal"),
            ],
        )

        # Sélecteur de couleur, aligné à droite des bots
        self.selecteur_couleur = SelecteurCouleur(
            self.canvas,
            cx=round(1250 * self.unit_x),
            cy=round(265 * self.unit_y),
            delai_apparition_ms=400,
        )

    def gestionnaire_boutons(self, cliquer_imaginaire, cliquer_reelle, cliquer_retour):
        """Crée les boutons de choix de carte et le bouton Retour avec leurs animations.

        Args:
            cliquer_imaginaire : callback pour la carte imaginaire
            cliquer_reelle     : callback pour la carte réelle
            cliquer_retour     : callback pour revenir au menu
        """
        self.btn_imaginaire = Bouton(
            self.canvas,
            self.W // 2 - 150,
            round(360 * self.unit_y),
            "Imaginaire",
            lambda e: cliquer_imaginaire(e, self.selecteur_bots.valeur),
            image="./assets/img/button_interaction.png",
            w=300,
            text_dx=5,
            text_color="#282828",
        )

        self.btn_reelle = Bouton(
            self.canvas,
            self.W // 2 - 150,
            round(490 * self.unit_y),
            "Réelle",
            lambda e: cliquer_reelle(e, self.selecteur_bots.valeur),
            image="./assets/img/button_interaction.png",
            w=300,
            text_dx=5,
            text_color="#181818",
        )

        self.btn_retour = Bouton(
            self.canvas,
            self.W // 2 - 150,
            round(650 * self.unit_y),
            "Retour",
            cliquer_retour,
            image="./assets/img/button_credits.png",
            w=300,
            text_dx=5,
            text_dy=10,
            text_color="#282828",
        )

        # Cascade d'animations : chaque bouton apparaît légèrement après le précédent
        FadeIn(self.canvas, self.btn_imaginaire.appliquer_alpha, delai_ms=600)
        FadeIn(self.canvas, self.btn_reelle.appliquer_alpha, delai_ms=900)
        FadeIn(self.canvas, self.btn_retour.appliquer_alpha, delai_ms=1200)

    def dessiner_textes(self):
        """Dessine le titre, le label du sélecteur et la note sur la carte réelle."""
        #Déclaration de polices
        police_titre = ImageFont.truetype("./assets/fonts/press_start.ttf", 22)
        police_label = ImageFont.truetype("./assets/fonts/press_start.ttf", 11)
        police_note = ImageFont.truetype("./assets/fonts/press_start.ttf", 9)

        def creer_image_texte(texte, police, couleur):
            """Crée une image RGBA transparente avec le texte dessiné dessus."""
            # Tracer le "canvas" du texte pour connaître sa taille exacte (évite les problèmes d'alignement)
            dessin_temporaire = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
            boite_englobante = dessin_temporaire.textbbox((0, 0), texte, font=police)
            largeur_texte = boite_englobante[2] - boite_englobante[0]
            hauteur_texte = boite_englobante[3] - boite_englobante[1]
            
            # On ajoute 6 pixels de marge pour que le texte ne soit pas trop serré
            image_texte = Image.new(
                "RGBA", (int(largeur_texte) + 6, int(hauteur_texte) + 6), (0, 0, 0, 0)
            )
            
            ImageDraw.Draw(image_texte).text((3, 3), texte, fill=couleur, font=police)
            return ImageTk.PhotoImage(image_texte)

        # Titre principal centré en haut
        self.tk_titre = creer_image_texte(
            "Type de carte", police_titre, (240, 226, 183, 255)
        )
        self.canvas.create_image(
            round(800 * self.unit_x),
            round(140 * self.unit_y),
            anchor="center",
            image=self.tk_titre,
        )

        # Labels au-dessus de chacun des trois sélecteurs
        self.tk_label_nom = creer_image_texte(
            "Nom du joueur", police_label, (200, 190, 160, 220)
        )
        self.canvas.create_image(
            round(350 * self.unit_x),
            round(213 * self.unit_y),
            anchor="center",
            image=self.tk_label_nom,
        )

        self.tk_label_bots = creer_image_texte(
            "Nombre de bots", police_label, (200, 190, 160, 220)
        )
        self.canvas.create_image(
            round(800 * self.unit_x),
            round(213 * self.unit_y),
            anchor="center",
            image=self.tk_label_bots,
        )

        self.tk_label_couleur = creer_image_texte(
            "Couleur", police_label, (200, 190, 160, 220)
        )
        self.canvas.create_image(
            round(1250 * self.unit_x),
            round(213 * self.unit_y),
            anchor="center",
            image=self.tk_label_couleur,
        )

        # Note indiquant si le fichier de carte réelle est présent ou non
        if os.path.isfile(CHEMIN_CARTE_REELLE):
            texte_note = f"{CHEMIN_CARTE_REELLE} trouvé"
            couleur_note = (140, 210, 140)  # vert = tout va bien
        else:
            texte_note = f"Requis : {CHEMIN_CARTE_REELLE}"
            couleur_note = (220, 160, 90)  # orange = fichier manquant

        self.tk_note = creer_image_texte(texte_note, police_note, couleur_note)
        self.canvas.create_image(
            round(800 * self.unit_x),
            round(560 * self.unit_y),
            anchor="center",
            image=self.tk_note,
        )
