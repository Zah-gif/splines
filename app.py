"""
SplinePath Analytics — Application web de simulation
de trajectoires de drones par splines.
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
from splines import trajectoire_cubique, trajectoire_quadratique, calculer_longueur
from symbolique import equations_quadratiques, equations_cubiques
from telemetrie import positions_drone, detecter_sauts_acceleration

# ── Configuration ──
st.set_page_config(
    page_title="SplinePath Analytics",
    page_icon="🚁",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── CSS ──
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

* { font-family: 'Inter', sans-serif; box-sizing: border-box; }

.stApp { background: #07091a; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0b0f22 0%, #080c1c 100%);
    border-right: 1px solid rgba(0,195,255,0.1);
}
[data-testid="stSidebar"] > div:first-child { padding-top: 1.5rem; }

/* ── Hero ── */
.hero {
    background: linear-gradient(135deg, #0d1b3e 0%, #160828 50%, #0d1b3e 100%);
    border: 1px solid rgba(0,195,255,0.18);
    border-radius: 20px;
    padding: 36px 48px;
    margin-bottom: 28px;
    position: relative;
    overflow: hidden;
}
.hero::before {
    content: "";
    position: absolute; inset: 0;
    background:
        radial-gradient(circle at 70% 30%, rgba(0,195,255,0.08) 0%, transparent 55%),
        radial-gradient(circle at 15% 75%, rgba(123,47,255,0.07) 0%, transparent 45%);
    pointer-events: none;
}
.hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(0,195,255,0.08);
    border: 1px solid rgba(0,195,255,0.25);
    color: #00c3ff;
    padding: 5px 14px;
    border-radius: 100px;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin-bottom: 14px;
}
.hero h1 {
    font-size: 2.8rem;
    font-weight: 800;
    background: linear-gradient(90deg, #00c3ff 0%, #a78bfa 60%, #ffffff 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0 0 10px 0;
    letter-spacing: -0.03em;
    line-height: 1.1;
}
.hero p {
    color: #6b7a99;
    font-size: 0.97rem;
    margin: 0;
    max-width: 620px;
    line-height: 1.6;
}
.hero-stats {
    display: flex;
    gap: 28px;
    margin-top: 22px;
    padding-top: 22px;
    border-top: 1px solid rgba(255,255,255,0.06);
}
.hero-stat-label {
    color: #3d4f6b;
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}
.hero-stat-value {
    color: #c9d1d9;
    font-size: 0.9rem;
    font-weight: 600;
    margin-top: 2px;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    gap: 4px;
    background: rgba(255,255,255,0.025);
    padding: 5px;
    border-radius: 12px;
    border: 1px solid rgba(255,255,255,0.06);
    margin-bottom: 4px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    color: #6b7a99;
    font-weight: 500;
    font-size: 0.88rem;
    padding: 9px 22px;
    transition: color 0.2s;
    border: none !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, rgba(0,195,255,0.15), rgba(123,47,255,0.15)) !important;
    color: #e8eaf6 !important;
    border: 1px solid rgba(0,195,255,0.25) !important;
}
.stTabs [data-baseweb="tab-panel"] { padding-top: 20px; }

/* ── Buttons ── */
.stButton > button {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    color: #8892a4 !important;
    border-radius: 8px !important;
    font-weight: 500 !important;
    font-size: 0.84rem !important;
    transition: all 0.2s !important;
    letter-spacing: 0.01em !important;
}
.stButton > button:hover {
    background: rgba(0,195,255,0.08) !important;
    border-color: rgba(0,195,255,0.35) !important;
    color: #00c3ff !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 16px rgba(0,195,255,0.12) !important;
}

/* ── Metrics ── */
[data-testid="stMetric"] {
    background: rgba(255,255,255,0.025) !important;
    border: 1px solid rgba(255,255,255,0.07) !important;
    border-radius: 14px !important;
    padding: 18px 20px !important;
    transition: border-color 0.2s, background 0.2s;
}
[data-testid="stMetric"]:hover {
    border-color: rgba(0,195,255,0.25) !important;
    background: rgba(0,195,255,0.04) !important;
}
[data-testid="stMetricLabel"] > div {
    color: #3d4f6b !important;
    font-size: 0.72rem !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.08em !important;
}
[data-testid="stMetricValue"] > div {
    color: #e8eaf6 !important;
    font-size: 1.55rem !important;
    font-weight: 700 !important;
}

/* ── Info / Warning / Success ── */
[data-testid="stAlert"] {
    border-radius: 12px !important;
    font-size: 0.88rem !important;
}

/* ── Inputs ── */
[data-testid="stNumberInput"] input,
.stTextInput input {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 8px !important;
    color: #c9d1d9 !important;
    font-size: 0.88rem !important;
}
[data-testid="stNumberInput"] input:focus,
.stTextInput input:focus {
    border-color: rgba(0,195,255,0.4) !important;
    box-shadow: 0 0 0 3px rgba(0,195,255,0.08) !important;
}
[data-testid="stNumberInput"] label,
.stTextInput label {
    color: #3d4f6b !important;
    font-size: 0.75rem !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.07em !important;
}

/* ── Checkbox ── */
.stCheckbox label p { color: #6b7a99 !important; font-size: 0.85rem !important; }
.stCheckbox { margin-bottom: 2px !important; }

/* ── Radio ── */
.stRadio label { font-size: 0.85rem !important; color: #6b7a99 !important; }
.stRadio [data-testid="stMarkdownContainer"] p { font-weight: 500; }

/* ── Divider ── */
hr { border: none !important; border-top: 1px solid rgba(255,255,255,0.06) !important; margin: 20px 0 !important; }

/* ── Waypoint card ── */
.wp-card {
    background: rgba(255,255,255,0.025);
    border: 1px solid rgba(255,255,255,0.06);
    border-left: 3px solid #ffd32a;
    border-radius: 8px;
    padding: 7px 12px;
    margin-bottom: 5px;
    font-size: 0.82rem;
    color: #8892a4;
    font-family: 'JetBrains Mono', 'Consolas', monospace;
    display: flex;
    align-items: center;
    gap: 10px;
}
.wp-num {
    color: #ffd32a;
    font-weight: 700;
    font-size: 0.75rem;
    min-width: 22px;
}
.wp-coords { color: #c9d1d9; }

/* ── Section header ── */
.sec-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin: 4px 0 18px 0;
    padding-bottom: 14px;
    border-bottom: 1px solid rgba(255,255,255,0.06);
}
.sec-icon {
    width: 34px; height: 34px;
    background: linear-gradient(135deg, rgba(0,195,255,0.15), rgba(123,47,255,0.15));
    border: 1px solid rgba(0,195,255,0.25);
    border-radius: 9px;
    display: flex; align-items: center; justify-content: center;
    font-size: 1rem;
}
.sec-title { color: #c9d1d9; font-size: 1rem; font-weight: 700; margin: 0; }
.sec-sub { color: #3d4f6b; font-size: 0.8rem; margin: 2px 0 0 0; }

/* ── Sidebar label ── */
.sidebar-label {
    color: #3d4f6b;
    font-size: 0.68rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    margin: 16px 0 8px 0;
}

/* ── Legend dot ── */
.legend-row {
    display: flex; align-items: center; gap: 10px;
    margin-bottom: 8px; font-size: 0.82rem; color: #6b7a99;
}
.leg-line { width: 22px; height: 2px; border-radius: 2px; flex-shrink: 0; }

/* ── Spline info card ── */
.spline-card {
    border-radius: 12px;
    padding: 16px 18px;
    margin-bottom: 4px;
}
.spline-card-title { font-weight: 700; font-size: 0.88rem; margin-bottom: 5px; }
.spline-card-body { font-size: 0.82rem; color: #6b7a99; line-height: 1.55; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: #07091a; }
::-webkit-scrollbar-thumb { background: rgba(0,195,255,0.15); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: rgba(0,195,255,0.3); }
</style>
""", unsafe_allow_html=True)

