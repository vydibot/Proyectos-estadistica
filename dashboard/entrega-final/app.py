"""
Tablero para el cliente · Entrega final · Estadística Multidimensional (26158) · Equipo 06 Barrera

Es la presentación al cliente (la Dirección de Cobertura y Equidad Territorial del MEN) en forma de tablero:
seis pantallas, una por minuto, en el orden de la guía de la entrega final:
  1. El problema del cliente          4. Qué hay detrás (factorial con PCFA y PF)
  2. Lo que muestran los datos        5. La recomendación (con el MANOVA por región)
  3. ¿Un número o varios?             6. Lo que no sabemos
Más dos pantallas de consulta: el mapa de Colombia (dónde invertir y en qué, por municipio y por departamento)
y «Municipio», para la pregunta del docente.

Todas las cifras salen de reports/entrega-final/informe-entrega-final.Rmd, que escribe dashboard/entrega-final/datos/.
El mapa usa los límites municipales y departamentales del DANE (MGN 2018, en geo/) y los códigos DIVIPOLA de data/raw/educacion.csv.
Ejecutar desde la raíz del proyecto:   python -m streamlit run dashboard/entrega-final/app.py
"""
from __future__ import annotations

import json
import math
import re
import unicodedata
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

DATOS = Path(__file__).resolve().parent / "datos"
GEO = Path(__file__).resolve().parent / "geo"
RAIZ = Path(__file__).resolve().parents[2]

# ---- Paleta del proyecto (la misma del informe y las láminas) ---------------------------
AZUL, NARANJA, ROJO, MORADO, AQUA, AMBAR, GRIS, TINTA, FONDO = (
    "#2a78d6", "#eb6834", "#b3261e", "#7b2cbf", "#1baf7a", "#e9a03b", "#898781", "#1d1d1b", "#f1f0eb")
COL_ZONA = {"Infraestructura": AZUL, "Tutorías": NARANJA, "Los dos fondos": ROJO, "Ninguno": "#cfcec8"}
COL_METODO = {"PCFA": NARANJA, "PF": AZUL}
COL_CASO = {"Leguízamo": ROJO, "Encino": AZUL, "Sipí": MORADO}

# ---- Pantallas (las seis primeras siguen la guía; las dos últimas son de consulta) -----------
PANTALLAS = [
    {"corto": "1 · Problema", "seccion": "El problema del cliente"},
    {"corto": "2 · Hallazgo", "seccion": "Lo que muestran los datos"},
    {"corto": "3 · ¿Uno o seis?", "seccion": "¿Un número o varios?"},
    {"corto": "4 · Detrás", "seccion": "Qué hay detrás"},
    {"corto": "5 · Decisión", "seccion": "La recomendación"},
    {"corto": "6 · Límites", "seccion": "Lo que no sabemos"},
    {"corto": "🗺️ Mapa", "seccion": "Mapa de Colombia"},
    {"corto": "🔎 Municipio", "seccion": "Consulta"},
]

st.set_page_config(page_title="Dónde invertir en 2025", page_icon="📊", layout="wide", initial_sidebar_state="collapsed")
st.markdown(f"""
<style>
  .block-container {{ padding-top: 2.6rem; padding-bottom: 0.6rem; max-width: 1500px; }}
  html, body, [class*="css"] {{ font-size: 17px; }}
  .cliente {{ color: {GRIS}; font-size: 0.9rem; letter-spacing: 0.04em; }}
  .seccion {{ color: {AZUL}; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; font-size: 0.9rem; margin-top: 0.3rem; }}
  .titular {{ font-size: 2.05rem; font-weight: 800; color: {TINTA}; line-height: 1.15; margin: 0.1rem 0 0.7rem 0; }}
  .kpi {{ background: {FONDO}; border-radius: 10px; padding: 0.7rem 1rem 0.8rem 1rem; height: 100%; }}
  .kpi .v {{ font-size: 2.5rem; font-weight: 800; line-height: 1.05; }}
  .kpi .t {{ color: #52514e; font-size: 0.95rem; line-height: 1.3; margin-top: 0.2rem; }}
  .estrellas {{ background: white; border: 1px solid #e1e0d9; border-left: 5px solid {AZUL}; border-radius: 8px; padding: 0.6rem 1rem; }}
  .estrellas p {{ margin: 0.35rem 0; font-size: 1.02rem; line-height: 1.4; }}
  .tarjeta {{ background: {FONDO}; border-radius: 10px; padding: 0.9rem 1.1rem; height: 100%; }}
  .tarjeta .cab {{ color: {GRIS}; font-weight: 700; font-size: 0.85rem; letter-spacing: 0.06em; text-transform: uppercase; }}
  .tarjeta .v {{ font-size: 2rem; font-weight: 800; line-height: 1.1; margin: 0.2rem 0 0.4rem 0; }}
  .tarjeta p {{ margin: 0.2rem 0; font-size: 1rem; line-height: 1.4; }}
  .caso {{ border-left: 4px solid; padding: 0.3rem 0.8rem; margin: 0.4rem 0; font-size: 0.98rem; line-height: 1.4; }}
  div[data-testid="stHorizontalBlock"] button p {{ font-size: 0.92rem; }}
</style>""", unsafe_allow_html=True)


# ---- Datos ------------------------------------------------------------------------------
@st.cache_data
def cargar():
    d = {f.stem: pd.read_csv(f, encoding="utf-8") for f in DATOS.glob("*.csv")}
    d["cf"] = dict(zip(d["cifras_final"]["clave"], d["cifras_final"]["valor"].astype(str)))
    return d


if not (DATOS / "cifras_final.csv").exists():
    st.error("Faltan los datos del tablero. Teja primero reports/entrega-final/informe-entrega-final.Rmd.")
    st.stop()
D = cargar()
CF = D["cf"]
MUN = D["municipios_2024"].copy()
MUN["Caso"] = MUN["Caso"].fillna("")
CASOS = D["casos"].set_index("Caso")
ss = st.session_state
# El corte compartido vive en una clave propia: Streamlit borra el estado de un deslizador cuando su pantalla no se dibuja,
# así que cada pantalla tiene su deslizador y todos leen y escriben «corte_tipico».
ss.setdefault("corte_tipico", 1.0)


def deslizador_corte(contenedor, etiqueta: str, clave: str) -> float:
    def guardar():
        ss.corte_tipico = ss[clave]
    return contenedor.slider(etiqueta, 0.5, 1.5, value=float(ss.corte_tipico), step=0.1, key=clave, on_change=guardar)


def num(x: float, d: int = 1) -> str:
    s = f"{x:,.{d}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def kpis(items):
    """Fila de cifras grandes: (valor, texto, color)."""
    for col, (v, t, c) in zip(st.columns(len(items)), items):
        col.markdown(f'<div class="kpi"><div class="v" style="color:{c}">{v}</div><div class="t">{t}</div></div>', unsafe_allow_html=True)
    st.write("")


