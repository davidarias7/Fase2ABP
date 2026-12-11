import io
import os
import tempfile
import numpy as np
import base64
import re
import unicodedata
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import streamlit as st
try:
    import streamlit.components.v1 as components
except Exception:
    components = None
from FASE2 import analizar_cercha, TOL

st.set_page_config(
    page_title="Ingeniería Civil · UCACUE — Vigas y Cerchas",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

if "modulo_activo" not in st.session_state:
    st.session_state.modulo_activo = "Fase 2: Cálculo de cerchas"

if "vista_cercha" not in st.session_state:
    st.session_state.vista_cercha = "Todo"

SVG_CATEDRAL = """
<svg viewBox="0 0 220 155" width="100%" height="120" xmlns="http://www.w3.org/2000/svg" fill="none" stroke="#E5E7EB" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
  <path d="M24 145 L24 56 L36 32 L48 56 L48 145 Z"/>
  <path d="M28 56 L44 56 M28 76 L44 76 M28 96 L44 96"/>
  <path d="M31 145 L31 116 A5 5 0 0 1 41 116 L41 145"/>
  <path d="M56 145 L56 88 A54 54 0 0 1 164 88 L164 145"/>
  <path d="M74 145 L74 96 A36 36 0 0 1 146 96 L146 145"/>
  <path d="M98 34 L122 34 M110 20 L110 48"/>
  <path d="M92 52 A18 18 0 0 1 128 52 L128 62 L92 62 Z"/>
  <path d="M64 145 L64 118 A8 8 0 0 1 80 118 L80 145"/>
  <path d="M88 145 L88 118 A8 8 0 0 1 104 118 L104 145"/>
  <path d="M116 145 L116 118 A8 8 0 0 1 132 118 L132 145"/>
  <path d="M140 145 L140 118 A8 8 0 0 1 156 118 L156 145"/>
  <path d="M172 145 L172 56 L184 32 L196 56 L196 145 Z"/>
  <path d="M176 56 L192 56 M176 76 L192 76 M176 96 L192 96"/>
  <path d="M179 145 L179 116 A5 5 0 0 1 189 116 L189 145"/>
  <line x1="12" y1="145" x2="208" y2="145" stroke-width="2"/>
</svg>
"""

SVG_CERCHA_ICON = """
<svg viewBox="0 0 80 54" width="64" height="44" xmlns="http://www.w3.org/2000/svg" fill="none" stroke="#FFFFFF" stroke-width="2.4" stroke-linejoin="round">
  <polygon points="8,42 40,10 72,42"/>
  <line x1="24" y1="26" x2="24" y2="42"/>
  <line x1="40" y1="10" x2="40" y2="42"/>
  <line x1="56" y1="26" x2="56" y2="42"/>
  <line x1="24" y1="26" x2="40" y2="42"/>
  <line x1="56" y1="26" x2="40" y2="42"/>
  <polygon points="8,42 3,50 13,50" fill="#FFFFFF" fill-opacity="0.25"/>
  <polygon points="72,42 67,50 77,50" fill="#FFFFFF" fill-opacity="0.25"/>
</svg>
"""

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, .stApp, [data-testid="stAppViewContainer"] {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        background-color: #F4F5F7 !important;
        color: #1E1E1E !important;
    }

    [data-testid="stHeader"] {
        background-color: #FFFFFF !important;
        border-bottom: 1px solid #E5E7EB !important;
    }

    .block-container {
        padding-top: 0.9rem !important;
        padding-bottom: 2rem !important;
        max-width: 98% !important;
    }

    [data-testid="stSidebar"] {
        background-color: #181B20 !important;
        border-right: 1px solid #2A2F3A !important;
        min-width: 250px !important;
        max-width: 275px !important;
    }
    [data-testid="stSidebar"] * {
        color: #E5E7EB !important;
    }

    .ucacue-brand {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 2px 2px 12px 2px;
        border-bottom: 1px solid #2A2F3A;
        margin-bottom: 10px;
    }
    .ucacue-mark {
        background: linear-gradient(135deg, #E53935, #991B1B);
        color: #FFFFFF !important;
        font-weight: 800;
        font-size: 1.05rem;
        padding: 7px 10px;
        border-radius: 10px;
    }
    .ucacue-title {
        font-size: 0.84rem;
        font-weight: 700;
        line-height: 1.2;
        color: #FFFFFF !important;
    }

    .sidebar-label {
        font-size: 0.74rem;
        font-weight: 700;
        color: #9CA3AF !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin: 10px 0 5px 4px;
    }

    [data-testid="stSidebar"] .stButton button {
        width: 100%;
        text-align: left !important;
        justify-content: flex-start !important;
        background-color: #20252E !important;
        color: #F3F4F6 !important;
        border: 1px solid #2E3542 !important;
        border-radius: 7px !important;
        padding: 0.44rem 0.7rem !important;
        font-weight: 600 !important;
        font-size: 0.84rem !important;
        margin-bottom: 4px;
    }
    [data-testid="stSidebar"] .stButton button:hover {
        background-color: #B91C1C !important;
        border-color: #EF4444 !important;
        color: #FFFFFF !important;
    }

    [data-testid="stFileUploaderDropzone"] {
        background-color: #222732 !important;
        border: 1px dashed #EF4444 !important;
        color: #F3F4F6 !important;
    }
    [data-testid="stFileUploaderDropzone"] button {
        background-color: #DC2626 !important;
        color: #FFFFFF !important;
        border: none !important;
    }

    .sidebar-footer-motto {
        text-align: center;
        font-style: italic;
        color: #E5E7EB !important;
        font-size: 0.86rem;
        margin-top: 4px;
        line-height: 1.3;
    }

    .top-utility-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 10px;
        padding: 0.42rem 0.9rem;
        margin-bottom: 0.8rem;
        box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
    }
    .top-pill-left {
        display: flex;
        align-items: center;
        gap: 8px;
        background-color: #F9FAFB;
        border: 1px solid #E5E7EB;
        padding: 0.25rem 0.7rem;
        border-radius: 8px;
        font-size: 0.82rem;
        font-weight: 600;
        color: #1F2937;
    }
    .top-pill-dot {
        color: #DC2626;
        font-weight: 800;
    }
    .top-right-group {
        display: flex;
        align-items: center;
        gap: 12px;
        font-size: 0.8rem;
        color: #374151;
    }
    .status-ready {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        color: #059669;
        font-weight: 600;
    }
    .status-dot {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background-color: #10B981;
        display: inline-block;
    }
    .avatar-d {
        width: 28px;
        height: 28px;
        border-radius: 50%;
        background: linear-gradient(135deg, #E53935, #991B1B);
        color: #FFFFFF;
        font-weight: 800;
        font-size: 0.82rem;
        display: inline-flex;
        align-items: center;
        justify-content: center;
    }

    .hero-cercha {
        background:
            radial-gradient(circle at 88% 35%, rgba(255, 255, 255, 0.12) 0%, transparent 45%),
            linear-gradient(95deg, #A91D22 0%, #C62828 50%, #8E161A 100%);
        border: 1px solid #B71C1C;
        border-radius: 12px;
        padding: 1.1rem 1.45rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 0.8rem;
        box-shadow: 0 6px 18px rgba(169, 29, 34, 0.22);
    }
    .hero-left {
        display: flex;
        align-items: center;
        gap: 1rem;
    }
    .hero-icon-box {
        background-color: rgba(127, 29, 29, 0.55);
        border: 1px solid rgba(255, 255, 255, 0.28);
        border-radius: 10px;
        padding: 0.45rem 0.65rem;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .hero-cercha h1 {
        margin: 0 !important;
        font-size: 1.45rem !important;
        font-weight: 800 !important;
        color: #FFFFFF !important;
    }
    .hero-cercha p {
        margin: 0.2rem 0 0 0 !important;
        font-size: 0.85rem !important;
        color: #FEE2E2 !important;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #FFFFFF !important;
        padding: 6px 8px !important;
        border-radius: 10px !important;
        border: 1px solid #E5E7EB !important;
        margin-bottom: 0.85rem !important;
    }
    .stTabs [data-baseweb="tab"],
    .stTabs [data-baseweb="tab"] button,
    .stTabs [data-baseweb="tab"] p,
    .stTabs [data-baseweb="tab"] span,
    .stTabs [data-baseweb="tab"] div {
        background-color: #F3F4F6 !important;
        color: #111827 !important;
        opacity: 1 !important;
    }
    .stTabs [data-baseweb="tab"] {
        border: 1px solid #D1D5DB !important;
        border-radius: 7px !important;
        font-weight: 700 !important;
        font-size: 0.84rem !important;
        padding: 7px 14px !important;
    }
    .stTabs [data-baseweb="tab"][aria-selected="true"],
    .stTabs [data-baseweb="tab"][aria-selected="true"] button,
    .stTabs [data-baseweb="tab"][aria-selected="true"] p,
    .stTabs [data-baseweb="tab"][aria-selected="true"] span,
    .stTabs [data-baseweb="tab"][aria-selected="true"] div {
        background-color: #C62828 !important;
        color: #FFFFFF !important;
        opacity: 1 !important;
    }
    .stTabs [data-baseweb="tab"][aria-selected="true"] {
        border-color: #991B1B !important;
    }

    .sec-heading {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 1.05rem;
        font-weight: 700;
        color: #111827;
        border-left: 4px solid #C62828;
        padding-left: 8px;
        margin: 0.35rem 0 0.75rem 0;
    }

    .eq-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 12px;
        margin-bottom: 0.85rem;
    }
    @media (max-width: 1100px) {
        .eq-grid { grid-template-columns: repeat(2, 1fr); }
    }
    .eq-card {
        border-radius: 10px;
        padding: 0.9rem 1rem;
        border: 1px solid #E5E7EB;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
    }
    .eq-card-1 { background: linear-gradient(135deg, #FFF5F5 0%, #FFE4E6 100%); border-color: #FECDD3; }
    .eq-card-2 { background: linear-gradient(135deg, #F0F9FF 0%, #E0F2FE 100%); border-color: #BAE6FD; }
    .eq-card-3 { background: linear-gradient(135deg, #F5F3FF 0%, #EDE9FE 100%); border-color: #DDD6FE; }
    .eq-card-4 { background: linear-gradient(135deg, #FFFBEB 0%, #FEF3C7 100%); border-color: #FDE68A; }

    .eq-card-top {
        display: flex;
        align-items: center;
        gap: 7px;
        font-size: 0.78rem;
        font-weight: 700;
        color: #374151;
        margin-bottom: 0.4rem;
    }
    .eq-card-val {
        font-size: 1.42rem;
        font-weight: 800;
        color: #111827;
        margin-bottom: 0.45rem;
    }
    .eq-card-foot {
        font-size: 0.75rem;
        font-weight: 700;
        color: #059669;
    }

    .eq-verified-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background-color: #ECFDF5;
        border: 1px solid #A7F3D0;
        border-radius: 10px;
        padding: 0.7rem 1.05rem;
        margin-bottom: 0.85rem;
        color: #065F46;
        font-size: 0.86rem;
        font-weight: 600;
    }
    .eq-tol-badge {
        background-color: #D1FAE5;
        border: 1px solid #6EE7B7;
        color: #065F46;
        padding: 0.18rem 0.6rem;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 700;
    }

    .topo-grid {
        display: grid;
        grid-template-columns: repeat(5, 1fr);
        gap: 12px;
        margin-bottom: 0.9rem;
    }
    @media (max-width: 1100px) {
        .topo-grid { grid-template-columns: repeat(2, 1fr); }
    }
    .topo-card {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 10px;
        padding: 0.8rem 0.95rem;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.03);
    }
    .topo-card-label {
        display: flex;
        align-items: center;
        gap: 6px;
        font-size: 0.76rem;
        font-weight: 700;
        color: #4B5563;
        margin-bottom: 0.3rem;
    }
    .topo-icon {
        color: #C62828;
        font-weight: 800;
    }
    .topo-card-val {
        font-size: 1.5rem;
        font-weight: 800;
        color: #C62828;
        line-height: 1.15;
    }

    .tabla-clara-wrap {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 10px;
        padding: 0.85rem 1rem;
        margin-bottom: 0.9rem;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.03);
    }
    .tabla-clara-wrap h4 {
        margin: 0 0 0.65rem 0;
        font-size: 0.95rem;
        font-weight: 700;
        color: #991B1B;
    }
    table.tbl-cercha {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.84rem;
        color: #1F2937;
        background-color: #FFFFFF;
    }
    table.tbl-cercha thead th {
        background-color: #FEE2E2;
        color: #7F1D1D;
        font-weight: 700;
        text-align: left;
        padding: 0.55rem 0.75rem;
        border-bottom: 2px solid #FCA5A5;
    }
    table.tbl-cercha tbody td {
        padding: 0.5rem 0.75rem;
        border-bottom: 1px solid #F3F4F6;
        color: #1F2937;
        background-color: #FFFFFF;
    }
    table.tbl-cercha tbody tr:nth-child(even) td {
        background-color: #FFF9F9;
    }
    .badge-trac {
        background-color: #DBEAFE;
        color: #1E40AF;
        padding: 2px 8px;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.74rem;
    }
    .badge-comp {
        background-color: #FEE2E2;
        color: #991B1B;
        padding: 2px 8px;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.74rem;
    }
    .badge-cero {
        background-color: #F3F4F6;
        color: #374151;
        padding: 2px 8px;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.74rem;
    }

    .grafico-compacto-box {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-top: 3px solid #C62828;
        border-radius: 10px;
        padding: 0.85rem 1.05rem;
        margin-top: 0.6rem;
        margin-bottom: 0.9rem;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.05);
    }
    .grafico-meta-bar {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        background-color: #FFF9F9;
        border: 1px solid #FECDD3;
        border-radius: 8px;
        padding: 0.45rem 0.75rem;
        margin-bottom: 0.65rem;
        font-size: 0.78rem;
        color: #374151;
        font-weight: 600;
    }

    .dictamen-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background-color: #ECFDF5;
        border: 1px solid #6EE7B7;
        border-radius: 10px;
        padding: 0.68rem 1.05rem;
        color: #064E3B;
        font-size: 0.85rem;
        font-weight: 700;
    }
    .dictamen-pill {
        background-color: #10B981;
        color: #FFFFFF;
        padding: 0.15rem 0.55rem;
        border-radius: 6px;
        font-weight: 800;
        font-size: 0.76rem;
        margin: 0 6px;
    }

    .stDownloadButton button {
        background-color: #C62828 !important;
        color: #FFFFFF !important;
        border: 1px solid #991B1B !important;
        font-weight: 700 !important;
        border-radius: 8px !important;
    }
    .stDownloadButton button:hover {
        background-color: #991B1B !important;
    }
[data-testid="stMetricLabel"] p,
[data-testid="stMetricLabel"] label {
    color: #374151 !important;
    font-weight: 700 !important;
}
[data-testid="stMetricValue"] div {
    color: #111827 !important;
    font-weight: 800 !important;
}

    .tabla-scroll {
        max-height: 480px;
        overflow: auto;
    }
    table.tbl-cercha thead th {
        position: sticky;
        top: 0;
        z-index: 1;
        white-space: nowrap;
    }
    table.tbl-cercha tbody td {
        white-space: nowrap;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================================
#  UTILIDADES GENERALES
# ============================================================================
DPI_CERCHA = 110


def _cero(v, tol=1e-9):
    """Evita mostrar '-0.00' por errores de redondeo."""
    v = float(v)
    return 0.0 if abs(v) < tol else v


def _sin_tildes(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


# ---- cajas orientadas (OBB) para detectar choques entre etiquetas ----------
def _obb(cx, cy, w, h, ang_deg=0.0):
    a = np.radians(ang_deg)
    c, s = float(np.cos(a)), float(np.sin(a))
    return (float(cx), float(cy), w / 2.0, h / 2.0, c, s, float(np.hypot(w, h)) / 2.0)


def _obb_cruza(a, b):
    ax_, ay_, aw, ah, ac, as_, ar = a
    bx_, by_, bw, bh, bc, bs, br = b
    dx, dy = bx_ - ax_, by_ - ay_
    if dx * dx + dy * dy > (ar + br) ** 2:
        return False
    for (c, s) in ((ac, as_), (-as_, ac), (bc, bs), (-bs, bc)):
        ra = aw * abs(ac * c + as_ * s) + ah * abs(-as_ * c + ac * s)
        rb = bw * abs(bc * c + bs * s) + bh * abs(-bs * c + bc * s)
        if abs(dx * c + dy * s) > ra + rb:
            return False
    return True


def _puntos_en_obb(P, o, margen=0.0):
    cx, cy, hw, hh, c, s, _ = o
    dx = P[:, 0] - cx
    dy = P[:, 1] - cy
    lx = dx * c + dy * s
    ly = -dx * s + dy * c
    return (np.abs(lx) <= hw + margen) & (np.abs(ly) <= hh + margen)


# ============================================================================
#  DIBUJO DE LA CERCHA (tamaño adaptativo para cualquier número de nudos)
# ============================================================================
def dibujar_cercha(nodos_raw, fuerzas, reacciones, mostrar_esfuerzos=True,
                   mostrar_reacciones=True, modo_etiqueta="fuerza"):
    """
    Dibuja la cercha con un tamaño de figura que crece según la cantidad de
    nudos/barras, de modo que las etiquetas nunca queden amontonadas.
    modo_etiqueta: 'id' | 'fuerza' | 'completa'
    Devuelve (fig, ancho_pulgadas, alto_pulgadas).
    """
    nodos = np.array(nodos_raw, dtype=float)
    idx = {int(n[0]): i for i, n in enumerate(nodos)}
    xs, ys = nodos[:, 1], nodos[:, 2]
    cxs, cys = nodos[:, 3], nodos[:, 4]
    ap = nodos[:, 5:7].astype(int)
    nn = len(nodos)

    FS_BARRA, FS_CARGA, FS_NODO, FS_APOYO = 8.5, 8.5, 10.5, 8.2

    # ---------------- barras y textos ----------------
    barras = []
    for k, f in enumerate(fuerzas):
        i1, i2 = idx[int(f["n1"])], idx[int(f["n2"])]
        val = _cero(f["fuerza_kN"], 5e-5)
        est = f["estado"]
        if mostrar_esfuerzos:
            if est == "COMPRESIÓN":
                color, borde, fondo, et = "#C62828", "#C62828", "#FFF5F5", "C"
            elif est == "TRACCIÓN":
                color, borde, fondo, et = "#1565C0", "#1565C0", "#EFF6FF", "T"
            else:
                color, borde, fondo, et = "#4B5563", "#6B7280", "#F9FAFB", "0"
            if modo_etiqueta == "id":
                texto = f"B{f['barra']}"
            elif modo_etiqueta == "completa":
                texto = f"B{f['barra']}: {val:+.2f} kN ({et})"
            else:
                texto = f"B{f['barra']}: {val:+.2f}"
        else:
            color, borde, fondo = "#991B1B", "#991B1B", "#FFFFFF"
            texto = f"B{f['barra']}"
        L = float(np.hypot(xs[i2] - xs[i1], ys[i2] - ys[i1]))
        barras.append(dict(k=k, i1=i1, i2=i2, L=L, texto=texto,
                           color=color, borde=borde, fondo=fondo))

    # ---------------- tamaño de la figura ----------------
    L_FLECHA, L_REACC, H_AP, W_AP = 0.95, 0.90, 0.36, 0.42      # pulgadas
    ext = np.full((nn, 4), 0.40)                                  # arriba, abajo, izq, der
    reac_en = {idx[int(r["nudo"])] for r in (reacciones or []) if abs(r["valor_kN"]) > TOL}
    for i in range(nn):
        if cys[i] < -TOL:
            ext[i, 0] = max(ext[i, 0], L_FLECHA + 0.45)
        elif cys[i] > TOL:
            ext[i, 1] = max(ext[i, 1], L_FLECHA + 0.45)
        if cxs[i] > TOL:
            ext[i, 2] = max(ext[i, 2], L_FLECHA + 0.60)
        elif cxs[i] < -TOL:
            ext[i, 3] = max(ext[i, 3], L_FLECHA + 0.60)
        if ap[i].any():
            prof = H_AP + 0.30 + ((L_REACC + 0.45) if (mostrar_reacciones and i in reac_en) else 0.0)
            ext[i, 1] = max(ext[i, 1], prof)
            ext[i, 3] = max(ext[i, 3], 1.30)
            if ap[i, 0] and not ap[i, 1]:
                ext[i, 2] = max(ext[i, 2], H_AP + L_REACC + 0.7)

    longs = np.array([b["L"] for b in barras if b["L"] > 1e-9])
    L_ref = float(np.percentile(longs, 25)) if len(longs) else 1.0
    n_ch = max((len(b["texto"]) for b in barras), default=4)
    label_in = n_ch * 0.078 + 0.16
    ipu = label_in / max(L_ref, 1e-6)                    # pulgadas por unidad de longitud
    for signo in (1, -1):                                # etiquetas de cargas no deben chocar
        xs_c = np.sort(xs[(cys * signo) > TOL])
        if len(xs_c) > 1:
            d = np.diff(xs_c)
            d = d[d > 1e-9]
            if len(d):
                ipu = max(ipu, 0.95 / float(d.min()))

    ML, MR, MT, MB = 0.85, 0.25, 0.75, 0.70
    span_x = max(float(xs.max() - xs.min()), 1e-9)

    def limites(ipu_):
        u_ = 1.0 / ipu_
        return ((xs - ext[:, 2] * u_).min(), (xs + ext[:, 3] * u_).max(),
                (ys - ext[:, 1] * u_).min(), (ys + ext[:, 0] * u_).max())

    for _ in range(4):
        x0, x1, y0, y1 = limites(ipu)
        plot_w = ipu * (x1 - x0)
        W = plot_w + ML + MR
        if W < 11.0 or W > 50.0:
            objetivo = (11.0 if W < 11.0 else 50.0) - ML - MR
            pads = plot_w - ipu * span_x
            nuevo = (objetivo - pads) / span_x
            if nuevo > 0:
                ipu = nuevo
    xmin, xmax, ymin, ymax = limites(ipu)
    u = 1.0 / ipu
    figw = ipu * (xmax - xmin) + ML + MR
    figh = ipu * (ymax - ymin) + MT + MB

    fig = plt.figure(figsize=(figw, figh), dpi=DPI_CERCHA)
    fig.patch.set_facecolor("#FFFFFF")
    ax = fig.add_axes([ML / figw, MB / figh, (figw - ML - MR) / figw, (figh - MT - MB) / figh])
    ax.set_facecolor("#FCFDFE")
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)
    ax.grid(True, linestyle="--", linewidth=0.55, color="#E5E7EB", alpha=0.85)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(labelsize=9, colors="#374151")
    ax.set_xlabel("Coordenada X (m)", fontweight="bold", color="#1F2937", fontsize=10)
    ax.set_ylabel("Coordenada Y (m)", fontweight="bold", color="#1F2937", fontsize=10)

    rend = fig.canvas.get_renderer()
    h_ap, w_ap = H_AP * u, W_AP * u
    l_carga, l_reacc = L_FLECHA * u, L_REACC * u

    fijas = []          # obstáculos (cajas orientadas, en píxeles)
    segmentos = []      # (id, x1, y1, x2, y2) en datos; id>=0 barra, -1 flecha

    def px(x, y):
        return ax.transData.transform((x, y))

    def obb_texto(t, margen):
        bb = t.get_window_extent(rend)
        return _obb((bb.x0 + bb.x1) / 2, (bb.y0 + bb.y1) / 2, bb.width + 2 * margen, bb.height + 2 * margen)

    def obb_rect_datos(xa, ya, xb, yb):
        p1, p2 = px(xa, ya), px(xb, yb)
        return _obb((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, abs(p2[0] - p1[0]), abs(p2[1] - p1[1]))

    # ---------------- barras ----------------
    for b in barras:
        x1, y1, x2, y2 = xs[b["i1"]], ys[b["i1"]], xs[b["i2"]], ys[b["i2"]]
        ax.plot([x1, x2], [y1, y2], color=b["color"], linewidth=3.0, solid_capstyle="round", zorder=3)
        segmentos.append((b["k"], x1, y1, x2, y2))

    # ---------------- apoyos ----------------
    for i in range(nn):
        x, y = float(xs[i]), float(ys[i])
        ap_x, ap_y = int(ap[i, 0]), int(ap[i, 1])
        if ap_x == 1 and ap_y == 1:
            tri = patches.Polygon([[x, y], [x - w_ap / 2, y - h_ap], [x + w_ap / 2, y - h_ap]],
                                  closed=True, facecolor="#FCA5A5", edgecolor="#7F1D1D", linewidth=1.8, zorder=4)
            ax.add_patch(tri)
            yb = y - h_ap
            ax.plot([x - w_ap * 0.75, x + w_ap * 0.75], [yb, yb], color="#7F1D1D", linewidth=2.2, zorder=4)
            for kh in np.linspace(-0.55, 0.55, 5):
                ax.plot([x + kh * w_ap, x + (kh - 0.16) * w_ap], [yb, yb - h_ap * 0.24],
                        color="#7F1D1D", linewidth=1.2, zorder=4)
            t = ax.text(x + w_ap * 0.95, y - h_ap * 0.80, "Apoyo fijo", fontsize=FS_APOYO,
                        color="#7F1D1D", fontweight="bold", ha="left", va="center", zorder=8)
            fijas.append(obb_texto(t, 3))
            fijas.append(obb_rect_datos(x - w_ap * 0.8, y - h_ap * 1.3, x + w_ap * 0.8, y))
        elif ap_x == 0 and ap_y == 1:
            tri = patches.Polygon([[x, y], [x - w_ap / 2, y - h_ap * 0.72], [x + w_ap / 2, y - h_ap * 0.72]],
                                  closed=True, facecolor="#FFFFFF", edgecolor="#B91C1C", linewidth=1.8, zorder=4)
            ax.add_patch(tri)
            r_r = h_ap * 0.14
            yc = y - h_ap * 0.72 - r_r
            for dxr in (-w_ap * 0.25, w_ap * 0.25):
                ax.add_patch(patches.Circle((x + dxr, yc), r_r, facecolor="#FEE2E2",
                                            edgecolor="#B91C1C", linewidth=1.3, zorder=4))
            ys_ = yc - r_r
            ax.plot([x - w_ap * 0.75, x + w_ap * 0.75], [ys_, ys_], color="#B91C1C", linewidth=2.0, zorder=4)
            t = ax.text(x + w_ap * 0.95, y - h_ap * 0.80, "Rodillo", fontsize=FS_APOYO,
                        color="#B91C1C", fontweight="bold", ha="left", va="center", zorder=8)
            fijas.append(obb_texto(t, 3))
            fijas.append(obb_rect_datos(x - w_ap * 0.8, y - h_ap * 1.3, x + w_ap * 0.8, y))
        elif ap_x == 1 and ap_y == 0:
            tri = patches.Polygon([[x, y], [x - h_ap * 0.72, y + w_ap / 2], [x - h_ap * 0.72, y - w_ap / 2]],
                                  closed=True, facecolor="#FFFFFF", edgecolor="#B91C1C", linewidth=1.8, zorder=4)
            ax.add_patch(tri)
            xp = x - h_ap * 0.92
            ax.plot([xp, xp], [y - w_ap * 0.75, y + w_ap * 0.75], color="#B91C1C", linewidth=2.0, zorder=4)
            t = ax.text(xp - h_ap * 0.2, y - w_ap * 0.9, "Rodillo", fontsize=FS_APOYO,
                        color="#B91C1C", fontweight="bold", ha="right", va="top", zorder=8)
            fijas.append(obb_texto(t, 3))
            fijas.append(obb_rect_datos(x - h_ap * 1.1, y - w_ap * 0.8, x, y + w_ap * 0.8))

    # ---------------- cargas ----------------
    caja_texto = dict(boxstyle="round,pad=0.22", facecolor="#FFF5F5", edgecolor="#FECDD3", lw=0.9)
    flecha_carga = dict(arrowstyle="-|>", color="#B91C1C", lw=2.4, mutation_scale=14)
    off_txt = 0.07 * u
    for i in range(nn):
        x, y, cx, cy = float(xs[i]), float(ys[i]), float(cxs[i]), float(cys[i])
        if abs(cx) > TOL:
            dx = 1.0 if cx > 0 else -1.0
            x_ini = x - dx * l_carga
            ax.annotate("", xy=(x, y), xytext=(x_ini, y), arrowprops=flecha_carga, zorder=6)
            segmentos.append((-1, x_ini, y, x, y))
            t = ax.text(x_ini, y + off_txt, f"Cx={cx:g} kN", color="#7F1D1D", fontsize=FS_CARGA,
                        fontweight="bold", ha="center", va="bottom", zorder=8, bbox=caja_texto)
            fijas.append(obb_texto(t, 4))
        if abs(cy) > TOL:
            dy = 1.0 if cy > 0 else -1.0
            y_ini = y - dy * l_carga
            ax.annotate("", xy=(x, y), xytext=(x, y_ini), arrowprops=flecha_carga, zorder=6)
            segmentos.append((-1, x, y_ini, x, y))
            t = ax.text(x, y_ini - dy * off_txt, f"Cy={cy:g} kN", color="#7F1D1D", fontsize=FS_CARGA,
                        fontweight="bold", ha="center", va="top" if dy > 0 else "bottom", zorder=8,
                        bbox=caja_texto)
            fijas.append(obb_texto(t, 4))

    # ---------------- reacciones ----------------
    if mostrar_reacciones and reacciones:
        flecha_r = dict(arrowstyle="-|>", color="#047857", lw=2.2, mutation_scale=13)
        caja_r = dict(boxstyle="round,pad=0.18", facecolor="#FFFFFF", edgecolor="#A7F3D0", lw=0.8)
        for r in reacciones:
            val = float(r["valor_kN"])
            if abs(val) <= TOL:
                continue
            i = idx[int(r["nudo"])]
            x, y = float(xs[i]), float(ys[i])
            if r["direccion"] == "Y":
                d = 1.0 if val > 0 else -1.0
                y_end = y - h_ap * 1.35 if d > 0 else y - h_ap * 1.35 - l_reacc
                y_start = y_end - l_reacc if d > 0 else y_end + l_reacc
                ax.annotate("", xy=(x, y_end), xytext=(x, y_start), arrowprops=flecha_r, zorder=6)
                segmentos.append((-1, x, y_start, x, y_end))
                t = ax.text(x + 0.06 * u, (y_start + y_end) / 2, f"Ry={val:+.2f} kN", color="#065F46",
                            fontsize=FS_CARGA, fontweight="bold", ha="left", va="center", zorder=8, bbox=caja_r)
                fijas.append(obb_texto(t, 4))
            else:
                d = 1.0 if val > 0 else -1.0
                x_end = x - d * h_ap * 1.35
                x_start = x_end - d * l_reacc
                ax.annotate("", xy=(x_end, y), xytext=(x_start, y), arrowprops=flecha_r, zorder=6)
                segmentos.append((-1, x_start, y, x_end, y))
                t = ax.text((x_start + x_end) / 2, y + off_txt, f"Rx={val:+.2f} kN", color="#065F46",
                            fontsize=FS_CARGA, fontweight="bold", ha="center", va="bottom", zorder=8, bbox=caja_r)
                fijas.append(obb_texto(t, 4))

    # ---------------- nudos (marcadores) ----------------
    ax.scatter(xs, ys, s=95, facecolor="#FFFFFF", edgecolor="#7F1D1D", linewidth=2.4, zorder=7)
    for i in range(nn):
        p = px(xs[i], ys[i])
        fijas.append(_obb(p[0], p[1], 22, 22))

    leyenda = [
        patches.Patch(facecolor="#C62828", edgecolor="#C62828", label="Compresión (C) / Cargas"),
        patches.Patch(facecolor="#1565C0", edgecolor="#1565C0", label="Tracción (T)"),
        patches.Patch(facecolor="#4B5563", edgecolor="#6B7280", label="Fuerza cero (0)"),
        patches.Patch(facecolor="#047857", edgecolor="#047857", label="Reacciones"),
    ]
    ax.legend(handles=leyenda, loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=4,
              frameon=True, facecolor="#FFF9F9", edgecolor="#FECDD3", fontsize=9)

    # ---------------- muestras de los segmentos (en píxeles) ----------------
    pts, ids = [], []
    for ident, a1, b1, a2, b2 in segmentos:
        p1, p2 = px(a1, b1), px(a2, b2)
        n = max(10, int(np.hypot(p2[0] - p1[0], p2[1] - p1[1]) / 5))
        t_ = np.linspace(0, 1, n + 1)
        pts.append(np.c_[p1[0] + (p2[0] - p1[0]) * t_, p1[1] + (p2[1] - p1[1]) * t_])
        ids.append(np.full(n + 1, ident))
    PTS = np.vstack(pts) if pts else np.zeros((0, 2))
    IDS = np.concatenate(ids) if ids else np.zeros(0, dtype=int)
    eje = ax.get_window_extent(rend)

    def puntaje(o, propio=None, peso=1.0):
        malo = 0.0
        for fx in fijas:
            if _obb_cruza(o, fx):
                malo += 40.0
        dentro = _puntos_en_obb(PTS, o, 1.0)
        if propio is not None:
            dentro &= (IDS != propio)
        malo += peso * float(dentro.sum())
        cx_, cy_, hw, hh, c, s, _ = o
        ex = hw * abs(c) + hh * abs(s)
        ey = hw * abs(s) + hh * abs(c)
        if cx_ - ex < eje.x0 or cx_ + ex > eje.x1 or cy_ - ey < eje.y0 or cy_ + ey > eje.y1:
            malo += 60.0
        return malo

    # ---------------- etiquetas de nudos ----------------
    r_nodo = 0.15 * u
    dirs = [(-1, 1), (1, 1), (-1, -1), (1, -1), (0, 1), (0, -1), (-1, 0), (1, 0)]
    for i in range(nn):
        x, y = float(xs[i]), float(ys[i])
        mejor = None
        for orden, (sx, sy) in enumerate(dirs):
            ha = "right" if sx < 0 else ("left" if sx > 0 else "center")
            va = "top" if sy < 0 else ("bottom" if sy > 0 else "center")
            t = ax.text(x + sx * r_nodo, y + sy * r_nodo, f"N{int(nodos[i, 0])}", fontsize=FS_NODO,
                        fontweight="bold", color="#111827", ha=ha, va=va, zorder=9,
                        bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.85))
            o = obb_texto(t, 4)
            p = puntaje(o, peso=2.0) + orden * 0.3
            if mejor is None or p < mejor[0]:
                if mejor is not None:
                    mejor[1].remove()
                mejor = (p, t, o)
            else:
                t.remove()
            if p < 0.5:
                break
        fijas.append(mejor[2])

    # ---------------- etiquetas de barras ----------------
    pad_px = 0.22 * FS_BARRA * DPI_CERCHA / 72.0 + 1.5
    offsets = (0.0, 0.20, -0.20, 0.40, -0.40)
    posiciones = (0.5, 0.4, 0.6, 0.3, 0.7, 0.22, 0.78)
    candidatos = [(tp, off) for off in offsets for tp in posiciones]
    for b in sorted(barras, key=lambda b: b["L"]):
        x1, y1, x2, y2 = xs[b["i1"]], ys[b["i1"]], xs[b["i2"]], ys[b["i2"]]
        dx, dy = x2 - x1, y2 - y1
        L = max(b["L"], 1e-9)
        ang = float(np.degrees(np.arctan2(dy, dx)))
        if ang > 90:
            ang -= 180
        elif ang <= -90:
            ang += 180
        nx, ny = -dy / L, dx / L
        if ny < 0 or (abs(ny) < 1e-9 and nx < 0):
            nx, ny = -nx, -ny
        t0 = ax.text(0, 0, b["texto"], fontsize=FS_BARRA, fontweight="bold")
        bb = t0.get_window_extent(rend)
        t0.remove()
        w_pix, h_pix = bb.width + 2 * pad_px, bb.height + 2 * pad_px

        mejor = None
        for orden, (tp, off) in enumerate(candidatos):
            xm = x1 + dx * tp + nx * off * u
            ym = y1 + dy * tp + ny * off * u
            pc = px(xm, ym)
            o = _obb(pc[0], pc[1], w_pix, h_pix, ang)
            p = puntaje(o, propio=b["k"], peso=1.5) + orden * 0.15
            if mejor is None or p < mejor[0]:
                mejor = (p, xm, ym, o)
            if p < 0.4:
                break
        _, xm, ym, o = mejor
        ax.text(xm, ym, b["texto"], fontsize=FS_BARRA, fontweight="bold", color="#111827",
                ha="center", va="center", rotation=ang, rotation_mode="anchor", zorder=8,
                bbox=dict(boxstyle="round,pad=0.22", facecolor=b["fondo"], edgecolor=b["borde"],
                          linewidth=1.0, alpha=0.98))
        fijas.append(o)

    return fig, figw, figh


@st.cache_data(show_spinner="Dibujando la cercha…")
def png_cercha(nodos_raw, fuerzas, reacciones, mostrar_esfuerzos, mostrar_reacciones, modo_etiqueta):
    """Genera el PNG del esquema (cacheado para que no se redibuje en cada clic)."""
    fig, figw, figh = dibujar_cercha(nodos_raw, fuerzas, reacciones,
                                     mostrar_esfuerzos, mostrar_reacciones, modo_etiqueta)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=DPI_CERCHA, facecolor="white")
    plt.close(fig)
    return buf.getvalue(), figw, figh


# ============================================================================
#  FASE 1 · VIGAS: lectura de archivo .txt, cálculo y dibujo
# ============================================================================
EJEMPLO_VIGA_TXT = """# ------------------------------------------------------------
#  Archivo de ejemplo · Fase 1 (Vigas)
#  Las líneas que empiezan con # son comentarios.
#  Puedes usar punto o coma decimal. Separa los datos con espacios.
# ------------------------------------------------------------
*VIGA
TIPO      SIMPLE        # SIMPLE (apoyo fijo A + móvil B)  |  VOLADIZO (empotrada en A)
LONGITUD  6             # metros

*CARGAS_PUNTUALES
# P(kN)   ANGULO(grados)   POSICION(m desde A)
20        90               3
10        60               1.5

*CARGA_DISTRIBUIDA
# w (kN/m) en toda la viga
5
"""


def _numero(txt):
    try:
        return float(txt.strip().rstrip(",").replace(",", "."))
    except ValueError:
        raise ValueError(f"«{txt}» no es un número")


def parsear_viga_txt(texto):
    """Lee el .txt de la viga. Devuelve (datos, errores)."""
    datos = {"tipo": None, "L": None, "cargas": [], "w": 0.0}
    errores = []
    seccion = None
    alias_seccion = {
        "VIGA": "VIGA",
        "CARGAS_PUNTUALES": "PUNT", "CARGA_PUNTUAL": "PUNT", "CARGAS": "PUNT", "PUNTUALES": "PUNT",
        "CARGA_DISTRIBUIDA": "DIST", "CARGAS_DISTRIBUIDAS": "DIST", "DISTRIBUIDA": "DIST",
    }
    for n, linea in enumerate(texto.replace("\ufeff", "").splitlines(), 1):
        linea = linea.split("#")[0].split("//")[0].strip()
        if not linea:
            continue
        if linea.startswith("*"):
            clave = _sin_tildes(linea[1:].strip()).upper().replace(" ", "_")
            seccion = alias_seccion.get(clave)
            if seccion is None:
                errores.append(f"Línea {n}: sección desconocida «{linea}». Usa *VIGA, *CARGAS_PUNTUALES o *CARGA_DISTRIBUIDA.")
            continue
        try:
            if seccion == "VIGA":
                m = re.match(r"^([A-Za-zÁÉÍÓÚÑáéíóúñ_]+)\s*[=:]?\s*(.+)$", linea)
                if not m:
                    raise ValueError("formato no reconocido")
                clave = _sin_tildes(m.group(1)).upper()
                valor = m.group(2).strip()
                if clave == "TIPO":
                    v = _sin_tildes(valor).upper().replace(" ", "_")
                    if v in ("SIMPLE", "SIMPLEMENTE_APOYADA", "APOYADA"):
                        datos["tipo"] = "simple"
                    elif v in ("VOLADIZO", "EMPOTRADA", "EMPOTRAMIENTO", "CANTILEVER"):
                        datos["tipo"] = "voladizo"
                    else:
                        raise ValueError("TIPO debe ser SIMPLE o VOLADIZO")
                elif clave in ("LONGITUD", "L"):
                    datos["L"] = _numero(valor.split()[0])
                elif clave == "W":
                    datos["w"] = _numero(valor.split()[0])
                else:
                    raise ValueError(f"dato desconocido «{m.group(1)}»")
            elif seccion == "PUNT":
                campos = [_numero(c) for c in re.split(r"[\s;]+", linea) if c.strip(",")]
                if len(campos) != 3:
                    raise ValueError("se esperan 3 valores: P, ángulo y posición")
                datos["cargas"].append(tuple(campos))
            elif seccion == "DIST":
                datos["w"] = _numero(re.split(r"[\s;]+", linea)[0])
            else:
                errores.append(f"Línea {n}: dato fuera de una sección («{linea}»). Empieza con *VIGA.")
        except ValueError as e:
            errores.append(f"Línea {n}: {e} («{linea}»).")

    if datos["tipo"] is None:
        errores.append("Falta TIPO en la sección *VIGA (SIMPLE o VOLADIZO).")
    if datos["L"] is None:
        errores.append("Falta LONGITUD en la sección *VIGA.")
    elif datos["L"] <= 0:
        errores.append("La longitud debe ser mayor que cero.")
    if datos["w"] < 0:
        errores.append("La carga distribuida w no puede ser negativa.")
    for k, (P, ang, pos) in enumerate(datos["cargas"], 1):
        if P < 0:
            errores.append(f"Carga puntual {k}: P no puede ser negativa.")
        if not 0 <= ang <= 180:
            errores.append(f"Carga puntual {k}: el ángulo debe estar entre 0° y 180°.")
        if datos["L"] and datos["L"] > 0 and not 0 <= pos <= datos["L"]:
            errores.append(f"Carga puntual {k}: la posición {pos:g} m está fuera de la viga (0 a {datos['L']:g} m).")
    return datos, errores


def calcular_viga(tipo, L, cargas, w):
    """Reacciones por equilibrio. Mantiene el modelo original (P con componente vertical hacia abajo)."""
    sum_px = sum(P * np.cos(np.radians(a)) for P, a, _ in cargas)
    sum_py = sum(P * np.sin(np.radians(a)) for P, a, _ in cargas)
    mom_p = sum(P * np.sin(np.radians(a)) * x for P, a, x in cargas)
    mom_w = w * L * L / 2.0
    ax_ = -sum_px
    if tipo == "simple":
        by = (mom_p + mom_w) / L
        ay = sum_py + w * L - by
        ma = 0.0
    else:
        by = 0.0
        ay = sum_py + w * L
        ma = mom_p + mom_w
    return dict(ax=_cero(ax_), ay=_cero(ay), by=_cero(by), ma=_cero(ma),
                sum_px=sum_px, sum_py=sum_py, mom_p=mom_p, mom_w=mom_w)


def dibujar_viga(tipo, L, cargas, w, r):
    """Esquema de cuerpo libre de la viga (cargas, apoyos y reacciones)."""
    t = 0.045 * L
    la = 0.17 * L
    hw = 0.075 * L
    sup = 0.06 * L
    ry_len = 0.13 * L
    azul, verde, naranja, rojo = "#1E293B", "#15803D", "#C2410C", "#047857"

    xmin = -0.22 * L if tipo == "simple" else -0.42 * L
    xmax = 1.30 * L if w > 0 else 1.16 * L
    ymax = t / 2 + (hw if w > 0 else 0) + la * 1.45 + 0.09 * L
    ymin = -t / 2 - sup - ry_len - 0.22 * L
    ancho = 8.0
    alto = max(ancho * (ymax - ymin) / (xmax - xmin) + 0.2, 3.6)
    fig, ax = plt.subplots(figsize=(ancho, alto), dpi=150)
    fig.patch.set_facecolor("white")
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.add_patch(patches.Rectangle((0, -t / 2), L, t, facecolor="#E2E8F0", edgecolor=azul, linewidth=2, zorder=3))

    # apoyos
    if tipo == "simple":
        ax.add_patch(patches.Polygon([[0, -t / 2], [-sup * 0.6, -t / 2 - sup], [sup * 0.6, -t / 2 - sup]],
                                     closed=True, facecolor="#FCA5A5", edgecolor="#7F1D1D", linewidth=1.8, zorder=2))
        yb = -t / 2 - sup
        ax.plot([-sup, sup], [yb, yb], color="#7F1D1D", linewidth=2.0)
        for kx in np.linspace(-0.8, 0.8, 6):
            ax.plot([kx * sup, kx * sup - sup * 0.25], [yb, yb - sup * 0.3], color="#7F1D1D", linewidth=1.1)
        ax.add_patch(patches.Polygon([[L, -t / 2], [L - sup * 0.6, -t / 2 - sup * 0.75], [L + sup * 0.6, -t / 2 - sup * 0.75]],
                                     closed=True, facecolor="white", edgecolor="#B91C1C", linewidth=1.8, zorder=2))
        rr = sup * 0.12
        yc = -t / 2 - sup * 0.75 - rr
        for dxr in (-sup * 0.28, sup * 0.28):
            ax.add_patch(patches.Circle((L + dxr, yc), rr, facecolor="#FEE2E2", edgecolor="#B91C1C", linewidth=1.2))
        ax.plot([L - sup, L + sup], [yc - rr, yc - rr], color="#B91C1C", linewidth=2.0)
        y_base_a, y_base_b = -t / 2 - sup, yc - rr
    else:
        ax.add_patch(patches.Rectangle((-0.035 * L, -0.11 * L), 0.035 * L, 0.22 * L, facecolor="#CBD5E1",
                                       edgecolor="#7F1D1D", hatch="////", linewidth=1.8, zorder=2))
        y_base_a, y_base_b = -t / 2, -t / 2

    # carga distribuida
    if w > 0:
        y0, y1 = t / 2, t / 2 + hw
        n = int(min(21, max(6, round(L * 2) + 1)))
        for xw in np.linspace(0, L, n):
            ax.annotate("", xy=(xw, y0), xytext=(xw, y1),
                        arrowprops=dict(arrowstyle="-|>", color=naranja, lw=1.4, mutation_scale=9))
        ax.plot([0, L], [y1, y1], color=naranja, linewidth=2.0)
        ax.text(L + 0.03 * L, (y0 + y1) / 2, f"w = {w:g}\nkN/m", ha="left", va="center", fontsize=10,
                fontweight="bold", color=naranja,
                bbox=dict(boxstyle="round,pad=0.25", facecolor="#FFF7ED", edgecolor="#FDBA74"))

    # cargas puntuales
    base_y = t / 2 + (hw if w > 0 else 0) + 0.02 * L
    for k, (P, ang, pos) in enumerate(cargas):
        if P <= 0:
            continue
        rad = np.radians(ang)
        largo = la * (1.0 + 0.45 * (k % 2))
        x_ini = pos - np.cos(rad) * largo
        y_ini = t / 2 + np.sin(rad) * largo
        if np.sin(rad) * largo < (base_y - t / 2):
            y_ini = max(y_ini, base_y) if np.sin(rad) > 0.2 else y_ini
        ax.annotate("", xy=(pos, t / 2), xytext=(x_ini, y_ini),
                    arrowprops=dict(arrowstyle="-|>", color=verde, lw=2.8, mutation_scale=16), zorder=6)
        nombre = "P" if len(cargas) == 1 else f"P{k + 1}"
        ax.text(x_ini, y_ini + 0.015 * L, f"{nombre} = {P:g} kN · {ang:g}°\nx = {pos:g} m", ha="center",
                va="bottom", fontsize=9.5, fontweight="bold", color=verde, zorder=8,
                bbox=dict(boxstyle="round,pad=0.25", facecolor="#F0FDF4", edgecolor="#86EFAC"))

    # reacciones
    ar = dict(arrowstyle="-|>", color=rojo, lw=2.4, mutation_scale=14)
    caja = dict(boxstyle="round,pad=0.22", facecolor="white", edgecolor="#A7F3D0")

    def reaccion_y(x, valor, nombre, y_base, ha):
        if abs(valor) < 1e-9:
            return
        if valor > 0:
            ax.annotate("", xy=(x, y_base - 0.012 * L), xytext=(x, y_base - ry_len), arrowprops=ar, zorder=6)
        else:
            ax.annotate("", xy=(x, y_base - ry_len), xytext=(x, y_base - 0.012 * L), arrowprops=ar, zorder=6)
        dx = 0.03 * L if ha == "left" else -0.03 * L
        ax.text(x + dx, y_base - ry_len / 2 - 0.01 * L, f"{nombre} = {valor:.2f} kN", ha=ha, va="center",
                fontsize=9.5, fontweight="bold", color="#065F46", bbox=caja)

    reaccion_y(0, r["ay"], "Ay", y_base_a, "left")
    if tipo == "simple":
        reaccion_y(L, r["by"], "By", y_base_b, "right")
    if abs(r["ax"]) > 1e-9:
        d = 1.0 if r["ax"] > 0 else -1.0
        if tipo == "simple":
            y_ax, xa = 0.0, 0.0
        else:
            y_ax, xa = -0.07 * L, -0.035 * L
        x_cola = xa - d * 0.14 * L if d > 0 else xa
        x_cabeza = xa if d > 0 else xa - 0.14 * L
        ax.annotate("", xy=(x_cabeza, y_ax), xytext=(x_cola, y_ax), arrowprops=ar, zorder=6)
        sube = tipo == "simple"
        ax.text((x_cabeza + x_cola) / 2, y_ax + (0.025 if sube else -0.025) * L, f"Ax = {r['ax']:.2f} kN",
                ha="center", va="bottom" if sube else "top", fontsize=9.5, fontweight="bold",
                color="#065F46", bbox=caja)
    if tipo != "simple" and abs(r["ma"]) > 1e-9:
        cx0, rad_m = -0.035 * L, 0.19 * L
        ax.add_patch(patches.Arc((cx0, 0), 2 * rad_m, 2 * rad_m, theta1=95, theta2=172,
                                 color=rojo, linewidth=2.2, zorder=6))
        a1, a2 = (np.radians(166), np.radians(176)) if r["ma"] > 0 else (np.radians(101), np.radians(91))
        ax.annotate("", xy=(cx0 + rad_m * np.cos(a2), rad_m * np.sin(a2)),
                    xytext=(cx0 + rad_m * np.cos(a1), rad_m * np.sin(a1)),
                    arrowprops=dict(arrowstyle="-|>", color=rojo, lw=2.2, mutation_scale=16), zorder=6)
        ax.text(cx0 - 0.23 * L, 0.17 * L, f"M_A = {r['ma']:.2f} kN·m", ha="right", va="center",
                fontsize=9.5, fontweight="bold", color="#065F46", bbox=caja)

    # cota de longitud
    yd = ymin + 0.07 * L
    ax.annotate("", xy=(0, yd), xytext=(L, yd), arrowprops=dict(arrowstyle="<|-|>", color="#475569", lw=1.4))
    ax.text(L / 2, yd + 0.012 * L, f"L = {L:g} m", ha="center", va="bottom", fontsize=10, fontweight="bold",
            color="#334155")
    fig.tight_layout(pad=0.3)
    return fig


def render_fase_1_vigas():
    st.markdown("<h1 style='text-align: center; color: #1E3A8A;'>UCACUE</h1>", unsafe_allow_html=True)
    st.markdown(
        "<h3 style='text-align: center; color: #4B5563;'>Facultad de Ingeniería - Cátedra de Estática · Fase 1: Cálculo de Vigas</h3>",
        unsafe_allow_html=True,
    )
    st.markdown("---")

    st.sidebar.markdown('<div class="sidebar-label">Origen de los datos</div>', unsafe_allow_html=True)
    origen = st.sidebar.radio("Origen de los datos:", ["Ingresar manualmente", "Subir archivo .txt"],
                              key="origen_f1", label_visibility="collapsed")

    tipo, L, cargas, w = None, None, [], 0.0
    nombre_archivo = ""

    if origen == "Ingresar manualmente":
        st.sidebar.markdown('<div class="sidebar-label">⚙️ Configuración de la Viga</div>', unsafe_allow_html=True)
        tipo_txt = st.sidebar.selectbox(
            "Selecciona el tipo de viga:",
            ["Simplemente Apoyada (Apoyo Fijo A + Apoyo Móvil B)", "Viga en Voladizo (Empotramiento en A)"],
        )
        tipo = "simple" if tipo_txt.startswith("Simplemente") else "voladizo"
        L = st.sidebar.number_input("Longitud total de la viga L (m):", min_value=1.0, max_value=20.0,
                                    value=6.0, step=0.5)
        st.sidebar.markdown('<div class="sidebar-label">📌 Cargas Aplicadas</div>', unsafe_allow_html=True)
        fuerza_p = st.sidebar.number_input("Fuerza Puntual P (kN):", min_value=0.0, max_value=500.0,
                                           value=20.0, step=1.0)
        angulo_p = st.sidebar.slider("Ángulo de P (grados respecto a la horizontal):", 0, 180, 90)
        posicion_p = st.sidebar.slider("Posición de la fuerza P (m desde A):", 0.0, float(L), float(L / 2))
        w = st.sidebar.number_input("Carga Distribuida w (kN/m):", min_value=0.0, max_value=100.0,
                                    value=5.0, step=0.5)
        cargas = [(fuerza_p, float(angulo_p), posicion_p)] if fuerza_p > 0 else []
    else:
        st.sidebar.markdown('<div class="sidebar-label">Adjuntar Archivo (.txt)</div>', unsafe_allow_html=True)
        archivo = st.sidebar.file_uploader("Adjunta tu viga (.txt)", type=["txt"], key="archivo_viga",
                                           help="Formato con *VIGA, *CARGAS_PUNTUALES y *CARGA_DISTRIBUIDA.")
        st.sidebar.download_button("⬇ Descargar archivo de ejemplo", data=EJEMPLO_VIGA_TXT.encode("utf-8"),
                                   file_name="viga_ejemplo.txt", mime="text/plain", use_container_width=True)
        if archivo is None:
            st.info("Adjunta un archivo `.txt` en la barra lateral izquierda para calcular la viga. "
                    "Si no sabes el formato, descarga el archivo de ejemplo.")
            return
        nombre_archivo = archivo.name
        try:
            texto = archivo.getvalue().decode("utf-8-sig")
        except UnicodeDecodeError:
            texto = archivo.getvalue().decode("latin-1")
        datos, errores = parsear_viga_txt(texto)
        if errores:
            st.error("No se pudo leer el archivo:\n\n" + "\n".join(f"- {e}" for e in errores))
            return
        tipo, L, cargas, w = datos["tipo"], datos["L"], datos["cargas"], datos["w"]

    r = calcular_viga(tipo, L, cargas, w)
    es_simple = tipo == "simple"
    nombre_tipo = "Simplemente apoyada" if es_simple else "Voladizo (empotrada en A)"

    col_grafico, col_resultados = st.columns([1.35, 1])

    with col_grafico:
        st.subheader("🎨 Diagrama de Cuerpo Libre (Esquema)")
        fig = dibujar_viga(tipo, L, cargas, w, r)
        st.pyplot(fig)
        plt.close(fig)
        if nombre_archivo:
            st.caption(f"Archivo: **{nombre_archivo}** · Tipo: **{nombre_tipo}** · L = {L:g} m · "
                       f"{len(cargas)} carga(s) puntual(es) · w = {w:g} kN/m")

    with col_resultados:
        st.subheader("📊 Resultados de las Reacciones")
        st.metric(label="Reacción Horizontal en A ($A_x$)", value=f"{r['ax']:.2f} kN")
        st.metric(label="Reacción Vertical en A ($A_y$)", value=f"{r['ay']:.2f} kN")
        if es_simple:
            st.metric(label="Reacción Vertical en B ($B_y$)", value=f"{r['by']:.2f} kN")
        else:
            st.metric(label="Momento de Empotramiento en A ($M_A$)", value=f"{r['ma']:.2f} kN·m")

    st.markdown("---")

    with st.expander("📖 **Ver paso a paso el cálculo de ecuaciones de equilibrio**"):
        st.markdown("### 1. Descomposición de Fuerzas")
        if not cargas:
            st.markdown("No hay cargas puntuales: solo actúa la carga distribuida.")
        for k, (P, ang, pos) in enumerate(cargas, 1):
            s = "" if len(cargas) == 1 else str(k)
            pxk, pyk = P * np.cos(np.radians(ang)), P * np.sin(np.radians(ang))
            st.latex(rf"P_{{{s}x}} = {P:g}\cos({ang:g}^\circ) = {pxk:.2f}\text{{ kN}}\qquad "
                     rf"P_{{{s}y}} = {P:g}\sin({ang:g}^\circ) = {pyk:.2f}\text{{ kN}}")
        suma_px, suma_py = r["sum_px"], r["sum_py"]
        terminos_m = " + ".join(f"({P * np.sin(np.radians(a)):.2f} \\cdot {x:g})" for P, a, x in cargas) or "0"

        st.markdown("### 2. Sumatoria de Fuerzas en $X$ ($\\sum F_x = 0$)")
        st.latex(rf"A_x + \sum P_x = 0 \implies A_x = -({suma_px:.2f}) = \mathbf{{{r['ax']:.2f} \text{{ kN}}}}")

        if es_simple:
            st.markdown("### 3. Sumatoria de Momentos en $A$ ($\\sum M_A = 0$)")
            st.latex(r"\sum (P_y \cdot x_P) + \left(w \cdot L \cdot \frac{L}{2}\right) - (B_y \cdot L) = 0")
            st.latex(rf"{terminos_m} + \left({w:g} \cdot {L:g} \cdot \frac{{{L:g}}}{{2}}\right) - (B_y \cdot {L:g}) = 0")
            st.latex(rf"B_y = \mathbf{{{r['by']:.2f} \text{{ kN}}}}")
            st.markdown("### 4. Sumatoria de Fuerzas en $Y$ ($\\sum F_y = 0$)")
            st.latex(r"A_y + B_y - \sum P_y - (w \cdot L) = 0")
            st.latex(rf"A_y + {r['by']:.2f} - {suma_py:.2f} - ({w:g} \cdot {L:g}) = 0 "
                     rf"\implies A_y = \mathbf{{{r['ay']:.2f} \text{{ kN}}}}")
        else:
            st.markdown("### 3. Sumatoria de Fuerzas en $Y$ ($\\sum F_y = 0$)")
            st.latex(rf"A_y - \sum P_y - (w \cdot L) = 0 \implies A_y = {suma_py:.2f} + ({w:g} \cdot {L:g}) "
                     rf"= \mathbf{{{r['ay']:.2f} \text{{ kN}}}}")
            st.markdown("### 4. Sumatoria de Momentos en $A$ ($\\sum M_A = 0$)")
            st.latex(r"M_A - \sum (P_y \cdot x_P) - \left(w \cdot L \cdot \frac{L}{2}\right) = 0")
            st.latex(rf"M_A = {terminos_m} + \left({w:g} \cdot {L:g} \cdot \frac{{{L:g}}}{{2}}\right) "
                     rf"= \mathbf{{{r['ma']:.2f} \text{{ kN}}\cdot\text{{m}}}}")


# ============================================================================
#  FASE 2 · CERCHAS: cálculos separados (geometría, nudos, barras, reacciones)
# ============================================================================
def calcular_nudos(res):
    """Equilibrio de cada nudo: cargas + reacciones + fuerzas de las barras que concurren."""
    nodos = np.array(res["nodos"], dtype=float)
    idx = {int(n[0]): i for i, n in enumerate(nodos)}
    n = len(nodos)
    sx, sy = np.zeros(n), np.zeros(n)
    rx, ry = np.zeros(n), np.zeros(n)
    for f in res["fuerzas"]:
        i1, i2 = idx[int(f["n1"])], idx[int(f["n2"])]
        dx, dy = nodos[i2, 1] - nodos[i1, 1], nodos[i2, 2] - nodos[i1, 2]
        L = float(np.hypot(dx, dy))
        if L < 1e-12:
            continue
        F = float(f["fuerza_kN"])
        sx[i1] += F * dx / L
        sy[i1] += F * dy / L
        sx[i2] -= F * dx / L
        sy[i2] -= F * dy / L
    for r in res["reacciones"]:
        i = idx[int(r["nudo"])]
        if r["direccion"] == "X":
            rx[i] += r["valor_kN"]
        else:
            ry[i] += r["valor_kN"]
    filas = []
    for i, fila in enumerate(nodos):
        res_x = sx[i] + fila[3] + rx[i]
        res_y = sy[i] + fila[4] + ry[i]
        ap_x, ap_y = int(fila[5]), int(fila[6])
        apoyo = "Fijo" if ap_x and ap_y else ("Rodillo" if (ap_x or ap_y) else "—")
        filas.append(dict(nudo=int(fila[0]), x=fila[1], y=fila[2], apoyo=apoyo, cx=fila[3], cy=fila[4],
                          rx=rx[i], ry=ry[i], sfx=res_x, sfy=res_y))
    return filas


def construir_csv_resultados(res):
    buf = io.StringIO()
    buf.write("SECCION,ID,NODO_1,NODO_2,VALOR_1,VALOR_2,ESTADO\n")
    for g in res["geom"]:
        buf.write(f"GEOMETRIA,{g['barra']},{g['n1']},{g['n2']},{g['L']:.4f},cos={g['cos']:.6f};sen={g['sen']:.6f},\n")
    for f in res["fuerzas"]:
        buf.write(f"FUERZA_BARRA,{f['barra']},{f['n1']},{f['n2']},{f['fuerza_kN']:.4f},,{f['estado']}\n")
    for r in res["reacciones"]:
        buf.write(f"REACCION,{r['nudo']},,,{r['valor_kN']:.4f},{r['direccion']},\n")
    if "nodos" in res:
        for n in calcular_nudos(res):
            buf.write(f"NUDO,{n['nudo']},,,{_cero(n['sfx'], 1e-9):.6f},{_cero(n['sfy'], 1e-9):.6f},\n")
    return buf.getvalue().encode("utf-8")


def _tabla(titulo, cabecera, filas_html):
    st.markdown(f"""
    <div class="tabla-clara-wrap">
        <h4>{titulo}</h4>
        <div class="tabla-scroll">
        <table class="tbl-cercha">
            <thead><tr>{''.join(f'<th>{c}</th>' for c in cabecera)}</tr></thead>
            <tbody>{filas_html}</tbody>
        </table>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_bloque_geometria(res):
    filas = "".join(
        f"<tr><td>B{g['barra']}</td><td>{g['n1']}</td><td>{g['n2']}</td>"
        f"<td>{g['L']:.4f}</td><td>{g['cos']:+.6f}</td><td>{g['sen']:+.6f}</td></tr>"
        for g in res["geom"])
    _tabla("📏 Geometría de Barras (Longitudes y Cosenos Directores)",
           ["Barra", "N1", "N2", "L (m)", "cos(θ)", "sen(θ)"], filas)


def render_bloque_nudos(res):
    if "nodos" not in res:
        st.info("Los datos de nudos no están disponibles en este resultado.")
        return
    tol = max(float(TOL), 1e-6)
    filas = ""
    for n in calcular_nudos(res):
        ok = abs(n["sfx"]) <= tol * 100 and abs(n["sfy"]) <= tol * 100
        marca = '<span class="badge-trac">✔ equilibrado</span>' if ok else '<span class="badge-comp">✖ revisar</span>'
        filas += (
            f"<tr><td><b>N{n['nudo']}</b></td><td>({n['x']:g}, {n['y']:g})</td><td>{n['apoyo']}</td>"
            f"<td>{n['cx']:+.2f}</td><td>{n['cy']:+.2f}</td>"
            f"<td>{n['rx']:+.2f}</td><td>{n['ry']:+.2f}</td>"
            f"<td>{_cero(n['sfx'], 1e-9):+.2e}</td><td>{_cero(n['sfy'], 1e-9):+.2e}</td><td>{marca}</td></tr>")
    _tabla("📍 Cálculo de Nudos (equilibrio en cada nudo, kN)",
           ["Nudo", "(x, y) m", "Apoyo", "Cx", "Cy", "Rx", "Ry", "ΣFx", "ΣFy", "Estado"], filas)


def render_bloque_barras(res):
    filas = ""
    for f in res["fuerzas"]:
        if f["estado"] == "TRACCIÓN":
            badge = '<span class="badge-trac">TRACCIÓN</span>'
        elif f["estado"] == "COMPRESIÓN":
            badge = '<span class="badge-comp">COMPRESIÓN</span>'
        else:
            badge = '<span class="badge-cero">FUERZA CERO</span>'
        filas += (f"<tr><td>B{f['barra']}</td><td>{f['n1']} → {f['n2']}</td>"
                  f"<td><b>{_cero(f['fuerza_kN'], 5e-5):+.4f}</b></td><td>{badge}</td></tr>")
    _tabla("🔩 Cálculo de las Barras (kN)", ["Barra", "Extremos", "Fuerza", "Estado"], filas)


def render_bloque_reacciones(res):
    filas = "".join(
        f"<tr><td>Nudo {r['nudo']}</td><td>{r['direccion']}</td><td><b>{r['valor_kN']:+.4f} kN</b></td></tr>"
        for r in res["reacciones"])
    _tabla("⚓ Cálculo de Reacciones", ["Apoyo", "Eje", "Reacción"], filas)


def render_bloque_equilibrio(resultados):
    eq = resultados["equilibrio"]
    st.markdown(f"""
    <div class="eq-grid">
        <div class="eq-card eq-card-1">
            <div class="eq-card-top"><span>↔</span><span>Residuo Nodal Máx. |Ax - b|</span></div>
            <div class="eq-card-val">{eq['max_residuo_nodal']:.2e} kN</div>
            <div class="eq-card-foot">✔ Convergencia alcanzada</div>
        </div>
        <div class="eq-card eq-card-2">
            <div class="eq-card-top"><span>↕</span><span>Equilibrio en X (ΣFx)</span></div>
            <div class="eq-card-val">{eq['SFx']:+.2e} kN</div>
            <div class="eq-card-foot">✔ Equilibrado</div>
        </div>
        <div class="eq-card eq-card-3">
            <div class="eq-card-top"><span>↕</span><span>Equilibrio en Y (ΣFy)</span></div>
            <div class="eq-card-val">{eq['SFy']:+.2e} kN</div>
            <div class="eq-card-foot">✔ Equilibrado</div>
        </div>
        <div class="eq-card eq-card-4">
            <div class="eq-card-top"><span>↷</span><span>Momentos en Origen (ΣMo)</span></div>
            <div class="eq-card-val">{eq['SMo']:+.2e} kN·m</div>
            <div class="eq-card-foot">✔ Equilibrado</div>
        </div>
    </div>
    <div class="eq-verified-bar">
        <div>✔ &nbsp; Equilibrio nodal y global verificados dentro de la tolerancia establecida.</div>
        <div class="eq-tol-badge">Tolerancia: {TOL} kN</div>
    </div>
    <div class="topo-grid">
        <div class="topo-card">
            <div class="topo-card-label"><span class="topo-icon">∴</span><span>Nudos (j)</span></div>
            <div class="topo-card-val">{resultados['j']}</div>
        </div>
        <div class="topo-card">
            <div class="topo-card-label"><span class="topo-icon">📏</span><span>Barras (m)</span></div>
            <div class="topo-card-val">{resultados['m']}</div>
        </div>
        <div class="topo-card">
            <div class="topo-card-label"><span class="topo-icon">▲</span><span>Reacciones (r)</span></div>
            <div class="topo-card-val">{resultados['r']}</div>
        </div>
        <div class="topo-card">
            <div class="topo-card-label"><span class="topo-icon">⇄</span><span>Grado Hiperest. (GH)</span></div>
            <div class="topo-card-val">{resultados['GH']}</div>
        </div>
        <div class="topo-card">
            <div class="topo-card-label"><span class="topo-icon">📄</span><span>Determinante det(A)</span></div>
            <div class="topo-card-val">{resultados['det_A']:.4f}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)




def _mostrar_html(html, alto):
    """Muestra HTML dentro de un marco con scroll (compatible con versiones nuevas y antiguas de Streamlit)."""
    if hasattr(st, "iframe"):
        st.iframe(html, width="stretch", height=alto)
    elif components is not None:
        components.html(html, height=alto, scrolling=True)
    else:
        st.markdown(html, unsafe_allow_html=True)


OPCIONES_ETIQUETA = {
    "ID + fuerza (recomendado)": "fuerza",
    "Solo ID de barra": "id",
    "Completa (ID, fuerza y T/C)": "completa",
}


def render_esquema(res, mostrar_colores, mostrar_reacciones, modo_etiqueta, zoom, ajustar):
    """Esquema de la cercha: se dibuja a tamaño legible y se desplaza dentro de su marco si es muy grande."""
    if "nodos" not in res:
        st.info("Los datos de nudos no están disponibles para dibujar la cercha.")
        return
    n_trac = sum(1 for f in res["fuerzas"] if f["estado"] == "TRACCIÓN")
    n_comp = sum(1 for f in res["fuerzas"] if f["estado"] == "COMPRESIÓN")
    n_cero = sum(1 for f in res["fuerzas"] if f["estado"] == "FUERZA CERO")
    st.markdown(f"""
    <div class="grafico-meta-bar">
        <span>Diagrama de cuerpo libre · {res['j']} nudos · {res['m']} barras · escala 1:1</span>
        <span>Tracción: <b>{n_trac}</b> · Compresión: <b>{n_comp}</b> · Fuerza cero: <b>{n_cero}</b></span>
    </div>
    """, unsafe_allow_html=True)

    png, figw, figh = png_cercha(
        [list(map(float, fila)) for fila in res["nodos"]],
        [dict(f) for f in res["fuerzas"]],
        [dict(r) for r in res["reacciones"]],
        bool(mostrar_colores), bool(mostrar_reacciones), modo_etiqueta,
    )
    b64 = base64.b64encode(png).decode("ascii")
    if ajustar:
        estilo = "width:100%;height:auto;display:block;"
        alto = int(min(1000, 1150 * figh / figw + 30))
    else:
        estilo = f"width:{int(figw * 96 * zoom / 100)}px;height:auto;max-width:none;display:block;"
        alto = int(min(1000, figh * 96 * zoom / 100 + 30))
    html = (f"<body style='margin:0;background:#FFFFFF;'>"
            f"<img src='data:image/png;base64,{b64}' style='{estilo}' alt='Esquema de la cercha'></body>")
    _mostrar_html(html, max(alto, 260))
    if figw * 96 * zoom / 100 > 1300 and not ajustar:
        st.caption("↔ El esquema es grande para que se lea bien: desplázalo dentro del recuadro "
                   "o usa «Ajustar al ancho» / el zoom en la barra lateral.")
    st.download_button("⬇ Descargar esquema (PNG)", data=png, file_name="esquema_cercha.png", mime="image/png")


def render_fase_2_cerchas():
    st.sidebar.markdown('<div class="sidebar-label">Secciones de cálculo</div>', unsafe_allow_html=True)
    botones = [
        ("🗂️  Todo (pestañas)", "Todo"),
        ("📐  Esquema", "Esquema"),
        ("⚖️  Equilibrio", "Equilibrio"),
        ("📍  Nudos", "Nudos"),
        ("📏  Geometría", "Geometría"),
        ("🔩  Barras", "Barras"),
        ("⚓  Reacciones", "Reacciones"),
    ]
    for etiqueta, clave in botones:
        if st.sidebar.button(etiqueta, key=f"btn_{clave}"):
            st.session_state.vista_cercha = clave

    st.sidebar.markdown('<div class="sidebar-label">Adjuntar Archivo (.txt)</div>', unsafe_allow_html=True)
    modo = st.sidebar.radio(
        "Origen:",
        ["Subir archivo .txt", "Usar cercha.txt local"],
        index=0,
        label_visibility="collapsed",
    )

    archivo_subido = None
    if modo == "Subir archivo .txt":
        archivo_subido = st.sidebar.file_uploader(
            "Adjunta tu cercha (.txt)",
            type=["txt"],
            help="Formato con *NUDOS y *BARRAS.",
        )
    else:
        st.sidebar.caption("Usando archivo local: cercha.txt")

    st.sidebar.markdown('<div class="sidebar-label">Opciones del esquema</div>', unsafe_allow_html=True)
    mostrar_colores = st.sidebar.checkbox("Colorear barras por esfuerzo", value=True)
    mostrar_reacciones = st.sidebar.checkbox("Mostrar reacciones en dibujo", value=True)
    etiqueta_sel = st.sidebar.selectbox("Etiquetas de barras:", list(OPCIONES_ETIQUETA))
    ajustar = st.sidebar.checkbox("Ajustar al ancho de pantalla", value=False)
    zoom = st.sidebar.slider("Zoom del esquema (%)", 50, 200, 100, step=10, disabled=ajustar)

    st.markdown(f"""
    <div class="hero-cercha">
        <div class="hero-left">
            <div class="hero-icon-box">{SVG_CERCHA_ICON}</div>
            <div>
                <h1>Analizador de Cerchas Planas Isostáticas</h1>
                <p>Resuelve por equilibrio nodal (A·X = b) · Geometría, Esfuerzos Axiales, Reacciones y Verificación Global</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    resultados = None
    nombre_archivo = ""

    if modo == "Subir archivo .txt":
        if archivo_subido is not None:
            nombre_archivo = archivo_subido.name
            with tempfile.NamedTemporaryFile(delete=False, suffix=".txt", mode="wb") as tmp:
                tmp.write(archivo_subido.getvalue())
                ruta_temp = tmp.name
            try:
                resultados = analizar_cercha(ruta_temp)
            finally:
                if os.path.exists(ruta_temp):
                    os.remove(ruta_temp)
        else:
            st.info(
                "Adjunta un archivo `.txt` en la barra lateral izquierda (o selecciona `Usar cercha.txt local`) para ver los cálculos y la cercha."
            )
    else:
        nombre_archivo = "cercha.txt"
        resultados = analizar_cercha("cercha.txt")

    if resultados is None:
        return
    if not resultados["exito"]:
        st.error(f"DETENIDO: {resultados['error']} — DICTAMEN: {resultados['dictamen']}")
        return

    def seccion(titulo):
        st.markdown(f'<div class="sec-heading"><span>{titulo}</span></div>', unsafe_allow_html=True)

    def bloque_esquema():
        seccion("📐 Esquema de la Cercha (Cargas, Apoyos y Esfuerzos)")
        render_esquema(resultados, mostrar_colores, mostrar_reacciones,
                       OPCIONES_ETIQUETA[etiqueta_sel], zoom, ajustar)

    def bloque_equilibrio():
        seccion("⚖️ Cálculo de Equilibrio Nodal y Global")
        render_bloque_equilibrio(resultados)

    def bloque_nudos():
        seccion("📍 Cálculo de Nudos")
        render_bloque_nudos(resultados)

    def bloque_geometria():
        seccion("📏 Geometría de Barras")
        render_bloque_geometria(resultados)

    def bloque_barras():
        seccion("🔩 Cálculo de las Barras")
        render_bloque_barras(resultados)

    def bloque_reacciones():
        seccion("⚓ Cálculo de Reacciones")
        render_bloque_reacciones(resultados)

    bloques = {
        "Esquema": bloque_esquema, "Equilibrio": bloque_equilibrio, "Nudos": bloque_nudos,
        "Geometría": bloque_geometria, "Barras": bloque_barras, "Reacciones": bloque_reacciones,
    }

    vista = st.session_state.vista_cercha
    st.caption(f"Sección activa: **{'Todo (pestañas)' if vista == 'Todo' else vista}** · Archivo: **{nombre_archivo}**")
    if vista in bloques:
        bloques[vista]()
    else:
        pestanas = st.tabs(["📐 Esquema", "⚖️ Equilibrio", "📍 Nudos", "📏 Geometría", "🔩 Barras", "⚓ Reacciones"])
        for pestana, clave in zip(pestanas, ["Esquema", "Equilibrio", "Nudos", "Geometría", "Barras", "Reacciones"]):
            with pestana:
                bloques[clave]()

    col_d, col_b = st.columns([5, 1])
    with col_d:
        st.markdown(f"""
        <div class="dictamen-bar">
            <div>✔ &nbsp; DICTAMEN: <span class="dictamen-pill">APROBADO</span> | {resultados['dictamen']} ({nombre_archivo})</div>
        </div>
        """, unsafe_allow_html=True)
    with col_b:
        st.download_button(
            label="⬇ Exportar CSV",
            data=construir_csv_resultados(resultados),
            file_name=f"resultados_{os.path.splitext(nombre_archivo)[0]}.csv",
            mime="text/csv",
            use_container_width=True,
        )


# --- PANEL IZQUIERDO PRINCIPAL ---
with st.sidebar:
    st.markdown("""
    <div class="ucacue-brand">
        <div class="ucacue-mark">U</div>
        <div class="ucacue-title">Universidad<br>Católica<br>de Cuenca</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sidebar-label">Módulo</div>', unsafe_allow_html=True)
    modulos = ["Fase 1: Cálculo de vigas", "Fase 2: Cálculo de cerchas"]
    modulo_sel = st.radio(
        "Selecciona el módulo:",
        modulos,
        index=modulos.index(st.session_state.modulo_activo),
        label_visibility="collapsed",
    )
    st.session_state.modulo_activo = modulo_sel

# --- BARRA SUPERIOR ---
st.markdown(f"""
<div class="top-utility-bar">
    <div class="top-pill-left">
        <span class="top-pill-dot">▲</span>
        <span>Ingeniería Civil · UCACUE — {st.session_state.modulo_activo}</span>
    </div>
    <div class="top-right-group">
        <span class="status-ready"><span class="status-dot"></span>Sistema Listo</span>
        <span>☀</span>
        <span class="avatar-d">D</span>
    </div>
</div>
""", unsafe_allow_html=True)

# --- RENDER SEGÚN MÓDULO ---
if st.session_state.modulo_activo == "Fase 1: Cálculo de vigas":
    render_fase_1_vigas()
else:
    render_fase_2_cerchas()

# --- PIE DE BARRA LATERAL ---
with st.sidebar:
    st.markdown(f"<div style='margin-top:8px;'>{SVG_CATEDRAL}</div>", unsafe_allow_html=True)
    st.markdown('<div class="sidebar-footer-motto">Formación que<br>construye futuro</div>', unsafe_allow_html=True)