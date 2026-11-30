import logging

import geopandas as gpd
from pyspark.sql import functions as F

from schemas import BaseSchema
from utils import enforce_schema


def transformacion(extracted_path: str, spark, logger=None):
    logger = logger or logging.getLogger(__name__)
    # Lectura de Raw data
    logger.info("Leyendo en formato geopandas")
    df = gpd.read_file(extracted_path) 

    # 1. Convertir geometrías a WKT (Texto) o WKB (Binario - más compacto)
    gdf_prep = df.copy()
    gdf_prep['geometry_wkt'] = gdf_prep['geometry'].to_wkt()
    gdf_prep = gdf_prep.drop(columns=['geometry']) # Eliminamos el objeto de Shapely

    # 2. Convertir a PySpark DataFrame
    logger.info("Transformando a Spark")
    df_spark = spark.createDataFrame(gdf_prep)

    # 1. Definir el esquema esperado usando StructType
    expected_schema = BaseSchema.get_struct_schema()
    print(f"Expected esquema : {expected_schema}")

    # Aplicación
    df_validado = enforce_schema(df_spark, expected_schema, logger)

    NOT_NULL_COLUMNS = [ col for col, (_, is_nullable) in BaseSchema.schema_definition.items() if not is_nullable ]

    # Transformaciones y limpieza de datos
    df_trim = df_validado.select(
        [F.trim(F.col(c)).alias(c) if dtype == "string" else F.col(c) for c, dtype in df_validado.dtypes]
    )

    # Eliminar acentos
    df_accent = df_trim.select(
        [F.translate(col, "áéíóúÁÉÍÓÚ", "aeiouAEIOU").alias(col) if dtype == 'string' else F.col(col) for col, dtype in df_trim.dtypes ]
    )


    # Detectar mandatorios NO nulos
    WARNING_COLS_NULL = [col_name for col_name in NOT_NULL_COLUMNS if df_accent.where(F.col(col_name).isNull()).first()]

    if WARNING_COLS_NULL:
        MSG = f"Columas mandatorias con valores nulos -> {WARNING_COLS_NULL}"
        logger.error(MSG)
        raise ValueError(MSG)

    logger.info("[transformacion] Nulidad validada correctamente")

    return df_accent