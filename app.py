import tkinter as tk
from jeu import Jeu
from menuprincipal import MenuPrincipal
from credits import RubriqueCredit

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Dominion Empire")
        self.geometry("1200x800")
        self.resizable(False, False)
        
        self.type_menu = "Principal"

        self.render()
    
    def cliquer_jouer(self, event):
        self.type_menu = "Jouer"
        self.menu.destroy()
        self.render()
    
    def cliquer_credits(self, event):
        self.type_menu = "Crédits"
        self.menu.destroy()
        self.render()
        
    def render(self):
        if self.type_menu == "Principal":
            self.menu = MenuPrincipal(self, self.cliquer_jouer, self.cliquer_credits)
            self.menu.pack(fill="both", expand=True)
        if self.type_menu == "Crédits":
            self.rubrique_credit = RubriqueCredit(self)
            self.rubrique_credit.pack(fill="both", expand=True)
        if self.type_menu == "Jouer":
            self.jeu = Jeu(self)
            self.jeu.pack(fill="both", expand=True)

app = App()
app.mainloop()