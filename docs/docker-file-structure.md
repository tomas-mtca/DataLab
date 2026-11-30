# Guía de Infraestructura: `Dockerfile.*`, `docker-compose.yml` y Conexión con tu Código

En distintos repositorios verás comandos distintos (`spark-submit`, `python main.py`, `tail -f /dev/null`, `ENTRYPOINT`, `CMD`) que logran cosas similares porque **el runtime de Docker es flexible**. Para entender qué hace cada pieza sin perderte, separa siempre **construcción de imagen**, **orquestación de contenedores** y **ejecución del código**.

---

## 1. Anatomía y función de un `Dockerfile.*`

Un `Dockerfile` es una **receta paso a paso para construir una imagen inmutable** (un snapshot con sistema operativo, librerías, binarios o JARs). Cada instrucción (`FROM`, `RUN`, `ENV`, `COPY`) crea una capa.

* **`FROM`**: Define la imagen base (ej. `python:3.11-slim`). Todo arranca desde ahí.
* **`ENV`**: Define variables de entorno dentro de la imagen (rutas como `JAVA_HOME`, `SPARK_HOME`, `PYTHONPATH`).
* **`RUN`**: Ejecuta comandos en tiempo de *build* (instalar paquetes del SO, descargar `.jar`, instalar paquetes de Python). Lo que haces aquí **queda grabado en la imagen**.
* **`COPY`**: Copia archivos desde tu máquina hacia la imagen (útil para dependencias fijas como `requirements.txt`; evita copiar código de negocio que cambia cada 5 minutos si vas a usar volúmenes).
* **`WORKDIR`**: Define el directorio de trabajo por defecto dentro del contenedor al entrar o ejecutar comandos.

```dockerfile
# ==============================================================================
# EJEMPLO COMENTADO: docker/Dockerfile.spark
# Función: Construir una imagen base con Java + PySpark + JARs de S3A/MinIO.
# NO ejecuta tu lógica de negocio; solo deja el entorno listo.
# ==============================================================================

# 1. Imagen base ligera de Python
FROM python:3.11-slim

# 2. Variables de entorno del sistema y de Spark dentro del contenedor
ENV DEBIAN_FRONTEND=noninteractive \
    JAVA_HOME=/usr/lib/jvm/default-java \
    SPARK_HOME=/opt/spark
ENV PATH="${SPARK_HOME}/bin:${PATH}"

# 3. Instala dependencias a nivel de SO (Java para la JVM de Spark, curl para JARs)
# Se agrupan en un solo RUN y se limpia caché apt para mantener la imagen ligera.
RUN apt-get update && apt-get install -y --no-install-recommends \
    default-jdk \
    curl \
    procps \
    && rm -rf /var/lib/apt/lists/*

# 4. Instala librerías Python del motor (PySpark / Delta)
RUN pip install --no-cache-dir \
    pyspark==3.5.3 \
    delta-spark==3.2.1

# 5. Descarga los JARs necesarios para hablar con MinIO vía protocolo s3a://
# Al quedar en $SPARK_HOME/jars, Spark los detecta automáticamente.
RUN mkdir -p ${SPARK_HOME}/jars && \
    curl -fsSL [https://repo1.maven.org/maven2/org/apache/hadoop/hadoop-aws/3.3.4/hadoop-aws-3.3.4.jar](https://repo1.maven.org/maven2/org/apache/hadoop/hadoop-aws/3.3.4/hadoop-aws-3.3.4.jar) \
      -o ${SPARK_HOME}/jars/hadoop-aws-3.3.4.jar && \
    curl -fsSL [https://repo1.maven.org/maven2/com/amazonaws/aws-java-sdk-bundle/1.12.262/aws-java-sdk-bundle-1.12.262.jar](https://repo1.maven.org/maven2/com/amazonaws/aws-java-sdk-bundle/1.12.262/aws-java-sdk-bundle-1.12.262.jar) \
      -o ${SPARK_HOME}/jars/aws-java-sdk-bundle-1.12.262.jar

# 6. Carpeta de trabajo estándar dentro del contenedor
WORKDIR /app