"""
Module de télémétrie pour SplinePath Analytics.
Génère les positions du drone pour l'animation
et prépare les données de vitesse et d'accélération.
"""
import numpy as np


def positions_drone(x_dense, y_dense, n_frames=40):
    """
    Génère les positions du drone le long de la trajectoire
    pour l'animation.

    Paramètres :
    ------------
    x_dense  : array - coordonnées x de la trajectoire
    y_dense  : array - coordonnées y de la trajectoire
    n_frames : int   - nombre de positions (frames)

    Retourne :
    ----------
    frames_x, frames_y : positions du drone à chaque frame
    """
    indices = np.linspace(0, len(x_dense)-1, n_frames, dtype=int)

    frames_x = []
    frames_y = []
    i = 0
    while i < len(indices):
        idx = indices[i]
        frames_x.append(x_dense[idx])
        frames_y.append(y_dense[idx])
        i = i + 1

    return frames_x, frames_y, indices


def detecter_sauts_acceleration(t_dense, acceleration, seuil=0.5):
    """
    Détecte les sauts brusques d'accélération (discontinuités).
    Utile pour la spline quadratique qui a une accélération discontinue.

    Paramètres :
    ------------
    t_dense      : array - axe temporel
    acceleration : array - valeurs d'accélération
    seuil        : float - seuil de détection d'un saut

    Retourne :
    ----------
    nb_sauts : int - nombre de sauts détectés
    """
    nb_sauts = 0
    i = 1
    while i < len(acceleration):
        diff = abs(acceleration[i] - acceleration[i-1])
        if diff > seuil:
            nb_sauts = nb_sauts + 1
        i = i + 1
    return nb_sauts