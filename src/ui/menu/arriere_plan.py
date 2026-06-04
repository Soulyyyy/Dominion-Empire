from PIL import Image, ImageTk


class ArrierePlan:
    """Arrière-plan animé : charge un GIF et le fait défiler en boucle sur le canvas."""

    def __init__(self, canvas, largeur=1600, hauteur=800):
        """
        Args:
            canvas : le canvas tkinter sur lequel afficher l'arrière-plan
            largeur: largeur de la fenêtre en pixels (le GIF sera redimensionné à cette taille)
            hauteur: hauteur de la fenêtre en pixels
        """
        self.canvas = canvas

        # On ouvre le GIF et on extrait chaque frame dans une liste
        image_gif = Image.open("./assets/img/background.gif")
        self.frames = []
        for numero_frame in range(image_gif.n_frames):
            image_gif.seek(numero_frame)
            # On redimensionne chaque frame à la taille de la fenêtre
            self.frames.append(
                ImageTk.PhotoImage(image_gif.copy().resize((largeur, hauteur)))
            )

        # On commence à la première frame
        self.index_frame_actuelle = 0

        # On crée l'image sur le canvas en partant du coin haut-gauche (anchor="nw")
        self.identifiant_fond = self.canvas.create_image(
            0, 0, anchor="nw", image=self.frames[0]
        )
        self.animer()

    def animer(self):
        """Passe à la frame suivante du GIF et se rappelle elle-même toutes les 200ms."""
        self.canvas.itemconfig(
            self.identifiant_fond, image=self.frames[self.index_frame_actuelle]
        )
        # Le modulo (%) fait revenir à 0 quand on atteint la dernière frame (boucle infinie)
        self.index_frame_actuelle = (self.index_frame_actuelle + 1) % len(self.frames)
        self.canvas.after(200, self.animer)
