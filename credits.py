
import tkinter as tk
from components.arriere_plan import ArrierePlan


class RubriqueCredit(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        print("Rubrique Affichée")
        self.canvas = tk.Canvas(self, width=1200, height=800)
        self.canvas.place(x=0, y=0)
        self.arriere_plan=ArrierePlan(self.canvas)
        
        self.affichage=tk.Label(self.canvas, text="RIEN")
        self.affichage.place(x=0, y=0)
        