# ── Hero Header ──
st.markdown("""
<div class="hero">
    <div class="hero-badge">Analyse Numérique &nbsp;·&nbsp; M1 Génie Informatique &nbsp;·&nbsp; 2026</div>
    <h1>SplinePath Analytics</h1>
    <p>Visualisation interactive des splines quadratiques (C¹) et cubiques (C²) pour la planification de trajectoires de drones — comparez graphiques, équations et physique en temps réel.</p>
    <div class="hero-stats">
        <div>
            <div class="hero-stat-label">Continuité C¹</div>
            <div class="hero-stat-value">Spline Quadratique</div>
        </div>
        <div style="width:1px;background:rgba(255,255,255,0.06);"></div>
        <div>
            <div class="hero-stat-label">Continuité C²</div>
            <div class="hero-stat-value">Spline Cubique</div>
        </div>
        <div style="width:1px;background:rgba(255,255,255,0.06);"></div>
        <div>
            <div class="hero-stat-label">Moteur Symbolique</div>
            <div class="hero-stat-value">SymPy + LaTeX</div>
        </div>
        <div style="width:1px;background:rgba(255,255,255,0.06);"></div>
        <div>
            <div class="hero-stat-label">Simulation</div>
            <div class="hero-stat-value">Plotly Animé</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Sidebar ──
with st.sidebar:
    st.markdown('<div class="sidebar-label">Affichage</div>', unsafe_allow_html=True)
    montrer_quad   = st.checkbox("Spline Quadratique (C¹)", value=True)
    montrer_cub    = st.checkbox("Spline Cubique (C²)", value=True)
    montrer_points = st.checkbox("Waypoints", value=True)

    st.markdown("---")
    st.markdown('<div class="sidebar-label">Légende</div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="margin-top:4px;">
        <div class="legend-row">
            <div class="leg-line" style="background:#ff4757;"></div>
            Quadratique — C¹
        </div>
        <div class="legend-row">
            <div class="leg-line" style="background:#00a8ff;border-top:2px dashed #00a8ff;"></div>
            Cubique — C²
        </div>
        <div class="legend-row">
            <div style="width:10px;height:10px;background:#ffd32a;border-radius:50%;flex-shrink:0;"></div>
            Waypoints de passage
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("""
    <div style="color:#222d42;font-size:0.72rem;text-align:center;padding:4px 0 8px;">
        SplinePath Analytics v1.0<br>Wilfried Vianney — M1 GI
    </div>
    """, unsafe_allow_html=True)

# ── Session state ──
if "waypoints" not in st.session_state:
    st.session_state.waypoints = [(0, 0), (2, 4), (4, 1), (6, 5), (8, 2)]

# ── Palettes Plotly ──
PLOT_BG = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(8,12,28,0.85)",
    font=dict(color="#6b7a99", family="Inter, sans-serif"),
    xaxis=dict(
        gridcolor="rgba(255,255,255,0.04)",
        linecolor="rgba(255,255,255,0.08)",
        tickfont=dict(color="#3d4f6b", size=10),
    ),
    yaxis=dict(
        gridcolor="rgba(255,255,255,0.04)",
        linecolor="rgba(255,255,255,0.08)",
        tickfont=dict(color="#3d4f6b", size=10),
    ),
    legend=dict(
        bgcolor="rgba(7,9,26,0.85)",
        bordercolor="rgba(255,255,255,0.08)",
        borderwidth=1,
        font=dict(color="#6b7a99", size=11),
        x=0.01, y=0.99
    ),
    margin=dict(l=10, r=10, t=54, b=10),
)

# ── Tabs ──
tab1, tab2, tab3 = st.tabs([
    "  Espace de Vol  ",
    "  Équations Mathématiques  ",
    "  Simulation Physique  ",
])

# ════════════════════════════════════════
# TAB 1 — ESPACE DE VOL
# ════════════════════════════════════════
with tab1:
    col_map, col_ctrl = st.columns([3, 1])

    # ── Panneau de contrôle ──
    with col_ctrl:
        st.markdown("""
        <div class="sec-header">
            <div class="sec-icon">📍</div>
            <div>
                <div class="sec-title">Waypoints</div>
                <div class="sec-sub">Points de passage</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        px = st.number_input("Coordonnée X", min_value=0.0, max_value=20.0, value=5.0, step=1.0)
        py = st.number_input("Coordonnée Y", min_value=0.0, max_value=20.0, value=5.0, step=1.0)

        col_add, col_clr = st.columns(2)
        with col_add:
            if st.button("➕ Ajouter", use_container_width=True):
                st.session_state.waypoints.append((px, py))
                st.rerun()
        with col_clr:
            if st.button("🗑 Effacer", use_container_width=True):
                st.session_state.waypoints = []
                st.rerun()

        if st.session_state.waypoints:
            n_wp = len(st.session_state.waypoints)
            st.markdown(f"""
            <div style="color:#3d4f6b;font-size:0.68rem;font-weight:700;
                        text-transform:uppercase;letter-spacing:0.1em;
                        margin:16px 0 8px 0;">
                {n_wp} point{'s' if n_wp > 1 else ''} enregistré{'s' if n_wp > 1 else ''}
            </div>
            """, unsafe_allow_html=True)

            i = 0
            while i < len(st.session_state.waypoints):
                p = st.session_state.waypoints[i]
                ca, cb = st.columns([5, 1])
                with ca:
                    st.markdown(f"""
                    <div class="wp-card">
                        <span class="wp-num">W{i+1}</span>
                        <span class="wp-coords">({p[0]:.1f}, {p[1]:.1f})</span>
                    </div>
                    """, unsafe_allow_html=True)
                with cb:
                    st.markdown("<div style='height:3px'></div>", unsafe_allow_html=True)
                    if st.button("×", key=f"del_{i}", help=f"Supprimer W{i+1}"):
                        st.session_state.waypoints.pop(i)
                        st.rerun()
                i += 1

    # ── Graphique trajectoires ──
    with col_map:
        fig = go.Figure()

        if len(st.session_state.waypoints) >= 2:
            wx = [p[0] for p in st.session_state.waypoints]
            wy = [p[1] for p in st.session_state.waypoints]

            if montrer_quad and len(wx) >= 3:
                xq, yq, vq, aq, tq = trajectoire_quadratique(wx, wy)
                fig.add_trace(go.Scatter(
                    x=xq, y=yq, mode="lines",
                    line=dict(color="#ff4757", width=2.5),
                    name="Quadratique (C¹)"
                ))

            if montrer_cub and len(wx) >= 4:
                xc, yc, vc, ac, tc = trajectoire_cubique(wx, wy)
                fig.add_trace(go.Scatter(
                    x=xc, y=yc, mode="lines",
                    line=dict(color="#00a8ff", width=2.5, dash="dash"),
                    name="Cubique (C²)"
                ))

            if montrer_points:
                fig.add_trace(go.Scatter(
                    x=wx, y=wy,
                    mode="markers+text",
                    marker=dict(
                        color="#ffd32a", size=11, symbol="circle",
                        line=dict(color="rgba(0,0,0,0.6)", width=2)
                    ),
                    text=[f"W{i+1}" for i in range(len(wx))],
                    textposition="top center",
                    textfont=dict(color="#ffd32a", size=10, family="monospace"),
                    name="Waypoints"
                ))

        layout = dict(**PLOT_BG)
        layout["height"] = 540
        layout["xaxis"] = dict(
            **PLOT_BG["xaxis"],
            title=dict(text="X (mètres)", font=dict(color="#3d4f6b", size=11)),
            range=[-1, 21]
        )
        layout["yaxis"] = dict(
            **PLOT_BG["yaxis"],
            title=dict(text="Y (mètres)", font=dict(color="#3d4f6b", size=11)),
            range=[-1, 21], scaleanchor="x", scaleratio=1
        )
        layout["title"] = dict(
            text="Espace de Vol — Trajectoires Calculées",
            font=dict(color="#8892a4", size=13),
            x=0.5, xanchor="center"
        )
        fig.update_layout(**layout)
        st.plotly_chart(fig, use_container_width=True)

    # ── Aide contextuelle ──
    n = len(st.session_state.waypoints)
    if n < 3:
        st.info(f"Ajoutez au moins **3 waypoints** pour tracer la spline quadratique (actuellement {n})")
    elif n < 4:
        st.info("Ajoutez **1 waypoint supplémentaire** pour débloquer la spline cubique et la comparaison complète")

    # ── Statistiques comparatives ──
    if len(st.session_state.waypoints) >= 4:
        wx = [p[0] for p in st.session_state.waypoints]
        wy = [p[1] for p in st.session_state.waypoints]
        xq, yq, vq, aq, tq = trajectoire_quadratique(wx, wy)
        xc, yc, vc, ac, tc = trajectoire_cubique(wx, wy)

        st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
        st.markdown("""
        <div class="sec-header" style="margin-top:8px;">
            <div class="sec-icon">📊</div>
            <div>
                <div class="sec-title">Comparaison des Trajectoires</div>
                <div class="sec-sub">Métriques calculées en temps réel</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        c1, c2, c3, c4, c5 = st.columns(5)
        with c1:
            st.metric("Longueur Quadratique", f"{calculer_longueur(xq, yq):.1f} m")
        with c2:
            st.metric("Longueur Cubique", f"{calculer_longueur(xc, yc):.1f} m")
        with c3:
            st.metric("Accél. max — Quad.", f"{max(aq):.2f}")
        with c4:
            st.metric("Accél. max — Cub.", f"{max(ac):.2f}")
        with c5:
            st.metric("Waypoints", str(len(wx)))

# ════════════════════════════════════════
# TAB 2 — ÉQUATIONS SYMBOLIQUES
# ════════════════════════════════════════
with tab2:
    if len(st.session_state.waypoints) < 4:
        st.info("Revenez dans **Espace de Vol** et ajoutez au moins **4 waypoints** pour afficher les équations symboliques.")
    else:
        wx = [p[0] for p in st.session_state.waypoints]
        wy = [p[1] for p in st.session_state.waypoints]

        st.markdown("""
        <div class="sec-header">
            <div class="sec-icon">📐</div>
            <div>
                <div class="sec-title">Équations Mathématiques Exactes</div>
                <div class="sec-sub">Calculées symboliquement avec SymPy — un morceau par intervalle entre waypoints</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        col_q, col_c = st.columns(2)

        with col_q:
            st.markdown("""
            <div style="background:rgba(255,71,87,0.05);border:1px solid rgba(255,71,87,0.18);
                        border-radius:12px;padding:16px 20px;margin-bottom:18px;">
                <div style="color:#ff4757;font-weight:700;font-size:0.88rem;letter-spacing:0.03em;">
                    Spline Quadratique
                </div>
                <div style="color:#3d4f6b;font-size:0.78rem;margin-top:4px;">
                    Degré 2 — Continuité C¹ (position + vitesse)
                </div>
            </div>
            """, unsafe_allow_html=True)
            eqs_q = equations_quadratiques(wx, wy)
            for i, eq in enumerate(eqs_q):
                st.markdown(f"<div style='color:#3d4f6b;font-size:0.78rem;margin-top:14px;margin-bottom:2px;'>Sur {eq['intervalle']} :</div>", unsafe_allow_html=True)
                st.latex(f"S_{{{i}}}(x) = {eq['latex']}")

        with col_c:
            st.markdown("""
            <div style="background:rgba(0,168,255,0.05);border:1px solid rgba(0,168,255,0.18);
                        border-radius:12px;padding:16px 20px;margin-bottom:18px;">
                <div style="color:#00a8ff;font-weight:700;font-size:0.88rem;letter-spacing:0.03em;">
                    Spline Cubique
                </div>
                <div style="color:#3d4f6b;font-size:0.78rem;margin-top:4px;">
                    Degré 3 — Continuité C² (position + vitesse + accélération)
                </div>
            </div>
            """, unsafe_allow_html=True)
            eqs_c = equations_cubiques(wx, wy)
            for i, eq in enumerate(eqs_c):
                st.markdown(f"<div style='color:#3d4f6b;font-size:0.78rem;margin-top:14px;margin-bottom:2px;'>Sur {eq['intervalle']} :</div>", unsafe_allow_html=True)
                st.latex(f"S_{{{i}}}(x) = {eq['latex']}")

# ════════════════════════════════════════
# TAB 3 — SIMULATION PHYSIQUE
# ════════════════════════════════════════
with tab3:
    if len(st.session_state.waypoints) < 4:
        st.info("Revenez dans **Espace de Vol** et ajoutez au moins **4 waypoints** pour lancer la simulation.")
    else:
        wx = [p[0] for p in st.session_state.waypoints]
        wy = [p[1] for p in st.session_state.waypoints]

        st.markdown("""
        <div class="sec-header">
            <div class="sec-icon">🚁</div>
            <div>
                <div class="sec-title">Laboratoire de Simulation Physique</div>
                <div class="sec-sub">Observez la télémétrie du drone — l'accélération révèle la différence C¹ vs C²</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        col_sel, col_info = st.columns([1, 2])
        with col_sel:
            spline_sim = st.radio(
                "Trajectoire à simuler",
                ["Quadratique (C¹)", "Cubique (C²)"],
            )
        with col_info:
            if spline_sim == "Quadratique (C¹)":
                st.markdown("""
                <div class="spline-card" style="background:rgba(255,71,87,0.05);
                     border:1px solid rgba(255,71,87,0.18);">
                    <div class="spline-card-title" style="color:#ff4757;">
                        Continuité C¹ — Quadratique
                    </div>
                    <div class="spline-card-body">
                        Position et vitesse continues aux waypoints.<br>
                        L'accélération peut présenter des <strong style="color:#ff4757;">discontinuités brusques</strong>
                        — le drone subirait des secousses moteur à chaque point de passage.
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown("""
                <div class="spline-card" style="background:rgba(0,168,255,0.05);
                     border:1px solid rgba(0,168,255,0.18);">
                    <div class="spline-card-title" style="color:#00a8ff;">
                        Continuité C² — Cubique
                    </div>
                    <div class="spline-card-body">
                        Position, vitesse et accélération toutes continues.<br>
                        Le drone vole <strong style="color:#00a8ff;">parfaitement en douceur</strong>
                        — aucun saut, transitions fluides à chaque waypoint.
                    </div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

        if spline_sim == "Quadratique (C¹)":
            xs, ys, vit, acc, ts = trajectoire_quadratique(wx, wy)
            couleur = "#ff4757"
        else:
            xs, ys, vit, acc, ts = trajectoire_cubique(wx, wy)
            couleur = "#00a8ff"

        # ── Animation Plotly ──
        n_frames = 40
        idx_frames = np.linspace(0, len(xs) - 1, n_frames, dtype=int)

        frames = []
        for k, fi in enumerate(idx_frames):
            frames.append(go.Frame(
                data=[
                    go.Scatter(x=xs, y=ys, mode="lines",
                               line=dict(color=couleur, width=2.5)),
                    go.Scatter(x=wx, y=wy, mode="markers",
                               marker=dict(color="#ffd32a", size=10,
                                           line=dict(color="rgba(0,0,0,0.5)", width=2))),
                    go.Scatter(x=[xs[fi]], y=[ys[fi]],
                               mode="markers+text",
                               marker=dict(color="white", size=20, symbol="circle",
                                           line=dict(color=couleur, width=3)),
                               text=["🚁"], textposition="middle center",
                               textfont=dict(size=16))
                ],
                name=str(k)
            ))

        fig_sim = go.Figure(
            data=[
                go.Scatter(x=xs, y=ys, mode="lines",
                           line=dict(color=couleur, width=2.5), name="Trajectoire"),
                go.Scatter(x=wx, y=wy, mode="markers",
                           marker=dict(color="#ffd32a", size=10,
                                       line=dict(color="rgba(0,0,0,0.5)", width=2)),
                           name="Waypoints"),
                go.Scatter(x=[xs[0]], y=[ys[0]],
                           mode="markers+text",
                           marker=dict(color="white", size=20, symbol="circle",
                                       line=dict(color=couleur, width=3)),
                           text=["🚁"], textposition="middle center",
                           textfont=dict(size=16), name="Drone"),
            ],
            frames=frames
        )

        sim_layout = dict(**PLOT_BG)
        sim_layout["height"] = 460
        sim_layout["xaxis"] = dict(
            **PLOT_BG["xaxis"],
            title=dict(text="X (mètres)", font=dict(color="#3d4f6b", size=11)),
            range=[-1, 21]
        )
        sim_layout["yaxis"] = dict(
            **PLOT_BG["yaxis"],
            title=dict(text="Y (mètres)", font=dict(color="#3d4f6b", size=11)),
            range=[-1, 21], scaleanchor="x", scaleratio=1
        )
        sim_layout["title"] = dict(
            text=f"Vol du Drone — Trajectoire {spline_sim}",
            font=dict(color="#8892a4", size=13),
            x=0.5, xanchor="center"
        )
        sim_layout["updatemenus"] = [{
            "type": "buttons",
            "showactive": False,
            "y": 1.12, "x": 0.5, "xanchor": "center",
            "bgcolor": "rgba(8,12,28,0.9)",
            "bordercolor": "rgba(255,255,255,0.12)",
            "font": {"color": "#c9d1d9", "size": 12},
            "buttons": [
                {
                    "label": "  ▶  Lancer  ",
                    "method": "animate",
                    "args": [None, {
                        "frame": {"duration": 60, "redraw": True},
                        "fromcurrent": True,
                        "transition": {"duration": 30}
                    }]
                },
                {
                    "label": "  ⏸  Pause  ",
                    "method": "animate",
                    "args": [[None], {
                        "frame": {"duration": 0, "redraw": False},
                        "mode": "immediate"
                    }]
                }
            ]
        }]
        fig_sim.update_layout(**sim_layout)
        st.plotly_chart(fig_sim, use_container_width=True)

        # ── Télémétrie ──
        idx = len(xs) - 1

        st.markdown("""
        <div class="sec-header" style="margin-top:8px;">
            <div class="sec-icon">📡</div>
            <div>
                <div class="sec-title">Télémétrie</div>
                <div class="sec-sub">Dérivées première et seconde de la trajectoire</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        col_v, col_a = st.columns(2)

        def make_telem(data, idx, line_color, fill_color, title, ylabel):
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=list(range(len(data))), y=data,
                mode="lines",
                line=dict(color=line_color, width=2),
                fill="tozeroy",
                fillcolor=fill_color,
                name=ylabel
            ))
            fig.add_trace(go.Scatter(
                x=[idx], y=[data[idx]],
                mode="markers",
                marker=dict(color="white", size=9, line=dict(color=line_color, width=2)),
                name="Position"
            ))
            layout = dict(**PLOT_BG)
            layout["height"] = 270
            layout["xaxis"] = dict(
                **PLOT_BG["xaxis"],
                title=dict(text="Position sur la trajectoire", font=dict(color="#3d4f6b", size=10))
            )
            layout["yaxis"] = dict(
                **PLOT_BG["yaxis"],
                title=dict(text=ylabel, font=dict(color="#3d4f6b", size=10))
            )
            layout["title"] = dict(
                text=title,
                font=dict(color="#8892a4", size=12),
                x=0.5, xanchor="center"
            )
            layout["showlegend"] = False
            layout["margin"] = dict(l=10, r=10, t=44, b=10)
            fig.update_layout(**layout)
            return fig

        with col_v:
            st.plotly_chart(
                make_telem(vit, idx, "#2ed573", "rgba(46,213,115,0.07)",
                           "Vitesse — Dérivée Première", "Vitesse"),
                use_container_width=True
            )
        with col_a:
            st.plotly_chart(
                make_telem(acc, idx, "#ff4757", "rgba(255,71,87,0.07)",
                           "Accélération — Dérivée Seconde", "Accélération"),
                use_container_width=True
            )

        # ── Analyse ──
        st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
        if spline_sim == "Quadratique (C¹)":
            st.warning(
                "**Spline Quadratique (C¹) :** Le graphe d'accélération présente des **sauts brusques aux waypoints** "
                "(discontinuités C¹). En conditions réelles, cela provoquerait des **secousses moteur** "
                "à chaque point de passage et une usure prématurée des composants."
            )
        else:
            st.success(
                "**Spline Cubique (C²) :** L'accélération est **parfaitement continue** tout au long de la trajectoire — "
                "aucun saut, aucune secousse. Le drone maintient des transitions fluides à chaque waypoint, "
                "idéal pour les missions de précision."
            )
