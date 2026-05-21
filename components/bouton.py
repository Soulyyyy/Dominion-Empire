from PIL import Image, ImageDraw, ImageFont, ImageTk
from components.animations import FadeIn


class Bouton:
    """Bouton transparent dessiné sur un canvas via une image PIL RGBA."""

    def __init__(self, canvas, x, y, w, h, texte, commande):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self._texte = texte

        try:
            self._font = ImageFont.truetype("arial.ttf", 16)
        except:
            self._font = ImageFont.load_default()

        vide = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self._img_tk = ImageTk.PhotoImage(vide)
        self._img_id = canvas.create_image(x, y, anchor="nw", image=self._img_tk)

        hitbox = canvas.create_rectangle(x, y, x+w, y+h, fill='', outline='')
        canvas.tag_bind(hitbox, '<Button-1>', commande)

        FadeIn(canvas, self._appliquer_alpha)

    def _appliquer_alpha(self, alpha):
        img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw.rectangle([0, 0, self.w, self.h], fill=(240, 240, 240, alpha))
        try:
            bbox = draw.textbbox((0, 0), self._texte, font=self._font)
            tw, th = bbox[2]-bbox[0], bbox[3]-bbox[1]
        except AttributeError:
            tw, th = len(self._texte) * 7, 14
        draw.text(((self.w-tw)//2, (self.h-th)//2), self._texte,
                  fill=(0, 0, 0, alpha), font=self._font)
        self._img_tk = ImageTk.PhotoImage(img)
        self.canvas.itemconfig(self._img_id, image=self._img_tk)
