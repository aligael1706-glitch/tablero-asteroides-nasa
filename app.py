"""
Tablero de asteroides cercanos a la Tierra con la API NeoWs de la NASA.
Herramientas de Visualización · IDIA223-4 · Evaluación EC.03.02
Autor: Ali Gael López Casimiro
Fuente de datos: NASA Near Earth Object Web Service (NeoWs), api.nasa.gov
"""

import requests
import pandas as pd
import plotly.express as px
import streamlit as st

# ---------------------------------------------------------------- Configuración
st.set_page_config(
    page_title="Asteroides cercanos a la Tierra · NASA NeoWs",
    page_icon="☄️",
    layout="wide",
)

API_URL = "https://api.nasa.gov/neo/rest/v1/feed"
FECHA_INICIO = "2026-10-16"
FECHA_FIN = "2026-12-03"
# La API NeoWs acepta como máximo 7 días por consulta.
VENTANAS = [
    ("2026-10-16", "2026-10-22"),
    ("2026-10-23", "2026-10-29"),
    ("2026-10-30", "2026-11-05"),
    ("2026-11-06", "2026-11-12"),
    ("2026-11-13", "2026-11-19"),
    ("2026-11-20", "2026-11-26"),
    ("2026-11-27", "2026-12-03"),
]

AUTOR = "Ali Gael López Casimiro"
MATERIA = "Herramientas de Visualización · IDIA223-4"


# ---------------------------------------------------------------- Llave de la API
def obtener_llave():
    """Lee la llave desde los secretos de Streamlit. Nunca va escrita en el código."""
    try:
        llave = st.secrets["api_key"]
    except Exception:
        llave = None
    if not llave or llave in ("", "PON_AQUI_TU_LLAVE", "TU_LLAVE_AQUI"):
        st.error(
            "Falta la llave de la API de la NASA. "
            "Configura `api_key` en `.streamlit/secrets.toml` (local) "
            "o en los Secrets de Streamlit Community Cloud para usar el tablero."
        )
        st.stop()
    return llave


# ---------------------------------------------------------------- Consulta y limpieza
@st.cache_data(ttl=3600)
def cargar_datos(api_key):
    """Consulta la API NeoWs en ventanas de 7 días, aplana el JSON y limpia los datos."""
    filas = []
    for inicio, fin in VENTANAS:
        respuesta = requests.get(
            API_URL,
            params={"start_date": inicio, "end_date": fin, "api_key": api_key},
            timeout=30,
        )
        respuesta.raise_for_status()
        datos = respuesta.json()
        for fecha, asteroides in datos["near_earth_objects"].items():
            for ast in asteroides:
                for acercamiento in ast["close_approach_data"]:
                    diametro = ast["estimated_diameter"]["kilometers"]
                    filas.append(
                        {
                            "fecha": acercamiento["close_approach_date"],
                            "nombre": ast["name"],
                            "magnitud_absoluta": ast["absolute_magnitude_h"],
                            "diametro_min_km": diametro["estimated_diameter_min"],
                            "diametro_max_km": diametro["estimated_diameter_max"],
                            "velocidad_kmh": float(
                                acercamiento["relative_velocity"]["kilometers_per_hour"]
                            ),
                            "distancia_km": float(acercamiento["miss_distance"]["kilometers"]),
                            "cuerpo_orbita": acercamiento["orbiting_body"],
                            "peligroso": "Sí"
                            if ast["is_potentially_hazardous_asteroid"]
                            else "No",
                        }
                    )
    df = pd.DataFrame(filas)
    df["fecha"] = pd.to_datetime(df["fecha"])
    df = df.drop_duplicates(subset=["nombre", "fecha"]).reset_index(drop=True)
    df["mes"] = df["fecha"].dt.strftime("%Y-%m")
    df["rango_diametro"] = pd.cut(
        df["diametro_max_km"],
        bins=[0, 0.1, 0.5, 1.0, 3.0],
        labels=["menor a 0.1 km", "0.1 a 0.5 km", "0.5 a 1 km", "más de 1 km"],
    )
    return df


# ---------------------------------------------------------------- Navegación (vista con enlace propio)
params = st.query_params
vista_inicial = params.get("vista", "Tablero")
if vista_inicial not in ("Tablero", "Informe"):
    vista_inicial = "Tablero"

st.sidebar.title("☄️ Asteroides cercanos")
vista = st.sidebar.radio(
    "Sección",
    ["Tablero", "Informe"],
    index=["Tablero", "Informe"].index(vista_inicial),
)
st.query_params["vista"] = vista

