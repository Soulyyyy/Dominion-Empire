import tkinter as tk


# Hauteur du bandeau HUD en pixels
HAUTEUR_HUD = 62

# Palette de couleurs
FOND_HUD            = "#0d1117"
BORD_HUD            = "#a08855"
TEXTE_LABEL         = "#8899aa"
TEXTE_VALEUR        = "#f0e2b7"
COULEUR_OR          = "#f0c040"
COULEUR_RESERVE     = "#50c878"
COULEUR_MISSION     = "#e05050"
COULEUR_BARRE_FOND  = "#1e2a3a"
COULEUR_SLIDER_FOND = "#2a3a4a"
COULEUR_SLIDER_BTN  = "#a08855"


def _fmt(n):
    """Formate un entier avec espaces insécables. Ex: 12345 → '12 345'."""
    return f"{int(n):,}".replace(",", "\u202f")


def _fmt_or(n):
    """Formate un montant d'or. ≥ 1 M → '1.23M', ≥ 1 K → '123K', sinon entier."""
    n = int(n)
    if n >= 1_000_000:
        return f"{n / 1_000_000:.2f}M"
    if n >= 1_000:
        return f"{n // 1_000}K"
    return str(n)


class Hud(tk.Canvas):
    """Barre HUD affichée sous la carte.

    Zones (de gauche à droite) :
      1. Carré couleur + nom
      2. Or (pièce + montant)
      3. Population totale
      4. Armée : réserve vs en mission (barre bicolore + compteurs)
      5. Territoire %
      6. Bouton Bâtiments (ouvre/ferme le panneau)
      7. Slider % armée envoyée
    """

    def __init__(self, master, largeur, couleur_joueur, nom_joueur,
                 rappel_batiments=None):
        super().__init__(master,
                         width=largeur, height=HAUTEUR_HUD,
                         bg=FOND_HUD, highlightthickness=0)
        self.pack()

        self.largeur = largeur
        self.couleur_joueur = couleur_joueur
        self.nom_joueur = nom_joueur
        self.rappel_batiments = rappel_batiments

        self.ratio_envoye = 0.5
        self._slider_en_drag = False
        self._or_courant = 0

        self._construire_ui()
        self._brancher_slider()

    def _couleur_hex(self):
        r, g, b = self.couleur_joueur
        return f"#{r:02x}{g:02x}{b:02x}"

    def _sep(self, x):
        self.create_line(x, 6, x, HAUTEUR_HUD - 6, fill=BORD_HUD, width=1)

    def _construire_ui(self):
        w = self.largeur
        h = HAUTEUR_HUD
        mid = h // 2

        self.create_rectangle(0, 0, w, h, fill=FOND_HUD, outline=BORD_HUD, width=1)

        # ---- Zone 1 : Couleur + nom ----
        self.create_rectangle(12, mid - 11, 30, mid + 11,
                               fill=self._couleur_hex(), outline=BORD_HUD, width=1)
        self.create_text(36, mid, text=self.nom_joueur,
                         fill=TEXTE_VALEUR, font=("Courier", 11, "bold"), anchor="w")

        x_sep1 = 230
        self._sep(x_sep1)

        # ---- Zone 2 : Or ----
        x2 = x_sep1 + 14
        self.create_text(x2, 12, text="OR",
                         fill=TEXTE_LABEL, font=("Courier", 8), anchor="w")
        self.create_oval(x2, mid - 2, x2 + 14, mid + 12,
                         fill=COULEUR_OR, outline="#c8a020", width=1)
        self._lbl_or = self.create_text(x2 + 20, mid + 5, text="0",
                                         fill=COULEUR_OR, font=("Courier", 13, "bold"), anchor="w")

        x_sep2 = x2 + 140
        self._sep(x_sep2)

        # ---- Zone 3 : Population + indicateur de croissance ----
        x3 = x_sep2 + 14
        self.create_text(x3, 10, text="POPULATION",
                         fill=TEXTE_LABEL, font=("Courier", 8), anchor="w")
        self._lbl_pop = self.create_text(x3, mid + 2, text="0",
                                          fill=TEXTE_VALEUR, font=("Courier", 12, "bold"), anchor="w")
        # Indicateur dérivée seconde : ▲ vert = accélération, ▼ orange = décélération
        self._lbl_croissance = self.create_text(x3, h - 6, text="≈ 0/s",
                                                fill="#aabbcc", font=("Courier", 9, "bold"), anchor="w")

        x_sep3 = x3 + 135
        self._sep(x_sep3)

        # ---- Zone 4 : Armée ----
        x4 = x_sep3 + 16
        barre_w = 220
        barre_h = 10
        barre_y0 = mid - barre_h // 2

        self.create_text(x4, 12, text="Travailleurs",
                         fill=COULEUR_RESERVE, font=("Courier", 8), anchor="w")
        self.create_text(x4 + barre_w, 12, text="Armée",
                         fill=COULEUR_MISSION, font=("Courier", 8), anchor="e")

        self.create_rectangle(x4, barre_y0, x4 + barre_w, barre_y0 + barre_h,
                               fill=COULEUR_BARRE_FOND, outline="")
        self._barre_reserve = self.create_rectangle(
            x4, barre_y0, x4 + barre_w, barre_y0 + barre_h,
            fill=COULEUR_RESERVE, outline="")
        self._barre_mission = self.create_rectangle(
            x4 + barre_w, barre_y0, x4 + barre_w, barre_y0 + barre_h,
            fill=COULEUR_MISSION, outline="")

        self._lbl_reserve = self.create_text(
            x4, barre_y0 + barre_h + 6, text="0",
            fill=COULEUR_RESERVE, font=("Courier", 8), anchor="w")
        self._lbl_armee = self.create_text(
            x4 + barre_w, barre_y0 + barre_h + 6, text="0",
            fill=COULEUR_MISSION, font=("Courier", 8), anchor="e")

        self._x4 = x4
        self._barre_w = barre_w
        self._barre_y0 = barre_y0
        self._barre_h = barre_h

        x_sep4 = x4 + barre_w + 20
        self._sep(x_sep4)

        # ---- Zone 5 : Territoire ----
        x5 = x_sep4 + 14
        self.create_text(x5, 12, text="TERRITOIRE",
                         fill=TEXTE_LABEL, font=("Courier", 8), anchor="w")
        self._lbl_territoire = self.create_text(x5, mid + 8, text="0.0%",
                                                 fill=TEXTE_VALEUR, font=("Courier", 14, "bold"), anchor="w")

        x_sep5 = x5 + 110
        self._sep(x_sep5)

        # ---- Zone 6 : Bouton Bâtiments ----
        x6 = x_sep5 + 10
        btn_w, btn_h = 100, 36
        self._btn_batiments_rect = self.create_rectangle(
            x6, mid - btn_h // 2, x6 + btn_w, mid + btn_h // 2,
            fill="#1e2a3a", outline=BORD_HUD, width=1)
        self._btn_batiments_txt = self.create_text(
            x6 + btn_w // 2, mid,
            text="Bâtiments", fill=TEXTE_VALEUR, font=("Courier", 9, "bold"))
        self.tag_bind(self._btn_batiments_rect, "<Button-1>", self._on_clic_batiments)
        self.tag_bind(self._btn_batiments_txt,  "<Button-1>", self._on_clic_batiments)
        self.tag_bind(self._btn_batiments_rect, "<Enter>",
                      lambda _: self.itemconfig(self._btn_batiments_rect, fill="#2a3a4a"))
        self.tag_bind(self._btn_batiments_rect, "<Leave>",
                      lambda _: self.itemconfig(self._btn_batiments_rect, fill="#1e2a3a"))

        x_sep6 = x6 + btn_w + 10
        self._sep(x_sep6)

        # ---- Zone 7 : Slider % armée ----
        slider_x_min = x_sep6 + 24
        slider_x_max = w - 24
        slider_y = mid

        self.create_text(slider_x_min, 12, text="0%",
                         fill=TEXTE_LABEL, font=("Courier", 8), anchor="w")
        self.create_text(slider_x_max, 12, text="100%",
                         fill=TEXTE_LABEL, font=("Courier", 8), anchor="e")
        self.create_text((slider_x_min + slider_x_max) // 2, 12, text="ARMÉE ENVOYÉE",
                         fill=TEXTE_LABEL, font=("Courier", 8), anchor="center")

        self.create_rectangle(slider_x_min, slider_y - 3, slider_x_max, slider_y + 3,
                               fill=COULEUR_SLIDER_FOND, outline=BORD_HUD, width=1)
        cx_s = slider_x_min + int(self.ratio_envoye * (slider_x_max - slider_x_min))
        self._curseur = self.create_oval(cx_s - 8, slider_y - 8, cx_s + 8, slider_y + 8,
                                          fill=COULEUR_SLIDER_BTN, outline=BORD_HUD, width=2)
        self._lbl_ratio = self.create_text(
            (slider_x_min + slider_x_max) // 2, h - 10,
            text="50%", fill=TEXTE_VALEUR, font=("Courier", 9, "bold"), anchor="center")

        self._slider_x_min = slider_x_min
        self._slider_x_max = slider_x_max
        self._slider_y = slider_y

    # ------------------------------------------------------------------
    # Bouton bâtiments
    # ------------------------------------------------------------------

    def _on_clic_batiments(self, _e):
        if self.rappel_batiments:
            self.rappel_batiments()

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
        x = self._slider_x_min + int(self.ratio_envoye * (self._slider_x_max - self._slider_x_min))
        y = self._slider_y
        self.coords(self._curseur, x - 8, y - 8, x + 8, y + 8)
        self.itemconfig(self._lbl_ratio, text=f"{int(self.ratio_envoye * 100)}%")

    # ------------------------------------------------------------------
    # Mise à jour des valeurs affichées
    # ------------------------------------------------------------------

    def mettre_a_jour(self, population, soldats_en_mission, surface_joueur,
                      surface_totale_terre, or_joueur=0, croissance=0.0, accel=0):
        """Rafraîchit le HUD.

        accel : +1 = d²P/dt² > 0 (vert), -1 = d²P/dt² < 0 (orange), 0 = stable (gris)
        """
        pop = int(population)
        # Armée et travailleurs dérivés du slider (lecture seule)
        armee       = int(pop * self.ratio_envoye)
        travailleurs = max(0, pop - armee)
        self._or_courant = or_joueur

        self.itemconfig(self._lbl_or,       text=_fmt_or(or_joueur))
        self.itemconfig(self._lbl_pop,      text=_fmt(pop))
        self.itemconfig(self._lbl_reserve,  text=_fmt(travailleurs))
        self.itemconfig(self._lbl_armee,    text=_fmt(armee))

        # Barre Travailleurs | Armée
        x0 = self._x4
        y0 = self._barre_y0
        y1 = y0 + self._barre_h
        x_coupure = x0 + int((1.0 - self.ratio_envoye) * self._barre_w)
        self.coords(self._barre_reserve, x0,        y0, x_coupure,          y1)
        self.coords(self._barre_mission, x_coupure, y0, x0 + self._barre_w, y1)

        pct = (surface_joueur / surface_totale_terre * 100) if surface_totale_terre > 0 else 0.0
        self.itemconfig(self._lbl_territoire, text=f"{pct:.1f}%")

        # Indicateur de croissance (dérivée seconde)
        taux = abs(croissance)
        if accel > 0:
            ind = f"▲ +{_fmt(taux)}/s"
            couleur_ind = "#50c878"   # vert
        elif accel < 0:
            ind = f"▼ +{_fmt(taux)}/s"
            couleur_ind = "#e07820"   # orange
        else:
            ind = f"= +{_fmt(taux)}/s"
            couleur_ind = "#778899"   # gris
        self.itemconfig(self._lbl_croissance, text=ind, fill=couleur_ind)

    def get_or(self):
        return self._or_courant



