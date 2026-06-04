import tkinter as tk
from PIL import Image, ImageTk
import numpy as np
from models.map_terrain import GenerateurTerrain
from models.chargeurs_csv.chargeur_terrains import COULEURS


class Map:
    """Carte interactive affichée dans l'écran de jeu.

    Supporte le zoom à la molette, le déplacement par glisser-déposer,
    et un curseur en croix qui suit la souris.
    """

    # Chaque case du terrain est affichée avec ce nombre de pixels de côté
    TAILLE_PIXEL = 1

    def __init__(
        self, master, hauteur, largeur, use_real_map=False, map_image_path=None
    ):
        self.master = master
        # Dimensions de la grille de terrain (en nombre de cases)
        self.hauteur = hauteur
        self.largeur = largeur
        # Stocke l'image RGB finale à afficher (None si on utilise les couleurs de terrain par défaut)
        self.image_rgb_affichage = None

        generateur = GenerateurTerrain()
        if use_real_map and map_image_path:
            # Charge et analyse une vraie photo de carte du monde
            self.terrain, self.image_rgb_affichage = generateur.charger_carte_reelle(
                map_image_path, hauteur, largeur
            )
        else:
            # Génère un terrain procédural avec un algorithme de bruit fractal (FBM)
            self.terrain = generateur.generer_fbm(hauteur, largeur)

        # Version numpy du terrain, mise en cache pour éviter de la recalculer à chaque tick
        self.terrain_np = np.array(self.terrain, dtype=np.int8)

        # Tableau de propriété : -1 = neutre, 0..N-1 = index du pays propriétaire de la case
        self.proprietaire = np.full((hauteur, largeur), -1, dtype=np.int32)

        # Couleurs RGB de chaque pays, dans le même ordre que leurs index
        self.couleurs_pays = []

        self.COULEURS = COULEURS

    def afficher_map(self, canvas_largeur, canvas_hauteur):
        """Crée le canvas, construit l'image de base et branche tous les événements souris."""

        # Dimensions du canvas en pixels à l'écran
        self.largeur_canvas = canvas_largeur
        self.hauteur_canvas = canvas_hauteur

        self.canvas = tk.Canvas(
            self.master,
            width=self.largeur_canvas,
            height=self.hauteur_canvas,
            bg="#000",
        )
        self.canvas.pack()

        if self.image_rgb_affichage is not None:
            # Carte réelle : on utilise l'image fusionnée (photo + couleurs de terrain)
            self.image_base = Image.fromarray(self.image_rgb_affichage, "RGB")
        else:
            # Carte imaginaire : on convertit chaque valeur de terrain en couleur RGB
            tableau_terrain = np.array(self.terrain, dtype=np.int8)
            self.image_base = Image.fromarray(
                self.COULEURS[tableau_terrain].astype(np.uint8), "RGB"
            )

        largeur_image, hauteur_image = self.image_base.size
        # Le zoom minimum est celui qui permet de voir toute la carte sans espace vide
        self.zoom_minimum = min(
            self.largeur_canvas / largeur_image, self.hauteur_canvas / hauteur_image
        )
        self.zoom = self.zoom_minimum
        # Décalage de la vue dans l'image (en pixels de l'image source)
        self.pan_x = 0.0
        self.pan_y = 0.0
        # Position de la souris au moment où le glisser-déposer commence
        self.debut_drag_x = 0
        self.debut_drag_y = 0

        self.img_item = self.canvas.create_image(0, 0, anchor="nw")

        # Pixels du terrain pur mis en cache (sert de base pour le rendu des territoires)
        self.pixels_terrain = np.array(self.image_base, dtype=np.uint8)
        # Tampon de pixels de jeu : source de vérité pour l'affichage.
        # Péinitialisé au terrain pur, mis à jour case par case via peindre_case().
        self._pixels_jeu_np = self.pixels_terrain.copy()
        # image_jeu est reconstruite depuis _pixels_jeu_np à chaque _redessiner()
        self.image_jeu = self.image_base.copy()

        # Labels des pays (nom + population) affichés sur la carte
        self._label_items = []  # items canvas actuels
        self._label_data = []  # (nom, pop, cy_t, cx_t) mis à jour 1x/s

        self._redessiner()

        # Les deux lignes du curseur en croix, cachées par défaut

        # Branchement des événements souris
        self.canvas.bind("<MouseWheel>", self._on_molette)
        self.canvas.bind("<ButtonPress-1>", self._on_debut_drag)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_fin_drag)

        # Rappel optionnel déclenché lors d'un clic simple (sans drag) en mode jeu
        self._rappel_conquete = None
        # Vrai si la souris a bougé depuis le ButtonPress (= drag, pas un clic simple)
        self._drag_actif = False

    def _redessiner(self):
        """Découpe la portion visible de l'image et l'affiche zoomée sur le canvas."""
        from PIL import ImageTk

        # Reconstruit image_jeu depuis le tampon numpy (opération C rapide, pas de numpy loop)
        self.image_jeu = Image.fromarray(self._pixels_jeu_np, "RGB")

        largeur_image, hauteur_image = self.image_base.size
        zoom_actuel = self.zoom

        # Taille de la zone visible dans les coordonnées de l'image source
        largeur_visible = self.largeur_canvas / zoom_actuel
        hauteur_visible = self.hauteur_canvas / zoom_actuel
        # On s'assure de ne pas sortir des bords de l'image
        self.pan_x = max(0.0, min(self.pan_x, largeur_image - largeur_visible))
        self.pan_y = max(0.0, min(self.pan_y, hauteur_image - hauteur_visible))

        debut_x = int(self.pan_x)
        debut_y = int(self.pan_y)
        fin_x = min(largeur_image, debut_x + int(largeur_visible) + 1)
        fin_y = min(hauteur_image, debut_y + int(hauteur_visible) + 1)

        # On découpe la région visible, puis on l'agrandit à la taille du canvas
        zone_decoupee = self.image_jeu.crop((debut_x, debut_y, fin_x, fin_y))
        # 0 = filtre Image.NEAREST (pas de lissage, pour garder l'aspect pixelisé)
        image_rendue = zone_decoupee.resize(
            (self.largeur_canvas, self.hauteur_canvas), 0
        )
        self.img_tk = ImageTk.PhotoImage(image_rendue)
        self.canvas.itemconfig(self.img_item, image=self.img_tk)
        self._mettre_a_jour_marqueur_canvas()
        self._repositionner_labels()

    def placer_joueur(self, joueur, cy, cx, rayon=6):
        """Place le territoire de départ du joueur à (cy, cx).

        Doit être appelé APRÈS initialiser_pays() pour que l'index joueur soit correct.
        Assigne joueur.index et ajoute sa couleur à self.couleurs_pays.
        """
        joueur.index = len(self.couleurs_pays)
        self.couleurs_pays.append(joueur.couleur)
        self._peindre_depart(joueur.index, cy, cx, rayon)

    def activer_mode_placement(self, rappel_preview):
        """Passe en mode 'placement' : chaque clic sur de la terre appelle rappel_preview(cy, cx).

        Le mode reste actif jusqu'à finaliser_placement(). Le joueur peut cliquer plusieurs
        fois pour changer d'avis — un marqueur blanc indique la position tentàtive.

        couleur_joueur : tuple (R, G, B) — réservé pour usage futur (aperçu couleuré)
        rappel_preview : function(cy, cx) appelée à chaque clic valide
        """
        self._rappel_placement = rappel_preview
        # Position tentative en coordonnées terrain (mis à jour à chaque clic)
        self._pos_marqueur_terrain = None
        self._marqueur_canvas = None
        # On remplace le handler de clic normal par le handler de placement
        self.canvas.bind("<ButtonPress-1>", self._on_clic_placement)
        # Curseur en croix pour signaler le mode placement
        self.canvas.config(cursor="crosshair")
        # Désactive le zoom
        self.canvas.unbind("<MouseWheel>")

    def _on_clic_placement(self, evenement):
        """Enregistre la position tentàtive à chaque clic — ne finalise pas le placement.

        Le joueur peut cliquer plusieurs fois pour changer d'avis.
        La finalisation a lieu quand le timer atteint zéro (géré par jeu.py).
        """
        # Conversion pixels canvas → cases du terrain
        cx = int(self.pan_x + evenement.x / self.zoom)
        cy = int(self.pan_y + evenement.y / self.zoom)

        # On s'assure de ne pas sortir des limites de la grille
        cy = max(0, min(self.hauteur - 1, cy))
        cx = max(0, min(self.largeur - 1, cx))

        # On refuse les clics sur l'eau ou sur un territoire déjà pris
        if self.terrain_np[cy, cx] == 0:
            return  # eau, on ignore le clic
        if self.proprietaire[cy, cx] != -1:
            return  # déjà occupé par un bot, on ignore le clic

        # Mise à jour du marqueur et notification de la nouvelle position tentàtive
        self._pos_marqueur_terrain = (cy, cx)
        self._mettre_a_jour_marqueur_canvas()
        self._rappel_placement(cy, cx)

    def _mettre_a_jour_marqueur_canvas(self):
        """Dessine ou déplace le cercle indicateur de la position tentàtive sur le canvas.

        Appelé à chaque clic ET à chaque redessinage (_redessiner) pour que le cercle
        suive correctement le pan et le zoom.
        """
        if (
            not hasattr(self, "_pos_marqueur_terrain")
            or self._pos_marqueur_terrain is None
        ):
            return

        cy, cx = self._pos_marqueur_terrain
        # Conversion coordonnées terrain → pixels canvas
        canvas_x = (cx - self.pan_x) * self.zoom
        canvas_y = (cy - self.pan_y) * self.zoom
        # Rayon du cercle en pixels canvas (fixe, indépendant du zoom)
        rayon = 18
        x0, y0 = canvas_x - rayon, canvas_y - rayon
        x1, y1 = canvas_x + rayon, canvas_y + rayon

        if self._marqueur_canvas is None:
            # Création initiale du cercle (contour blanc, sans remplissage)
            self._marqueur_canvas = self.canvas.create_oval(
                x0, y0, x1, y1, outline="#f0e2b7", width=3, fill=""
            )
        else:
            # Déplacement du cercle existant
            self.canvas.coords(self._marqueur_canvas, x0, y0, x1, y1)

    def finaliser_placement(self):
        """Désactive le mode placement, retire le marqueur et restaure les handlers normaux."""
        self.canvas.bind("<ButtonPress-1>", self._on_debut_drag)
        # réactive le zoom
        self.canvas.bind("<MouseWheel>", self._on_molette)

        # Supprime le cercle indicateur
        self._pos_marqueur_terrain = None
        if hasattr(self, "_marqueur_canvas") and self._marqueur_canvas is not None:
            self.canvas.delete(self._marqueur_canvas)
            self._marqueur_canvas = None

    def rafraichir_labels(self, pays_list):
        """Recrée les labels nom+population pour chaque pays (appelé 1x/s)."""
        MIN_CASES = 80
        self._label_data = []
        for p in pays_list:
            masque = self.proprietaire == p.index
            if np.count_nonzero(masque) < MIN_CASES:
                continue
            ys, xs = np.where(masque)
            pop = int(p.population_totale) if hasattr(p, 'population_totale') else int(p.population)
            cap = int(p.capacite_population)
            fmt = lambda v: f"{v // 1000}K" if v >= 1000 else str(v)
            depls = getattr(p, 'deploiements', [])
            suffixe = f" [{len(depls)}▶]" if depls else ""
            self._label_data.append(
                (f"{p.nom}{suffixe}\n{fmt(pop)}/{fmt(cap)}", float(np.mean(ys)), float(np.mean(xs)))
            )
        self._repositionner_labels(create=True)

    def _repositionner_labels(self, create=False):
        """Place ou déplace les labels selon le zoom/pan courant."""
        if not self._label_data:
            return
        if create:
            for item in self._label_items:
                self.canvas.delete(item)
            self._label_items = []
            for txt, cy_t, cx_t in self._label_data:
                cx_c = (cx_t - self.pan_x) * self.zoom
                cy_c = (cy_t - self.pan_y) * self.zoom
                self._label_items.append(
                    self.canvas.create_text(
                        cx_c + 1,
                        cy_c + 1,
                        text=txt,
                        fill="#000",
                        font=("Courier", 8, "bold"),
                        anchor="center",
                        justify="center",
                    )
                )
                self._label_items.append(
                    self.canvas.create_text(
                        cx_c,
                        cy_c,
                        text=txt,
                        fill="#fff",
                        font=("Courier", 8, "bold"),
                        anchor="center",
                        justify="center",
                    )
                )
        else:
            # Juste déplacer les items existants (pas de recréation)
            for k, (txt, cy_t, cx_t) in enumerate(self._label_data):
                cx_c = (cx_t - self.pan_x) * self.zoom
                cy_c = (cy_t - self.pan_y) * self.zoom
                shadow = self._label_items[k * 2]
                label = self._label_items[k * 2 + 1]
                self.canvas.coords(shadow, cx_c + 1, cy_c + 1)
                self.canvas.coords(label, cx_c, cy_c)

    def zoomer_vers(self, cy, cx):
        """Centre la vue sur la position terrain (cy, cx) au niveau de zoom donné.

        cy, cx     : coordonnées terrain (ligne, colonne) de la cible
        zoom_cible : niveau de zoom final (None = 5 x zoom_minimum, plafonné à 8)
        """
        zoom_cible = min(self.zoom_minimum * 5, 8.0)

        self.zoom = zoom_cible

        # Pan pour centrer (cy, cx) sur l'écran
        self.pan_x = cx - self.largeur_canvas / (2.0 * zoom_cible)
        self.pan_y = cy - self.hauteur_canvas / (2.0 * zoom_cible)

        self._redessiner()

    def initialiser_pays(self, pays_list, rayon_depart=5):
        """Place chaque pays sur une case de terre aléatoire avec un territoire de départ.

        pays_list   : liste d'objets Pays (Bot) — leur attribut .index est assigné ici
        rayon_depart: rayon en cases du disque de départ accordé à chaque pays
        """
        self.couleurs_pays = [p.couleur for p in pays_list]
        nb_pays = len(pays_list)

        # Récupérer toutes les cases de terre disponibles sous forme de tableau [[y, x], ...]
        cases_terre = np.argwhere(self.terrain_np > 0)

        # Choisir nb_pays positions espacées d'au moins 2x le rayon de départ
        distance_min = rayon_depart * 2 + 1
        rng = np.random.default_rng()
        positions = []
        candidats = cases_terre.copy()
        rng.shuffle(candidats)
        for candidat in candidats:
            if len(positions) >= nb_pays:
                break
            cy, cx = int(candidat[0]), int(candidat[1])
            # Rejeter si trop proche d'une position déjà choisie
            trop_proche = any(
                abs(cy - py) + abs(cx - px) < distance_min
                for py, px in positions
            )
            if not trop_proche:
                positions.append((cy, cx))

        for i, (cy, cx) in enumerate(positions):
            pays_list[i].index = i
            self._peindre_depart(i, cy, cx, rayon_depart)

    def _peindre_depart(self, index_pays, cy, cx, rayon):
        """Peint un disque de cases de départ pour un pays autour du point (cy, cx).

        Seules les cases de terre sont attribuées au pays.
        """
        y_min = max(0, cy - rayon)
        y_max = min(self.hauteur, cy + rayon + 1)
        x_min = max(0, cx - rayon)
        x_max = min(self.largeur, cx + rayon + 1)

        # On fabrique une grille de coordonnées pour la zone autour du centre
        ys = np.arange(y_min, y_max)
        xs = np.arange(x_min, x_max)
        grille_y, grille_x = np.meshgrid(ys, xs, indexing="ij")

        # Masque des cases dans le disque de rayon 'rayon'
        dans_disque = (grille_y - cy) ** 2 + (grille_x - cx) ** 2 <= rayon**2
        # On ne peint que sur de la terre
        sur_terre = self.terrain_np[y_min:y_max, x_min:x_max] > 0

        masque = dans_disque & sur_terre
        self.proprietaire[y_min:y_max, x_min:x_max][masque] = index_pays

    def _construire_image_jeu(self):
        """Fusionne les pixels du terrain avec les couleurs des pays propriétaires.

        Rendu inspiré d'openfront.io :
          - Intérieur : couleur du pays modulée par la luminosité du terrain
            (terrain quasi-invisible, juste une texture de brillance légère)
          - Bordure (case adjacente à un pays ou terrain différent) : couleur très sombre
        Retourne une PIL Image prête à remplacer image_jeu.
        """
        pixels = self.pixels_terrain.copy().astype(np.float32)

        masque_bordures = self._calculer_bordures()

        # Luminosité du terrain normalisée : [0, 1]
        lum = (
            self.pixels_terrain[:, :, 0].astype(np.float32)
            + self.pixels_terrain[:, :, 1].astype(np.float32)
            + self.pixels_terrain[:, :, 2].astype(np.float32)
        ) / (3.0 * 255.0)
        # Facteur de modulation : terrain sombre → légèrement plus sombre, terrain clair → légèrement plus clair
        mod = 0.82 + lum * 0.36  # plage 0.82 .. 1.18

        for index_pays, (r, g, b) in enumerate(self.couleurs_pays):
            masque_pays = self.proprietaire == index_pays
            if not np.any(masque_pays):
                continue

            masque_interieur = masque_pays & ~masque_bordures
            masque_bordure = masque_pays & masque_bordures

            # Intérieur — couleur du pays modulée par la luminosité locale du terrain
            # (presque flat, juste une légère texture de relief)
            pixels[masque_interieur, 0] = np.clip(r * mod[masque_interieur], 0, 255)
            pixels[masque_interieur, 1] = np.clip(g * mod[masque_interieur], 0, 255)
            pixels[masque_interieur, 2] = np.clip(b * mod[masque_interieur], 0, 255)

            # Bordure — couleur très sombre (28 %) : ligne nette entre territoires
            pixels[masque_bordure, 0] = r * 0.28
            pixels[masque_bordure, 1] = g * 0.28
            pixels[masque_bordure, 2] = b * 0.28

        return Image.fromarray(np.clip(pixels, 0, 255).astype(np.uint8), "RGB")

    def _calculer_bordures(self):
        """Retourne un masque (H, W) bool : True pour toute case en bordure de territoire.

        Une case est en bordure si elle appartient à un pays ET qu'au moins un de ses
        4 voisins directs (haut, bas, gauche, droite) appartient à un pays différent.
        """
        p = self.proprietaire

        # Pour chaque direction, on compare chaque case avec son voisin
        # Si les deux propriétaires sont différents, les deux cases sont des bordures
        diff_vertical = p[:-1, :] != p[1:, :]  # compare ligne i avec ligne i+1
        diff_horizontal = p[:, :-1] != p[:, 1:]  # compare col  j avec col  j+1

        masque = np.zeros((self.hauteur, self.largeur), dtype=bool)

        # Les deux cases de chaque paire divergente sont marquées bordure
        masque[:-1, :] |= diff_vertical  # case du haut
        masque[1:, :] |= diff_vertical  # case du bas
        masque[:, :-1] |= diff_horizontal  # case de gauche
        masque[:, 1:] |= diff_horizontal  # case de droite

        # On ne marque bordure que les cases qui appartiennent à un pays (pas neutres)
        masque &= p >= 0
        return masque

    def rafraichir_territoires(self):
        """Reconstruit entièrement _pixels_jeu_np depuis l'état de proprietaire.

        Utilisé uniquement pour la synchronisation complète (initialisation, debug).
        En cours de partie, peindre_case() maintient le tampon de façon incrémentale.
        """
        img = self._construire_image_jeu()
        self._pixels_jeu_np = np.array(img, dtype=np.uint8)
        self._redessiner()

    def peindre_case(self, ty, tx):
        """Met à jour le pixel de la case (ty, tx) et ses 4 voisins dans _pixels_jeu_np.

        Appelé immédiatement après chaque conquête individuelle — O(5 pixels).
        Le canvas sera raffraichi lors du prochain _redessiner() (30fps).
        """
        H, W = self.hauteur, self.largeur
        self._peindre_tile_np(ty, tx)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = ty + dy, tx + dx
            if 0 <= ny < H and 0 <= nx < W:
                self._peindre_tile_np(ny, nx)

    def _peindre_tile_np(self, ty, tx):
        """Peint un seul pixel dans _pixels_jeu_np selon le propriétaire actuel.

        Même logique que _construire_image_jeu (version incrémentale, O(1)) :
          - Neutre   : terrain pur
          - Intérieur: couleur du pays modulée par la luminosité terrain
          - Bordure  : couleur du pays à 28 % (ligne sombre nette)
        """
        owner = int(self.proprietaire[ty, tx])
        if owner < 0:
            self._pixels_jeu_np[ty, tx] = self.pixels_terrain[ty, tx]
            return
        r, g, b = self.couleurs_pays[owner]
        H, W = self.hauteur, self.largeur
        is_border = False
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = ty + dy, tx + dx
            if 0 <= ny < H and 0 <= nx < W and self.proprietaire[ny, nx] != owner:
                is_border = True
                break
        if is_border:
            self._pixels_jeu_np[ty, tx, 0] = int(r * 0.28)
            self._pixels_jeu_np[ty, tx, 1] = int(g * 0.28)
            self._pixels_jeu_np[ty, tx, 2] = int(b * 0.28)
        else:
            tr, tg, tb = self.pixels_terrain[ty, tx]
            lum = (int(tr) + int(tg) + int(tb)) / (3.0 * 255.0)
            mod = 0.82 + lum * 0.36
            self._pixels_jeu_np[ty, tx, 0] = min(255, int(r * mod))
            self._pixels_jeu_np[ty, tx, 1] = min(255, int(g * mod))
            self._pixels_jeu_np[ty, tx, 2] = min(255, int(b * mod))

    # ------------------------------------------------------------------
    # Gestion des événements souris
    # ------------------------------------------------------------------

    def _on_molette(self, evenement):
        """Zoom avant ou arrière centré sur la position de la souris."""
        # Sur Windows event.delta > 0 = zoom avant, sur Linux on utilise event.num (4 ou 5)
        facteur_zoom = 1.25 if (evenement.delta > 0 or evenement.num == 4) else 1 / 1.25
        ancien_zoom = self.zoom
        nouveau_zoom = max(self.zoom_minimum, min(ancien_zoom * facteur_zoom, 32.0))
        self.zoom = nouveau_zoom
        # On ajuste le pan pour que le point sous la souris reste fixe après le zoom
        self.pan_x += evenement.x * (1 / ancien_zoom - 1 / nouveau_zoom)
        self.pan_y += evenement.y * (1 / ancien_zoom - 1 / nouveau_zoom)
        self._redessiner()

    def _on_debut_drag(self, evenement):
        """Mémorise la position de départ du glisser-déposer."""
        self.debut_drag_x = evenement.x
        self.debut_drag_y = evenement.y
        self._drag_actif = False

    def _on_drag(self, evenement):
        """Déplace la vue en fonction du mouvement de la souris."""
        self._drag_actif = True
        # On convertit le déplacement en pixels canvas en déplacement dans l'image source
        self.pan_x -= (evenement.x - self.debut_drag_x) / self.zoom
        self.pan_y -= (evenement.y - self.debut_drag_y) / self.zoom
        self.debut_drag_x = evenement.x
        self.debut_drag_y = evenement.y
        self._redessiner()

    def _on_fin_drag(self, evenement):
        """Différencie un clic simple d'un drag. Si c'est un clic, déclenche la conquête."""
        if self._drag_actif or self._rappel_conquete is None:
            return  # c'était un drag ou pas de mode conquête actif
        # Conversion pixels canvas → cases terrain
        cx = int(self.pan_x + evenement.x / self.zoom)
        cy = int(self.pan_y + evenement.y / self.zoom)
        cy = max(0, min(self.hauteur - 1, cy))
        cx = max(0, min(self.largeur - 1, cx))
        # On n'agit que sur la terre (eau = clic ignoré)
        if self.terrain_np[cy, cx] == 0:
            return
        self._rappel_conquete(cy, cx)

    def canvas_vers_terrain(self, canvas_x, canvas_y):
        """Convertit des coordonnées canvas en indices (col, row) du terrain.

        Retourne (None, None) si hors limites.
        """
        col = int(self.pan_x + canvas_x / self.zoom)
        row = int(self.pan_y + canvas_y / self.zoom)
        if 0 <= row < self.hauteur and 0 <= col < self.largeur:
            return col, row
        return None, None

    def activer_mode_conquete(self, rappel_conquete):
        """Active le mode conquête : chaque clic simple (sans drag) appelle rappel_conquete(cy, cx)."""
        self._rappel_conquete = rappel_conquete
