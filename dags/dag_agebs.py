import os
from datetime import datetime, timedelta
from airflow.decorators import dag, task

# Lista de los 32 estados de México (Ejemplo corto)
# ESTADOS = [
#     "aguascalientes", "baja_california", "baja_california_sur", "campeche",
#     "coahuila", "colima", "chiapas", "chihuahua", "ciudad_de_mexico",
#     "durango", "guanajuato", "guerrero", "hidalgo", "jalisco"]
ESTADOS = ["22"] #[str(i).zfill(2) for i in range(1, 33)]

# Construcción de la ruta absoluta hacia spark/jobs/main.py
DAG_DIR = os.path.dirname(os.path.abspath(__file__))
SPARK_JOB_PATH = os.path.abspath(os.path.join(DAG_DIR, "../spark/jobs/silver/AGEBS/main.py"))
PROJECT_ROOT = os.path.dirname(DAG_DIR)


@dag(
    dag_id="etl_spark_estados_mexico",
    start_date=datetime(2026, 1, 1),
    schedule_interval=None,
    catchup=False,
    default_args={
        "owner": "data_eng",
        "retries": 1,
        "retry_delay": timedelta(minutes=3),
    },
    tags=["spark", "dynamic_mapping", "mexico"],
)
def pipeline_estados():

    @task
    def obtener_estados() -> list[str]:
        """Devuelve los estados a procesar en forma str XX (09, 12,...)
        (pueden ser filtrados si fuera necesario)."""
        return ESTADOS

    # task.override / partial permite definir límites de ejecución paralela
    @task(max_active_tis_per_dag=1) 
    def ejecutar_job_spark(estado: str):
        import subprocess
        
        spark_master_url = os.environ["SPARK_MASTER_URL"]
        cmd = ["spark-submit","--master",spark_master_url,SPARK_JOB_PATH,"--estado",estado,]
        env = os.environ.copy()
        env["PYTHONPATH"] = os.pathsep.join(
            path for path in (PROJECT_ROOT, env.get("PYTHONPATH")) if path
        )
        result = subprocess.run(cmd, capture_output=True, text=True, env=env)
        
        if result.returncode != 0:
            output = "\n".join(part for part in (result.stdout, result.stderr) if part)
            raise Exception(f"Error procesando {estado}:\n{output}")
            
        print(f"STDOUT: {result.stdout}")
        return f"OK: {estado}"

    # Flujo de ejecución claro y sin duplicados:
    lista_estados = obtener_estados()
    ejecutar_job_spark.expand(estado=lista_estados)

pipeline_estados()
