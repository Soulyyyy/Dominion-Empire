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
            menu = MenuPrincipal(self, self.type_menu)
            menu.pack(fill="both", expand=True)

app = App()
app.mainloop()