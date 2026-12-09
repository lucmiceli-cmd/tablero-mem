# 📈 Tablero MEM – Demanda y precios del mercado eléctrico argentino

Gráficos simples del **Mercado Eléctrico Mayorista (MEM)** que se **actualizan solos varias veces por día** con datos públicos de CAMMESA.

> **En resumen:** un script en Python consulta la API pública de demanda de CAMMESA, acumula el histórico en archivos CSV y regenera los gráficos. Un GitHub Action lo corre 4 veces por día, sin intervención manual. Los precios se cargan a mano en una planilla mensual.

---

## Demanda de los últimos 7 días
![Demanda reciente](graficos/demanda_reciente.png)

## Demanda máxima y promedio por día
![Máximos diarios](graficos/demanda_maximos_diarios.png)

## Precios del MEM
![Precios](graficos/precios.png)

*El gráfico de precios aparece cuando se cargan datos en [`datos/precios.csv`](datos/precios.csv).*

---

## 📂 Qué hay en el repositorio

| Archivo | Para qué sirve |
|---|---|
| `actualizar.py` | Baja los datos, actualiza los CSV y genera los gráficos |
| `datos/demanda_sadi.csv` | Demanda del sistema total (SADI), cada 5 minutos |
| `datos/demanda_gba.csv` | Demanda y temperatura del Gran Buenos Aires |
| `datos/regiones.csv` | Listado de regiones que informa la API |
| `datos/precios.csv` | Precios mensuales (carga manual) |
| `graficos/` | Los gráficos que se muestran arriba |
| `.github/workflows/actualizar.yml` | La tarea automática que corre el script |

## 🔌 Fuente de datos

API pública de CAMMESA:
- `https://api.cammesa.com/demanda-svc/demanda/RegionesDemanda`
- `https://api.cammesa.com/demanda-svc/demanda/ObtieneDemandaYTemperaturaRegionByFecha?fecha=AAAA-MM-DD&id_region=N`

## ▶️ Correrlo en tu compu

```bash
pip install -r requirements.txt
python actualizar.py
```

## 🙌 Créditos

Inspirado en [reportes_api_mem](https://github.com/rikivillalba/reportes_api_mem) (rikivillalba).

---

**Lucas Miceli**, Ingeniero Industrial (UTN FRBA), especialista en regulación del sector eléctrico argentino.
Ver también: [Normativa del Sector Eléctrico Argentino](https://github.com/lucmiceli-cmd/normativa-electrica-argentina)

*Los datos son públicos y se muestran con fines informativos. No es una fuente oficial.*
