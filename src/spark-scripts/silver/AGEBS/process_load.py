import logging


def carga(df_partitions, minio_bucket, target_prefix, logger=None):
    logger = logger or logging.getLogger(__name__)
    
    path_target = f"s3a://{minio_bucket}/{target_prefix}"
    logger.info("[carga] Target path > %s", path_target)

    (
        df_partitions
        .write
        .mode("overwrite")
        .partitionBy("CVE_ENT", "CVE_MUN")
        .parquet(path_target)
    )

    df_partitions.unpersist()
    logger.info("[carga] Carga exitosa")