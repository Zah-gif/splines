"""
Module de calcul des splines pour SplinePath Analytics.
Calcule les trajectoires quadratiques et cubiques,
ainsi que leurs dérivées (vitesse et accélération).
"""
import numpy as np
from scipy.interpolate import make_interp_spline


def trajectoire_cubique(points_x, points_y, n_points=300):
    """
    Génère une trajectoire lisse par spline cubique (degré 3).
    Continuité C² : position, vitesse ET accélération continues.

    Paramètres :
    ------------
    points_x : list - coordonnées x des waypoints
    points_y : list - coordonnées y des waypoints
    n_points : int  - nombre de points pour lisser la courbe

    Retourne :
    ----------
    x_dense, y_dense, vitesse, acceleration
    """
    x = np.array(points_x, dtype=float)
    y = np.array(points_y, dtype=float)

    # Paramétrer par la distance cumulée (pour gérer trajectoire 2D)
    t = np.zeros(len(x))
    i = 1
    while i < len(x):
        t[i] = t[i-1] + np.sqrt((x[i]-x[i-1])**2 + (y[i]-y[i-1])**2)
        i = i + 1

    t_dense = np.linspace(t[0], t[-1], n_points)

    # Spline cubique (degré 3)
    spl_x = make_interp_spline(t, x, k=3)
    spl_y = make_interp_spline(t, y, k=3)

    x_dense = spl_x(t_dense)
    y_dense = spl_y(t_dense)

    # Dérivées : vitesse (1ère) et accélération (2ème)
    vx = spl_x.derivative(1)(t_dense)
    vy = spl_y.derivative(1)(t_dense)
    vitesse = np.sqrt(vx**2 + vy**2)

    ax = spl_x.derivative(2)(t_dense)
    ay = spl_y.derivative(2)(t_dense)
    acceleration = np.sqrt(ax**2 + ay**2)

    return x_dense, y_dense, vitesse, acceleration, t_dense


def trajectoire_quadratique(points_x, points_y, n_points=300):
    """
    Génère une trajectoire lisse par spline quadratique (degré 2).
    Continuité C¹ : position et vitesse continues, mais
    accélération DISCONTINUE aux nœuds.

    Paramètres :
    ------------
    points_x : list - coordonnées x des waypoints
    points_y : list - coordonnées y des waypoints
    n_points : int  - nombre de points pour lisser la courbe

    Retourne :
    ----------
    x_dense, y_dense, vitesse, acceleration, t_dense
    """
    x = np.array(points_x, dtype=float)
    y = np.array(points_y, dtype=float)

    # Paramétrer par la distance cumulée
    t = np.zeros(len(x))
    i = 1
    while i < len(x):
        t[i] = t[i-1] + np.sqrt((x[i]-x[i-1])**2 + (y[i]-y[i-1])**2)
        i = i + 1

    t_dense = np.linspace(t[0], t[-1], n_points)

    # Spline quadratique (degré 2)
    spl_x = make_interp_spline(t, x, k=2)
    spl_y = make_interp_spline(t, y, k=2)

    x_dense = spl_x(t_dense)
    y_dense = spl_y(t_dense)

    # Dérivées
    vx = spl_x.derivative(1)(t_dense)
    vy = spl_y.derivative(1)(t_dense)
    vitesse = np.sqrt(vx**2 + vy**2)

    ax = spl_x.derivative(2)(t_dense)
    ay = spl_y.derivative(2)(t_dense)
    acceleration = np.sqrt(ax**2 + ay**2)

    return x_dense, y_dense, vitesse, acceleration, t_dense


def calculer_longueur(x_dense, y_dense):
    """
    Calcule la longueur totale d'une trajectoire.

    Paramètres :
    ------------
    x_dense : array - coordonnées x de la trajectoire
    y_dense : array - coordonnées y de la trajectoire

    Retourne :
    ----------
    longueur : float
    """
    longueur = 0.0
    i = 1
    while i < len(x_dense):
        dx = x_dense[i] - x_dense[i-1]
        dy = y_dense[i] - y_dense[i-1]
        longueur += np.sqrt(dx**2 + dy**2)
        i = i + 1
    return longueur


# TEST
if __name__ == "__main__":
    px = [0, 2, 4, 6, 8]
    py = [0, 4, 1, 5, 2]

    xc, yc, vc, ac, tc = trajectoire_cubique(px, py)
    print("Spline cubique :")
    print("  Longueur :", round(calculer_longueur(xc, yc), 2))
    print("  Accélération max :", round(max(ac), 2))

    xq, yq, vq, aq, tq = trajectoire_quadratique(px, py)
    print("Spline quadratique :")
    print("  Longueur :", round(calculer_longueur(xq, yq), 2))
    print("  Accélération max :", round(max(aq), 2))