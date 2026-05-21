import tkinter as tk
import winsound
from components.arriere_plan import ArrierePlan
from components.logo import Logo
from components.animations import FadeIn
from PIL import Image, ImageDraw, ImageFont, ImageTk


class MenuPrincipal(tk.Frame):
    def __init__(self, parent, cliquer_jouer, cliquer_credits):
        super().__init__(parent)
        winsound.PlaySound("assets/sound/Musique menu principal.wav", winsound.SND_ASYNC | winsound.SND_LOOP)

        self.canvas = tk.Canvas(self, width=1200, height=800)
        self.canvas.place(x=0, y=0)

        self.arriere_plan = ArrierePlan(self.canvas)
        self.logo = Logo(self.canvas)

        # Boutons PIL — transparence réelle via image RGBA
        try:
            self._font = ImageFont.truetype("arial.ttf", 16)
        except:
            self._font = ImageFont.load_default()

        # (x, y, largeur, hauteur, texte, commande) — relatifs à l'overlay
        self._OX, self._OY = 490, 390          # position de l'overlay sur le canvas
        self._btn_data = [
            (5,  5,  210, 50, "Jouer",   cliquer_jouer),
            (5, 70, 210, 50, "Crédits", cliquer_credits),
        ]

        vide = Image.new("RGBA", (220, 145), (0, 0, 0, 0))
        self._btn_tk = ImageTk.PhotoImage(vide)
        self._btn_id = self.canvas.create_image(self._OX, self._OY, anchor="nw", image=self._btn_tk)

        # Hitboxes invisibles au-dessus de l'image pour les clics
        for x, y, w, h, _, cmd in self._btn_data:
            cx, cy = self._OX + x, self._OY + y
            hitbox = self.canvas.create_rectangle(cx, cy, cx+w, cy+h, fill='', outline='')
            self.canvas.tag_bind(hitbox, '<Button-1>', cmd)

        FadeIn(self.canvas, self._apply_boutons_alpha)

    def _apply_boutons_alpha(self, alpha):
        img = Image.new("RGBA", (220, 145), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        for x, y, w, h, texte, _ in self._btn_data:
            draw.rectangle([x, y, x+w, y+h], fill=(240, 240, 240, alpha))
            try:
                bbox = draw.textbbox((0, 0), texte, font=self._font)
                tw, th = bbox[2]-bbox[0], bbox[3]-bbox[1]
            except AttributeError:
                tw, th = len(texte) * 7, 14
            draw.text((x + (w-tw)//2, y + (h-th)//2), texte,
                      fill=(0, 0, 0, alpha), font=self._font)
        self._btn_tk = ImageTk.PhotoImage(img)
        self.canvas.itemconfig(self._btn_id, image=self._btn_tk)


class rubrique_credit(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        parent.title("Crédits")
        self.arriere_plan=ArrierePlan(parent)
        self.affichage=tk.Label(parent, text="RIEN",width=1200, height=800)
        



    

