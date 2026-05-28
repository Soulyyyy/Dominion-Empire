import math


class Corde:

    # Couches du plus large/sombre (contour) au plus étroit/clair (reflet central)
    _LAYERS = [
        ("#000000", +4),   # contour noir
        ("#2E1A0E", +2),   # marron très foncé
        ("#7A3B1E",  0),   # marron foncé
        ("#B5651D", -2),   # marron moyen
        ("#D4956A", -4),   # reflet central clair
    ]

    _STRIPE_COLOR = "#1A0A04"  # couleur des stries (marron quasi-noir)
    _STRIPE_STEP  = 3          # une strie tous les N points bezier
    _STRIPE_WIDTH = 2          # épaisseur (px) de chaque strie
    _STRIPE_SKEW  = 0.55       # inclinaison oblique (0 = perpendiculaire, 1 = 45°)

    def __init__(self, canvas, ax, ay, bx_repos, by_repos, longueur,
                 nb_points=50, epaisseur=5):
        self.canvas    = canvas
        self.ax        = ax
        self.ay        = ay
        self.bx_repos  = bx_repos
        self.by_repos  = by_repos
        self.longueur  = longueur
        self.epaisseur = epaisseur
        self.nb_points = nb_points

        # Couches de dégradé arrière (0..3) — dessous
        self._gradient_back = []
        for color, dw in self._LAYERS[:4]:
            w    = max(1, epaisseur + dw)
            item = canvas.create_line(0, 0, 1, 1,
                                      fill=color, width=w,
                                      smooth=True, capstyle='round',
                                      joinstyle='round')
            self._gradient_back.append(item)

        # Stries obliques pixelisées — intercalées entre les couches et le reflet
        n_stripes = nb_points // self._STRIPE_STEP
        self._stripe_items = []
        for _ in range(n_stripes):
            item = canvas.create_line(0, 0, 1, 1,
                                      fill=self._STRIPE_COLOR,
                                      width=self._STRIPE_WIDTH,
                                      capstyle='round')
            self._stripe_items.append(item)

        # Couche de reflet (la plus claire) — dessus
        color, dw = self._LAYERS[4]
        w = max(1, epaisseur + dw)
        self._highlight = canvas.create_line(0, 0, 1, 1,
                                             fill=color, width=w,
                                             smooth=True, capstyle='round',
                                             joinstyle='round')

        self.update(0.0)
        self._apply_alpha(0)   # invisible au départ (fondu géré par FadeIn)

    def _apply_alpha(self, alpha: int) -> None:
        """Fondu en entrée via stipple tkinter : 0 = invisible → 255 = plein."""
        if alpha <= 0:
            state, stipple = 'hidden', ''
        elif alpha < 64:
            state, stipple = 'normal', 'gray12'
        elif alpha < 128:
            state, stipple = 'normal', 'gray25'
        elif alpha < 192:
            state, stipple = 'normal', 'gray50'
        elif alpha < 255:
            state, stipple = 'normal', 'gray75'
        else:
            state, stipple = 'normal', ''

        for item in self._gradient_back + self._stripe_items + [self._highlight]:
            self.canvas.itemconfig(item, state=state, stipple=stipple)

    def lower_below(self, canvas_item_id: int) -> None:
        """Place tous les éléments derrière canvas_item_id en respectant l'ordre z."""
        # tag_lower(item, ref) place item juste sous ref ;
        # en traitant bas→haut chaque item s'empile au-dessus du précédent.
        for item in self._gradient_back:
            self.canvas.tag_lower(item, canvas_item_id)
        for item in self._stripe_items:
            self.canvas.tag_lower(item, canvas_item_id)
        self.canvas.tag_lower(self._highlight, canvas_item_id)

    @staticmethod
    def _bezier(t: float, p0, p1, p2):
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        return x, y

    def update(self, dx: float) -> None:
        bx = self.bx_repos + dx
        by = self.by_repos

        d     = math.hypot(bx - self.ax, by - self.ay)
        slack = max(0.0, self.longueur - d)
        droop = math.sqrt(slack * self.longueur / 8)

        p0 = (self.ax, self.ay)
        p1 = ((self.ax + bx) / 2, (self.ay + by) / 2 + droop)
        p2 = (bx, by)

        n  = self.nb_points
        dt = 1.0 / (n - 1)

        points = [self._bezier(i * dt, p0, p1, p2) for i in range(n)]

        # Mise à jour des lignes de dégradé
        coords = [c for pt in points for c in pt]
        for item in self._gradient_back:
            self.canvas.coords(item, *coords)
        self.canvas.coords(self._highlight, *coords)

        # Mise à jour des stries obliques pixelisées
        half_w = self.epaisseur / 2 + 1
        skew   = self._STRIPE_SKEW
        step   = self._STRIPE_STEP

        for k, item in enumerate(self._stripe_items):
            i = k * step
            if i >= n:
                self.canvas.coords(item, 0, 0, 0, 0)
                continue

            x, y = points[i]

            # Tangente locale par différences finies
            i_prev = max(0, i - 2)
            i_next = min(n - 1, i + 2)
            dtx = points[i_next][0] - points[i_prev][0]
            dty = points[i_next][1] - points[i_prev][1]
            lg  = math.hypot(dtx, dty) or 1.0
            tx, ty = dtx / lg, dty / lg
            nx, ny = -ty, tx          # normale perpendiculaire

            # Strie : traverse la corde avec une inclinaison oblique (coordonnées entières = pixelisé)
            x1 = round(x - nx * half_w - tx * half_w * skew)
            y1 = round(y - ny * half_w - ty * half_w * skew)
            x2 = round(x + nx * half_w + tx * half_w * skew)
            y2 = round(y + ny * half_w + ty * half_w * skew)

            self.canvas.coords(item, x1, y1, x2, y2)
