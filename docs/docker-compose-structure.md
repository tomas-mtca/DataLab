# Estructura de `docker/docker-compose.yml`

Este Compose coordina MinIO, un clúster Spark, Jupyter y Airflow. No construye una sola aplicación: define varios servicios que comparten una red, configuración y, en algunos casos, archivos del repositorio.

## Rutas de build y montaje

El archivo Compose vive en `docker/`, pero el contexto de build apunta a la raíz del repositorio (`..`). Por eso, los Dockerfiles se indican desde esa raíz:

```yaml
build:
  context: ..
  dockerfile: docker/Dockerfile.spark
```

La misma regla se aplica a `docker/Dockerfile.airflow` y `docker/Dockerfile.jupyter`. Así el contexto también incluye archivos raíz como `requirements.txt`, que los Dockerfiles copian durante el build.

Las rutas de los bind mounts se resuelven desde la carpeta que contiene el archivo Compose. Por ejemplo, `../dags:/opt/airflow/dags` comparte la carpeta `dags/` del repositorio con Airflow. En este proyecto:

| Ruta del host desde `docker/` | Ruta en el contenedor | Uso |
|---|---|---|
| `../dags` | `/opt/airflow/dags` | DAGs de Airflow |
| `../spark` | `/opt/airflow/spark` | Jobs y código bajo `spark/` |
| `../notebooks` | `/home/jovyan/work` | Notebooks de Jupyter |
| `../shared` | `/shared` | Área compartida configurada para los servicios |
| `../plugins` | `/opt/airflow/plugins` | Plugins configurados para Airflow |

`shared/` y `plugins/` no están actualmente en el árbol del repositorio. Si se necesitan, hay que crearlos; el formato corto de bind mount de Compose puede crear las carpetas fuente ausentes automáticamente. No contienen datos por el solo hecho de aparecer en el YAML.

## Servicios y dependencias

- **MinIO** expone la API S3 en el puerto `9000` y la consola en `9001`. El volumen nombrado `minio_data` conserva sus objetos.
- **minio-init** espera a que MinIO esté saludable y crea el bucket configurado.
- **spark-master** y **spark-worker** forman el clúster; el worker se conecta usando el nombre de servicio `spark-master`.
- **Jupyter** ofrece notebooks en el puerto `8888` y se conecta al master Spark.
- **airflow-init**, **airflow-webserver** y **airflow-scheduler** comparten la configuración base de Airflow. El init migra la base de datos y crea el usuario inicial.
- **Postgres** es la base de datos de Airflow. **airflow_logs** conserva sus logs.

Los servicios se descubren por nombre dentro de la red de Compose; por ejemplo, MinIO se alcanza como `minio:9000`. No hace falta montar una carpeta para que dos servicios se comuniquen por red.

## Persistencia y configuración

Las variables sensibles se esperan en el `.env` de la raíz del repositorio; no deben escribirse como secretos en el YAML. Las declaraciones de nivel superior `minio_data` y `airflow_logs` son volúmenes administrados por Docker, distintos de las carpetas del host montadas con rutas `../...`.

Para más detalle sobre la diferencia entre rutas de host, carpetas compartidas y volúmenes nombrados, consulta [comparation-docker-files.md](./comparation-docker-files.md).
