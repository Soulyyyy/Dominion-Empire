class SelecteurNombre:
    """Widget +/- pour sélectionner un entier dans un intervalle, affiché sur un canvas Tkinter.

    Le widget apparaît après un délai pour s'intégrer dans la cascade d'animations de l'écran.
    La valeur courante est toujours accessible via l'attribut public 'valeur'.
    """

    # Taille (côté) des boutons - et + (en pixels)
    TAILLE_BTN = 46
    # Largeur de la zone d'affichage de la valeur courante
    LARGEUR_AFFICHAGE = 90
    # Espace entre les trois éléments (bouton -, affichage, bouton +)
    ESPACEMENT = 10

    # Palette visuelle — doit rester cohérente avec le thème du jeu
    COULEUR_FOND = "#1a1e2e"  # fond sombre des rectangles
    COULEUR_BORD = "#a08855"  # contour doré
    COULEUR_TEXTE_BTN = "#f0e2b7"  # texte des boutons +/- (crème)
    COULEUR_VALEUR = "#ffffff"  # valeur affichée (blanc)

    def __init__(
        self, canvas, cx, cy, min_val, max_val, valeur_initiale, delai_apparition_ms=600
    ):
        """
        Args:
            canvas              : le canvas tkinter sur lequel dessiner
            cx, cy              : centre du widget (en pixels)
            min_val, max_val    : bornes inclusives de la sélection
            valeur_initiale     : valeur affichée au départ
            delai_apparition_ms : délai avant apparition (pour la cascade d'animations)
        """
        self.canvas = canvas
        self.min_val = min_val
        self.max_val = max_val
        self.valeur = valeur_initiale

        # Calcul du coin supérieur gauche à partir du centre (cx, cy)
        largeur_totale = (
            self.TAILLE_BTN * 2 + self.LARGEUR_AFFICHAGE + self.ESPACEMENT * 2
        )
        x_depart = cx - largeur_totale // 2
        y_depart = cy - self.TAILLE_BTN // 2

        # Bouton −
        x_moins = x_depart
        self._rect_moins = canvas.create_rectangle(
            x_moins,
            y_depart,
            x_moins + self.TAILLE_BTN,
            y_depart + self.TAILLE_BTN,
            fill=self.COULEUR_FOND,
            outline=self.COULEUR_BORD,
            width=2,
            state="hidden",
        )
        self._txt_moins = canvas.create_text(
            x_moins + self.TAILLE_BTN // 2,
            y_depart + self.TAILLE_BTN // 2,
            text="-",
            fill=self.COULEUR_TEXTE_BTN,
            font=("Courier", 24, "bold"),
            state="hidden",
        )
        self._attacher_clic(self._rect_moins, self._decrementer)
        self._attacher_clic(self._txt_moins, self._decrementer)

        # Affichage de la valeur courante
        x_affichage = x_moins + self.TAILLE_BTN + self.ESPACEMENT
        self._rect_affichage = canvas.create_rectangle(
            x_affichage,
            y_depart,
            x_affichage + self.LARGEUR_AFFICHAGE,
            y_depart + self.TAILLE_BTN,
            fill=self.COULEUR_FOND,
            outline=self.COULEUR_BORD,
            width=2,
            state="hidden",
        )
        self._txt_valeur = canvas.create_text(
            x_affichage + self.LARGEUR_AFFICHAGE // 2,
            y_depart + self.TAILLE_BTN // 2,
            text=str(valeur_initiale),
            fill=self.COULEUR_VALEUR,
            font=("Courier", 20, "bold"),
            state="hidden",
        )

        # Bouton +
        x_plus = x_affichage + self.LARGEUR_AFFICHAGE + self.ESPACEMENT
        self._rect_plus = canvas.create_rectangle(
            x_plus,
            y_depart,
            x_plus + self.TAILLE_BTN,
            y_depart + self.TAILLE_BTN,
            fill=self.COULEUR_FOND,
            outline=self.COULEUR_BORD,
            width=2,
            state="hidden",
        )
        self._txt_plus = canvas.create_text(
            x_plus + self.TAILLE_BTN // 2,
            y_depart + self.TAILLE_BTN // 2,
            text="+",
            fill=self.COULEUR_TEXTE_BTN,
            font=("Courier", 24, "bold"),
            state="hidden",
        )
        self._attacher_clic(self._rect_plus, self._incrementer)
        self._attacher_clic(self._txt_plus, self._incrementer)

        # Liste de tous les items canvas pour les opérations globales (show/hide)
        self._items = [
            self._rect_moins,
            self._txt_moins,
            self._rect_affichage,
            self._txt_valeur,
            self._rect_plus,
            self._txt_plus,
        ]

        # Apparition différée pour s'intégrer dans la cascade d'animations de l'écran
        canvas.after(delai_apparition_ms, self._afficher)

    def _attacher_clic(self, item, commande):
        """Attache un clic gauche et le changement de curseur à un item canvas."""
        self.canvas.tag_bind(item, "<Button-1>", commande)
        self.canvas.tag_bind(
            item, "<Enter>", lambda e: self.canvas.config(cursor="hand2")
        )
        self.canvas.tag_bind(item, "<Leave>", lambda e: self.canvas.config(cursor=""))
        # Si le clic est maintenu enfoncé, on répète l'action toutes les 50ms pour une expérience utilisateur fluide
        self.canvas.tag_bind(
            item, "<ButtonPress-1>", lambda e: self._repetition_clic(commande)
        )
        self.canvas.tag_bind(
            item, "<ButtonRelease-1>", lambda e: self._arreter_repetition_clic()
        )

    def _repetition_clic(self, commande):
        """Répète la commande toutes les 50ms tant que le clic est maintenu."""
        self._commande_repetee = commande
        self._repetition_clic_id = self.canvas.after(50, self._executer_repetition_clic)

    def _executer_repetition_clic(self):
        """Exécute la commande répétée et planifie la suivante."""
        if hasattr(self, "_commande_repetee"):
            self._commande_repetee(
                None
            )  # On peut passer None car la commande n'utilise pas l'événement
            self._repetition_clic_id = self.canvas.after(
                50, self._executer_repetition_clic
            )

    def _arreter_repetition_clic(self):
        """Arrête la répétition du clic."""
        if hasattr(self, "_commande_repetee"):
            self.canvas.after_cancel(self._repetition_clic_id)
            del self._commande_repetee
            del self._repetition_clic_id

    def _afficher(self):
        """Rend tous les éléments du widget visibles."""
        for item in self._items:
            self.canvas.itemconfig(item, state="normal")

    def _decrementer(self, evenement):
        """Diminue la valeur d'un cran si on n'est pas déjà au minimum."""
        if self.valeur > self.min_val:
            self.valeur -= 1
            self.canvas.itemconfig(self._txt_valeur, text=str(self.valeur))

    def _incrementer(self, evenement):
        """Augmente la valeur d'un cran si on n'est pas déjà au maximum."""
        if self.valeur < self.max_val:
            self.valeur += 1
            self.canvas.itemconfig(self._txt_valeur, text=str(self.valeur))
