import tkinter as tk
from menuprincipal import MenuPrincipal

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Dominion Empire")
        self.geometry("1200x800")
        self.resizable(False, False)
        
        self.type_menu = "Principal"

        if self.type_menu == "Principal":
            menu = MenuPrincipal(self, self.cliquer_jouer, self.cliquer_credits)
            menu.pack(fill="both", expand=True)
    
    def cliquer_jouer(self, event):
        self.type_menu = "Jouer"
    
    def cliquer_credits(self, event):
        self.type_menu = "Crédits"

app = App()
app.mainloop()