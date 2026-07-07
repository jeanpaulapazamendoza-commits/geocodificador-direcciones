# 🌎 Geocodificador (dirección ↔ coordenadas)

Librería en Python para convertir **direcciones en coordenadas** y **coordenadas en
direcciones**, en ambos sentidos. Es el port de las funciones de Google Apps Script
`GMAPS_LATLONG` y `GMAPS_ADDRESS` (incluidas en [`GMaps_Geocode.gs.txt`](GMaps_Geocode.gs.txt)
como referencia), con **caché** y **limitación de frecuencia** incorporadas.

Pensada para tareas como: un cliente te entrega direcciones escritas y necesitas las
coordenadas para un sistema de ruteo, o tienes coordenadas y quieres la dirección legible.

## ✨ Características

- **Bidireccional**: dirección → coordenadas y coordenadas → dirección.
- **Multi-proveedor**:
  - `nominatim` — OpenStreetMap, **gratis y sin clave** (límite ~1 req/seg).
  - `google` — Google Maps Geocoding API, **máxima precisión** (requiere API key con
    facturación activada).
  - `auto` — usa Google si entregas `api_key`, si no Nominatim.
- **Caché** en memoria (TTL 6 h) para no repetir llamadas iguales y ahorrar cuota.
- **Rate-limit** automático para respetar la política de Nominatim.
- **Modo lote** para procesar listas/CSV de direcciones.
- **Sin dependencias pesadas**: el núcleo solo usa `requests`.

## 📦 Instalación

```bash
pip install requests          # núcleo
pip install streamlit pandas  # opcional, solo para la demo
```

## 🚀 Uso como librería

```python
from geocodificador import geocode, reverse_geocode

# Dirección -> coordenadas
r = geocode("Av. Javier Prado Este 4200, Lima, Perú", pais="pe")
print(r.coords_str())     # "-12.0876, -76.9748"
print(r.lat, r.lon)
print(r.componentes)      # {'country': 'Perú', 'locality': 'Lima', ...}

# Coordenadas -> dirección
r = reverse_geocode(-12.046374, -77.042793)
print(r.direccion)

# Con Google (más preciso)
r = geocode("Jr. de la Unión 800, Lima", proveedor="google",
            api_key="TU_API_KEY", pais="pe")

# Precisión de Google SIN API key: vía una Web App de Apps Script (gratis)
r = geocode("Jr. de la Unión 800, Lima", proveedor="apps_script",
            apps_script_url="https://script.google.com/macros/s/XXXX/exec", pais="pe")
```

### 🟢 Proveedor "Google gratis" vía Apps Script (recomendado para Perú/LatAm)

Google Apps Script incluye `Maps.newGeocoder()`, que usa el geocoder de Google
**sin API key ni facturación**. Puedes exponerlo como Web App y usarlo desde aquí:

1. Abre [`apps_script_web_app.gs`](apps_script_web_app.gs) y sigue sus instrucciones
   (pegar en <https://script.google.com>, Implementar → Aplicación web, acceso
   «Cualquiera», copiar la URL `/exec`).
2. Úsalo con `proveedor="apps_script"` y `apps_script_url="…/exec"`.

Ventaja: precisión de Google (entiende direcciones informales y Plus Codes) sin el
engorro de crear una API key en Google Cloud.

### Procesar una lista (CSV de clientes)

```python
from geocodificador import geocode_lote

direcciones = ["Cusco, Perú", "Arequipa, Perú", "Trujillo, Perú"]
for r in geocode_lote(direcciones, pais="pe"):
    print(r.coords_str() if r else "sin resultado")
```

### Alias compatibles con Apps Script

```python
from geocodificador import gmaps_latlong, gmaps_address

gmaps_latlong("Plaza Mayor de Lima")          # "-12.0459, -77.0306"
gmaps_address("-12.0459, -77.0306")           # dirección formateada
gmaps_address("Plaza Mayor de Lima", "country")  # "Perú"
```

## 🖥️ Demo interactiva (Streamlit)

```bash
streamlit run app_demo.py
```

Incluye tres pestañas: dirección → coordenadas, coordenadas → dirección y conversión
masiva por **CSV** con descarga de resultados.

## 🧰 CLI

```bash
python geocodificador.py "Av. Arequipa 1000, Lima, Perú" --pais pe
python geocodificador.py "-12.046374, -77.042793"            # reverse automático
python geocodificador.py "Lima" --proveedor google --api-key TU_KEY
```

## 📑 API

| Función | Descripción |
|---|---|
| `geocode(consulta, proveedor, api_key, idioma, pais)` | Dirección → `GeoResultado`. Si la entrada ya es `"lat, lon"` la devuelve tal cual. |
| `reverse_geocode(lat, lon, ...)` | Coordenadas → `GeoResultado`. Acepta `(lat, lon)` o `"lat, lon"`. |
| `geocode_lote(consultas, ...)` | Lista de direcciones → lista de `GeoResultado` (o `None` por fallo). |
| `gmaps_latlong` / `gmaps_address` | Alias con la firma de las funciones originales de Apps Script. |
| `es_coordenada(texto)` | Detecta si un texto es un par `lat,lon` válido. |
| `limpiar_cache()` | Vacía el caché en memoria. |

`GeoResultado` expone: `lat`, `lon`, `direccion`, `componentes`, `proveedor`, `raw`,
y los métodos `coords_str()` y `componente(parte)`.

## ⚠️ Notas sobre proveedores

- **Nominatim**: uso gratuito sujeto a su [política](https://operations.osmfoundation.org/policies/nominatim/):
  máximo 1 petición/segundo y un `User-Agent` identificable (configurable con la
  constante `USER_AGENT`). No apto para volúmenes masivos.
- **Google**: precisión muy alta para Perú/LatAm, pero cobra por uso tras la cuota
  gratuita; necesitas crear una API key y **activar la facturación**.

## 📄 Licencia

MIT.
