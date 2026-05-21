import math
from PIL import Image, ImageTk
from components.animations import FadeIn


class Logo:
    def __init__(self, canvas, x=600, y=20):
        self.canvas = canvas
        self.x = x
        self.hover_y = y
        self.hover_step = 0
        self.hover_amplitude = 8

        self.logo = Image.open("./assets/img/mainlogo.png").convert("RGBA")
        resize_factor = 1.25
        self.logo = self.logo.resize(
            (int(self.logo.width // resize_factor), int(self.logo.height // resize_factor))
        )
        self.logo_alpha = 0

        logo_vide = Image.new("RGBA", self.logo.size, (0, 0, 0, 0))
        self.logo_tk = ImageTk.PhotoImage(logo_vide)
        self.logo_id = self.canvas.create_image(x, y, anchor="n", image=self.logo_tk)

        self.canvas.after(1000, self.hover)
        FadeIn(canvas, self._apply_alpha)

    def hover(self):
        self.hover_step += 0.15
        offset = self.hover_amplitude * math.sin(self.hover_step)
        self.canvas.coords(self.logo_id, self.x, self.hover_y + offset)
        self.canvas.after(100, self.hover)

    def _apply_alpha(self, alpha):
        logo = self.logo.copy()
        logo.putalpha(logo.split()[3].point(lambda p: p * alpha // 255))
        self.logo_tk = ImageTk.PhotoImage(logo)
        self.canvas.itemconfig(self.logo_id, image=self.logo_tk)