def estrellas(veo: str, significa: str, decide: str):
    st.markdown(f"""<div class="estrellas">
      <p>⭐ <b>Qué veo.</b> {veo}</p>
      <p>⭐ <b>Qué significa para usted.</b> {significa}</p>
      <p>⭐ <b>Qué decide.</b> {decide}</p></div>""", unsafe_allow_html=True)


def caso(nombre: str, texto: str):
    st.markdown(f'<div class="caso" style="border-color:{COL_CASO[nombre]}"><b style="color:{COL_CASO[nombre]}">{nombre}</b> · {texto}</div>',
                unsafe_allow_html=True)


def tarjeta(col, cab, valor, color, texto):
    col.markdown(f'<div class="tarjeta"><div class="cab">{cab}</div><div class="v" style="color:{color}">{valor}</div>'
                 f'<p>{texto}</p></div>', unsafe_allow_html=True)


# Colores de celda en lugar de íconos: verde = entra a su fondo, rojo = se escapa, ámbar = alerta.
CELDA = {"si": "background-color: #d3efe1; color: #0f5c3f", "no": "background-color: #f6d5d2; color: #8a1c15",
         "alerta": "background-color: #fbe6c2; color: #7a4a06", "": ""}


def tabla_coloreada(datos: pd.DataFrame, estados: pd.DataFrame):
    """Devuelve la tabla con el fondo de cada celda según su estado («si», «no», «alerta» o vacío)."""
    return datos.style.apply(lambda _: estados.replace(CELDA), axis=None)


def estilo(fig, alto=420):
    con_titulo = bool(fig.layout.title.text)
    fig.update_layout(height=alto, margin=dict(l=10, r=10, t=86 if con_titulo else 40, b=10), plot_bgcolor="white", paper_bgcolor="white",
                      font=dict(size=15, color=TINTA), hoverlabel=dict(font_size=14),
                      title=dict(y=0.985, yanchor="top", x=0, xanchor="left", font=dict(size=17)),
                      legend=dict(orientation="h", y=1.0, yanchor="bottom", x=0, title=None, font=dict(size=14)))
    fig.update_xaxes(gridcolor="#e1e0d9", zeroline=False)
    fig.update_yaxes(gridcolor="#e1e0d9", zeroline=False)
    return fig


def zona_con_corte(df: pd.DataFrame, corte: float) -> pd.Series:
    acc, tut = df["Acceso"] < -corte, df["LineaMasBaja"] < -corte
    z = pd.Series("Ninguno", index=df.index)
    z[acc] = "Infraestructura"
    z[tut] = "Tutorías"
    z[acc & tut] = "Los dos fondos"
    return z


def municipios_con_corte(corte: float) -> pd.DataFrame:
    df = MUN.copy()
    df["Zona"] = zona_con_corte(df, corte)
    return df


# ---- Estado y encabezado: cliente y navegación ------------------------------------------------
ss.setdefault("pantalla", 0)

st.markdown('<div class="cliente">DIRECCIÓN DE COBERTURA Y EQUIDAD TERRITORIAL · MINISTERIO DE EDUCACIÓN NACIONAL · '
            'DIAGNÓSTICO 2024 PARA LOS FONDOS DE 2025</div>', unsafe_allow_html=True)
for i, (col, p) in enumerate(zip(st.columns(len(PANTALLAS)), PANTALLAS)):
    if col.button(p["corto"], key=f"nav{i}", use_container_width=True, type="primary" if i == ss.pantalla else "secondary"):
        ss.pantalla = i
        st.rerun()

P = PANTALLAS[ss.pantalla]


def encabezado(titular: str):
    st.markdown(f'<div class="seccion">{P["seccion"]}</div><div class="titular">{titular}</div>', unsafe_allow_html=True)


# ==== 1 · El problema del cliente ============================================================
def pantalla_1():
    encabezado("¿Dónde invertir en 2025: en cupos o en tutorías?")
    kpis([(CF["Evaluables"], "municipios para repartir, con los datos de 2024", AZUL),
          ("2 fondos", "<b>cupos</b>, donde los niños no logran entrar, y <b>tutorías</b>, donde entran pero no avanzan o se van", NARANJA),
          (CF["CifrasVeinticuatro"], "cifras: 30 indicadores por municipio. Nadie decide bien leyendo tantas", GRIS),
          (f"{CF['RepDiecinueve']} → {CF['RepVeinticuatro']} %", "repitencia mediana de 2019 a 2024: la urgencia", MORADO)])
    c1, c2 = st.columns([1.5, 1])
    with c1:
        ev = D["evolucion"].rename(columns={"Repitencia mediana (%)": "Repitencia", "Deserción mediana (%)": "Deserción"})
        ev = ev.melt(id_vars="AÑO", value_vars=["Repitencia", "Deserción"], var_name="Indicador", value_name="Mediana de los municipios (%)")
        fig = px.line(ev, x="AÑO", y="Mediana de los municipios (%)", color="Indicador", markers=True,
                      color_discrete_map={"Repitencia": MORADO, "Deserción": ROJO}, title="Desde 2020 se repite mucho más")
        fig.update_traces(line=dict(width=3.5), marker=dict(size=8))
        fig.update_xaxes(title=None, dtick=1)
        st.plotly_chart(estilo(fig, 380), use_container_width=True)
    with c2:
        st.markdown(f"""<div class="tarjeta">
          <div class="cab">Lo que le cuesta equivocarse</div>
          <p>Si manda <b>aulas</b> donde los niños ya entran pero se van, o <b>tutorías</b> donde no hay cupo, el dinero no llega a quien lo necesita.</p>
          <p>Y el municipio que el resumen no ve <b>no recibe nada</b>.</p>
          <div class="cab" style="margin-top:0.8rem">Lo que le traemos</div>
          <p>Un <b>diagnóstico de 2024</b>: dónde están los problemas y quiénes se parecen. <b>No</b> es una predicción de 2025.</p>
          <div class="cab" style="margin-top:0.8rem">Tres municipios que vamos a seguir</div>
          <p><b style="color:{ROJO}">Leguízamo</b> (deserción {CF['LeguiDes']} %), <b style="color:{AZUL}">Encino</b> (cobertura {CF['EncinoCob']} %)
             y <b style="color:{MORADO}">Sipí</b> (repitencia {CF['SipiRep']} %).</p></div>""", unsafe_allow_html=True)


