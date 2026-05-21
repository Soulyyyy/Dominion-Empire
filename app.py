import tkinter as tk
from menuprincipal import MenuPrincipal
from menuprincipal import rubrique_credit
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Dominion Empire")
        self.geometry("1200x800")
        self.resizable(False, False)
        
        self.type_menu = "Principal"

        if self.type_menu == "Principal":
            self.menu = MenuPrincipal(self, self.cliquer_jouer, self.cliquer_credits)
            self.menu.pack(fill="both", expand=True)
        if self.type_menu=="Crédits":
            self.menu=rubrique_credit(tk.Frame)

    
    def cliquer_jouer(self, event):
        self.type_menu = "Jouer"
    
    def cliquer_credits(self, event):
          if self.type_menu == "Principal":
              self.menu.destroy()
              self.type_menu = "Crédits"
        

app = App()
app.mainloop()