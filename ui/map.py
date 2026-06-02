import tkinter as tk
from PIL import Image
import numpy as np
from ui.action_wheel import ActionWheel
from ui.map_terrain import generer_fbm, charger_carte_reelle


class Map:
    """Carte interactive affichée dans l'écran de jeu.

    Supporte le zoom à la molette, le déplacement par glisser-déposer,
    et un curseur en croix qui suit la souris.
    """

    # Chaque case du terrain est affichée avec ce nombre de pixels de côté
    TAILLE_PIXEL = 2

    # Couleur RGB associée à chaque type de terrain (index = valeur dans self.terrain)
    # 0=océan, 1=plaine, 2=forêt, 3=désert, 4=montagne, 5=neige
    COULEURS_TERRAIN = np.array([
        [ 66, 128, 176],   # 0 - océan (bleu)
        [190, 210, 138],   # 1 - plaine (vert clair)
        [110, 160,  75],   # 2 - forêt (vert foncé)
        [228, 211, 166],   # 3 - désert (beige)
        [242, 242, 242],   # 4 - montagne (gris clair)
        [250, 252, 255],   # 5 - neige (blanc)
    ], dtype=np.uint8)

    # Longueur des bras du curseur en croix (en pixels sur le canvas)
    LONGUEUR_BRAS_CURSEUR = 16

    def __init__(self, master, hauteur, largeur, use_real_map=False, map_image_path=None):
        self.master = master
        # Dimensions de la grille de terrain (en nombre de cases)
        self.hauteur = hauteur
        self.largeur = largeur
        # Stocke l'image RGB finale à afficher (None si on utilise les couleurs de terrain par défaut)
        self.image_rgb_affichage = None

        if use_real_map and map_image_path:
            # Charge et analyse une vraie photo de carte du monde
            self.terrain, self.image_rgb_affichage = charger_carte_reelle(map_image_path, hauteur, largeur)
        else:
            # Génère un terrain procédural avec un algorithme de bruit fractal (FBM)
            self.terrain, _ = generer_fbm(hauteur, largeur)

        # Version numpy du terrain, mise en cache pour éviter de la recalculer à chaque tick
        self.terrain_np = np.array(self.terrain, dtype=np.int8)

        # Tableau de propriété : -1 = neutre, 0..N-1 = index du pays propriétaire de la case
        self.proprietaire = np.full((hauteur, largeur), -1, dtype=np.int32)

        # Couleurs RGB de chaque pays, dans le même ordre que leurs index
        self.couleurs_pays = []

    def afficher_map(self, canvas_largeur=None, canvas_hauteur=None):
        """Crée le canvas, construit l'image de base et branche tous les événements souris."""
        from PIL import ImageTk

        # Dimensions du canvas en pixels à l'écran
        self.largeur_canvas = canvas_largeur if canvas_largeur is not None else self.largeur * self.TAILLE_PIXEL
        self.hauteur_canvas = canvas_hauteur if canvas_hauteur is not None else self.hauteur * self.TAILLE_PIXEL

        self.canvas = tk.Canvas(self.master, width=self.largeur_canvas, height=self.hauteur_canvas, cursor="none", bg="#000")
        self.canvas.pack()

        if self.image_rgb_affichage is not None:
            # Carte réelle : on utilise l'image fusionnée (photo + couleurs de terrain)
            self.image_base = Image.fromarray(self.image_rgb_affichage, "RGB")
        else:
            # Carte imaginaire : on convertit chaque valeur de terrain en couleur RGB
            tableau_terrain = np.array(self.terrain, dtype=np.int8)
            self.image_base = Image.fromarray(self.COULEURS_TERRAIN[tableau_terrain].astype(np.uint8), "RGB")

        largeur_image, hauteur_image = self.image_base.size
        # Le zoom minimum est celui qui permet de voir toute la carte sans espace vide
        self.zoom_minimum = min(self.largeur_canvas / largeur_image, self.hauteur_canvas / hauteur_image)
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
        # Image de jeu = terrain + couleurs des pays. Au départ, c'est juste le terrain.
        self.image_jeu = self.image_base.copy()

        self._redessiner()

        # Les deux lignes du curseur en croix, cachées par défaut
        couleur_curseur = "#888888"
        self.ligne_croix_h = self.canvas.create_line(0, 0, 0, 0, fill=couleur_curseur, width=1, state="hidden")
        self.ligne_croix_v = self.canvas.create_line(0, 0, 0, 0, fill=couleur_curseur, width=1, state="hidden")

        # Branchement des événements souris
        self.canvas.bind("<MouseWheel>", self._on_molette)
        self.canvas.bind("<ButtonPress-1>", self._on_debut_drag)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_fin_drag)
        self.canvas.bind("<ButtonPress-3>", self._on_button3_press)
        self.canvas.bind("<ButtonRelease-3>", self._on_button3_release)
        self.canvas.bind("<B3-Motion>", self._on_button3_motion)
        self.canvas.bind("<ButtonPress-2>", self._on_button3_press)
        self.canvas.bind("<ButtonRelease-2>", self._on_button3_release)
        self.canvas.bind("<B2-Motion>", self._on_button3_motion)
        self.canvas.bind("<Motion>", self._on_mouvement_souris)
        self.canvas.bind("<Leave>", self._on_sortie_souris)

        # Rappel optionnel déclenché lors d'un clic simple (sans drag) en mode jeu
        self._rappel_conquete = None
        # Rappel pour les interactions contextuelles (roue d'action)
        self._rappel_interaction = None
        self._rappel_interaction_execute = None
        self._action_wheel = None
        self._long_press_after = None
        self._long_press_start = None
        # Vrai si la souris a bougé depuis le ButtonPress (= drag, pas un clic simple)
        self._drag_actif = False

    def _redessiner(self):
        """Découpe la portion visible de l'image et l'affiche zoomée sur le canvas."""
        from PIL import ImageTk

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
        image_rendue = zone_decoupee.resize((self.largeur_canvas, self.hauteur_canvas), 0)
        self.img_tk = ImageTk.PhotoImage(image_rendue)
        self.canvas.itemconfig(self.img_item, image=self.img_tk)
        # Si un marqueur de placement est actif, on met à jour sa position selon le zoom/pan
        self._mettre_a_jour_marqueur_canvas()

    def placer_joueur(self, couleur, cy, cx, rayon=6):
        """Place le territoire de départ du joueur à (cy, cx) avec la couleur donnée.

        Doit être appelé APRÈS initialiser_pays() pour que l'index joueur soit correct.
        Retourne l'index attribué au joueur dans self.couleurs_pays.
        """
        # L'index joueur vient après tous les bots déjà enregistrés
        index_joueur = len(self.couleurs_pays)
        self.couleurs_pays.append(couleur)
        self._peindre_depart(index_joueur, cy, cx, rayon)
        return index_joueur

    def activer_mode_placement(self, couleur_joueur, rappel_preview):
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
        if not hasattr(self, '_pos_marqueur_terrain') or self._pos_marqueur_terrain is None:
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
                x0, y0, x1, y1,
                outline="#f0e2b7", width=3, fill=""
            )
        else:
            # Déplacement du cercle existant
            self.canvas.coords(self._marqueur_canvas, x0, y0, x1, y1)

    def finaliser_placement(self):
        """Désactive le mode placement, retire le marqueur et restaure les handlers normaux."""
        self.canvas.bind("<ButtonPress-1>", self._on_debut_drag)
        self.canvas.config(cursor="none")
        # Supprime le cercle indicateur
        self._pos_marqueur_terrain = None
        if hasattr(self, '_marqueur_canvas') and self._marqueur_canvas is not None:
            self.canvas.delete(self._marqueur_canvas)
            self._marqueur_canvas = None

    # ------------------------------------------------------------------
    # Gestion des territoires
    # ------------------------------------------------------------------

    def initialiser_pays(self, couleurs_pays, rayon_depart=5):
        """Place chaque pays sur une case de terre aléatoire avec un territoire de départ.

        couleurs_pays : liste de tuples (R, G, B) — une couleur par pays
        rayon_depart  : rayon en cases du disque de départ accordé à chaque pays
        """
        self.couleurs_pays = couleurs_pays
        nb_pays = len(couleurs_pays)

        # Récupérer toutes les cases de terre disponibles sous forme de tableau [[y, x], ...]
        cases_terre = np.argwhere(self.terrain_np > 0)
        nb_cases = cases_terre.shape[0]

        # Choisir nb_pays positions distinctes au hasard parmi les cases de terre
        rng = np.random.default_rng()
        indices_choisis = rng.choice(nb_cases, size=nb_pays, replace=False)

        for index_pays, idx in enumerate(indices_choisis):
            cy = int(cases_terre[idx, 0])
            cx = int(cases_terre[idx, 1])
            self._peindre_depart(index_pays, cy, cx, rayon_depart)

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
        grille_y, grille_x = np.meshgrid(ys, xs, indexing='ij')

        # Masque des cases dans le disque de rayon 'rayon'
        dans_disque = (grille_y - cy) ** 2 + (grille_x - cx) ** 2 <= rayon ** 2
        # On ne peint que sur de la terre
        sur_terre = self.terrain_np[y_min:y_max, x_min:x_max] > 0

        masque = dans_disque & sur_terre
        self.proprietaire[y_min:y_max, x_min:x_max][masque] = index_pays

    def _construire_image_jeu(self):
        """Fusionne les pixels du terrain avec les couleurs des pays propriétaires.

        Rendu inspiré d'openfront.io :
          - Intérieur du territoire : 30% terrain + 70% couleur du pays
          - Bordure (case adjacente à un pays différent) : couleur très assombrie
        Retourne une PIL Image prête à remplacer image_jeu.
        """
        # On part d'une copie des pixels du terrain de base
        pixels = self.pixels_terrain.copy().astype(np.int32)

        # Calcule une fois pour tous les pays quelles cases sont en bordure
        masque_bordures = self._calculer_bordures()

        for index_pays, (r, g, b) in enumerate(self.couleurs_pays):
            masque_pays = (self.proprietaire == index_pays)
            if not np.any(masque_pays):
                continue

            # Intérieur : cases du pays qui ne sont PAS en bordure
            masque_interieur = masque_pays & ~masque_bordures
            # Bordure : cases du pays qui sont en contact avec un autre propriétaire
            masque_bordure   = masque_pays & masque_bordures

            # Intérieur — 30% terrain + 70% couleur du pays (territoire bien visible)
            pixels[masque_interieur, 0] = pixels[masque_interieur, 0] * 30 // 100 + r * 70 // 100
            pixels[masque_interieur, 1] = pixels[masque_interieur, 1] * 30 // 100 + g * 70 // 100
            pixels[masque_interieur, 2] = pixels[masque_interieur, 2] * 30 // 100 + b * 70 // 100

            # Bordure — couleur du pays assombrie à 25% pour un trait bien opaque
            pixels[masque_bordure, 0] = r * 25 // 100
            pixels[masque_bordure, 1] = g * 25 // 100
            pixels[masque_bordure, 2] = b * 25 // 100

        return Image.fromarray(pixels.astype(np.uint8), "RGB")

    def _calculer_bordures(self):
        """Retourne un masque (H, W) bool : True pour toute case en bordure de territoire.

        Une case est en bordure si elle appartient à un pays ET qu'au moins un de ses
        4 voisins directs (haut, bas, gauche, droite) appartient à un pays différent.
        """
        p = self.proprietaire

        # Pour chaque direction, on compare chaque case avec son voisin
        # Si les deux propriétaires sont différents, les deux cases sont des bordures
        diff_vertical   = p[:-1, :] != p[1:,  :]   # compare ligne i avec ligne i+1
        diff_horizontal = p[:,  :-1] != p[:, 1:]    # compare col  j avec col  j+1

        masque = np.zeros((self.hauteur, self.largeur), dtype=bool)

        # Les deux cases de chaque paire divergente sont marquées bordure
        masque[:-1, :] |= diff_vertical    # case du haut
        masque[1:,  :] |= diff_vertical    # case du bas
        masque[:,  :-1] |= diff_horizontal  # case de gauche
        masque[:,  1:]  |= diff_horizontal  # case de droite

        # On ne marque bordure que les cases qui appartiennent à un pays (pas neutres)
        masque &= (p >= 0)
        return masque

    def rafraichir_territoires(self):
        """Reconstruit l'image de jeu à partir des territoires actuels et redessine le canvas."""
        self.image_jeu = self._construire_image_jeu()
        self._redessiner()

    # ------------------------------------------------------------------
    # Gestion des événements souris
    # ------------------------------------------------------------------

    def _on_mouvement_souris(self, evenement):
        """Déplace le curseur en croix à la position de la souris."""
        souris_x = evenement.x
        souris_y = evenement.y
        bras = self.LONGUEUR_BRAS_CURSEUR
        self.canvas.coords(self.ligne_croix_h, souris_x - bras, souris_y, souris_x + bras, souris_y)
        self.canvas.coords(self.ligne_croix_v, souris_x, souris_y - bras, souris_x, souris_y + bras)
        self.canvas.itemconfig(self.ligne_croix_h, state="normal")
        self.canvas.itemconfig(self.ligne_croix_v, state="normal")

    def _on_sortie_souris(self, evenement):
        """Cache le curseur en croix quand la souris quitte le canvas."""
        self.canvas.itemconfig(self.ligne_croix_h, state="hidden")
        self.canvas.itemconfig(self.ligne_croix_v, state="hidden")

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
        if self._action_wheel is not None:
            return
        self.debut_drag_x = evenement.x
        self.debut_drag_y = evenement.y
        self._drag_actif = False
        if evenement.num == 1 and self._rappel_interaction is not None and self._rappel_conquete is None:
            self._long_press_start = (evenement.x, evenement.y)
            self._long_press_after = self.canvas.after(500, self._on_long_press)

    def _on_drag(self, evenement):
        """Déplace la vue en fonction du mouvement de la souris."""
        if self._action_wheel is not None:
            return
        self._drag_actif = True
        if self._long_press_after is not None:
            self.canvas.after_cancel(self._long_press_after)
            self._long_press_after = None

        # On convertit le déplacement en pixels canvas en déplacement dans l'image source
        self.pan_x -= (evenement.x - self.debut_drag_x) / self.zoom
        self.pan_y -= (evenement.y - self.debut_drag_y) / self.zoom
        self.debut_drag_x = evenement.x
        self.debut_drag_y = evenement.y
        self._redessiner()
        self._on_mouvement_souris(evenement)

    def _on_fin_drag(self, evenement):
        """Différencie un clic simple d'un drag. Si c'est un clic, déclenche la conquête."""
        if self._action_wheel is not None:
            return
        if self._long_press_after is not None:
            self.canvas.after_cancel(self._long_press_after)
            self._long_press_after = None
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

    def activer_mode_conquete(self, rappel_conquete):
        """Active le mode conquête : chaque clic simple (sans drag) appelle rappel_conquete(cy, cx)."""
        self._rappel_conquete = rappel_conquete

    def activer_mode_interaction(self, rappel_actions, rappel_execute=None):
        """Active la roue d'action sur clic droit et long-press sur un élément interactif."""
        self._rappel_interaction = rappel_actions
        self._rappel_interaction_execute = rappel_execute

    def _on_button3_press(self, evenement):
        """Ouvre la roue d'action sur clic droit et ferme la roue existante."""
        if self._action_wheel is not None:
            self._action_wheel.close()
            self._action_wheel = None
            return "break"
        self._open_action_wheel(evenement.x, evenement.y)
        return "break"

    def _on_button3_release(self, evenement):
        """Ignore le relâchement si la roue est ouverte."""
        if self._action_wheel is not None:
            return "break"

    def _on_button3_motion(self, evenement):
        """Permet au survol d'actualiser la sélection pendant le maintien du clic droit."""
        if self._action_wheel is not None:
            self._action_wheel._on_motion(evenement)

    def _on_long_press(self):
        """Déclenche la roue d'action après un maintien long."""
        self._long_press_after = None
        if self._drag_actif or self._action_wheel is not None:
            return
        if self._rappel_interaction is None:
            return
        x, y = self._long_press_start
        self._open_action_wheel(x, y)

    def _open_action_wheel(self, x, y):
        if self._rappel_interaction is None:
            return
        interactions = self._rappel_interaction(self._terrain_coords(x, y))
        if not interactions:
            self._show_message("aucune action possible", x, y)
            return
        self._action_wheel = ActionWheel(self.canvas, x, y, interactions, self._on_action_selected, self._on_wheel_closed)

    def _on_action_selected(self, action, index):
        callback = action.get("callback")
        if callback is not None:
            callback(action, index)
            return
        if self._rappel_interaction_execute is not None:
            callback = self._rappel_interaction_execute
            callback(action, index)

    def _on_wheel_closed(self):
        self._action_wheel = None

    def _terrain_coords(self, x, y):
        cx = int(self.pan_x + x / self.zoom)
        cy = int(self.pan_y + y / self.zoom)
        cy = max(0, min(self.hauteur - 1, cy))
        cx = max(0, min(self.largeur - 1, cx))
        return cy, cx

    def _show_message(self, texte, x, y):
        msg = self.canvas.create_text(
            x, y - 40,
            text=texte,
            fill="#f0e2b7",
            font=("Courier", 10, "bold"),
            anchor="s"
        )
        self.canvas.after(700, lambda: self.canvas.delete(msg))