# ==== 2 · Lo que muestran los datos ==========================================================
def pantalla_2():
    encabezado(f"{CF['Atendidos']} municipios necesitan un fondo, y no todos el mismo")
    c1, c2 = st.columns([1.7, 1])
    with c1:
        corte = deslizador_corte(st, "Dónde pone usted el corte (variaciones típicas por debajo del promedio de 2024)", "corte_p2")
        df = municipios_con_corte(corte)
        fig = px.scatter(df, x="Acceso", y="LineaMasBaja", color="Zona", color_discrete_map=COL_ZONA, opacity=0.6,
                         category_orders={"Zona": list(COL_ZONA)}, hover_name="Municipio",
                         hover_data={"Departamento": True, "Cobertura": ":.1f", "Deserción": ":.1f", "Repitencia": ":.1f",
                                     "Acceso": False, "LineaMasBaja": False, "Zona": True},
                         labels={"Acceso": "Acceso: ¿entran los niños?  →", "LineaMasBaja": "Tutorías: ¿avanzan y se quedan?  →"})
        fig.add_vline(x=-corte, line_dash="dash", line_color=TINTA)
        fig.add_hline(y=-corte, line_dash="dash", line_color=TINTA)
        cs = df[df["Caso"] != ""]
        for _, r in cs.iterrows():
            fig.add_trace(go.Scatter(x=[r["Acceso"]], y=[r["LineaMasBaja"]], mode="markers+text", text=[f"<b>{r['Caso']}</b>"],
                                     textposition="middle left" if r["Caso"] != "Sipí" else "middle right",
                                     marker=dict(size=18, color="rgba(0,0,0,0)", line=dict(width=3, color=COL_CASO[r["Caso"]])),
                                     textfont=dict(size=16, color=COL_CASO[r["Caso"]]), showlegend=False, hoverinfo="skip"))
        st.plotly_chart(estilo(fig, 470), use_container_width=True)
    with c2:
        n = df["Zona"].value_counts()
        cupos = n.get("Infraestructura", 0) + n.get("Los dos fondos", 0)
        tut = n.get("Tutorías", 0) + n.get("Los dos fondos", 0)
        ninos = lambda zonas: df.loc[df["Zona"].isin(zonas), "Niños"].sum() / 1e6
        st.write("")
        kpi = lambda v, t, c: st.markdown(f'<div class="kpi" style="margin-bottom:0.6rem"><div class="v" style="color:{c}">{v}</div>'
                                          f'<div class="t">{t}</div></div>', unsafe_allow_html=True)
        kpi(num(cupos, 0), f"municipios para <b>cupos</b> · {num(ninos(['Infraestructura', 'Los dos fondos']), 2)} millones de niños de 5 a 16 años", AZUL)
        kpi(num(tut, 0), f"municipios para <b>tutorías</b> · {num(ninos(['Tutorías', 'Los dos fondos']), 2)} millones de niños", NARANJA)
        kpi(num(n.get("Los dos fondos", 0), 0), "necesitan <b>los dos</b>: por aquí se empieza", ROJO)
    estrellas(f"Entrar y quedarse son problemas distintos: sus indicadores forman {CF['AnguloFlechas']}° en el mapa. No hay grupos naturales: "
              "es una sola nube y el corte lo pone usted.",
              "Un municipio puede tener cupos y aun así perder a sus estudiantes: necesita dos fondos, no uno. "
              "Leguízamo y Sipí necesitan los dos; Encino, cupos.",
              f"Dos fondos separados, empezando por los {CF['ZonaDos']} municipios que necesitan los dos. El corte final lo fija su presupuesto.")


# ==== 3 · ¿Un número o varios? ===============================================================
def pantalla_3():
    encabezado(f"Con un solo número se le escapan {CF['EscapanDesUno']} de los {CF['GrupoDes']} municipios donde más se abandona")
    kpis([("6 números", f"en vez de 30 indicadores: guardan <b>{CF['PctK']}</b> de cada 100 partes de la información", AZUL),
          (f"{CF['EscapanDesUno']} → {CF['EscapanDesSeis']}", f"municipios con deserción alta que se escapan: con 1 número y con 6", ROJO),
          (f"{CF['EscapanCobUno']} → {CF['EscapanCobSeis']}", f"de los {CF['GrupoCob']} municipios sin cupos que se escapan: con 1 número y con 6", AZUL)])
    c1, c2 = st.columns([1.5, 1])
    with c1:
        p = D["pca_costo_en_casos"].copy()
        p["Grupo"] = p["Grupo"].replace({"Cobertura neta de 60 % o menos": "Cobertura ≤ 60 %", "Deserción mayor que 6,5 %": "Deserción > 6,5 %",
                                         "El 10 % con menor aprobación": "Menor aprobación", "El 10 % con más repitencia": "Más repitencia"})
        p["Grupo"] = p["Grupo"] + " (" + p["Municipios"].astype(str) + ")"
        largo = p.melt(id_vars="Grupo", value_vars=["Uno", "Dos", "Seis"], var_name="Resumen", value_name="Se escapan")
        largo["Resumen"] = largo["Resumen"].map({"Uno": "1 número", "Dos": "2 números", "Seis": "6 números"})
        fig = px.bar(largo, x="Grupo", y="Se escapan", color="Resumen", barmode="group", text="Se escapan",
                     color_discrete_map={"1 número": "#cfcec8", "2 números": "#bcd3ef", "6 números": AZUL},
                     title="Municipios de cada grupo que quedan fuera de su fondo (2024)")
        fig.update_traces(textposition="outside", textfont_size=15)
        fig.update_xaxes(title=None)
        fig.update_yaxes(title="Se escapan")
        st.plotly_chart(estilo(fig, 400), use_container_width=True)
    with c2:
        st.markdown("**Los tres casos con cada resumen** (entra a su fondo si queda por debajo de −1: "
                    '<span style="background:#d3efe1;padding:0 6px;border-radius:4px">entra</span> · '
                    '<span style="background:#f6d5d2;padding:0 6px;border-radius:4px">se escapa</span>)', unsafe_allow_html=True)
        filas = [("Encino", "Cupos", "PC1 (un número)", "Acceso con dos", "Acceso con seis"),
                 ("Leguízamo", "Retener", None, "Permanecer con dos", "Permanecer con seis"),
                 ("Sipí", "No repetir", None, None, "No repetir con seis")]
        tabla, estados = [], []
        for nombre, linea, uno, dos, seis in filas:
            v = lambda c: "—" if c is None else num(CASOS.loc[nombre, c], 2)
            e = lambda c: "" if c is None else ("si" if CASOS.loc[nombre, c] < -1 else "no")
            tabla.append({"Caso": nombre, "Fondo": linea, "1 número": v(uno), "2 números": v(dos), "6 números": v(seis)})
            estados.append({"Caso": "", "Fondo": "", "1 número": e(uno), "2 números": e(dos), "6 números": e(seis)})
        st.dataframe(tabla_coloreada(pd.DataFrame(tabla), pd.DataFrame(estados)), hide_index=True, use_container_width=True)
        caso("Encino", f"con {CF['EncinoCob']} % de cobertura, un solo número no lo ve; con seis entra a cupos.")
        caso("Leguízamo", f"con {CF['LeguiDes']} % de deserción, dos números no lo ven; con seis entra a retener.")
        caso("Sipí", "ni con seis entra a «no repetir»: la repitencia es lo más difícil de resumir.")
    estrellas(f"Seis números guardan {CF['PctK']} de cada 100 partes. Con uno se escapan {CF['EscapanCobUno']} municipios sin cupos y "
              f"{CF['EscapanDesUno']} donde se abandona; con seis, ninguno.",
              "Gana leer seis cifras por municipio en vez de 30. Lo que perdería con un índice único son municipios concretos, como Encino.",
              "No usar un índice único. Y mirar qué hay detrás de la repitencia, que es donde está Sipí.")


