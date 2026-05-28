from random import randint
import tkinter as tk
from PIL import Image
import numpy as np

class Map:
    TAILLE_PIXEL = 3

    def __init__(self, master, hauteur, largeur,
                 use_real_map=False, map_image_path=None):
        self.master   = master
        self.hauteur  = hauteur
        self.largeur  = largeur
        self.COLOR_MAP = {0: "#1565c0", 1: "#2e7d32"}
        self.map = []

        if use_real_map and map_image_path:
            self.map = self.load_real_map(map_image_path, hauteur, largeur)
        else:
            self.map = self.fbm_numpy(hauteur, largeur)


    def fbm_numpy(self, hauteur, largeur):
        rng       = np.random.default_rng(randint(0, 2**31 - 1))
        scale     = 4.0
        sea_level = -0.1
        octaves   = 6
        persist   = 0.5

        heightmap  = np.zeros((hauteur, largeur), dtype=np.float64)
        amplitude  = 1.0
        total_amp  = 0.0

        for o in range(octaves):
            freq = 2.0 ** o
            gw = max(3, int(scale * freq) + 3)
            gh = max(3, int(scale * freq * hauteur / largeur) + 3)
            grid = rng.uniform(-1.0, 1.0, (gh, gw))

            xs = np.linspace(0, gw - 2, largeur, endpoint=False)
            ys = np.linspace(0, gh - 2, hauteur, endpoint=False)
            xx, yy = np.meshgrid(xs, ys)

            ix = xx.astype(np.int32)
            iy = yy.astype(np.int32)
            dx = xx - ix
            dy = yy - iy
            sx = dx * dx * (3 - 2 * dx)
            sy = dy * dy * (3 - 2 * dy)

            ix1 = np.minimum(ix + 1, gw - 1)
            iy1 = np.minimum(iy + 1, gh - 1)

            layer = (grid[iy,  ix ] * (1 - sx) + grid[iy,  ix1] * sx) * (1 - sy) \
                  + (grid[iy1, ix ] * (1 - sx) + grid[iy1, ix1] * sx) * sy

            heightmap += layer * amplitude
            total_amp += amplitude
            amplitude *= persist

        heightmap /= total_amp

        bx = np.abs(np.linspace(-1, 1, largeur))
        by = np.abs(np.linspace(-1, 1, hauteur))
        gx, gy = np.meshgrid(bx, by)
        heightmap -= np.maximum(gx, gy) ** 2 * 0.25

        return (heightmap > sea_level).astype(np.int8).tolist()

    def load_real_map(self, image_path, hauteur, largeur):
        try:
            img = Image.open(image_path).convert("RGB")
            img = img.resize((largeur, hauteur), 1)

            try:
                import numpy as np
                arr = np.array(img, dtype=np.int16)
                r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
                is_water = (b > 80) & (b - r > 30) & (b - g > -20)
                land = (~is_water).astype(np.int8)
                return [[int(land[i, j]) for j in range(largeur)] for i in range(hauteur)]

            except ImportError:
                pixels   = list(img.getdata())
                map_data = []
                for i in range(hauteur):
                    ligne = []
                    for j in range(largeur):
                        r, g, b = pixels[i * largeur + j]
                        is_water = b > 80 and (b - r) > 30 and (b - g) > -20
                        ligne.append(0 if is_water else 1)
                    map_data.append(ligne)
                return map_data

        except Exception as e:
            print(f"[Map] Impossible de charger '{image_path}' : {e}")
            return self.fbm_numpy(hauteur, largeur)

    def afficher_map(self):
        """Affiche la map dans un Canvas tkinter."""
        t = self.TAILLE_PIXEL
        w = self.largeur * t
        h = self.hauteur  * t
        self.canvas = tk.Canvas(self.master, width=w, height=h)
        self.canvas.pack()

        # Rendu rapide via PIL + PhotoImage (une seule image au lieu de ~10⁶ rects)
        try:
            import numpy as np
            from PIL import Image, ImageTk

            COLORS = np.array([[21, 101, 192],   # océan  (#1565c0)
                                [46, 125,  50]],  # terre  (#2e7d32)
                               dtype=np.uint8)
            arr    = np.array(self.map, dtype=np.int8)
            rgb    = COLORS[arr]
            rgb_big = np.repeat(np.repeat(rgb, t, axis=0), t, axis=1)
            img    = Image.fromarray(rgb_big, "RGB")
            self.tk_image = ImageTk.PhotoImage(img)
            self.canvas.create_image(0, 0, anchor="nw", image=self.tk_image)

        except ImportError:
            # Fallback : rectangles tkinter (lent pour grande map)
            for i in range(self.hauteur):
                for j in range(self.largeur):
                    x1, y1 = j * t, i * t
                    self.canvas.create_rectangle(
                        x1, y1, x1 + t, y1 + t,
                        fill=self.COLOR_MAP[int(self.map[i][j])], outline=""
                    )
