"""
Tablero MEM: baja la demanda eléctrica de la API pública de CAMMESA,
acumula el histórico en CSV y genera los gráficos del README.

Uso:
    python actualizar.py              # baja datos nuevos y regenera gráficos
    python actualizar.py --sin-descarga   # solo regenera gráficos con los CSV existentes
"""

import sys
import time
from datetime import date, timedelta
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd
import requests

# ---------------------------------------------------------------- configuración

API = "https://api.cammesa.com/demanda-svc/demanda/"

# Regiones a seguir: texto a buscar en el nombre que devuelve la API -> nombre del archivo
REGIONES = {
    "SADI": "sadi",  # total del sistema interconectado
    "GBA": "gba",    # Gran Buenos Aires
}

DIAS_INICIALES = 15  # días hacia atrás que se bajan la primera vez
DIAS_GRAFICO = 7      # ventana del gráfico de demanda reciente
ZONA = "America/Argentina/Buenos_Aires"

RAIZ = Path(__file__).parent
DATOS = RAIZ / "datos"
GRAFICOS = RAIZ / "graficos"

AZUL = "#1f5fa8"
NARANJA = "#e07b00"
GRIS = "#6b6b6b"


# ---------------------------------------------------------------- descarga

CABECERAS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0 Safari/537.36",
    "Accept": "application/json",
}


def pedir(endpoint, **params):
    """GET a la API con reintentos. Devuelve None si no hay respuesta."""
    for intento in range(3):
        try:
            r = requests.get(API + endpoint, params=params, headers=CABECERAS, timeout=(10, 20))
            r.raise_for_status()
            return r.json()
        except Exception as e:  # noqa: BLE001
            print(f"  aviso: {endpoint} {params} falló ({type(e).__name__}), intento {intento + 1}/3")
            time.sleep(2 * (intento + 1))
    return None


def obtener_regiones():
    respuesta = pedir("RegionesDemanda")
    if not respuesta:
        raise SystemExit("ERROR: la API de CAMMESA no respondió a RegionesDemanda.")
    regiones = pd.DataFrame(respuesta)
    regiones = regiones.drop_duplicates("id", keep="last")
    regiones.to_csv(DATOS / "regiones.csv", index=False)
    return regiones


def demanda_del_dia(fecha, id_region):
    datos = pedir(
        "ObtieneDemandaYTemperaturaRegionByFecha",
        fecha=fecha.isoformat(),
        id_region=id_region,
    )
    df = pd.DataFrame(datos or [])
    if df.empty:
        return df
    df["fecha"] = pd.to_datetime(df["fecha"], utc=True)
    columnas = [c for c in ("fecha", "dem", "temp") if c in df.columns]
    return df[columnas]


def leer_historico(archivo):
    ruta = DATOS / f"demanda_{archivo}.csv"
    if not ruta.exists():
        return pd.DataFrame(columns=["fecha", "dem", "temp"])
    df = pd.read_csv(ruta)
    df["fecha"] = pd.to_datetime(df["fecha"], utc=True, format="ISO8601")
    return df


def actualizar_region(id_region, archivo):
    historico = leer_historico(archivo)
    hoy = date.today()
    if historico.empty:
        desde = hoy - timedelta(days=DIAS_INICIALES)
    else:
        # se vuelve a pedir el último día porque puede haber quedado incompleto
        desde = historico["fecha"].max().tz_convert(ZONA).date() - timedelta(days=1)

    nuevos = []
    dia = desde
    while dia <= hoy:
        df = demanda_del_dia(dia, id_region)
        print(f"  {archivo}: {dia} -> {len(df)} registros")
        nuevos.append(df)
        dia += timedelta(days=1)
    if all(n.empty for n in nuevos):
        print(f"  aviso: no llegaron datos nuevos para {archivo}")
        return

    todo = pd.concat([historico, *nuevos], ignore_index=True)
    todo = todo.drop_duplicates("fecha", keep="last").sort_values("fecha")
    todo.to_csv(DATOS / f"demanda_{archivo}.csv", index=False, date_format="%Y-%m-%dT%H:%M:%SZ")
    print(f"  {archivo}: {len(todo)} registros")


def descargar():
    regiones = obtener_regiones()
    for texto, archivo in REGIONES.items():
        coincide = regiones[regiones["nombre"].astype(str).str.contains(texto, case=False)]
        if coincide.empty:
            print(f"  aviso: no encontré la región '{texto}'. Mirá datos/regiones.csv")
            continue
        fila = coincide.iloc[0]
        print(f"Región '{fila['nombre']}' (id {fila['id']})")
        actualizar_region(int(fila["id"]), archivo)


# ---------------------------------------------------------------- gráficos

def estilo(ax, titulo, subtitulo=None):
    ax.set_title(titulo, loc="left", fontsize=14, fontweight="bold", pad=22)
    if subtitulo:
        ax.text(0, 1.02, subtitulo, transform=ax.transAxes, fontsize=10, color=GRIS)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    ax.grid(axis="y", alpha=0.25)


def pie(fig, texto="Fuente: CAMMESA (api.cammesa.com)"):
    actualizado = pd.Timestamp.now(tz=ZONA).strftime("%d/%m/%Y %H:%M")
    fig.text(0.01, 0.01, f"{texto} · Actualizado: {actualizado}", fontsize=8, color=GRIS)


