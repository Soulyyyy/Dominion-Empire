MUSIQUES: dict[str, str | None] = {
    "menu":      "assets/sound/Musique menu principal.wav",
    "choix_map": "assets/sound/Musique sélection.wav",
    "credits":   "assets/sound/Musique menu principal.wav",   # à remplacer par "assets/sound/Musique credits.wav"
    "jeu":       "assets/sound/Musique jeu.wav",   # à remplacer par "assets/sound/Musique jeu.wav"
}

import subprocess
import sys
import threading

# Windows: winsound | Linux: aplay | macOS: afplay
def _play_loop(path):
    """Plays a WAV file in a background thread, looping until _stop_event is set."""
    while not _stop_event.is_set():
        if sys.platform == "win32":
            import winsound # Très cursed au niveau de la gestion des dépendances, mais c'est la seule façon simple de jouer du son en boucle sur Windows sans installer de bibliothèque externe
            winsound.PlaySound(path, winsound.SND_FILENAME)
        elif sys.platform == "darwin":
            subprocess.run(["afplay", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            subprocess.run(["aplay", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

_thread: threading.Thread | None = None
_stop_event = threading.Event()
_piste_courante: str | None = None

def jouer(nom_ecran: str) -> None:
    global _piste_courante, _thread, _stop_event
    piste = MUSIQUES.get(nom_ecran)
    if piste == _piste_courante:
        return
    arreter()
    _piste_courante = piste
    if piste:
        _stop_event = threading.Event()
        _thread = threading.Thread(target=_play_loop, args=(piste,), daemon=True)
        _thread.start()

def arreter() -> None:
    global _piste_courante
    _piste_courante = None
    _stop_event.set()