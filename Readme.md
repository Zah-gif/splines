# 🚁 SplinePath Analytics

Application web interactive d'interpolation et de simulation de trajectoires de drones par splines quadratiques et cubiques.

---

## 📋 Description

SplinePath Analytics permet de comparer **graphiquement, mathématiquement et physiquement** les splines quadratiques et cubiques à partir de points de passage (waypoints) définis par l'utilisateur.

L'objectif pédagogique central est de démontrer visuellement la différence entre :
- **Spline quadratique** → continuité **C¹** (position et vitesse continues)
- **Spline cubique** → continuité **C²** (position, vitesse ET accélération continues)

Cette différence est illustrée par la simulation d'un drone qui se déplace le long de la trajectoire, avec affichage en temps réel de sa vitesse et de son accélération.

---

## 🎯 Le concept clé

> Sur la spline **quadratique**, l'accélération fait des **sauts brusques** aux waypoints (le drone subirait des secousses).
> Sur la spline **cubique**, l'accélération est **continue** (le drone vole en douceur).

C'est l'illustration concrète des notions de continuité C¹ et C² vues en analyse numérique.

---

## 🗂️ Structure du Projet

```
SplinePath/
│
├── app.py            → Interface web Streamlit principale
├── splines.py        → Calcul des trajectoires + dérivées (vitesse, accélération)
├── symbolique.py     → Équations symboliques exactes (SymPy) + LaTeX
├── telemetrie.py     → Positions du drone + détection des sauts d'accélération
└── README.md         → Documentation
```

---

## ⚙️ Installation

### Prérequis
- Python 3.8+
- pip

### Installer les dépendances

```bash
pip install streamlit numpy scipy sympy plotly pandas
```

---

## 🚀 Lancer l'application

```bash
streamlit run app.py
```

L'application s'ouvre dans le navigateur à l'adresse **http://localhost:8501**

---

## 📊 Fonctionnalités

### 1. 📍 Espace de Vol Interactif
- Saisie de waypoints (points de passage) via coordonnées X, Y
- Ajout et suppression de points
- Affichage simultané des deux trajectoires (quadratique en rouge, cubique en bleu)

### 2. 📊 Comparaison des Trajectoires
- Longueur de chaque trajectoire
- Accélération maximale de chaque spline
- Nombre de waypoints

### 3. 📐 Équations Mathématiques (SymPy)
- Formules exactes de chaque morceau de spline
- Affichage en notation LaTeX
- Spline quadratique (degré 2) et cubique (degré 3) côte à côte

### 4. 🚁 Laboratoire de Simulation Physique
- Animation du drone le long de la trajectoire choisie
- Bouton de lecture / pause
- Télémétrie en direct : graphiques de vitesse et d'accélération
- Analyse de la continuité C¹ vs C²

---

## 🔬 Fondements Mathématiques

### Spline Quadratique (degré 2, continuité C¹)

Chaque morceau :
```
Si(x) = (zi+1 - zi)/(2(xi+1 - xi)) (x - xi)² + zi(x - xi) + yi
```

Récurrence des dérivées :
```
zi+1 = 2(yi+1 - yi)/(xi+1 - xi) - zi
```

### Spline Cubique (degré 3, continuité C²)

Chaque morceau :
```
Si(x) = ai(x - xi)³ + bi(x - xi)² + ci(x - xi) + di
```

Les coefficients sont obtenus par résolution d'un système tridiagonal garantissant la continuité de la dérivée seconde aux nœuds (spline cubique naturelle).

### Analyse physique
- **Dérivée première** = vitesse du drone
- **Dérivée seconde** = accélération du drone

---

## 🛠️ Technologies Utilisées

| Bibliothèque | Rôle |
|---|---|
| **Streamlit** | Interface web interactive |
| **NumPy** | Calculs numériques et matriciels |
| **SciPy** | Interpolation par splines (make_interp_spline) |
| **SymPy** | Calcul symbolique des équations |
| **Plotly** | Graphiques interactifs et animation |

---

## 📚 Contexte Académique

Projet réalisé dans le cadre du cours d'**Analyse Numérique**
Master 1 — Génie Informatique
Juin 2026

---

## 👤 Auteur

Wilfried Vianney — M1 Génie Informatique