def grafico_demanda_reciente():
    sadi = leer_historico("sadi")
    gba = leer_historico("gba")
    base, nombre = (sadi, "SADI (total país)") if not sadi.empty else (gba, "GBA")
    if base.empty:
        print("  sin datos para el gráfico de demanda reciente")
        return

    desde = base["fecha"].max() - pd.Timedelta(days=DIAS_GRAFICO)
    d = base[base["fecha"] >= desde].copy()
    d["fecha"] = d["fecha"].dt.tz_convert(ZONA)

    fig, ax = plt.subplots(figsize=(12, 5.5))
    ax.plot(d["fecha"], d["dem"], color=AZUL, lw=1.6, label=f"Demanda {nombre}")

    pico = d.loc[d["dem"].idxmax()]
    ax.scatter(pico["fecha"], pico["dem"], color="#c0392b", zorder=5)
    ax.annotate(
        f"Máx: {pico['dem']:,.0f} MW\n{pico['fecha']:%d/%m %H:%M}".replace(",", "."),
        (pico["fecha"], pico["dem"]), xytext=(8, -28), textcoords="offset points", fontsize=9,
    )
    ax.set_ylabel("MW")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}".replace(",", ".")))
    dias = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
    zona = d["fecha"].dt.tz
    ax.xaxis.set_major_locator(mdates.DayLocator(tz=zona))
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(
        lambda v, _: (lambda f: f"{dias[f.weekday()]} {f:%d/%m}")(mdates.num2date(v, tz=zona))
    ))

    # temperatura de GBA en eje secundario, si la API la informa
    if not gba.empty and "temp" in gba and gba["temp"].notna().any():
        t = gba[(gba["fecha"] >= desde) & gba["temp"].notna()].copy()
        t["fecha"] = t["fecha"].dt.tz_convert(ZONA)
        ax2 = ax.twinx()
        ax2.plot(t["fecha"], t["temp"], color=NARANJA, lw=1.2, ls="--", label="Temperatura GBA")
        ax2.set_ylabel("°C", color=NARANJA)
        ax2.tick_params(axis="y", colors=NARANJA)
        ax2.spines["top"].set_visible(False)
        lineas = ax.get_legend_handles_labels()[0] + ax2.get_legend_handles_labels()[0]
        ax.legend(lineas, [l.get_label() for l in lineas], loc="upper left", frameon=False, fontsize=9)
    else:
        ax.legend(loc="upper left", frameon=False, fontsize=9)

    estilo(ax, f"Demanda eléctrica – últimos {DIAS_GRAFICO} días", "Potencia demandada cada 5 minutos")
    pie(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(GRAFICOS / "demanda_reciente.png", dpi=110)
    plt.close(fig)


def grafico_maximos_diarios():
    sadi = leer_historico("sadi")
    base, nombre = (sadi, "SADI") if not sadi.empty else (leer_historico("gba"), "GBA")
    if base.empty:
        return
    base["dia"] = base["fecha"].dt.tz_convert(ZONA).dt.date
    hoy = pd.Timestamp.now(tz=ZONA).date()
    base = base[base["dia"] < hoy]  # el día en curso está incompleto
    if base.empty:
        return
    diario = base.groupby("dia")["dem"].agg(["max", "mean"])
    diario.index = pd.to_datetime(diario.index)

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.bar(diario.index, diario["max"], color=AZUL, alpha=0.85, width=0.8, label="Máximo del día")
    ax.plot(diario.index, diario["mean"], color=NARANJA, lw=1.6, label="Promedio del día")
    ax.set_ylabel("MW")
    ax.set_ylim(diario["mean"].min() * 0.8, diario["max"].max() * 1.05)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}".replace(",", ".")))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m/%y"))
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    estilo(ax, f"Demanda máxima y promedio por día – {nombre}", f"{len(diario)} días acumulados")
    pie(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(GRAFICOS / "demanda_maximos_diarios.png", dpi=110)
    plt.close(fig)


def grafico_precios():
    ruta = DATOS / "precios.csv"
    if not ruta.exists():
        return
    p = pd.read_csv(ruta, comment="#")
    if p.empty:
        print("  precios.csv está vacío: no se genera el gráfico de precios")
        return
    p["mes"] = pd.to_datetime(p["mes"])
    unidad = p["unidad"].iloc[0]

    fig, ax = plt.subplots(figsize=(12, 5))
    colores = [AZUL, NARANJA, "#2e8b57", "#8e44ad"]
    for i, (concepto, g) in enumerate(p.sort_values("mes").groupby("concepto")):
        ax.plot(g["mes"], g["valor"], marker="o", lw=1.8, color=colores[i % len(colores)], label=concepto)
    ax.set_ylabel(unidad)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%y"))
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    estilo(ax, "Precios del MEM", "Valores mensuales")
    pie(fig, "Fuente: CAMMESA, informes mensuales (carga manual)")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(GRAFICOS / "precios.png", dpi=110)
    plt.close(fig)


# ---------------------------------------------------------------- main

if __name__ == "__main__":
    DATOS.mkdir(exist_ok=True)
    GRAFICOS.mkdir(exist_ok=True)
    if "--sin-descarga" not in sys.argv:
        descargar()
    print("Generando gráficos...")
    grafico_demanda_reciente()
    grafico_maximos_diarios()
    grafico_precios()
    print("Listo.")
