# Análisis de datos de residuos sólidos - Distrito del Cusco

Proyecto académico relacionado con la tesis:

**Modelo predictivo basado en Machine Learning (Random Forest) con variables espacio-temporales para la identificación y prevención de puntos críticos de acumulación de residuos sólidos en la ciudad del Cusco.**

## Objetivo

Realizar un diagnóstico inicial de las fuentes de datos relacionadas con residuos sólidos y preparar el proceso de obtención, limpieza, análisis y validación de información para construir un dataset propio del distrito del Cusco.

## Fuentes consideradas

1. **Puntos críticos históricos del distrito del Cusco (2009).**  
   Plan de Desarrollo Provincial Concertado Cusco al 2021, Anexo N.° 68, página 193.  
   [Consultar documento PDF](https://www.web.cusco.gob.pe/wp-content/uploads/2024/09/planeamiento/Plan%20de%20Desarrollo%20Provincial%20Concertado%20Cusco%20al%202021.pdf)

2. **Composición de residuos sólidos domiciliarios - MINAM.**  
   [Consultar dataset en Datos Abiertos](https://www.datosabiertos.gob.pe/dataset/composici%C3%B3n-de-residuos-s%C3%B3lidos-domiciliarios)

3. **Generación anual de residuos sólidos domiciliarios y municipales - MINAM.**  
   [Consultar dataset en Datos Abiertos](https://www.datosabiertos.gob.pe/dataset/generaci%C3%B3n-anual-de-residuos-s%C3%B3lidos-domiciliarios-y-municipales-ministerio-del-ambiente)

**Importante:** los enlaces conducen a las fuentes para su consulta y descarga. Los archivos CSV no están incluidos en este repositorio; deben descargarse desde los portales oficiales y colocarse en `data/raw/`. Al usar fuentes nacionales, se deben filtrar los registros del departamento, provincia y distrito del Cusco, según las columnas disponibles.

## Estructura

```text
tesis_residuos_cusco_github/
├── data/
│   ├── raw/                 # Colocar aquí los CSV originales
│   └── processed/           # Archivos después de limpieza básica
├── outputs/
│   └── figures/             # Gráficos generados
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Archivos CSV esperados

Guarda los archivos descargados con estos nombres:

- `data/raw/composicion_residuos.csv`
- `data/raw/generacion_residuos.csv`
- `data/raw/puntos_criticos_2009.csv`

El archivo de puntos críticos debe prepararse a partir de la tabla del documento municipal, transcribiendo los registros y verificándolos con el PDF original.

## Instalación y ejecución

Recomendado: Python 3.10 o superior.

```bash
python -m venv .venv
```

En Windows:

```powershell
.venv\Scripts\activate
```

Instalar dependencias:

```bash
pip install -r requirements.txt
```

Ejecutar:

```bash
python main.py
```

## Resultados

El programa genera:

- copias sin filas completamente vacías ni duplicados exactos en `data/processed/`;
- diagnóstico de valores faltantes en `outputs/`;
- estadísticas descriptivas en `outputs/`;
- histogramas en `outputs/figures/`;
- una plantilla vacía para registrar datos de campo.

## Alcance y limitaciones

Este programa realiza el diagnóstico y análisis exploratorio inicial. No une automáticamente las fuentes porque pueden tener periodos, escalas geográficas y unidades distintas. Tampoco entrena todavía Random Forest: para ello se necesita una base integrada y validada, con observaciones reales y una variable objetivo definida.

Los 16 puntos críticos del documento municipal son históricos (2009), por lo que no deben presentarse como mediciones actuales.
