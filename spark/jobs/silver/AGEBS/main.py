import argparse
import sys
import shutil
import os
from spark.jobs.silver.AGEBS.process_extraction import extraccion
from spark.jobs.silver.AGEBS.process_load import carga
from spark_configs import create_spark_session
from spark.jobs.silver.AGEBS.process_transformation import transformacion
from utils import configure_logging, get_logger, resolve_estado


MINIO_ENDPOINT = os.environ["MINIO_ENDPOINT"]
MINIO_ROOT_USER = os.environ["MINIO_ROOT_USER"]
MINIO_ROOT_PASSWORD = os.environ["MINIO_ROOT_PASSWORD"]
MINIO_BUCKET = os.environ.get("MINIO_BUCKET", "silver")
DENUE_TARGET_PREFIX = os.environ.get("AGEBS_TARGET_PREFIX", "AGEBS/MEXICO/2025")



# 1. Definición de argumentos de línea de comandos
def parse_args_function():
    parser = argparse.ArgumentParser(
        description="Job de PySpark para procesamiento por estado."
    )
    parser.add_argument(
        "--estado",
        type=str,
        required=True,
        help="Número del estado a procesar (ej. 01, 22 etc.)",
    )
    return parser.parse_args()




def main():
    args = parse_args_function()
    estado_codigo, estado_nombre = resolve_estado(args.estado)
    configure_logging()
    logger = get_logger(__name__)

    logger.info("=== Iniciando proceso de PySpark para: %s (%s) ===", estado_nombre, estado_codigo)

    spark = create_spark_session(logger)

    try:
        logger.info("Procesando datos para el estado: %s", estado_nombre)
        extracted_path = extraccion(estado_codigo, logger=logger)
        df = transformacion(extracted_path, spark, logger)
        carga(df, MINIO_BUCKET, DENUE_TARGET_PREFIX, logger)
        data_dir = "/shared/conjunto_de_datos"
        if os.path.isdir(data_dir):
            shutil.rmtree(data_dir)

        logger.info("=== Proceso finalizado exitosamente para: %s ===", estado_nombre)

    except Exception as e:
        logger.exception("Error procesando el estado %s: %s", estado_nombre, e)
        sys.exit(1)

    finally:
        spark.stop()


if __name__ == "__main__":
    main()