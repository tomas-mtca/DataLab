import logging
import os
from pathlib import Path

from pyspark.sql import SparkSession


def create_spark_session(logger=None):
    logger = logger or logging.getLogger(__name__)
    minio_endpoint = os.environ["MINIO_ENDPOINT"]
    minio_root_user = os.environ["MINIO_ROOT_USER"]
    minio_root_password = os.environ["MINIO_ROOT_PASSWORD"]
    jar_names = ("hadoop-aws-3.3.4.jar", "aws-java-sdk-bundle-1.12.262.jar")
    jar_roots = (
        Path("/opt/airflow/jars"),
        Path("/opt/bitnami/spark/jars"),
        Path("/home/airflow/.local/lib/python3.11/site-packages/pyspark/jars"),
    )
    jar_paths = [next((root / name for root in jar_roots if (root / name).exists()), None) for name in jar_names]
    if any(path is None for path in jar_paths):
        missing_jars = [name for name, path in zip(jar_names, jar_paths) if path is None]
        raise FileNotFoundError(f"No se encontraron los jars de S3A: {sorted(missing_jars)}")
    s3a_jars = ",".join(str(path) for path in jar_paths)

    spark = (
        SparkSession.builder
        .appName("DENUE ETL Spark")
        .master("spark://spark-master:7077")
        .config("spark.hadoop.fs.s3a.endpoint", f"http://{minio_endpoint}")
        .config("spark.hadoop.fs.s3a.access.key", minio_root_user)
        .config("spark.hadoop.fs.s3a.secret.key", minio_root_password)
        .config("spark.hadoop.fs.s3a.aws.credentials.provider", "org.apache.hadoop.fs.s3a.SimpleAWSCredentialsProvider")
        .config("spark.hadoop.fs.s3a.path.style.access", "true")
        .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")
        .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false")
        .config("spark.jars", s3a_jars)
        .config("spark.driver.extraClassPath", s3a_jars)
        .config("spark.executor.extraClassPath", s3a_jars)
        .config("spark.sql.sources.partitionOverwriteMode", "dynamic")
        .getOrCreate()
    )

    

    logger.info("SparkSession iniciada correctamente en el cluster.")

    return spark