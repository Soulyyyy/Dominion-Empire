import tkinter as tk

FOND_OPAQUE = "#0d1117"
BORD = "#a08855"
TEXTE_ENTETE = "#8899aa"
TEXTE_VALEUR = "#f0e2b7"
COULEUR_JOUEUR = "#ffe060"

POLICE = "Courier"
TAILLE_ENTETE = 10
TAILLE_VALEUR = 13

LARGEUR = 400
ENTETE_H = 36
LIGNE_H = 50
MARGE = 12
NB_LIGNES = 5

COL_RANG = MARGE
COL_NOM  = MARGE + 26
COL_POP  = LARGEUR - 100
COL_PCT  = LARGEUR - MARGE
LARGEUR_NOM = COL_POP - COL_NOM - 10


class Classement(tk.Canvas):
    """Panneau de classement affiche en haut a gauche.

    Colonnes : # | Nom | Population | Territoire%
    Affiche les 5 premiers pays par surface.
    """

    def __init__(self, master):
        hauteur = ENTETE_H + NB_LIGNES * LIGNE_H + MARGE
        super().__init__(
            master,
            width=LARGEUR,
            height=hauteur,
            bg=FOND_OPAQUE,
            highlightthickness=1,
            highlightbackground=BORD,
        )
        self._construire_entete()
        self._lignes = [self._creer_ligne(i) for i in range(NB_LIGNES)]
        self.place(x=10, y=10)

    def _construire_entete(self):
        y = ENTETE_H // 2
        self.create_text(COL_RANG, y, text="#",          fill=TEXTE_ENTETE, font=(POLICE, TAILLE_ENTETE, "bold"), anchor="w")
        self.create_text(COL_NOM,  y, text="Nom",        fill=TEXTE_ENTETE, font=(POLICE, TAILLE_ENTETE, "bold"), anchor="w")
        self.create_text(COL_POP,  y, text="Pop",        fill=TEXTE_ENTETE, font=(POLICE, TAILLE_ENTETE, "bold"), anchor="e")
        self.create_text(COL_PCT,  y, text="Territoire", fill=TEXTE_ENTETE, font=(POLICE, TAILLE_ENTETE, "bold"), anchor="e")
        self.create_line(MARGE, ENTETE_H, LARGEUR - MARGE, ENTETE_H, fill=BORD, width=1)

    def _creer_ligne(self, index):
        y = ENTETE_H + index * LIGNE_H + MARGE + LIGNE_H // 2
        return {
            "rang": self.create_text(COL_RANG, y, text="", fill=TEXTE_VALEUR, font=(POLICE, TAILLE_VALEUR), anchor="w"),
            "nom":  self.create_text(COL_NOM,  y, text="", fill=TEXTE_VALEUR, font=(POLICE, TAILLE_VALEUR), anchor="w",  width=LARGEUR_NOM),
            "pop":  self.create_text(COL_POP,  y, text="", fill=TEXTE_VALEUR, font=(POLICE, TAILLE_VALEUR), anchor="e"),
            "pct":  self.create_text(COL_PCT,  y, text="", fill=TEXTE_VALEUR, font=(POLICE, TAILLE_VALEUR), anchor="e"),
        }

    def mettre_a_jour(self, noms, surfaces, populations, surface_totale, index_joueur):
        ordre = sorted(range(len(noms)), key=lambda i: surfaces[i], reverse=True)
        top = ordre[:NB_LIGNES]

        for rang, (ids, idx) in enumerate(zip(self._lignes, top)):
            pct = surfaces[idx] / max(surface_totale, 1) * 100
            couleur = COULEUR_JOUEUR if idx == index_joueur else TEXTE_VALEUR
            self.itemconfig(ids["rang"], text=str(rang + 1))
            self.itemconfig(ids["nom"],  text=noms[idx], fill=couleur)
            self.itemconfig(ids["pop"],  text=self._fmt_nombre(populations[idx]))
            self.itemconfig(ids["pct"],  text=f"{pct:.1f}%")

        for ids in self._lignes[len(top):]:
            for item in ids.values():
                self.itemconfig(item, text="")

    @staticmethod
    def _fmt_nombre(n):
        n = int(n)
        if n >= 1_000_000:
            return f"{n / 1_000_000:.1f}M"
        if n >= 1_000:
            return f"{n // 1_000}K"
        return str(n)
