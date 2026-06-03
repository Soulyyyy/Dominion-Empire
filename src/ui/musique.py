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
    import time
    if sys.platform == "win32":
        import winsound
        while not _stop_event.is_set():
            winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP)
            # SND_LOOP+SND_ASYNC handles looping natively; just wait for stop signal
            while not _stop_event.is_set():
                time.sleep(0.1)
        winsound.PlaySound(None, winsound.SND_PURGE)
    elif sys.platform == "darwin":
        while not _stop_event.is_set():
            subprocess.run(["afplay", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        while not _stop_event.is_set():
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