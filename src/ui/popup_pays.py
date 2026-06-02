import tkinter as tk


FOND_OPAQUE  = "#0d1117"
BORD         = "#a08855"
TEXTE_LABEL  = "#8899aa"
TEXTE_VALEUR = "#f0e2b7"
COULEUR_OR   = "#f0c040"

COULEUR_RESERVE = "#4caf50"
COULEUR_MISSION = "#e53935"
COULEUR_BARRE   = "#1a2230"

LARGEUR  = 380
HAUTEUR  = 170


def _fmt(n):
    n = int(n)
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n // 1_000}K"
    return str(n)


def _fmt_or(n):
    n = int(n)
    if n >= 1_000_000:
        return f"{n / 1_000_000:.2f}M"
    if n >= 1_000:
        return f"{n // 1_000}K"
    return str(n)


class PopupPays(tk.Canvas):
    """Popup d'informations sur un pays, affiché au bas-centre de la carte.

    Montre : nom, population, armée (barre), territoire, or.
    Se ferme avec le bouton × en haut à droite.
    """

    def __init__(self, master, rappel_fermeture):
        super().__init__(master, width=LARGEUR, height=HAUTEUR,
                         bg=FOND_OPAQUE, highlightthickness=1,
                         highlightbackground=BORD)
        self._rappel_fermeture = rappel_fermeture
        self._construire_ui()
        self.place_forget()  # caché par défaut

    def _construire_ui(self):
        w, h = LARGEUR, HAUTEUR
        MARGE = 14
        mi = h // 2

        # Titre / nom du pays
        self._lbl_nom = self.create_text(
            MARGE, 14, text="—",
            fill=TEXTE_VALEUR, font=("Courier", 13, "bold"), anchor="w")

        # Couleur indicateur
        self._rect_couleur = self.create_rectangle(
            w - 50, 6, w - 30, 22,
            fill="#888888", outline=BORD, width=1)

        # Bouton fermer
        btn = self.create_text(w - 14, 6, text="✕",
                               fill=TEXTE_LABEL, font=("Courier", 11), anchor="ne")
        self.tag_bind(btn, "<Button-1>", lambda _e: self._rappel_fermeture())
        self.tag_bind(btn, "<Enter>", lambda _e: self.itemconfig(btn, fill=TEXTE_VALEUR))
        self.tag_bind(btn, "<Leave>", lambda _e: self.itemconfig(btn, fill=TEXTE_LABEL))

        # Ligne 1 : Population | Or
        y1 = 36
        self.create_text(MARGE, y1,        text="Pop :", fill=TEXTE_LABEL, font=("Courier", 9), anchor="w")
        self._lbl_pop  = self.create_text(MARGE + 60, y1, text="0", fill=TEXTE_VALEUR, font=("Courier", 9, "bold"), anchor="w")

        self.create_text(w // 2, y1,       text="Or :", fill=TEXTE_LABEL, font=("Courier", 9), anchor="w")
        self._lbl_or   = self.create_text(w // 2 + 44, y1, text="0", fill=COULEUR_OR, font=("Courier", 9, "bold"), anchor="w")

        # Ligne 2 : Territoire
        y2 = 56
        self.create_text(MARGE, y2,        text="Territoire :", fill=TEXTE_LABEL, font=("Courier", 9), anchor="w")
        self._lbl_territoire = self.create_text(MARGE + 100, y2, text="0.0%", fill=TEXTE_VALEUR, font=("Courier", 9, "bold"), anchor="w")

        # Barre armée
        y_barre = 80
        barre_w = w - MARGE * 2
        barre_h = 12
        self.create_text(MARGE, y_barre - 14,    text="réserve",    fill=COULEUR_RESERVE, font=("Courier", 7), anchor="w")
        self.create_text(w - MARGE, y_barre - 14, text="en mission", fill=COULEUR_MISSION, font=("Courier", 7), anchor="e")

        self.create_rectangle(MARGE, y_barre, MARGE + barre_w, y_barre + barre_h,
                              fill=COULEUR_BARRE, outline="")
        self._barre_reserve = self.create_rectangle(
            MARGE, y_barre, MARGE + barre_w, y_barre + barre_h,
            fill=COULEUR_RESERVE, outline="")
        self._barre_mission = self.create_rectangle(
            MARGE + barre_w, y_barre, MARGE + barre_w, y_barre + barre_h,
            fill=COULEUR_MISSION, outline="")

        self._barre_x0 = MARGE
        self._barre_w  = barre_w
        self._barre_y0 = y_barre
        self._barre_h  = barre_h

        # Ligne sous barre : compteurs armée
        y3 = y_barre + barre_h + 8
        self._lbl_reserve = self.create_text(MARGE, y3, text="0", fill=COULEUR_RESERVE, font=("Courier", 8), anchor="w")
        self._lbl_mission = self.create_text(w - MARGE, y3, text="0", fill=COULEUR_MISSION, font=("Courier", 8), anchor="e")

        # Ligne : taux croissance
        y4 = y3 + 18
        self.create_text(MARGE, y4, text="Croissance :", fill=TEXTE_LABEL, font=("Courier", 9), anchor="w")
        self._lbl_croissance = self.create_text(MARGE + 104, y4, text="—", fill=TEXTE_VALEUR, font=("Courier", 9, "bold"), anchor="w")

    def afficher(self, nom, couleur_rgb, population, soldats_en_mission,
                 surface, surface_totale, or_pays, taux_croissance,
                 canvas_largeur, canvas_hauteur):
        """Affiche le popup centré horizontalement, ancré en bas de la carte."""
        self.mettre_a_jour(nom, couleur_rgb, population, soldats_en_mission,
                           surface, surface_totale, or_pays, taux_croissance)
        x = (canvas_largeur - LARGEUR) // 2
        y = canvas_hauteur - HAUTEUR - 10
        self.place(x=x, y=y)
        self.lift()

    def cacher(self):
        self.place_forget()

    def mettre_a_jour(self, nom, couleur_rgb, population, soldats_en_mission,
                      surface, surface_totale, or_pays, taux_croissance):
        pop    = int(population)
        en_mission = min(soldats_en_mission, pop)
        en_reserve = max(0, pop - en_mission)
        pct    = surface / max(surface_totale, 1) * 100

        r, g, b = couleur_rgb
        couleur_hex = f"#{r:02x}{g:02x}{b:02x}"

        self.itemconfig(self._lbl_nom,        text=nom)
        self.itemconfig(self._rect_couleur,   fill=couleur_hex)
        self.itemconfig(self._lbl_pop,        text=_fmt(pop))
        self.itemconfig(self._lbl_or,         text=_fmt_or(or_pays))
        self.itemconfig(self._lbl_territoire, text=f"{pct:.1f}%")
        self.itemconfig(self._lbl_reserve,    text=_fmt(en_reserve))
        self.itemconfig(self._lbl_mission,    text=_fmt(en_mission))
        self.itemconfig(self._lbl_croissance, text=f"+{taux_croissance:.0f}/s")

        # Barre bicolore
        x0 = self._barre_x0
        y0 = self._barre_y0
        y1 = y0 + self._barre_h
        ratio_mission = en_mission / max(pop, 1)
        x_coupure = x0 + int((1.0 - ratio_mission) * self._barre_w)
        self.coords(self._barre_reserve, x0,         y0, x_coupure,          y1)
        self.coords(self._barre_mission, x_coupure,  y0, x0 + self._barre_w, y1)
