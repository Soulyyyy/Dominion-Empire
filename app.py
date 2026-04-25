import tkinter as tk
from menuprincipal import MenuPrincipal

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Dominion Empire")
        self.geometry("1200x800")
        self.resizable(False, False)

        menu = MenuPrincipal(self)
        menu.pack(fill="both", expand=True)

app = App()
app.mainloop()