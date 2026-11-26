# -*- coding: utf-8 -*-
"""
Proyecto de análisis de datos para la tesis:
Modelo predictivo basado en Machine Learning (Random Forest) con variables
espacio-temporales para identificar puntos críticos de acumulación de
residuos sólidos en el distrito del Cusco.

IMPORTANTE:
- Coloca los CSV descargados en data/raw/.
- Este programa no inventa registros ni combina automáticamente tablas
  que pueden tener niveles geográficos o periodos diferentes.
- Primero genera un diagnóstico de cada fuente. La integración y el
  entrenamiento de Random Forest se realizarán cuando se verifiquen
  las columnas, periodos y unidades de los archivos.
"""

from pathlib import Path
import warnings
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# ----------------------------------------------------------------------
# Paso 0. Configuración y adquisición de datos
# ----------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
FIGURES_DIR = BASE_DIR / "outputs" / "figures"
REPORTS_DIR = BASE_DIR / "outputs"

for folder in (RAW_DIR, PROCESSED_DIR, FIGURES_DIR, REPORTS_DIR):
    folder.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")
plt.rcParams["figure.figsize"] = (10, 5)

# Nombres de archivos esperados. Puedes cambiarlos si tus descargas
# tienen otros nombres.
FUENTES = {
    "composicion_residuos": RAW_DIR / "composicion_residuos.csv",
    "generacion_residuos": RAW_DIR / "generacion_residuos.csv",
    "puntos_criticos_2009": RAW_DIR / "puntos_criticos_2009.csv",
}


def cargar_csv(ruta: Path) -> pd.DataFrame:
    """Lee CSV probando codificaciones y separadores comunes."""
    if not ruta.exists():
        print(f"[AVISO] No se encontró: {ruta}")
        return pd.DataFrame()

    errores = []
    for encoding in ("utf-8", "utf-8-sig", "latin-1"):
        for sep in (",", ";", "\t"):
            try:
                datos = pd.read_csv(
                    ruta,
                    encoding=encoding,
                    sep=sep,
                    low_memory=False
                )
                # Evita aceptar una lectura que haya metido todo en una columna.
                if datos.shape[1] > 1 or datos.empty:
                    return datos
            except Exception as exc:
                errores.append(str(exc))

    raise ValueError(
        f"No se pudo leer {ruta.name}. Revisa el formato del archivo."
    )


datasets = {}
for nombre, ruta in FUENTES.items():
    datasets[nombre] = cargar_csv(ruta)

print("\n=== FUENTES CARGADAS ===")
for nombre, datos in datasets.items():
    if not datos.empty:
        print(f"{nombre}: {datos.shape[0]:,} registros y "
              f"{datos.shape[1]:,} columnas")
        print("Columnas:", list(datos.columns))
    else:
        print(f"{nombre}: archivo pendiente de agregar")


# ----------------------------------------------------------------------
# Paso 1. Descripción y taxonomía de variables
# ----------------------------------------------------------------------

print("\n=== PASO 1: DESCRIPCIÓN DE LAS FUENTES ===")

for nombre, datos in datasets.items():
    if datos.empty:
        continue

    print(f"\n--- {nombre.upper()} ---")
    print("Dimensiones:", datos.shape)
    print("\nTipos de variables:")
    print(datos.dtypes)
    print("\nPrimeros registros:")
    print(datos.head())


# ----------------------------------------------------------------------
# Paso 2. Limpieza y preprocesamiento
# ----------------------------------------------------------------------

print("\n=== PASO 2: LIMPIEZA Y PREPROCESAMIENTO ===")

resumen_faltantes = []

for nombre, datos in datasets.items():
    if datos.empty:
        continue

    datos = datos.copy()
    datos.columns = [str(col).strip() for col in datos.columns]

    # Elimina filas completamente vacías y duplicados exactos.
    filas_iniciales = len(datos)
    datos = datos.dropna(how="all").drop_duplicates()
    filas_finales = len(datos)

    faltantes = datos.isna().sum()
    for columna, cantidad in faltantes.items():
        resumen_faltantes.append({
            "fuente": nombre,
            "variable": columna,
            "valores_faltantes": int(cantidad),
            "porcentaje_faltante": round(
                (cantidad / len(datos) * 100) if len(datos) else 0, 2
            )
        })

    # Guarda una copia limpia sin modificar los valores originales.
    salida = PROCESSED_DIR / f"{nombre}_limpio.csv"
    datos.to_csv(salida, index=False, encoding="utf-8-sig")

    datasets[nombre] = datos
    print(
        f"{nombre}: {filas_iniciales} filas iniciales, "
        f"{filas_finales} después de retirar filas vacías y duplicados."
    )

