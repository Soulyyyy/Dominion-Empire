"""musique.py — Gestion de la lecture musicale du jeu.

La musique change selon l'écran affiché (menu, sélection de carte, jeu, etc.).
La lecture tourne dans un thread séparé pour ne pas bloquer l'interface.

Un "thread" est un fil d'exécution parallèle : la musique tourne en arrière-plan
pendant que le reste du programme continue.
"""

from pathlib import Path
import subprocess
import sys
import threading

# Association écran -> fichier audio à jouer
MUSIQUES_PAR_ECRAN = {
    "menu": "assets/sound/Musique menu principal.wav",
    "choix_map": "assets/sound/Musique sélection.wav",
    "credits": "assets/sound/Musique menu principal.wav",
    "jeu": "assets/sound/Musique jeu.wav",
}


class GestionnaireMusique:
    """Contrôle la lecture de musique de fond en boucle.

    Une seule piste est active à la fois.
    Changer d'écran déclenche automatiquement la bonne musique.
    La lecture est gérée dans un thread séparé pour ne pas bloquer Tkinter.
    """

    def __init__(self):
        self._fil_lecture = None
        self._signal_arret = threading.Event()
        self._piste_en_cours = None

    def jouer(self, nom_ecran):
        """Lance la musique associée à l'écran donné.

        Si c'est la même musique qu'actuellement, rien ne se passe.

        Args:
            nom_ecran: Nom de l'écran ("menu", "jeu", "choix_map", "credits").
        """
        fichier_audio = MUSIQUES_PAR_ECRAN.get(nom_ecran)
        if fichier_audio == self._piste_en_cours:
            return
        self.arreter()
        self._piste_en_cours = fichier_audio
        if fichier_audio and Path(fichier_audio).is_file():
            self._signal_arret = threading.Event()
            self._fil_lecture = threading.Thread(
                target=self._lire_en_boucle,
                args=(fichier_audio,),
                daemon=True,
            )
            self._fil_lecture.start()

    def arreter(self):
        """Arrête la musique en cours."""
        self._piste_en_cours = None
        self._signal_arret.set()

    def _lire_en_boucle(self, chemin_fichier):
        """Joue le fichier audio en boucle jusqu'à ce que le signal d'arrêt soit déclenché.

        Utilise l'API audio native selon le système d'exploitation :
        - Windows : winsound (intégré à Python)
        - macOS : afplay (commande système)
        - Linux : aplay (commande système)

        Args:
            chemin_fichier: Chemin vers le fichier WAV à jouer.
        """
        import time

        if sys.platform == "win32":
            import winsound

            while not self._signal_arret.is_set():
                # SND_LOOP + SND_ASYNC gère la boucle nativement sous Windows
                winsound.PlaySound(
                    chemin_fichier,
                    winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP,
                )
                while not self._signal_arret.is_set():
                    time.sleep(0.1)
            winsound.PlaySound(None, winsound.SND_PURGE)
        elif sys.platform == "darwin":
            while not self._signal_arret.is_set():
                subprocess.run(
                    ["afplay", chemin_fichier],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
        else:
            while not self._signal_arret.is_set():
                subprocess.run(
                    ["aplay", chemin_fichier],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
