class SelecteurCouleur:
    """Widget ←/-> pour sélectionner une couleur parmi une palette, affiché sur un canvas Tkinter.

    Même structure visuelle que SelecteurNombre : deux boutons flèches encadrent une
    zone colorée qui reflète la couleur actuellement choisie.
    La couleur courante (hex) est accessible via l'attribut public 'couleur'.
    """

    TAILLE_BTN = 46
    LARGEUR_AFFICHAGE = 90
    ESPACEMENT = 10

    COULEUR_FOND = "#1a1e2e"
    COULEUR_BORD = "#a08855"
    COULEUR_TEXTE = "#f0e2b7"

    PALETTE = [
        ("#d94040", "Rouge"),
        ("#4090d9", "Bleu"),
        ("#40c040", "Vert"),
        ("#d9b840", "Jaune"),
        ("#9040d9", "Violet"),
        ("#d97030", "Orange"),
        ("#d94090", "Rose"),
        ("#40c0b0", "Cyan"),
    ]

    def __init__(self, canvas, cx, cy, delai_apparition_ms=400):
        """
        Args:
            canvas              : le canvas tkinter sur lequel dessiner
            cx, cy              : centre du widget (en pixels)
            delai_apparition_ms : délai avant apparition (pour la cascade d'animations)
        """
        self.canvas = canvas
        self._index = 0

        largeur_totale = (
            self.TAILLE_BTN * 2 + self.LARGEUR_AFFICHAGE + self.ESPACEMENT * 2
        )
        x0 = cx - largeur_totale // 2
        y0 = cy - self.TAILLE_BTN // 2

        # Bouton
        self._rect_gauche = canvas.create_rectangle(
            x0,
            y0,
            x0 + self.TAILLE_BTN,
            y0 + self.TAILLE_BTN,
            fill=self.COULEUR_FOND,
            outline=self.COULEUR_BORD,
            width=2,
            state="hidden",
        )
        self._txt_gauche = canvas.create_text(
            x0 + self.TAILLE_BTN // 2,
            y0 + self.TAILLE_BTN // 2,
            text="←",
            fill=self.COULEUR_TEXTE,
            font=("Courier", 20, "bold"),
            state="hidden",
        )
        self._attacher_clic(self._rect_gauche, self._precedent)
        self._attacher_clic(self._txt_gauche, self._precedent)

        # Zone d'affichage de la couleur courante
        xa = x0 + self.TAILLE_BTN + self.ESPACEMENT
        self._rect_couleur = canvas.create_rectangle(
            xa,
            y0,
            xa + self.LARGEUR_AFFICHAGE,
            y0 + self.TAILLE_BTN,
            fill=self.PALETTE[0][0],
            outline=self.COULEUR_BORD,
            width=2,
            state="hidden",
        )

        #  Bouton
        xr = xa + self.LARGEUR_AFFICHAGE + self.ESPACEMENT
        self._rect_droite = canvas.create_rectangle(
            xr,
            y0,
            xr + self.TAILLE_BTN,
            y0 + self.TAILLE_BTN,
            fill=self.COULEUR_FOND,
            outline=self.COULEUR_BORD,
            width=2,
            state="hidden",
        )
        self._txt_droite = canvas.create_text(
            xr + self.TAILLE_BTN // 2,
            y0 + self.TAILLE_BTN // 2,
            text="->",
            fill=self.COULEUR_TEXTE,
            font=("Courier", 20, "bold"),
            state="hidden",
        )
        self._attacher_clic(self._rect_droite, self._suivant)
        self._attacher_clic(self._txt_droite, self._suivant)

        self._items = [
            self._rect_gauche,
            self._txt_gauche,
            self._rect_couleur,
            self._rect_droite,
            self._txt_droite,
        ]

        canvas.after(delai_apparition_ms, self._afficher)

    # Propriétés publiques

    @property
    def couleur(self):
        """Couleur sélectionnée au format hexadécimal (#RRGGBB)."""
        return self.PALETTE[self._index][0]

    @property
    def nom(self):
        """Nom français de la couleur sélectionnée."""
        return self.PALETTE[self._index][1]

    # Méthodes privées

    def _attacher_clic(self, item, commande):
        """Attache un clic gauche et le changement de curseur à un item canvas."""
        self.canvas.tag_bind(item, "<Button-1>", commande)
        self.canvas.tag_bind(
            item, "<Enter>", lambda e: self.canvas.config(cursor="hand2")
        )
        self.canvas.tag_bind(item, "<Leave>", lambda e: self.canvas.config(cursor=""))

    def _afficher(self):
        """Rend tous les éléments du widget visibles."""
        for item in self._items:
            self.canvas.itemconfig(item, state="normal")

    def _precedent(self, _):
        """Sélectionne la couleur précédente dans la palette."""
        self._index = (self._index - 1) % len(self.PALETTE)
        self.canvas.itemconfig(self._rect_couleur, fill=self.PALETTE[self._index][0])

    def _suivant(self, _):
        """Sélectionne la couleur suivante dans la palette."""
        self._index = (self._index + 1) % len(self.PALETTE)
        self.canvas.itemconfig(self._rect_couleur, fill=self.PALETTE[self._index][0])