if resumen_faltantes:
    pd.DataFrame(resumen_faltantes).to_csv(
        REPORTS_DIR / "diagnostico_valores_faltantes.csv",
        index=False,
        encoding="utf-8-sig"
    )


# ----------------------------------------------------------------------
# Paso 3. Análisis exploratorio de datos (EDA)
# ----------------------------------------------------------------------

print("\n=== PASO 3: ANÁLISIS EXPLORATORIO ===")

for nombre, datos in datasets.items():
    if datos.empty:
        continue

    print(f"\n--- ESTADÍSTICAS: {nombre.upper()} ---")

    numericas = datos.select_dtypes(include=np.number)
    if not numericas.empty:
        print(numericas.describe().round(2))
        numericas.describe().round(2).to_csv(
            REPORTS_DIR / f"estadisticas_{nombre}.csv",
            encoding="utf-8-sig"
        )

        # Histogramas de variables numéricas (máximo 6 por fuente).
        columnas_grafico = list(numericas.columns[:6])
        for columna in columnas_grafico:
            serie = numericas[columna].dropna()
            if serie.empty:
                continue

            plt.figure()
            sns.histplot(serie, kde=True)
            plt.title(f"{columna} - {nombre.replace('_', ' ').title()}")
            plt.xlabel(columna)
            plt.ylabel("Frecuencia")
            plt.tight_layout()
            plt.savefig(
                FIGURES_DIR / f"{nombre}_{columna}_histograma.png",
                dpi=150
            )
            plt.close()
    else:
        print("No se identificaron columnas numéricas en esta fuente.")

    categoricas = datos.select_dtypes(
        include=["object", "category", "bool"]
    )
    for columna in list(categoricas.columns[:4]):
        frecuencias = datos[columna].astype(str).value_counts().head(15)
        if frecuencias.empty:
            continue

        frecuencias.to_csv(
            REPORTS_DIR / f"frecuencias_{nombre}_{columna}.csv",
            header=["frecuencia"],
            encoding="utf-8-sig"
        )


# ----------------------------------------------------------------------
# Paso 4. Preparación para la futura integración del dataset
# ----------------------------------------------------------------------

print("\n=== PASO 4: PREPARACIÓN DEL DATASET DE INVESTIGACIÓN ===")

print(
    """
Las fuentes no se unen automáticamente porque pueden tener diferentes
periodos, escalas geográficas y unidades de análisis.

Antes de integrarlas, verifica:
1. Que los registros correspondan al distrito del Cusco.
2. El periodo al que corresponde cada observación.
3. Las unidades de medida de las variables.
4. Si existen coordenadas geográficas y qué sistema de referencia usan.
5. Que cada observación represente una ubicación y periodo definidos.

Para el dataset propio de la investigación se propone considerar, cuando
se hayan obtenido realmente, variables como:
- identificador del punto de observación;
- latitud y longitud;
- fecha y hora de observación;
- volumen estimado de residuos (m³);
- frecuencia de acumulación;
- densidad comercial de la zona;
- precipitación;
- condición de punto crítico (variable objetivo).

No se generan valores de ejemplo como si fueran observaciones reales.
"""
)

# Plantilla vacía para documentar el esquema de los datos de campo.
columnas_dataset_propuesto = [
    "id_observacion",
    "latitud",
    "longitud",
    "fecha",
    "hora",
    "volumen_residuos_m3",
    "frecuencia_acumulacion",
    "densidad_comercial",
    "precipitacion_mm",
    "es_punto_critico"
]

plantilla = pd.DataFrame(columns=columnas_dataset_propuesto)
plantilla.to_csv(
    RAW_DIR / "plantilla_datos_campo.csv",
    index=False,
    encoding="utf-8-sig"
)


# ----------------------------------------------------------------------
# Paso 5. Validación y conclusiones del diagnóstico
# ----------------------------------------------------------------------

print("\n=== PASO 5: VALIDACIÓN INICIAL ===")

for nombre, datos in datasets.items():
    if datos.empty:
        continue

    print(f"\nFuente: {nombre}")
    print(f"Registros disponibles: {len(datos)}")
    print(f"Duplicados restantes: {datos.duplicated().sum()}")
    print(f"Celdas vacías: {int(datos.isna().sum().sum())}")

print(
    """
Conclusión:
El programa realiza un diagnóstico inicial de las fuentes incorporadas.
La validación definitiva requiere revisar los diccionarios de datos,
confirmar que los registros pertenezcan al distrito del Cusco y contrastar
la información con los registros de campo.

El entrenamiento de Random Forest se implementará cuando exista una base
integrada con suficientes observaciones verificadas y una variable
objetivo definida. No se calcula todavía un F1-score ni otras métricas
predictivas porque no hay un conjunto de entrenamiento y prueba validado.
"""
)

print("\nProceso terminado. Revisa la carpeta 'outputs' y 'data/processed'.")