# ==== 4 · Qué hay detrás (factorial con PCFA y PF) ============================================
def pantalla_4():
    encabezado("Detrás de los indicadores hay tres comportamientos: entrar, irse y repetir")
    cg = D["fa_cargas"]
    top = lambda f: ", ".join(cg.loc[cg[f"{f} · PCFA"].abs().nlargest(3).index, "Variable"].str.lower())
    t1, t2, t3 = st.columns(3)
    tarjeta(t1, "Comportamiento 1", "Entrar", AZUL, f"Se mueven juntas las coberturas netas de todos los niveles ({top('Acceso')}). Es el fondo de <b>cupos</b>.")
    tarjeta(t2, "Comportamiento 2", "Irse", ROJO, f"Sube la deserción y baja la aprobación ({top('Abandonar')}). Es la tutoría para <b>retener</b>.")
    tarjeta(t3, "Comportamiento 3", "Repetir", MORADO, f"Se mueven juntas las repitencias ({top('Repetir')}). Es la tutoría para <b>reforzar</b>.")
    st.write("")
    c1, c2 = st.columns([1.45, 1])
    with c1:
        vista = st.radio("Gráfica", ["¿Qué parte de cada indicador es compartida?", "¿Cuántos encuentra cada método?"], horizontal=True,
                         label_visibility="collapsed")
        if vista.startswith("¿Qué"):
            c = D["fa_comun_y_propio"].sort_values("PCFA")
            fig = go.Figure()
            for _, r in c.iterrows():
                fig.add_trace(go.Scatter(x=[r["PF"] * 100, r["PCFA"] * 100], y=[r["Variable"]] * 2, mode="lines",
                                         line=dict(color=GRIS, width=2.5), showlegend=False, hoverinfo="skip"))
            for m in ["PCFA", "PF"]:
                fig.add_trace(go.Scatter(x=c[m] * 100, y=c["Variable"], mode="markers", name=m, marker=dict(size=14, color=COL_METODO[m]),
                                         hovertemplate="%{y}: %{x:.0f} de cada 100<extra>" + m + "</extra>"))
            fig.update_xaxes(range=[0, 100], title="Parte compartida con los comportamientos (de cada 100)")
            fig.update_layout(title="PCFA cuenta como compartido más que PF; el tamaño del municipio va por su lado")
            st.plotly_chart(estilo(fig, 440), use_container_width=True)
        else:
            g = D["fa_grupos_por_metodo"].copy()
            g["Grupo"] = g["Alerta"].map({"Acceso": "Sin cupos", "Abandonar": "Abandonan", "Repetir": "Más repiten"}) + " (" + g["Municipios"].astype(str) + ")"
            largo = g.melt(id_vars="Grupo", value_vars=["PCFA", "PF"], var_name="Método", value_name="Encontrados")
            fig = px.bar(largo, x="Grupo", y="Encontrados", color="Método", barmode="group", text="Encontrados", color_discrete_map=COL_METODO,
                         title="Municipios de cada grupo que encuentra cada método")
            fig.update_traces(textposition="outside", textfont_size=15)
            fig.update_xaxes(title=None)
            st.plotly_chart(estilo(fig, 440), use_container_width=True)
    with c2:
        kpi = lambda v, t, c: st.markdown(f'<div class="kpi" style="margin-bottom:0.6rem"><div class="v" style="color:{c}">{v}</div>'
                                          f'<div class="t">{t}</div></div>', unsafe_allow_html=True)
        kpi(f"{CF['Cambian']} municipios", f"cambian de alerta según el método; <b>{CF['CambianRep']}</b> de ellos en «repetir»", ROJO)
        kpi(f"{CF['CaptaRepPCFA']} vs {CF['CaptaRepPF']}", f"de los {CF['GrupoRpt']} municipios que más repiten, los que encuentra PCFA y PF", NARANJA)
        caso("Sipí", f"repite {CF['SipiRepPri']} % en primaria y {CF['SipiRepSec']} % en secundaria. Con PCFA tiene alerta; "
                     "con PF no, porque ahí «repetir» es sobre todo repetir en secundaria.")
    estrellas(f"Los dos métodos encuentran los mismos tres comportamientos. PCFA cuenta como compartido {CF['ComunPCFA']} de cada 100 partes "
              f"y PF {CF['ComunPF']}: PCFA lo infla. PF reproduce mejor los datos (error {CF['RmsrPF']} frente a {CF['RmsrPCFA']}).",
              "Para cupos y para retener, el método no cambia la respuesta. Para «repetir» sí: cambia qué municipios ve.",
              f"Usamos PCFA para la lista, porque su pregunta es no dejar a nadie por fuera: encuentra {CF['CaptaRepPCFA']} de los "
              f"{CF['GrupoRpt']} que más repiten, frente a {CF['CaptaRepPF']} con PF.")


