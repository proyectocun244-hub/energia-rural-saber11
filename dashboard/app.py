"""Tablero de control: cobertura eléctrica rural y rendimiento en Saber 11 (Colombia, 2019–2022).

Lee el modelo dimensional (esquema estrella) que genera el cuaderno ACA2:
    data/dw/modelo_dimensional.sqlite
Ejecutar desde la raíz del repositorio:
    pip install -r dashboard/requirements.txt
    streamlit run dashboard/app.py
"""
import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data/dw/modelo_dimensional.sqlite"
BANDAS = ["Baja (<70 %)", "Media (70–95 %)", "Alta (≥95 %)"]
COLORES_BANDA = {"Baja (<70 %)": "#eb6834", "Media (70–95 %)": "#8a8984", "Alta (≥95 %)": "#2a78d6"}

st.set_page_config(page_title="Cobertura eléctrica rural y Saber 11", layout="wide")


def es(x, d=1):
    """Formato numérico en español (punto de miles, coma decimal)."""
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


@st.cache_data
def cargar():
    with sqlite3.connect(DB) as con:
        hechos = pd.read_sql(
            """
            SELECT f.*, m.municipio, m.departamento, m.region, b.banda_icee, c.icee_rural, c.icee_urbano,
                   c.vt_rural, c.vcs_rural, t.periodo
            FROM fact_saber11_rural f
            JOIN dim_municipio m ON f.cod_mpio = m.cod_mpio
            JOIN dim_banda_icee b ON f.id_banda = b.id_banda
            JOIN dim_tiempo t ON f.anio = t.anio
            JOIN fact_cobertura c ON f.cod_mpio = c.cod_mpio AND f.anio = c.anio
            """,
            con,
        )
        cobertura = pd.read_sql(
            """
            SELECT c.anio, m.region, SUM(c.vcs_rural) AS vcs, SUM(c.vt_rural) AS vt
            FROM fact_cobertura c JOIN dim_municipio m ON c.cod_mpio = m.cod_mpio
            GROUP BY c.anio, m.region
            """,
            con,
        )
    return hechos, cobertura


if not DB.exists():
    st.error("No se encontró data/dw/modelo_dimensional.sqlite. Ejecute primero el cuaderno ACA2.")
    st.stop()

hechos, cobertura = cargar()

# ---- Filtros -------------------------------------------------------------------------------------------------
st.sidebar.header("Filtros")
anios = st.sidebar.multiselect("Año", sorted(hechos["anio"].unique()), default=sorted(hechos["anio"].unique()))
regiones = st.sidebar.multiselect("Región", sorted(hechos["region"].unique()), default=sorted(hechos["region"].unique()))
bandas = st.sidebar.multiselect("Banda de cobertura rural (ICEE)", BANDAS, default=BANDAS)
deptos = st.sidebar.multiselect("Departamento (opcional)", sorted(hechos["departamento"].dropna().unique()))
st.sidebar.caption("Fuentes: ICFES (Saber 11, CC BY-SA 4.0) y UPME (ICEE). Unidad: municipio–año, estudiantes de sedes rurales.")

f = hechos[hechos["anio"].isin(anios) & hechos["region"].isin(regiones) & hechos["banda_icee"].isin(bandas)]
if deptos:
    f = f[f["departamento"].isin(deptos)]
if f.empty:
    st.warning("No hay datos con esos filtros.")
    st.stop()

# ---- KPIs ----------------------------------------------------------------------------------------------------
st.title("Cobertura eléctrica rural y rendimiento en Saber 11")
st.caption("Municipios con estudiantes de sedes rurales, calendario A, 2019, 2020 y 2022. KPIs definidos en el protocolo de evaluación (sección 7.9).")

kpi1 = f["suma_puntaje"].sum() / f["n_estudiantes"].sum()
con_urb = f[f["n_estudiantes_urbano"].notna()]
kpi2 = (con_urb["suma_puntaje_urbano"].sum() / con_urb["n_estudiantes_urbano"].sum()
        - con_urb["suma_puntaje"].sum() / con_urb["n_estudiantes"].sum()) if len(con_urb) else float("nan")
kpi3 = 100 * f["vcs_rural"].sum() / f["vt_rural"].sum()
media_banda = f.groupby("banda_icee")["punt_global"].mean()
kpi4 = media_banda.get("Alta (≥95 %)", float("nan")) - media_banda.get("Baja (<70 %)", float("nan"))
kpi5 = f["icee_rural"].corr(f["punt_global"], method="spearman") if len(f) > 3 else float("nan")