# ---------------------------------------------------------------- Carga de datos
api_key = obtener_llave()
with st.spinner("Consultando la API NeoWs de la NASA..."):
    df = cargar_datos(api_key)

# ---------------------------------------------------------------- Filtros
st.sidebar.header("Filtros")
fecha_min = df["fecha"].min().date()
fecha_max = df["fecha"].max().date()
rango_fechas = st.sidebar.slider(
    "Rango de fechas",
    min_value=fecha_min,
    max_value=fecha_max,
    value=(fecha_min, fecha_max),
)
opciones_peligro = st.sidebar.multiselect(
    "Potencialmente peligroso",
    options=["Sí", "No"],
    default=["Sí", "No"],
)
diametro_min = st.sidebar.slider(
    "Diámetro máximo mínimo (km)",
    min_value=0.0,
    max_value=float(df["diametro_max_km"].max()),
    value=0.0,
    step=0.05,
)

df_f = df[
    (df["fecha"].dt.date >= rango_fechas[0])
    & (df["fecha"].dt.date <= rango_fechas[1])
    & (df["peligroso"].isin(opciones_peligro))
    & (df["diametro_max_km"] >= diametro_min)
].copy()

# ---------------------------------------------------------------- Encabezado
st.title("Asteroides cercanos a la Tierra")
st.markdown(
    f"**Autor:** {AUTOR} · **Materia:** {MATERIA}  \n"
    "Fuente: NASA Near Earth Object Web Service (NeoWs), api.nasa.gov"
)

# ---------------------------------------------------------------- Panel de métricas
st.subheader("Panel de métricas")
col1, col2, col3 = st.columns(3)
col1.metric("Registros", f"{len(df_f):,}".replace(",", " "))
col2.metric("Columnas", len(df_f.columns))
col3.metric("Fecha de referencia", df_f["fecha"].max().strftime("%d/%m/%Y"))

col4, col5, col6 = st.columns(3)
pct_peligrosos = (
    (df_f["peligroso"] == "Sí").mean() * 100 if len(df_f) else 0
)
col4.metric("Potencialmente peligrosos", f"{pct_peligrosos:.1f} %")
col5.metric(
    "Velocidad promedio",
    f"{df_f['velocidad_kmh'].mean():,.0f} km/h".replace(",", " "),
)
col6.metric(
    "Acercamiento más cercano",
    f"{df_f['distancia_km'].min():,.0f} km".replace(",", " "),
)

if vista == "Tablero":
    # ---------------------------------------------------------- Visualizaciones
    st.subheader("Visualizaciones")

    por_dia = df_f.groupby("fecha").size().reset_index(name="acercamientos")
    fig1 = px.line(
        por_dia,
        x="fecha",
        y="acercamientos",
        markers=True,
        title="Acercamientos por día (serie temporal)",
        labels={"fecha": "Fecha", "acercamientos": "Asteroides"},
    )
    st.plotly_chart(fig1, width="stretch")

    vel_dia = df_f.groupby("fecha")["velocidad_kmh"].mean().reset_index()
    fig2 = px.line(
        vel_dia,
        x="fecha",
        y="velocidad_kmh",
        markers=True,
        title="Velocidad promedio por día (misma serie temporal, otra columna)",
        labels={"fecha": "Fecha", "velocidad_kmh": "Velocidad promedio (km/h)"},
    )
    st.plotly_chart(fig2, width="stretch")

    fig3 = px.histogram(
        df_f,
        x="diametro_max_km",
        nbins=25,
        title="Distribución del diámetro máximo estimado (km)",
        labels={"diametro_max_km": "Diámetro máximo (km)"},
    )
    st.plotly_chart(fig3, width="stretch")

    fig4 = px.scatter(
        df_f,
        x="distancia_km",
        y="velocidad_kmh",
        color="peligroso",
        hover_name="nombre",
        title="Velocidad contra distancia de acercamiento, por peligrosidad",
        labels={
            "distancia_km": "Distancia mínima (km)",
            "velocidad_kmh": "Velocidad (km/h)",
            "peligroso": "Peligroso",
        },
    )
    st.plotly_chart(fig4, width="stretch")

    conteo_peligro = (
        df_f["peligroso"].value_counts().reset_index()
    )
    conteo_peligro.columns = ["peligroso", "cantidad"]
    fig5 = px.bar(
        conteo_peligro,
        x="peligroso",
        y="cantidad",
        color="peligroso",
        title="Asteroides potencialmente peligrosos contra no peligrosos",
        labels={"peligroso": "Potencialmente peligroso", "cantidad": "Cantidad"},
    )
    st.plotly_chart(fig5, width="stretch")

    top10 = df_f.nlargest(10, "diametro_max_km").sort_values("diametro_max_km")
    fig6 = px.bar(
        top10,
        x="diametro_max_km",
        y="nombre",
        orientation="h",
        title="Los 10 asteroides más grandes (diámetro máximo estimado)",
        labels={"diametro_max_km": "Diámetro máximo (km)", "nombre": "Asteroide"},
    )
    st.plotly_chart(fig6, width="stretch")

    dist_mes = df_f.groupby("mes")["distancia_km"].mean().reset_index()
    fig7 = px.bar(
        dist_mes,
        x="mes",
        y="distancia_km",
        title="Distancia promedio de acercamiento por mes",
        labels={"mes": "Mes", "distancia_km": "Distancia promedio (km)"},
    )
    st.plotly_chart(fig7, width="stretch")

    st.subheader("Datos filtrados")
    st.dataframe(df_f, width="stretch")
    st.download_button(
        "Descargar datos filtrados (CSV)",
        data=df_f.to_csv(index=False).encode("utf-8"),
        file_name="asteroides_cercanos.csv",
        mime="text/csv",
    )