# ==== 5 · La recomendación =================================================================
def pantalla_5():
    encabezado("Tres decisiones para repartir los fondos en 2025")
    t1, t2, t3 = st.columns(3)
    tarjeta(t1, "1 · Dos fondos con el mapa", f"{CF['FondoInfra']} y {CF['FondoTut']}", AZUL,
            f"municipios para <b>cupos</b> y para <b>tutorías</b>, con seis números y no con un índice único. "
            f"Primero los <b>{CF['ZonaDos']}</b> que necesitan los dos, como Leguízamo y Sipí.")
    tarjeta(t2, "2 · Tutorías en dos líneas", f"{CF['AlertaAba']} y {CF['AlertaRep']}", MORADO,
            f"municipios para <b>retener</b> al que se va y para <b>reforzar</b> al que repite; solo {CF['AlertaAmbas']} necesitan las dos. "
            "Con la lista de PCFA, para no perder a Sipí.")
    tarjeta(t3, "3 · Municipio por municipio", f"{CF['EtaRegion']} de cada 100", NARANJA,
            f"partes de las diferencias son de región. Con los indicadores se adivina la región de {CF['AciertoRegion']} % de los municipios; "
            f"sin mirarlos, de {CF['BaseRegion']} %. <b>Nada de cuotas regionales.</b>")
    st.write("")
    c1, c2 = st.columns([1.45, 1])
    with c1:
        zr = D["manova_zonas_por_region"].melt(id_vars="Región", var_name="Zona", value_name="%")
        fig = px.bar(zr, x="%", y="Región", color="Zona", orientation="h", color_discrete_map=COL_ZONA, text=zr["%"].round(0),
                     category_orders={"Zona": list(COL_ZONA)}, title="En todas las regiones hay de todo (% de municipios de cada región)")
        fig.update_xaxes(title=None)
        fig.update_yaxes(title=None)
        st.plotly_chart(estilo(fig, 360), use_container_width=True)
    with c2:
        st.markdown(f"""<div class="tarjeta">
          <div class="cab">¿Repartir por región? (MANOVA)</div>
          <p><b>¿Es real?</b> Sí: Pillai {CF['PillaiRegion']}, valor p {CF['PRegion']}. Pero eso solo dice que existe.</p>
          <p><b>¿Es grande?</b> No: la región explica {CF['EtaRegionUno']} de cada 100 partes de cobertura, aprobación, deserción y repitencia.</p>
          <p><b>¿Separa?</b> No: acierta {CF['AciertoRegion']} % frente a {CF['BaseRegion']} % sin mirar los datos.</p>
          <p><b>¿Qué viaja con ella?</b> El tamaño ({CF['PobMin']} niños de mediana en la {CF['PobMinReg']} frente a {CF['PobMax']} en el {CF['PobMaxReg']}),
             pero no explica la diferencia: sin él, la región sigue en {CF['EtaRegionSinTamano']}.</p></div>""", unsafe_allow_html=True)
    lista = municipios_con_corte(ss.corte_tipico)
    lista = lista[lista["Zona"] != "Ninguno"][["Municipio", "Departamento", "Región", "Zona", "Niños", "Cobertura", "Deserción", "Repitencia"]]
    st.download_button(f"⬇ Descargar la lista de municipios por fondo (corte en {num(ss.corte_tipico)})", lista.to_csv(index=False).encode("utf-8-sig"),
                       "municipios_por_fondo_2024.csv", "text/csv")


# ==== 6 · Lo que no sabemos =================================================================
def pantalla_6():
    encabezado("Lo que no sabemos, y qué hace falta para saberlo")
    t1, t2, t3 = st.columns(3)
    tarjeta(t1, "Causas", "Por qué", ROJO,
            f"No sabemos si más cupos reducen el abandono: en 2024 la cobertura y la deserción van por separado (correlación {CF['RCobDes']}). "
            f"Tampoco por qué la repitencia pasó de {CF['RepDiecinueve']} % a {CF['RepVeinticuatro']} % desde 2020: puede ser un cambio en la forma de registrar.")
    tarjeta(t2, "Datos que faltan", f"{CF['CobCien']} municipios", NARANJA,
            "tienen cobertura mayor que 100 %: la población proyectada no cuadra. No hay costos por municipio ni resultados de pruebas: aprobar no es aprender.")
    tarjeta(t3, "Dónde no aplica", f"{CF['ErroresVeinticuatro']} municipios", AZUL,
            "tienen datos mal anotados en 2024 y se revisan a mano. Y no predecimos 2025: para saber si un fondo funciona hay que medir después de invertir.")
    st.write("")
    st.markdown(f"""<div class="tarjeta" style="border-left:5px solid {AZUL}">
      <div class="cab">Lo que le pedimos</div>
      <p style="font-size:1.25rem"><b>1.</b> El costo de atender cada municipio. &nbsp; <b>2.</b> Los resultados de las pruebas Saber. &nbsp;
      <b>3.</b> La validación de los {CF['ErroresVeinticuatro']} municipios con error y de los {CF['CobCien']} con cobertura mayor que 100 %.</p></div>""",
                unsafe_allow_html=True)
    st.write("")
    estrellas("Ocho límites concretos: causas, datos que faltan y casos a los que el diagnóstico no se aplica.",
              "El diagnóstico dice dónde están los problemas en 2024, no por qué ni qué va a pasar en 2025.",
              "Repartir con el diagnóstico y medir después: así sabrá si los fondos funcionaron.")


# ==== Mapa de Colombia: dónde invertir y en qué ================================================
FONDO = {"Infraestructura": "Cupos", "Tutorías": "Tutorías", "Los dos fondos": "Cupos y tutorías", "Ninguno": "Sin fondo"}
COL_FONDO = {FONDO[k]: v for k, v in COL_ZONA.items()}
QUE_HACER = {"Cupos": "aulas, docentes y transporte para que los niños entren",
             "Tutorías": "acompañamiento para que avancen y no se vayan",
             "Cupos y tutorías": "los dos fondos: por aquí se empieza",
             "Sin fondo": "seguimiento con los datos de 2025"}
SIN_DATO = "#f1f0eb"


def _clave(texto: str) -> str:
    """Nombre sin tildes, mayúsculas ni signos, para unir «Bogotá D.C.» con «Bogotá, D.C.»."""
    t = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", t)


def _redondear(c, d: int = 3):
    return [_redondear(x, d) for x in c] if isinstance(c[0], list) else [round(c[0], d), round(c[1], d)]


@st.cache_data
def cargar_mapa():
    """Límites del DANE (MGN 2018) con las coordenadas redondeadas, y los códigos DIVIPOLA de cada municipio."""
    capas = {}
    for nivel, archivo, cod in [("mpio", "co_2018_MGN_MPIO_POLITICO.geojson", "MPIO_CCNCT"), ("dpto", "co_2018_MGN_DPTO_POLITICO.geojson", "DPTO_CCDGO")]:
        g = json.loads((GEO / archivo).read_text(encoding="utf-8"))
        for f in g["features"]:
            f["geometry"]["coordinates"] = _redondear(f["geometry"]["coordinates"])
            f["properties"] = {"cod": f["properties"][cod]}
        capas[nivel] = g
    raw = pd.read_csv(RAIZ / "data" / "raw" / "educacion.csv", dtype=str, encoding="utf-8",
                      usecols=["AÑO", "CÓDIGO_MUNICIPIO", "MUNICIPIO", "CÓDIGO_DEPARTAMENTO", "DEPARTAMENTO"])
    r24 = raw[raw["AÑO"] == "2024"].copy()
    r24["k"] = r24["MUNICIPIO"].map(_clave) + "|" + r24["DEPARTAMENTO"].map(_clave)
    return capas, r24[["k", "CÓDIGO_MUNICIPIO", "CÓDIGO_DEPARTAMENTO", "MUNICIPIO", "DEPARTAMENTO"]]


