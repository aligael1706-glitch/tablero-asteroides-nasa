# Tablero de asteroides cercanos a la Tierra (NASA NeoWs)

Tablero en Streamlit que consume la API Near Earth Object Web Service (NeoWs)
de la NASA. Evaluación EC.03.02 de Herramientas de Visualización, IDIA223-4.

Autor: Ali Gael López Casimiro

## Qué muestra

- 292 acercamientos de asteroides entre el 16 de octubre y el 3 de diciembre de 2026.
- 7 visualizaciones: serie temporal por día, velocidad promedio por día,
  histograma de diámetros, dispersión velocidad contra distancia, conteo de
  peligrosos, top 10 más grandes y distancia promedio por mes.
- Panel de métricas (registros, columnas, fecha de referencia) y 3 filtros
  (fechas, peligrosidad y diámetro mínimo).
- Vista de Informe con el análisis y el PDF descargable.

## Archivos

- `app.py`: el tablero completo (un solo archivo).
- `requirements.txt`: dependencias.
- `informe.pdf`: informe con la API, las visualizaciones y el análisis.
- `.streamlit/secrets.toml`: aquí va la llave de la API (ver abajo).

## Cómo correrlo en local

```bash
python -m venv venv
source venv/bin/activate  # en Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Crea `.streamlit/secrets.toml` con tu llave de https://api.nasa.gov/:

```toml
api_key = "TU_LLAVE_AQUI"
```

Y luego:

```bash
streamlit run app.py
```

La llave nunca va escrita en el código ni se sube con su valor real al
repositorio: en Streamlit Community Cloud se configura en los Secrets de la
aplicación.

## Fuente

NASA Near Earth Object Web Service (NeoWs), api.nasa.gov.
