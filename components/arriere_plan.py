from PIL import Image, ImageTk


class ArrierePlan:
    def __init__(self, canvas):
        self.canvas = canvas

        gif = Image.open("./assets/img/background.gif")
        self.frames = []
        for i in range(gif.n_frames):
            gif.seek(i)
            self.frames.append(ImageTk.PhotoImage(gif.copy().resize((1200, 800))))
        self.index = 0

        self.bg_id = self.canvas.create_image(0, 0, anchor="nw", image=self.frames[0])

        self.animer()

    def animer(self):
        self.canvas.itemconfig(self.bg_id, image=self.frames[self.index])
        self.index = (self.index + 1) % len(self.frames)
        self.canvas.after(200, self.animer)
        