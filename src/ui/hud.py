import tkinter as tk

HAUTEUR_HUD  = 62
FOND_HUD     = "#0d1117"
BORD_HUD     = "#a08855"
TEXTE_LABEL  = "#8899aa"
TEXTE_VALEUR = "#f0e2b7"


def _fmt(n):
    """12345 → '12 345'"""
    return f"{int(n):,}".replace(",", "\u202f")


class Hud(tk.Canvas):
    """Barre HUD minimaliste : Population | Territoire %"""

    def __init__(self, master, largeur):
        super().__init__(master, width=largeur, height=HAUTEUR_HUD,
                         bg=FOND_HUD, highlightthickness=0)
        self.pack()
        mid = HAUTEUR_HUD // 2

        # ── Population ───────────────────────────────────────────────
        x1 = 30
        self.create_text(x1, 12, text="POPULATION",
                         fill=TEXTE_LABEL, font=("Courier", 8), anchor="w")
        self._lbl_pop = self.create_text(x1, mid + 8, text="0",
                                          fill=TEXTE_VALEUR,
                                          font=("Courier", 16, "bold"), anchor="w")

        # séparateur
        self.create_line(250, 8, 250, HAUTEUR_HUD - 8, fill=BORD_HUD, width=1)

        # ── Territoire ───────────────────────────────────────────────
        x2 = 270
        self.create_text(x2, 12, text="TERRITOIRE",
                         fill=TEXTE_LABEL, font=("Courier", 8), anchor="w")
        self._lbl_territoire = self.create_text(x2, mid + 8, text="0.0%",
                                                 fill=TEXTE_VALEUR,
                                                 font=("Courier", 16, "bold"), anchor="w")

    def mettre_a_jour(self, population, surface_joueur, surface_totale):
        self.itemconfig(self._lbl_pop, text=_fmt(population))
        pct = (surface_joueur / surface_totale * 100) if surface_totale > 0 else 0.0
        self.itemconfig(self._lbl_territoire, text=f"{pct:.1f}%")
