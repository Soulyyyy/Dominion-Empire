import tkinter as tk
from models.batiments_catalogue import CATALOGUE


FOND_OPAQUE  = "#0d1117"
BORD         = "#a08855"
TEXTE_ENTETE = "#8899aa"
TEXTE_VALEUR = "#f0e2b7"
COULEUR_OR   = "#f0c040"
COULEUR_HOVER= "#1a2a3a"

LARGEUR      = 320
LIGNE_H      = 56
ENTETE_H     = 40
MARGE        = 10
PIED_H       = 36  # zone affichage or courant


def _fmt_or(n):
    n = int(n)
    if n >= 1_000_000:
        return f"{n / 1_000_000:.2f}M"
    if n >= 1_000:
        return f"{n // 1_000}K"
    return str(n)


class PanneauBatiments(tk.Canvas):
    """Panneau de boutique bâtiments, affiché en overlay sur la carte.

    Chaque bâtiment liste : nom [compteur], description, coût.
    Clic = achat si assez d'or.
    """

    def __init__(self, master, rappel_achat, rappel_fermeture):
        """
        rappel_achat(cle, cout) -> bool  (déduit l'or côté jeu.py, retourne True si ok)
        rappel_fermeture()              (ferme le panneau)
        """
        hauteur = ENTETE_H + len(CATALOGUE) * LIGNE_H + PIED_H + MARGE
        super().__init__(master, width=LARGEUR, height=hauteur,
                         bg=FOND_OPAQUE, highlightthickness=1,
                         highlightbackground=BORD, cursor="hand2")
        self._rappel_achat       = rappel_achat
        self._rappel_fermeture   = rappel_fermeture
        self._compteurs          = {b["cle"]: 0 for b in CATALOGUE}
        self._lignes_ids         = []
        self._or_courant         = 0.0

        self._construire_ui()

    # ------------------------------------------------------------------

    def _construire_ui(self):
        w = LARGEUR

        # ---- Entête ----
        self.create_text(MARGE, ENTETE_H // 2, text="BÂTIMENTS",
                         fill=TEXTE_VALEUR, font=("Courier", 11, "bold"), anchor="w")
        btn_close = self.create_text(w - MARGE, ENTETE_H // 2, text="✕",
                                     fill=TEXTE_ENTETE, font=("Courier", 11), anchor="e")
        self.tag_bind(btn_close, "<Button-1>", lambda _e: self._rappel_fermeture())
        self.tag_bind(btn_close, "<Enter>",    lambda _e: self.itemconfig(btn_close, fill=TEXTE_VALEUR))
        self.tag_bind(btn_close, "<Leave>",    lambda _e: self.itemconfig(btn_close, fill=TEXTE_ENTETE))
        self.create_line(MARGE, ENTETE_H, w - MARGE, ENTETE_H, fill=BORD, width=1)

        # ---- Lignes bâtiments ----
        for i, bat in enumerate(CATALOGUE):
            y_top = ENTETE_H + i * LIGNE_H
            ids = self._creer_ligne_batiment(bat, y_top)
            self._lignes_ids.append(ids)

        # ---- Pied : or disponible ----
        y_pied = ENTETE_H + len(CATALOGUE) * LIGNE_H
        self.create_line(MARGE, y_pied, w - MARGE, y_pied, fill=BORD, width=1)
        self.create_text(MARGE, y_pied + PIED_H // 2, text="Or disponible :",
                         fill=TEXTE_ENTETE, font=("Courier", 9), anchor="w")
        self._lbl_or = self.create_text(w - MARGE, y_pied + PIED_H // 2, text="0",
                                        fill=COULEUR_OR, font=("Courier", 9, "bold"), anchor="e")

    def _creer_ligne_batiment(self, bat, y_top):
        w = LARGEUR
        mid = y_top + LIGNE_H // 2

        # Fond invisible (tag de clic)
        fond = self.create_rectangle(0, y_top, w, y_top + LIGNE_H,
                                     fill=FOND_OPAQUE, outline="", tags=("ligne", bat["cle"]))
        # Hover
        self.tag_bind(fond, "<Enter>",    lambda _e, f=fond: self.itemconfig(f, fill=COULEUR_HOVER))
        self.tag_bind(fond, "<Leave>",    lambda _e, f=fond: self.itemconfig(f, fill=FOND_OPAQUE))
        self.tag_bind(fond, "<Button-1>", lambda _e, b=bat: self._on_achat(b))

        # Nom + compteur
        lbl_nom = self.create_text(
            MARGE, y_top + 12, text=f"{bat['nom']}  [0]",
            fill=TEXTE_VALEUR, font=("Courier", 9, "bold"), anchor="w")
        self.tag_bind(lbl_nom, "<Enter>",    lambda _e, f=fond: self.itemconfig(f, fill=COULEUR_HOVER))
        self.tag_bind(lbl_nom, "<Leave>",    lambda _e, f=fond: self.itemconfig(f, fill=FOND_OPAQUE))
        self.tag_bind(lbl_nom, "<Button-1>", lambda _e, b=bat: self._on_achat(b))

        # Description
        lbl_desc = self.create_text(
            MARGE, y_top + 28, text=bat["description"][:44],
            fill=TEXTE_ENTETE, font=("Courier", 7), anchor="w")

        # Coût
        lbl_cout = self.create_text(
            w - MARGE, mid, text=f"🪙 {_fmt_or(bat['cout'])}",
            fill=COULEUR_OR, font=("Courier", 8, "bold"), anchor="e")

        # Séparateur
        self.create_line(MARGE, y_top + LIGNE_H - 1, w - MARGE, y_top + LIGNE_H - 1,
                         fill="#1a2230", width=1)

        return {"nom": lbl_nom, "desc": lbl_desc, "cout": lbl_cout}

    def _on_achat(self, bat):
        """Tente d'acheter ce bâtiment."""
        if self._rappel_achat(bat["cle"], bat["cout"]):
            self._compteurs[bat["cle"]] += 1
            i = next(j for j, b in enumerate(CATALOGUE) if b["cle"] == bat["cle"])
            ids = self._lignes_ids[i]
            cnt = self._compteurs[bat["cle"]]
            self.itemconfig(ids["nom"], text=f"{bat['nom']}  [{cnt}]")

    def mettre_a_jour_or(self, or_courant):
        """Rafraîchit l'affichage de l'or disponible."""
        self._or_courant = or_courant
        self.itemconfig(self._lbl_or, text=_fmt_or(or_courant))
