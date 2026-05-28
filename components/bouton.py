from PIL import Image, ImageDraw, ImageFont, ImageTk


class Bouton:
    """Bouton transparent dessiné sur un canvas via une image PIL RGBA."""

    def __init__(self, canvas, x, y, texte, commande, image=None, w=None, h=None, text_dx=0, text_dy=0, text_color=(255, 255, 255)):
        self.canvas = canvas
        self.x = x
        self.y = y
        self._texte = texte
        if isinstance(text_color, str) and text_color.startswith('#'):
            hex_str = text_color.lstrip('#')
            self._text_color: tuple[int, int, int] = (int(hex_str[0:2], 16), int(hex_str[2:4], 16), int(hex_str[4:6], 16))
        else:
            assert isinstance(text_color, tuple)
            self._text_color = text_color

        if image:
            src = Image.open(image).convert("RGBA")
            iw, ih = src.size
            if w is not None and h is None:
                h = round(w * ih / iw)
            elif h is not None and w is None:
                w = round(h * iw / ih)
            elif w is None and h is None:
                w, h = iw, ih
            assert w is not None and h is not None
            self._bg = src.resize((w, h))
        else:
            if w is None or h is None:
                raise ValueError("w and h are required when no image is provided")
            self._bg = None

        assert w is not None and h is not None
        self.w: int = w
        self.h: int = h

        try:
            self._font = ImageFont.truetype("./assets/fonts/press_start.ttf", 16)
        except:
            self._font = ImageFont.load_default()

        vide = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self._img_tk = ImageTk.PhotoImage(vide)
        self._img_id = canvas.create_image(x, y, anchor="nw", image=self._img_tk)

        self._hitbox_id = canvas.create_rectangle(x, y, x+w, y+h, fill='', outline='')
        canvas.tag_bind(self._hitbox_id, '<Button-1>', commande)
        canvas.tag_bind(self._hitbox_id, '<Enter>', lambda e: canvas.config(cursor='hand2'))
        canvas.tag_bind(self._hitbox_id, '<Leave>', lambda e: canvas.config(cursor=''))

        self._text_dx = text_dx
        self._text_dy = text_dy

        self._appliquer_alpha(0)

    def _set_sway(self, dx: float):
        ox = self.x + round(dx)
        self.canvas.coords(self._img_id, ox, self.y)
        self.canvas.coords(self._hitbox_id, ox, self.y, ox + self.w, self.y + self.h)

    def _appliquer_alpha(self, alpha):
        if self._bg:
            img = self._bg.copy()
            img.putalpha(img.split()[3].point(lambda p: p * alpha // 255))
        else:
            img = Image.new("RGBA", (self.w, self.h), (240, 240, 240, alpha))
        draw = ImageDraw.Draw(img)
        try:
            bbox = draw.textbbox((0, 0), self._texte, font=self._font)
            tw, th = bbox[2]-bbox[0], bbox[3]-bbox[1]
        except AttributeError:
            tw, th = len(self._texte) * 7, 14
        draw.text(((self.w-tw)//2 + self._text_dx, (self.h-th)//2 + self._text_dy), self._texte,
                  fill=self._text_color + (alpha,), font=self._font)
        
        self._img_tk = ImageTk.PhotoImage(img)
        self.canvas.itemconfig(self._img_id, image=self._img_tk)
