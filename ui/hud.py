import tkinter as tk
from models.moteur_population import POP_MAX_PAR_CASE, TAUX_CROISSANCE


# Hauteur du bandeau HUD en pixels
HAUTEUR_HUD = 86

# Palette de couleurs (cohérente avec le reste du projet)
FOND_HUD            = "#0d1117"
BORD_HUD            = "#a08855"
TEXTE_LABEL         = "#8899aa"
TEXTE_VALEUR        = "#f0e2b7"
TEXTE_SECONDARY     = "#6b7f99"
COULEUR_INFO        = "#70d7ff"
COULEUR_RESERVE     = "#50c878"   # vert : soldats en réserve
COULEUR_MISSION     = "#e05050"   # rouge : soldats en mission
COULEUR_BARRE_FOND  = "#1e2a3a"
COULEUR_SLIDER_FOND = "#2a3a4a"
COULEUR_SLIDER_BTN  = "#a08855"


def _fmt(n):
    """Formate un entier avec des espaces insécables comme séparateurs de milliers.
    Exemple : 12345 → '12 345'.
    """
    return f"{int(n):,}".replace(",", "\u202f")


class Hud(tk.Canvas):
    """Barre d'interface affichée sous la carte.

    Affiche pour le joueur :
      - Couleur + nom du pays
      - Population totale
      - Armée : réserve vs en mission (barre bicolore + compteurs)
      - Pourcentage de territoire contrôlé
      - Slider : % de l'armée envoyée lors du prochain clic de conquête

    Usage :
        hud = Hud(parent, largeur=1600, couleur_joueur=(240,240,230), nom_joueur="Votre Empire")
        hud.mettre_a_jour(population, soldats_en_mission, surface_joueur, surface_totale_terre)
        pct = hud.ratio_envoye   # float 0..1, mis à jour par le slider
    """

    def __init__(self, master, largeur, couleur_joueur, nom_joueur):
        super().__init__(master,
                         width=largeur, height=HAUTEUR_HUD,
                         bg=FOND_HUD, highlightthickness=0)
        self.pack()

        self.largeur = largeur
        self.couleur_joueur = couleur_joueur
        self.nom_joueur = nom_joueur

        # Fraction de l'armée envoyée lors d'un clic de conquête (0.0 = rien, 1.0 = tout)
        self.ratio_envoye = 0.5
        self._population_actuelle = 0

        self._slider_en_drag = False
        self._construire_ui()
        self._brancher_slider()

    # ------------------------------------------------------------------
    # Construction initiale de l'interface
    # ------------------------------------------------------------------

    def _couleur_hex(self):
        """Convertit la couleur (R, G, B) du joueur en '#rrggbb' pour tkinter."""
        r, g, b = self.couleur_joueur
        return f"#{r:02x}{g:02x}{b:02x}"

    def _sep(self, x):
        """Dessine un séparateur vertical fin à la position x."""
        self.create_line(x, 6, x, HAUTEUR_HUD - 6, fill=BORD_HUD, width=1)

    def _construire_ui(self):
        """Crée tous les éléments statiques et dynamiques du HUD."""
        w = self.largeur
        h = HAUTEUR_HUD
        mid = h // 2

        # Fond + contour
        self.create_rectangle(0, 0, w, h, fill=FOND_HUD, outline=BORD_HUD, width=1)

        # ---- Zone 1 : Carré de couleur + nom ----
        self.create_rectangle(12, mid - 11, 30, mid + 11,
                               fill=self._couleur_hex(), outline=BORD_HUD, width=1)
        self.create_text(36, mid, text=self.nom_joueur,
                         fill=TEXTE_VALEUR, font=("Courier", 11, "bold"), anchor="w")

        x_sep1 = 230
        self._sep(x_sep1)

        # ---- Zone 2 : Population ----
        x2 = x_sep1 + 14
        self.create_text(x2, 12, text="POPULATION",
                         fill=TEXTE_LABEL, font=("Courier", 8), anchor="w")
        self._lbl_pop = self.create_text(x2, mid + 4, text="0",
                                          fill=TEXTE_VALEUR, font=("Courier", 16, "bold"), anchor="w")
        self._lbl_croissance = self.create_text(x2, mid + 28,
                                                text="+0/s", fill=COULEUR_INFO,
                                                font=("Courier", 8), anchor="w")

        x_sep2 = x2 + 160
        self._sep(x_sep2)

        # ---- Zone 3 : Armée (réserve vs en mission) ----
        x3 = x_sep2 + 16
        barre_w  = 240
        barre_h  = 10
        barre_y0 = mid - barre_h // 2

        self.create_text(x3, 12, text="réserve",
                         fill=COULEUR_RESERVE, font=("Courier", 8), anchor="w")
        self.create_text(x3 + barre_w, 12, text="en mission",
                         fill=COULEUR_MISSION, font=("Courier", 8), anchor="e")

        # Fond de la barre
        self.create_rectangle(x3, barre_y0, x3 + barre_w, barre_y0 + barre_h,
                               fill=COULEUR_BARRE_FOND, outline="")
        # Part verte (réserve, depuis la gauche)
        self._barre_reserve = self.create_rectangle(
            x3, barre_y0, x3 + barre_w, barre_y0 + barre_h,
            fill=COULEUR_RESERVE, outline="")
        # Part rouge (en mission, depuis la droite — dessinée par-dessus)
        self._barre_mission = self.create_rectangle(
            x3 + barre_w, barre_y0, x3 + barre_w, barre_y0 + barre_h,
            fill=COULEUR_MISSION, outline="")

        # Compteurs texte sous la barre
        self._lbl_reserve = self.create_text(
            x3, barre_y0 + barre_h + 6, text="0",
            fill=COULEUR_RESERVE, font=("Courier", 8), anchor="w")
        self._lbl_mission = self.create_text(
            x3 + barre_w, barre_y0 + barre_h + 6, text="0",
            fill=COULEUR_MISSION, font=("Courier", 8), anchor="e")

        # Mémorisation pour les mises à jour
        self._x3 = x3
        self._barre_w = barre_w
        self._barre_y0 = barre_y0
        self._barre_h = barre_h

        x_sep3 = x3 + barre_w + 20
        self._sep(x_sep3)

        # ---- Zone 4 : Territoire ----
        x4 = x_sep3 + 14
        self.create_text(x4, 12, text="TERRITOIRE",
                         fill=TEXTE_LABEL, font=("Courier", 8), anchor="w")
        self._lbl_territoire = self.create_text(x4, mid + 4, text="0.0%",
                                                 fill=TEXTE_VALEUR, font=("Courier", 16, "bold"), anchor="w")
        self._lbl_surface = self.create_text(x4, mid + 28,
                                             text="0 / 0 cases",
                                             fill=TEXTE_SECONDARY,
                                             font=("Courier", 8), anchor="w")

        x_sep4 = x4 + 150
        self._sep(x_sep4)

        # ---- Zone 5 : Slider % armée envoyée ----
        slider_x_min = x_sep4 + 24
        slider_x_max = w - 24
        slider_y = mid

        self.create_text(slider_x_min, 12, text="0%",
                         fill=TEXTE_LABEL, font=("Courier", 8), anchor="w")
        self.create_text(slider_x_max, 12, text="100%",
                         fill=TEXTE_LABEL, font=("Courier", 8), anchor="e")
        self.create_text((slider_x_min + slider_x_max) // 2, 12, text="ARMÉE ENVOYÉE",
                         fill=TEXTE_LABEL, font=("Courier", 8), anchor="center")

        # Rail
        self.create_rectangle(slider_x_min, slider_y - 3, slider_x_max, slider_y + 3,
                               fill=COULEUR_SLIDER_FOND, outline=BORD_HUD, width=1)

        # Curseur
        cx = slider_x_min + int(self.ratio_envoye * (slider_x_max - slider_x_min))
        self._curseur = self.create_oval(cx - 8, slider_y - 8, cx + 8, slider_y + 8,
                                          fill=COULEUR_SLIDER_BTN, outline=BORD_HUD, width=2)
        self._lbl_ratio = self.create_text(
            (slider_x_min + slider_x_max) // 2, h - 18,
            text="50%\n0 soldats", fill=TEXTE_VALEUR,
            font=("Courier", 9, "bold"), anchor="center")
        self._lbl_cible = self.create_text(
            slider_x_min, h - 10,
            text="Cible : aucune", fill=TEXTE_SECONDARY,
            font=("Courier", 8), anchor="w")

        self._slider_x_min = slider_x_min
        self._slider_x_max = slider_x_max
        self._slider_y = slider_y

    # ------------------------------------------------------------------
    # Slider interactif
    # ------------------------------------------------------------------

    def _brancher_slider(self):
        self.tag_bind(self._curseur, "<ButtonPress-1>", self._on_debut_drag)
        self.bind("<B1-Motion>", self._on_drag)
        self.bind("<ButtonRelease-1>", self._on_fin_drag)

    def _on_debut_drag(self, _e):
        self._slider_en_drag = True

    def _on_drag(self, e):
        if not self._slider_en_drag:
            return
        x = max(self._slider_x_min, min(self._slider_x_max, e.x))
        self.ratio_envoye = (x - self._slider_x_min) / (self._slider_x_max - self._slider_x_min)
        self._repositionner_curseur()

    def _on_fin_drag(self, _e):
        self._slider_en_drag = False

    def _repositionner_curseur(self):
        """Déplace le curseur et met à jour le texte du ratio."""
        x = self._slider_x_min + int(self.ratio_envoye * (self._slider_x_max - self._slider_x_min))
        y = self._slider_y
        self.coords(self._curseur, x - 8, y - 8, x + 8, y + 8)
        soldats = _fmt(int(self.ratio_envoye * self._population_actuelle))
        self.itemconfig(self._lbl_ratio,
                        text=f"{int(self.ratio_envoye * 100)}%\n{soldats} soldats")

    def _calculer_croissance(self, population, surface_joueur):
        """Calcule la croissance estimée par seconde sur le territoire actuel."""
        capacite = max(surface_joueur * POP_MAX_PAR_CASE, 1)
        dp = TAUX_CROISSANCE * population * (1.0 - population / capacite)
        return int(max(0, dp))

    # ------------------------------------------------------------------
    # Mise à jour des valeurs affichées
    # ------------------------------------------------------------------

    def mettre_a_jour(self, population, soldats_en_mission, surface_joueur, surface_totale_terre, cible_conquete=None):
        """Rafraîchit tous les indicateurs du HUD.

        population           : float — population totale du joueur
        soldats_en_mission   : int   — soldats actuellement en train de conquérir
        surface_joueur       : int   — cases possédées
        surface_totale_terre : int   — cases de terre totales sur la carte
        cible_conquete       : tuple ou None — coordonnées terrain visées
        """
        pop = int(population)
        self._population_actuelle = pop
        en_mission = min(soldats_en_mission, pop)
        en_reserve = max(0, pop - en_mission)

        # Population
        self.itemconfig(self._lbl_pop, text=_fmt(pop))
        croissance = self._calculer_croissance(pop, surface_joueur)
        self.itemconfig(self._lbl_croissance, text=f"+{_fmt(croissance)}/s")

        # Compteurs armée
        self.itemconfig(self._lbl_reserve, text=_fmt(en_reserve))
        self.itemconfig(self._lbl_mission, text=_fmt(en_mission))

        # Barre bicolore réserve / mission
        x0 = self._x3
        y0 = self._barre_y0
        y1 = y0 + self._barre_h
        ratio_mission = en_mission / max(pop, 1)
        x_coupure = x0 + int((1.0 - ratio_mission) * self._barre_w)
        self.coords(self._barre_reserve, x0,        y0, x_coupure,          y1)
        self.coords(self._barre_mission, x_coupure, y0, x0 + self._barre_w, y1)

        # Territoire
        pct = (surface_joueur / surface_totale_terre * 100) if surface_totale_terre > 0 else 0.0
        self.itemconfig(self._lbl_territoire, text=f"{pct:.1f}%")
        self.itemconfig(self._lbl_surface,
                        text=f"{surface_joueur} / {surface_totale_terre} cases")

        # Cible de conquête
        cible_texte = "aucune" if cible_conquete is None else f"{cible_conquete[0]},{cible_conquete[1]}"
        self.itemconfig(self._lbl_cible, text=f"Cible : {cible_texte}")

        # Mise à jour du ratio avec le dernier nombre de soldats calculé
        self._repositionner_curseur()
