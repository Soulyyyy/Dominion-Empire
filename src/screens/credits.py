import tkinter as tk
from ui.menu.arriere_plan import ArrierePlan


class Credits(tk.Frame):
    """L'écran des crédits. Pour l'instant il affiche juste l'arrière-plan animé."""

    def __init__(self, parent):
        """Args:
            parent : fenêtre parente (App)
        """
        super().__init__(parent)
        W, H = parent.W, parent.H
        # Le canvas est la zone de dessin sur laquelle tout est affiché
        self.canvas = tk.Canvas(self, width=W, height=H)
        self.canvas.place(x=0, y=0)
        # L'arrière-plan animé (même que le menu principal)
        self.arriere_plan = ArrierePlan(self.canvas, W, H)
        # Texte temporaire, les vrais crédits seront ajoutés plus tard
        self.label = tk.Label(self.canvas, text="RIEN")
        self.label.place(x=0, y=0)