def datos_mapa(corte: float):
    capas, r24 = cargar_mapa()
    m = municipios_con_corte(corte)
    m["k"] = m["Municipio"].map(_clave) + "|" + m["Departamento"].map(_clave)
    m = m.merge(r24, on="k", how="left").rename(columns={"CÓDIGO_MUNICIPIO": "Codigo", "CÓDIGO_DEPARTAMENTO": "CodDpto"})
    m["Fondo"] = m["Zona"].map(FONDO)
    m["Qué hacer"] = m["Fondo"].map(QUE_HACER)
    aba, rep = m["AbandonarPCFA"] > 1, m["RepetirPCFA"] > 1
    m["Línea de tutoría"] = "—"
    m.loc[aba, "Línea de tutoría"] = "retener al que se va"
    m.loc[rep, "Línea de tutoría"] = "reforzar al que repite"
    m.loc[aba & rep, "Línea de tutoría"] = "retener y reforzar"
    m["Gravedad"] = m[["Acceso", "LineaMasBaja"]].min(axis=1)
    con_poligono = {f["properties"]["cod"] for f in capas["mpio"]["features"]}
    fuera = r24[r24["CÓDIGO_MUNICIPIO"].isin(con_poligono - set(m["Codigo"].dropna()))]
    sin_limite = m[~m["Codigo"].isin(con_poligono)]
    return capas, m, fuera, sin_limite


def resumen_departamentos(m: pd.DataFrame) -> pd.DataFrame:
    n = pd.crosstab([m["CodDpto"], m["Departamento"]], m["Fondo"]).reindex(columns=list(COL_FONDO), fill_value=0).reset_index()
    n["Municipios"] = n[list(COL_FONDO)].sum(axis=1)
    n["Con fondo"] = n["Municipios"] - n["Sin fondo"]
    n["% con fondo"] = 100 * n["Con fondo"] / n["Municipios"]
    ninos = m[m["Fondo"] != "Sin fondo"].groupby("CodDpto")["Niños"].sum()
    n["Niños con fondo"] = n["CodDpto"].map(ninos).fillna(0)
    cupos = n["Cupos"] + n["Cupos y tutorías"]
    tut = n["Tutorías"] + n["Cupos y tutorías"]
    n["Lo que más necesita"] = "Ningún fondo"
    n.loc[(n["Con fondo"] > 0) & (tut > cupos), "Lo que más necesita"] = "Más tutorías"
    n.loc[(n["Con fondo"] > 0) & (cupos > tut), "Lo que más necesita"] = "Más cupos"
    n.loc[(n["Con fondo"] > 0) & (cupos == tut), "Lo que más necesita"] = "Cupos y tutorías por igual"
    return n


# El mapa usa MapLibre con fondo blanco: no descarga mosaicos ni costas, así funciona aunque falle el internet del salón.
NUEVO_MAPA = hasattr(px, "choropleth_map")          # plotly >= 5.24; si no, la versión «mapbox» (igual de offline)
coropleta = px.choropleth_map if NUEVO_MAPA else px.choropleth_mapbox
Capa = go.Choroplethmap if NUEVO_MAPA else go.Choroplethmapbox


def capa_fija(geo, codigos, relleno="rgba(0,0,0,0)", borde=TINTA, ancho=1.1, textos=None, plantilla=None):
    """Capa de un solo color: bordes de departamentos (sin relleno) o áreas sin datos (gris claro)."""
    codigos = list(codigos)
    return Capa(geojson=geo, locations=codigos, z=[0] * len(codigos), featureidkey="properties.cod",
                colorscale=[[0, relleno], [1, relleno]], showscale=False, marker_line_color=borde, marker_line_width=ancho,
                text=textos, hovertemplate=plantilla, hoverinfo=None if plantilla else "skip")


def _puntos(c):
    if isinstance(c[0], (int, float)):
        yield c
    else:
        for x in c:
            yield from _puntos(x)


def encuadre(geo, codigos, ancho=880, alto=700):
    """Centro y zoom para que quepan los polígonos elegidos (proyección de Mercator, mosaicos de 512 px)."""
    codigos = set(codigos)
    pts = [p for f in geo["features"] if f["properties"]["cod"] in codigos for p in _puntos(f["geometry"]["coordinates"])]
    lon0, lon1 = min(p[0] for p in pts), max(p[0] for p in pts)
    lat0, lat1 = min(p[1] for p in pts), max(p[1] for p in pts)
    y = lambda lat: math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))
    z_lon = math.log2(ancho * 360 / (512 * max(lon1 - lon0, 0.05)))
    z_lat = math.log2(alto * 2 * math.pi / (512 * max(y(lat1) - y(lat0), 0.001)))
    lat_c = math.degrees(2 * math.atan(math.exp((y(lat0) + y(lat1)) / 2)) - math.pi / 2)
    return dict(lon=(lon0 + lon1) / 2, lat=lat_c), min(z_lon, z_lat) - 0.15


def lienzo(fig, centro, zoom, alto=700):
    vista = dict(style="white-bg", center=centro, zoom=zoom)
    fig.update_layout(**({"map": vista} if NUEVO_MAPA else {"mapbox": vista}))
    fig.update_layout(height=alto, margin=dict(l=0, r=0, t=10, b=0), paper_bgcolor="white", font=dict(size=15, color=TINTA),
                      hoverlabel=dict(font_size=14, bgcolor="white", align="left"), separators=",.",
                      legend=dict(orientation="h", y=1.0, yanchor="bottom", x=0, title=None, font=dict(size=14)))
    return fig


