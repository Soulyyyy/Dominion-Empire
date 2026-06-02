import math

class FadeIn:
    """Animation qui fait apparaître un élément progressivement (de transparent à opaque).

    Elle fonctionne en appelant une fonction à chaque 'tick' avec une valeur d'opacité
    qui augmente de 0 à 255.
    """

    def __init__(self, canvas, fonction_alpha, pas_alpha=5, intervalle_ms=30, delai_ms=1000):
        self.canvas = canvas
        # La fonction à appeler à chaque étape, avec l'opacité (0-255) en argument
        self.fonction_alpha = fonction_alpha
        # De combien on augmente l'opacité à chaque étape (plus c'est grand, plus c'est rapide)
        self.pas_alpha = pas_alpha
        # Temps en millisecondes entre chaque étape de l'animation
        self.intervalle_ms = intervalle_ms
        # On commence avec une opacité de 0 (complètement transparent)
        self.opacite = 0
        # On attend delai_ms avant de commencer (pour synchroniser avec d'autres animations)
        canvas.after(delai_ms, self.tick)

    def tick(self):
        """Appelé à chaque étape : augmente l'opacité et programme la prochaine étape."""
        if self.opacite < 255:
            # min(255, ...) pour ne pas dépasser la valeur maximale
            self.opacite = min(255, self.opacite + self.pas_alpha)
            self.fonction_alpha(self.opacite)
            self.canvas.after(self.intervalle_ms, self.tick)


class Sway:
    """Animation de balancement continu (mouvement de gauche à droite en sinusïde).

    Elle appelle une fonction à chaque tick avec le décalage horizontal calculé.
    """

    def __init__(self, canvas, fonction_sway, amplitude=6, vitesse=0.03, intervalle_ms=30, phase=0.0):
        self.canvas = canvas
        # La fonction à appeler à chaque étape, avec le décalage horizontal en argument
        self.fonction_sway = fonction_sway
        # Amplitude du balancement en pixels (combien l'objet se déplace de chaque côté)
        self.amplitude = amplitude
        # Vitesse d'avancement dans le cycle sinusoïdal (plus grand = plus rapide)
        self.vitesse = vitesse
        # Temps en millisecondes entre chaque étape
        self.intervalle_ms = intervalle_ms
        # L'angle courant dans le cycle sinusoïdal, initialisé à la phase de départ
        self.angle_courant = phase
        self.tick()

    def tick(self):
        """Appelé à chaque étape : calcule le décalage et programme la prochaine étape."""
        # sin() renvoie une valeur entre -1 et 1, qu'on multiplie par l'amplitude
        self.fonction_sway(self.amplitude * math.sin(self.angle_courant))
        self.angle_courant += self.vitesse
        self.canvas.after(self.intervalle_ms, self.tick)
        
def animer_sway(decalage_x, boutons, corde_gauche, corde_droite):
    """Appelé à chaque frame du balancement : déplace le bouton Jouer."""
    for bouton in boutons:
        bouton.set_sway(decalage_x)
    corde_gauche.update(decalage_x)
    corde_droite.update(decalage_x)