else:
    # ---------------------------------------------------------- Informe
    st.subheader("Informe")
    st.markdown(
        """
        ### API utilizada
        NASA Near Earth Object Web Service (NeoWs), `api.nasa.gov`.
        Se consultó el endpoint de alimentación (`/neo/rest/v1/feed`) en ventanas
        de 7 días, del 16 de octubre al 3 de diciembre de 2026, con una llave
        personal gratuita. Cada registro es un acercamiento de un asteroide a la
        Tierra, con su fecha, diámetro estimado, magnitud absoluta, velocidad
        relativa y distancia mínima de acercamiento.

        ### Limpieza de los datos
        Se aplanó el JSON de la API a una tabla, se convirtieron las fechas y los
        valores numéricos a su tipo correcto, se eliminaron duplicados por
        asteroide y fecha, y se agregaron dos columnas derivadas: el mes del
        acercamiento y el rango de diámetro. El resultado supera los 200 registros
        que pide la evaluación.

        ### Visualizaciones realizadas
        Serie temporal de acercamientos por día, velocidad promedio por día,
        histograma de diámetros, dispersión de velocidad contra distancia por
        peligrosidad, conteo de asteroides peligrosos contra no peligrosos,
        los 10 asteroides más grandes y distancia promedio por mes.
        """
    )
    if len(df_f):
        mas_grande = df_f.loc[df_f["diametro_max_km"].idxmax()]
        mas_cercano = df_f.loc[df_f["distancia_km"].idxmin()]
        mas_rapido = df_f.loc[df_f["velocidad_kmh"].idxmax()]
        st.markdown(
            f"""
            ### Análisis de los datos
            - **Registros analizados:** {len(df_f)} acercamientos entre el
              {df_f['fecha'].min().strftime('%d/%m/%Y')} y el
              {df_f['fecha'].max().strftime('%d/%m/%Y')}.
            - **Peligrosos:** {(df_f['peligroso'] == 'Sí').sum()} de {len(df_f)}
              ({pct_peligrosos:.1f} %) están clasificados como potencialmente
              peligrosos.
            - **Velocidad promedio:** {df_f['velocidad_kmh'].mean():,.0f} km/h.
            - **Asteroide más grande:** {mas_grande['nombre']}, con un diámetro
              máximo estimado de {mas_grande['diametro_max_km']:.2f} km
              ({mas_grande['fecha'].strftime('%d/%m/%Y')}).
            - **Acercamiento más cercano:** {mas_cercano['nombre']}, a
              {mas_cercano['distancia_km']:,.0f} km el
              {mas_cercano['fecha'].strftime('%d/%m/%Y')}.
            - **El más rápido:** {mas_rapido['nombre']}, a
              {mas_rapido['velocidad_kmh']:,.0f} km/h.
            - La mayoría de los asteroides son pequeños (diámetro promedio
              máximo de {df_f['diametro_max_km'].mean():.2f} km) y noviembre
              concentró la mayor cantidad de acercamientos del periodo.
            """
        )
    try:
        with open("informe.pdf", "rb") as pdf:
            st.download_button(
                "Descargar el informe completo (PDF)",
                data=pdf.read(),
                file_name="informe_asteroides_nasa.pdf",
                mime="application/pdf",
            )
    except FileNotFoundError:
        st.info("El informe en PDF se adjunta junto con la entrega en Classroom.")

st.markdown("---")
st.caption(
    f"Tablero de {AUTOR} · {MATERIA} · Fuente: NASA NeoWs (api.nasa.gov)"
)