def pantalla_mapa():
    corte = ss.corte_tipico
    capas, m, fuera, sin_limite = datos_mapa(corte)
    encabezado("Dónde invertir y en qué, municipio por municipio")
    c1, c2, c3, c4 = st.columns([1, 1.3, 1.3, 1.5])
    nivel = c1.radio("Ver por", ["Municipios", "Departamentos"], horizontal=True)
    if nivel == "Municipios":
        color = c2.selectbox("Color del mapa", ["En qué invertir", "Cobertura neta (%)", "Deserción (%)", "Repitencia (%)"])
    else:
        color = c2.selectbox("Color del mapa", ["Municipios con fondo (%)", "Niños en municipios con fondo", "Lo que más necesita"])
    deptos = ["Todo el país"] + sorted(m["Departamento"].unique())
    depto = c3.selectbox("Acercar a un departamento", deptos)
    corte = deslizador_corte(c4, "Corte (el mismo de la pantalla 2)", "corte_mapa")
    sel = m if depto == "Todo el país" else m[m["Departamento"] == depto]
    cod_sel = sorted(sel["CodDpto"].dropna().unique())
    todos_dpto = [f["properties"]["cod"] for f in capas["dpto"]["features"]]

    izq, der = st.columns([1.6, 1])
    with izq:
        if nivel == "Municipios":
            vista = sel[sel["Codigo"].notna()]
            datos_hover = ["Departamento", "Fondo", "Qué hacer", "Línea de tutoría", "Niños", "Cobertura", "Deserción", "Repitencia"]
            plantilla = ("<b>%{hovertext}</b> · %{customdata[0]}<br>Fondo: <b>%{customdata[1]}</b> (%{customdata[2]})"
                         "<br>Línea de tutoría: %{customdata[3]}<br>%{customdata[4]:,.0f} niños de 5 a 16 años"
                         "<br>Cobertura %{customdata[5]:.1f} % · deserción %{customdata[6]:.1f} % · repitencia %{customdata[7]:.1f} %<extra></extra>")
            if color == "En qué invertir":
                fig = coropleta(vista, geojson=capas["mpio"], locations="Codigo", featureidkey="properties.cod", color="Fondo", opacity=1,
                                    color_discrete_map=COL_FONDO, category_orders={"Fondo": list(COL_FONDO)},
                                    hover_name="Municipio", custom_data=datos_hover)
            else:
                var, escala, invertir = {"Cobertura neta (%)": ("Cobertura", "Blues", True), "Deserción (%)": ("Deserción", "Reds", False),
                                         "Repitencia (%)": ("Repitencia", "Purples", False)}[color]
                lo, hi = m[var].quantile([0.02, 0.98])
                fig = coropleta(vista, geojson=capas["mpio"], locations="Codigo", featureidkey="properties.cod", color=var, opacity=1,
                                    color_continuous_scale=escala + ("_r" if invertir else ""), range_color=(lo, hi),
                                    hover_name="Municipio", custom_data=datos_hover)
                fig.update_layout(coloraxis_colorbar=dict(title=dict(text=f"{var} (%)", side="right"), thickness=14, len=0.7))
            fig.update_traces(hovertemplate=plantilla, marker_line_color="white", marker_line_width=0.3)
            if depto == "Todo el país" and len(fuera):
                fig.add_trace(capa_fija(capas["mpio"], fuera["CÓDIGO_MUNICIPIO"], relleno=SIN_DATO, borde="white", ancho=0.3,
                                        textos=fuera["MUNICIPIO"].tolist(),
                                        plantilla="<b>%{text}</b><br>Área no municipalizada: no entra en el diagnóstico<extra></extra>"))
            fig.add_trace(capa_fija(capas["dpto"], todos_dpto if depto == "Todo el país" else cod_sel))
        else:
            dep = resumen_departamentos(m)
            vista = dep if depto == "Todo el país" else dep[dep["Departamento"] == depto]
            datos_hover = ["Municipios", "Cupos", "Tutorías", "Cupos y tutorías", "Sin fondo", "Niños con fondo", "% con fondo", "Lo que más necesita"]
            plantilla = ("<b>%{hovertext}</b> · %{customdata[0]} municipios<br>Lo que más necesita: <b>%{customdata[7]}</b>"
                         "<br>Cupos: %{customdata[1]} · Tutorías: %{customdata[2]} · Los dos: %{customdata[3]} · Sin fondo: %{customdata[4]}"
                         "<br>%{customdata[6]:.0f} % de sus municipios con fondo · %{customdata[5]:,.0f} niños en ellos<extra></extra>")
            if color == "Lo que más necesita":
                col_nec = {"Más cupos": AZUL, "Más tutorías": NARANJA, "Cupos y tutorías por igual": ROJO, "Ningún fondo": "#cfcec8"}
                fig = coropleta(vista, geojson=capas["dpto"], locations="CodDpto", featureidkey="properties.cod", color="Lo que más necesita", opacity=1,
                                    color_discrete_map=col_nec, category_orders={"Lo que más necesita": list(col_nec)},
                                    hover_name="Departamento", custom_data=datos_hover)
            else:
                var = "% con fondo" if color.startswith("Municipios") else "Niños con fondo"
                fig = coropleta(vista, geojson=capas["dpto"], locations="CodDpto", featureidkey="properties.cod", color=var, opacity=1,
                                    color_continuous_scale="Oranges", hover_name="Departamento", custom_data=datos_hover)
                fig.update_layout(coloraxis_colorbar=dict(title=dict(text=color, side="right"), thickness=14, len=0.7))
            fig.update_traces(hovertemplate=plantilla, marker_line_color="white", marker_line_width=1)
        centro, zoom = encuadre(capas["dpto"], todos_dpto if depto == "Todo el país" else cod_sel)
        st.plotly_chart(lienzo(fig, centro, zoom), use_container_width=True, config={"scrollZoom": True, "displaylogo": False})

    with der:
        n = sel["Fondo"].value_counts()
        cupos = n.get("Cupos", 0) + n.get("Cupos y tutorías", 0)
        tut = n.get("Tutorías", 0) + n.get("Cupos y tutorías", 0)
        donde = "en el país" if depto == "Todo el país" else f"en {depto}"
        kpi = lambda v, t, c: st.markdown(f'<div class="kpi" style="margin-bottom:0.5rem"><div class="v" style="color:{c};font-size:2.1rem">{v}</div>'
                                          f'<div class="t">{t}</div></div>', unsafe_allow_html=True)
        k1, k2 = st.columns(2)
        with k1:
            kpi(num(cupos, 0), f"municipios para <b>cupos</b> {donde}", AZUL)
            kpi(num(n.get("Cupos y tutorías", 0), 0), "necesitan <b>los dos</b>", ROJO)
        with k2:
            kpi(num(tut, 0), f"municipios para <b>tutorías</b> {donde}", NARANJA)
            ninos = sel.loc[sel["Fondo"] != "Sin fondo", "Niños"].sum()
            kpi(num(ninos / 1e6, 2) if ninos >= 1e6 else num(ninos, 0), ("millones de niños" if ninos >= 1e6 else "niños") + " de 5 a 16 años en ellos", MORADO)
        if nivel == "Departamentos" and depto == "Todo el país":
            dep = resumen_departamentos(m).sort_values("Con fondo")
            dep["Departamento"] = dep["Departamento"].replace({"Archipiélago de San Andrés, Providencia y Santa Catalina": "San Andrés"})
            largo = dep.melt(id_vars="Departamento", value_vars=["Cupos", "Cupos y tutorías", "Tutorías"], var_name="Fondo", value_name="N")
            largo = largo.rename(columns={"N": "Municipios"})
            fig = px.bar(largo, x="Municipios", y="Departamento", color="Fondo", orientation="h", color_discrete_map=COL_FONDO,
                         category_orders={"Fondo": ["Cupos", "Cupos y tutorías", "Tutorías"]}, title="Municipios con fondo en cada departamento")
            fig.update_yaxes(title=None, tickfont=dict(size=12), tickmode="linear", dtick=1)
            fig.update_xaxes(title=None)
            fig.update_traces(marker_line_width=0)
            st.plotly_chart(estilo(fig, 600), use_container_width=True)
        else:
            orden = {"Cupos y tutorías": 0, "Cupos": 1, "Tutorías": 2}
            pri = sel[sel["Fondo"] != "Sin fondo"].assign(o=lambda d: d["Fondo"].map(orden)).sort_values(["o", "Gravedad"])
            st.markdown(f"**Por dónde empezar** {donde} (primero los que necesitan los dos fondos, y entre ellos los más rezagados)")
            tabla = pri[["Municipio", "Departamento", "Fondo", "Línea de tutoría", "Niños", "Cobertura", "Deserción", "Repitencia"]]
            if depto != "Todo el país":
                tabla = tabla.drop(columns="Departamento")
            st.dataframe(tabla, hide_index=True, use_container_width=True, height=330,
                         column_config={"Niños": st.column_config.NumberColumn(format="%d"),
                                        "Cobertura": st.column_config.NumberColumn("Cobertura %", format="%.1f"),
                                        "Deserción": st.column_config.NumberColumn("Deserción %", format="%.1f"),
                                        "Repitencia": st.column_config.NumberColumn("Repitencia %", format="%.1f")})
            st.download_button(f"⬇ Descargar esta lista ({len(pri)} municipios)", tabla.to_csv(index=False).encode("utf-8-sig"),
                               f"donde_invertir_{_clave(depto)}.csv", "text/csv")
    notas = [f"Corte en {num(corte)}" + (" (el del informe)" if abs(corte - 1) < 1e-9 else "") + ". Límites del DANE (Marco Geoestadístico Nacional 2018)."]
    for _, r in sin_limite.iterrows():
        notas.append(f"{r['Municipio']} ({r['Departamento']}) no tiene límite en el mapa de 2018: su fondo es «{r['Fondo']}».")
    st.caption(" ".join(notas) + " Use la rueda del ratón para acercar y pase el cursor por un municipio para ver qué necesita.")
    dep = resumen_departamentos(m)
    con = int((dep["Con fondo"] > 0).sum())
    top = dep.sort_values("Con fondo", ascending=False).iloc[0]
    dep["% los dos"] = 100 * dep["Cupos y tutorías"] / dep["Municipios"]
    casi = dep[dep["% los dos"] >= 50].sort_values("% los dos", ascending=False)
    nombres = list(casi["Departamento"])
    casi_txt = (", ".join(nombres[:-1]) + " y " + nombres[-1]) if len(nombres) > 1 else (nombres[0] if nombres else "ningún departamento")
    estrellas(f"Hay municipios con fondo en {con} de los {len(dep)} departamentos. {top['Departamento']} es el que más tiene "
              f"({top['Con fondo']} de {top['Municipios']}), pero en {casi_txt} la mitad o más de los municipios necesitan los dos fondos.",
              "Contar por departamento engaña: uno grande suma muchos municipios aunque la mayoría estén bien, y uno pequeño suma pocos "
              "aunque casi todos estén mal. Lo que decide es cada municipio.",
              "Mandar cada fondo a sus municipios con esta lista, empezando por los que necesitan los dos, y no repartir cuotas por departamento ni por región.")


