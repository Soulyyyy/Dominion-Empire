from PIL import Image, ImageDraw, ImageFont, ImageTk


class Bouton:
    """Bouton cliquable affiché sur un canvas Tkinter, avec image de fond et texte centré."""

    def __init__(
        self,
        canvas,
        position_x,
        position_y,
        texte,
        commande,
        image,
        w,
        h=None,
        text_dx=0,
        text_dy=0,
        text_color=(255, 255, 255),
    ):
        """
        Args:
            canvas     : le canvas tkinter sur lequel dessiner le bouton
            position_x : position X du coin haut-gauche du bouton
            position_y : position Y du coin haut-gauche du bouton
            texte      : texte affiché au centre du bouton
            commande   : callback appelé lors d'un clic
            image      : chemin vers le fichier image de fond (optionnel)
            w, h       : dimensions souhaitées ; si un seul est donné, l'autre est calculé
            text_dx    : décalage X du texte par rapport au centre
            text_dy    : décalage Y du texte par rapport au centre
            text_color : couleur du texte en tuple RGB ou chaîne hex (#RRGGBB)
        """
        self.canvas = canvas
        # Position du coin haut-gauche du bouton sur le canvas
        # Ces attributs sont lus depuis l'extérieur (ex: pour positionner les cordes)
        self.x = position_x
        self.y = position_y
        self.texte = texte

        # Si la couleur est donnée en hexadécimal (#RRGGBB), on la convertit en tuple RGB
        if isinstance(text_color, str) and text_color.startswith("#"):
            chaine_hex = text_color.lstrip("#")
            self.text_color = (
                int(chaine_hex[0:2], 16),
                int(chaine_hex[2:4], 16),
                int(chaine_hex[4:6], 16),
            )
        else:
            self.text_color = text_color

        if image:
            image_source = Image.open(image).convert("RGBA")
            largeur_image_source, hauteur_image_source = image_source.size
            # Si on donne seulement la largeur, on calcule la hauteur pour garder les proportions
            if w is not None and h is None:
                h = round(w * hauteur_image_source / largeur_image_source)
            elif h is not None and w is None:
                w = round(h * largeur_image_source / hauteur_image_source)
            elif w is None and h is None:
                w, h = largeur_image_source, hauteur_image_source
            self.bg_image = image_source.resize((w, h))
        else:
            self.bg_image = None

        # On stocke les dimensions pour pouvoir les réutiliser ailleurs (ex: positionnement des cordes)
        self.w = w
        self.h = h
        # Décalage du texte par rapport au centre du bouton (pour ajuster visuellement)
        self.text_dx = text_dx
        self.text_dy = text_dy

        self.font = ImageFont.truetype("./assets/fonts/press_start.ttf", 16)

        # On crée une image transparente pour occuper la place avant le premier appel à appliquer_alpha
        image_vide = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.img_tk = ImageTk.PhotoImage(image_vide)
        self.img_id = canvas.create_image(
            position_x, position_y, anchor="nw", image=self.img_tk
        )

        # La hitbox est un rectangle invisible qui reçoit les clics et change le curseur
        self.hitbox_id = canvas.create_rectangle(
            position_x, position_y, position_x + w, position_y + h, fill="", outline=""
        )
        canvas.tag_bind(self.hitbox_id, "<Button-1>", commande)
        canvas.tag_bind(
            self.hitbox_id, "<Enter>", lambda evenement: canvas.config(cursor="hand2")
        )
        canvas.tag_bind(
            self.hitbox_id, "<Leave>", lambda evenement: canvas.config(cursor="")
        )

        # On démarre complètement transparent (opacite=0)
        self.appliquer_alpha(0)

    def set_sway(self, decalage_x):
        """Déplace le bouton horizontalement selon le décalage donné par l'animation de balancement."""
        # On arrondit le décalage pour éviter les positions à virgule (pixels fractionnaires)
        position_x_avec_sway = self.x + round(decalage_x)
        self.canvas.coords(self.img_id, position_x_avec_sway, self.y)
        self.canvas.coords(
            self.hitbox_id,
            position_x_avec_sway,
            self.y,
            position_x_avec_sway + self.w,
            self.y + self.h,
        )

    def appliquer_alpha(self, opacite):
        """Redessine le bouton avec l'opacité donnée (0 = invisible, 255 = opaque)."""
        if self.bg_image:
            # On copie l'image pour ne pas modifier l'originale stockée en mémoire
            image_rendue = self.bg_image.copy()
            # On multiplie chaque pixel du canal alpha par (opacite / 255)
            image_rendue.putalpha(
                image_rendue.split()[3].point(lambda p: p * opacite // 255)
            )
        else:
            image_rendue = Image.new("RGBA", (self.w, self.h), (240, 240, 240, opacite))
        crayon = ImageDraw.Draw(image_rendue)
        # On mesure le texte pour le centrer précisément dans le bouton
        boite_englobante = crayon.textbbox((0, 0), self.texte, font=self.font)
        largeur_texte = boite_englobante[2] - boite_englobante[0]
        hauteur_texte = boite_englobante[3] - boite_englobante[1]
        # On ajoute l'opacité à la couleur du texte (même transparence que le bouton)
        crayon.text(
            (
                (self.w - largeur_texte) // 2 + self.text_dx,
                (self.h - hauteur_texte) // 2 + self.text_dy,
            ),
            self.texte,
            fill=(*self.text_color, opacite),
            font=self.font,
        )
        self.img_tk = ImageTk.PhotoImage(image_rendue)
        self.canvas.itemconfig(self.img_id, image=self.img_tk)
