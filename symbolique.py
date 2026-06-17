"""
Module de calcul symbolique pour SplinePath Analytics.
Utilise SymPy pour extraire les équations exactes
de chaque morceau de spline et les afficher en LaTeX.
"""
import numpy as np
import sympy as sp


def equations_cubiques(points_x, points_y):
    """
    Calcule les équations symboliques de la spline cubique naturelle
    pour chaque intervalle entre deux waypoints.
    Continuité C² (dérivée seconde continue).

    Paramètres :
    ------------
    points_x : list - coordonnées x des waypoints
    points_y : list - coordonnées y des waypoints

    Retourne :
    ----------
    equations : list de dict avec intervalle et formule LaTeX
    """
    x = sp.Symbol('x')
    n = len(points_x)
    xs = np.array(points_x, dtype=float)
    ys = np.array(points_y, dtype=float)

    # Pas entre chaque nœud
    h = np.diff(xs)

    # Système tridiagonal pour les dérivées secondes M aux nœuds
    A = np.zeros((n, n))
    rhs = np.zeros(n)

    # Conditions naturelles : M[0] = M[n-1] = 0
    A[0, 0] = 1
    A[n-1, n-1] = 1

    i = 1
    while i < n - 1:
        A[i, i-1] = h[i-1]
        A[i, i]   = 2 * (h[i-1] + h[i])
        A[i, i+1] = h[i]
        rhs[i] = 6 * ((ys[i+1]-ys[i])/h[i] - (ys[i]-ys[i-1])/h[i-1])
        i = i + 1

    M = np.linalg.solve(A, rhs)

    # Construction de chaque morceau cubique
    equations = []
    i = 0
    while i < n - 1:
        x0, x1 = xs[i], xs[i+1]
        y0, y1 = ys[i], ys[i+1]
        hi = h[i]

        terme1 = M[i]   / (6*hi) * (x1 - x)**3
        terme2 = M[i+1] / (6*hi) * (x - x0)**3
        terme3 = (y0/hi - M[i]*hi/6)   * (x1 - x)
        terme4 = (y1/hi - M[i+1]*hi/6) * (x - x0)

        poly = sp.expand(terme1 + terme2 + terme3 + terme4)
        poly = poly.evalf(4)  # arrondir les coefficients

        equations.append({
            "intervalle": f"[{x0:.1f}, {x1:.1f}]",
            "latex": sp.latex(poly)
        })
        i = i + 1

    return equations


def equations_quadratiques(points_x, points_y):
    """
    Calcule les équations symboliques de la spline quadratique
    pour chaque intervalle entre deux waypoints.
    Continuité C¹ (dérivée première continue).

    Paramètres :
    ------------
    points_x : list - coordonnées x des waypoints
    points_y : list - coordonnées y des waypoints

    Retourne :
    ----------
    equations : list de dict avec intervalle et formule LaTeX
    """
    x = sp.Symbol('x')
    n = len(points_x)
    equations = []

    # Calcul des dérivées zi par récurrence (spline quadratique)
    z = [0]  # z0 = 0
    i = 0
    while i < n - 1:
        zi1 = 2*(points_y[i+1]-points_y[i])/(points_x[i+1]-points_x[i]) - z[i]
        z.append(zi1)
        i = i + 1

    # Construction de chaque morceau
    i = 0
    while i < n - 1:
        x0, x1 = points_x[i], points_x[i+1]
        y0 = points_y[i]
        zi, zi1 = z[i], z[i+1]

        # Si(x) = (zi+1 - zi)/(2(x1-x0)) (x-x0)² + zi(x-x0) + y0
        coef = (zi1 - zi) / (2 * (x1 - x0))
        poly = sp.expand(coef * (x - x0)**2 + zi * (x - x0) + y0)

        equations.append({
            "intervalle": f"[{x0:.1f}, {x1:.1f}]",
            "latex": sp.latex(sp.nsimplify(poly, rational=False))
        })
        i = i + 1

    return equations


# TEST
if __name__ == "__main__":
    px = [0, 2, 4, 6]
    py = [0, 4, 1, 5]

    print("=== Équations Quadratiques ===")
    for eq in equations_quadratiques(px, py):
        print(f"Intervalle {eq['intervalle']} : {eq['latex']}")

    print("\n=== Équations Cubiques ===")
    for eq in equations_cubiques(px, py):
        print(f"Intervalle {eq['intervalle']} : {eq['latex']}")