import winsound


# -----------------------------------------------------------------------
# Table de correspondance  écran → fichier WAV
# Mettre None pour silence. Remplacer les valeurs None par de vrais fichiers
# quand les musiques correspondantes seront ajoutées dans assets/sound/.
# -----------------------------------------------------------------------
MUSIQUES: dict[str, str | None] = {
    "menu":      "assets/sound/Musique menu principal.wav",
    "choix_map": "assets/sound/Musique sélection.wav",
    "credits":   "assets/sound/Musique menu principal.wav",   # à remplacer par "assets/sound/Musique credits.wav"
    "jeu":       "assets/sound/Musique jeu.wav",   # à remplacer par "assets/sound/Musique jeu.wav"
}

# Piste en cours de lecture (None = silence)
_piste_courante: str | None = None


def jouer(nom_ecran: str) -> None:
    """Lance la musique associée à l'écran donné.

    - Si la piste est déjà en cours, ne fait rien (pas de redémarrage).
    - Si aucune musique n'est définie pour cet écran, arrête la musique.
    """
    global _piste_courante
    piste = MUSIQUES.get(nom_ecran)
    if piste == _piste_courante:
        return
    _piste_courante = piste
    if piste:
        winsound.PlaySound(piste, winsound.SND_ASYNC | winsound.SND_LOOP)
    else:
        winsound.PlaySound(None, winsound.SND_ASYNC)


def arreter() -> None:
    """Arrête immédiatement la musique en cours."""
    global _piste_courante
    _piste_courante = None
    winsound.PlaySound(None, winsound.SND_ASYNC)