# ==== Consulta: su municipio =================================================================
def pantalla_consulta():
    encabezado("Consulte cualquier municipio de 2024")
    municipios = municipios_con_corte(ss.corte_tipico)
    nombres = (municipios["Municipio"] + " (" + municipios["Departamento"] + ")").tolist()
    elegido = st.selectbox("Municipio", nombres, index=nombres.index("Sipí (Chocó)") if "Sipí (Chocó)" in nombres else 0)
    r = municipios.iloc[nombres.index(elegido)]
    kpis([(f"{num(r['Cobertura'])} %", "cobertura neta", AZUL), (f"{num(r['Aprobación'])} %", "aprobación", AQUA),
          (f"{num(r['Deserción'])} %", "deserción", ROJO), (f"{num(r['Repitencia'])} %", "repitencia", MORADO),
          (r["Zona"], f"zona con el corte en {num(ss.corte_tipico)} · {r['Región']} · {num(r['Niños'], 0)} niños de 5 a 16 años", COL_ZONA[r["Zona"]])])
    est = lambda alerta: "alerta" if alerta else ""
    c1, c2 = st.columns(2)
    c1.markdown('**En el resumen** (entra a su fondo si queda por debajo de −1; '
                '<span style="background:#fbe6c2;padding:0 6px;border-radius:4px">en alerta</span>)', unsafe_allow_html=True)
    lect = [("Un número (PC1)", "PC1"), ("Acceso con dos", "AccesoDos"), ("Acceso con seis", "Acceso"),
            ("Aprender", "Aprender"), ("Permanecer", "Permanecer"), ("No repetir", "NoRepetir")]
    c1.dataframe(tabla_coloreada(pd.DataFrame({"Lectura": [t for t, _ in lect], "Valor": [num(r[c], 2) for _, c in lect]}),
                                 pd.DataFrame({"Lectura": [""] * len(lect), "Valor": [est(r[c] < -1) for _, c in lect]})),
                 hide_index=True, use_container_width=True)
    c2.markdown("**En los tres comportamientos**" + (" · *cambia de alerta según el método*" if r["CambiaMetodo"] else ""))
    comp = [("Entrar (alerta si < −1)", "Acceso", lambda v: v < -1), ("Irse (alerta si > 1)", "Abandonar", lambda v: v > 1),
            ("Repetir (alerta si > 1)", "Repetir", lambda v: v > 1)]
    c2.dataframe(tabla_coloreada(
        pd.DataFrame({"Comportamiento": [t for t, _, _ in comp], "PCFA": [num(r[c + "PCFA"], 2) for _, c, _ in comp],
                      "PF": [num(r[c + "PF"], 2) for _, c, _ in comp]}),
        pd.DataFrame({"Comportamiento": [""] * 3, "PCFA": [est(f(r[c + "PCFA"])) for _, c, f in comp],
                      "PF": [est(f(r[c + "PF"])) for _, c, f in comp]})),
        hide_index=True, use_container_width=True)


[pantalla_1, pantalla_2, pantalla_3, pantalla_4, pantalla_5, pantalla_6, pantalla_mapa, pantalla_consulta][ss.pantalla]()

# ---- Pie: avanzar y retroceder --------------------------------------------------------------
st.write("")
a, _, b = st.columns([1, 6, 1])
if a.button("← Anterior", use_container_width=True, disabled=ss.pantalla == 0):
    ss.pantalla -= 1
    st.rerun()
if b.button("Siguiente →", use_container_width=True, disabled=ss.pantalla == len(PANTALLAS) - 1):
    ss.pantalla += 1
    st.rerun()
st.caption("Datos: Ministerio de Educación Nacional, 2011-2024 (educacion_limpio.csv). Cálculos del Equipo 06 · Barrera: "
           "David Santiago Lugo Piñeros · Luisa Fernanda Velasco López · Jairo Arturo Barrera Mosquera · Gabriela Martínez Silva.")
