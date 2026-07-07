"""
Demo Streamlit del geocodificador (dirección <-> coordenadas).

Ejecutar:  streamlit run app_demo.py
"""
import io

import pandas as pd
import streamlit as st

from geocodificador import (
    geocode, reverse_geocode, geocode_lote, es_coordenada, GeoError,
)

st.set_page_config(page_title="Geocodificador", page_icon="🌎", layout="centered")

st.title("🌎 Geocodificador")
st.caption("Convierte **direcciones ↔ coordenadas** en ambos sentidos. "
           "Port en Python de las funciones GMAPS_LATLONG / GMAPS_ADDRESS.")

# --- Configuración (sidebar) ------------------------------------------------
with st.sidebar:
    st.header("⚙️ Configuración")
    proveedor = st.radio(
        "Proveedor",
        ["nominatim", "apps_script", "google"],
        format_func=lambda p: {"nominatim": "Nominatim (gratis)",
                               "apps_script": "Google vía Apps Script (gratis) ⭐",
                               "google": "Google Maps (API key)"}[p],
    )
    api_key = apps_script_url = apps_script_token = None
    if proveedor == "google":
        api_key = st.text_input("Google API key", type="password",
                                help="Requiere facturación activada en Google Cloud.") or None
    elif proveedor == "apps_script":
        apps_script_url = st.text_input(
            "URL de la Web App (/exec)",
            help="Despliega apps_script_web_app.gs como Web App con acceso "
                 "«Cualquiera» y pega la URL /exec. Precisión de Google sin API key.") or None
        apps_script_token = st.text_input("Token (opcional)", type="password") or None
    pais = st.text_input("Sesgo por país (ISO-2)", value="pe",
                         help="Mejora la precisión. Ej.: pe, cl, mx. Vacío = global.") or None
    idioma = st.text_input("Idioma", value="es")

prov_kw = dict(proveedor=proveedor, api_key=api_key, idioma=idioma,
               apps_script_url=apps_script_url, apps_script_token=apps_script_token)

tab1, tab2, tab3 = st.tabs(["📍 Dirección → Coords", "🏠 Coords → Dirección", "📑 Lote (CSV)"])

# --- Dirección -> coordenadas ----------------------------------------------
with tab1:
    direccion = st.text_input("Dirección a buscar",
                              placeholder="Av. Javier Prado Este 4200, Lima, Perú")
    if st.button("Buscar coordenadas", type="primary", disabled=not direccion):
        try:
            with st.spinner("Geocodificando…"):
                r = geocode(direccion, pais=pais, **prov_kw)
            c1, c2 = st.columns(2)
            c1.metric("Latitud", f"{r.lat:.6f}")
            c2.metric("Longitud", f"{r.lon:.6f}")
            st.code(r.coords_str(), language=None)
            st.success(r.direccion)
            st.map(pd.DataFrame({"lat": [r.lat], "lon": [r.lon]}), zoom=14)
            with st.expander("Componentes / respuesta cruda"):
                st.json(r.componentes)
        except GeoError as e:
            st.error(str(e))

# --- Coordenadas -> dirección ----------------------------------------------
with tab2:
    c1, c2 = st.columns(2)
    lat = c1.number_input("Latitud", value=-12.046374, format="%.6f")
    lon = c2.number_input("Longitud", value=-77.042793, format="%.6f")
    if st.button("Buscar dirección", type="primary"):
        try:
            with st.spinner("Geocodificando…"):
                r = reverse_geocode(lat, lon, **prov_kw)
            st.success(r.direccion)
            st.map(pd.DataFrame({"lat": [r.lat], "lon": [r.lon]}), zoom=14)
            with st.expander("Componentes / respuesta cruda"):
                st.json(r.componentes)
        except GeoError as e:
            st.error(str(e))

# --- Lote (CSV) -------------------------------------------------------------
with tab3:
    st.write("Sube un CSV y elige la columna de **direcciones** (dirección → coords) "
             "o de **coordenadas** `lat,lon` (coords → dirección).")
    archivo = st.file_uploader("CSV", type=["csv"])
    if archivo is not None:
        df = pd.read_csv(archivo)
        st.dataframe(df.head(), use_container_width=True)
        col = st.selectbox("Columna a convertir", df.columns)
        modo = st.radio("Dirección de conversión", ["Dirección → Coords", "Coords → Dirección"],
                        horizontal=True)
        if st.button("Procesar lote", type="primary"):
            valores = df[col].astype(str).tolist()
            filas = []
            barra = st.progress(0.0, "Procesando…")
            for i, v in enumerate(valores):
                try:
                    if modo.startswith("Dirección"):
                        r = geocode(v, pais=pais, **prov_kw)
                    else:
                        r = reverse_geocode(v, **prov_kw)
                    filas.append({"entrada": v, "lat": r.lat, "lon": r.lon,
                                  "direccion": r.direccion, "error": ""})
                except GeoError as e:
                    filas.append({"entrada": v, "lat": None, "lon": None,
                                  "direccion": "", "error": str(e)})
                barra.progress((i + 1) / len(valores), f"{i + 1}/{len(valores)}")
            res_df = pd.DataFrame(filas)
            st.dataframe(res_df, use_container_width=True)
            buf = io.StringIO()
            res_df.to_csv(buf, index=False)
            st.download_button("⬇️ Descargar resultados (CSV)", buf.getvalue(),
                               file_name="geocodificado.csv", mime="text/csv")
            if proveedor == "nominatim":
                st.caption("⏱️ Nominatim limita a ~1 dirección/seg. Para volúmenes "
                           "grandes considera Google.")