c = st.columns(5)
c[0].metric("KPI 1 · Puntaje global rural", es(kpi1), help="Σ puntajes / Σ estudiantes rurales")
c[1].metric("KPI 2 · Brecha urbano–rural", f"{es(kpi2)} pts", help="Puntaje urbano − rural, municipios con ambas zonas")
c[2].metric("KPI 3 · ICEE rural", f"{es(kpi3)} %", help="Σ viviendas rurales con servicio / Σ viviendas rurales")
c[3].metric("KPI 4 · Alta − Baja", f"{es(kpi4)} pts", help="Puntaje medio banda Alta − banda Baja")
c[4].metric("KPI 5 · ρ de Spearman", es(kpi5, 2), help="Asociación ICEE rural – puntaje rural")
st.caption(f"{es(len(f), 0)} municipio–año · {es(f['cod_mpio'].nunique(), 0)} municipios · {es(f['n_estudiantes'].sum(), 0)} estudiantes rurales")

# ---- Gráficas ------------------------------------------------------------------------------------------------
izq, der = st.columns(2)
with izq:
    fig = px.scatter(f, x="icee_rural", y="punt_global", color="banda_icee", color_discrete_map=COLORES_BANDA,
                     category_orders={"banda_icee": BANDAS}, opacity=0.55, trendline="lowess", trendline_scope="overall",
                     hover_data=["municipio", "departamento", "anio", "n_estudiantes"],
                     labels={"icee_rural": "ICEE rural del municipio (%)", "punt_global": "Puntaje global rural", "banda_icee": "Banda"},
                     trendline_color_override="#1f1f1f",
                     title="El puntaje rural sube con la cobertura eléctrica")
    fig.for_each_trace(lambda t: t.update(name="Tendencia (LOWESS)", line=dict(width=3)) if t.mode == "lines" else None)
    fig.update_layout(legend=dict(orientation="h", y=-0.2), margin=dict(t=50, b=10))
    st.plotly_chart(fig, use_container_width=True)
with der:
    tb = f.groupby(["anio", "banda_icee"], as_index=False).agg(puntaje=("punt_global", "mean"), municipios=("cod_mpio", "size"))
    fig = px.bar(tb, x="anio", y="puntaje", color="banda_icee", barmode="group", color_discrete_map=COLORES_BANDA,
                 category_orders={"banda_icee": BANDAS}, text_auto=".1f", hover_data=["municipios"],
                 labels={"anio": "Año", "puntaje": "Puntaje global rural medio", "banda_icee": "Banda"},
                 title="Puntaje medio por banda de cobertura y año")
    fig.update_xaxes(type="category"); fig.update_yaxes(range=[180, tb["puntaje"].max() + 15])
    fig.update_layout(legend=dict(orientation="h", y=-0.2), margin=dict(t=50, b=10))
    st.plotly_chart(fig, use_container_width=True)

izq, der = st.columns(2)
with izq:
    dep = (f.groupby("departamento", as_index=False)
             .agg(icee=("icee_rural", "mean"), puntaje=("punt_global", "mean"), municipios=("cod_mpio", "nunique"))
             .sort_values("icee"))
    fig = px.bar(dep, y="departamento", x="icee", color="puntaje", color_continuous_scale="Blues", orientation="h",
                 hover_data=["municipios"], labels={"icee": "ICEE rural medio (%)", "departamento": "", "puntaje": "Puntaje"},
                 title="Cobertura rural y puntaje por departamento")
    fig.update_layout(height=max(380, 18 * len(dep)), margin=dict(t=50, b=10))
    st.plotly_chart(fig, use_container_width=True)
with der:
    cob = cobertura[cobertura["region"].isin(regiones)].copy()
    cob["icee"] = 100 * cob["vcs"] / cob["vt"]
    fig = px.line(cob, x="anio", y="icee", color="region", markers=True,
                  labels={"anio": "Año", "icee": "ICEE rural (%)", "region": "Región"},
                  title="ICEE rural por región, 2019–2024 (todos los municipios UPME)")
    fig.update_layout(legend=dict(orientation="h", y=-0.2), margin=dict(t=50, b=10))
    st.plotly_chart(fig, use_container_width=True)

# ---- Priorización --------------------------------------------------------------------------------------------
st.subheader("Municipios prioritarios: baja cobertura y bajo puntaje")
umbral = st.slider("Puntaje rural por debajo del percentil", 5, 50, 25, step=5)
lim = f["punt_global"].quantile(umbral / 100)
prior = (f[(f["icee_rural"] < 70) & (f["punt_global"] <= lim)]
         [["anio", "municipio", "departamento", "region", "icee_rural", "punt_global", "n_estudiantes"]]
         .sort_values(["anio", "icee_rural"]).rename(columns={"icee_rural": "ICEE rural (%)", "punt_global": "Puntaje rural",
                                                               "n_estudiantes": "Estudiantes", "anio": "Año"}))
st.caption(f"ICEE rural < 70 % y puntaje ≤ {es(lim)} (percentil {umbral}). {es(len(prior), 0)} municipio–año.")
st.dataframe(prior.round(1), use_container_width=True, hide_index=True)
st.download_button("Descargar lista (CSV)", prior.to_csv(index=False).encode("utf-8"), "municipios_prioritarios.csv", "text/csv")
st.caption("Asociaciones descriptivas, no efectos causales. Datos agregados por municipio: no se trasladan a estudiantes individuales.")
