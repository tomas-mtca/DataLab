# Por qué varían los archivos `docker-compose.yml`

Dos archivos Compose pueden lograr el mismo objetivo —construir y ejecutar una aplicación— usando configuraciones distintas porque **Compose describe cómo se conectan el código, la imagen, el almacenamiento y los servicios**, no una única estructura obligatoria. La elección depende del flujo de trabajo y de qué necesita ver o conservar cada contenedor.

## Cómo leer una ruta de volumen

En una entrada como:

```yaml
volumes:
  - ./app:/app
```

el elemento a la izquierda de `:` es la ruta del host (tu repositorio) y el de la derecha es la ruta dentro del contenedor. `./app` significa la carpeta `app/` relativa al archivo Compose; `/app` es una ruta Linux dentro del contenedor. A veces se escribe por error `.app:/app`; normalmente se quiere decir `./app:/app`.

Las rutas relativas de bind mount se resuelven desde la carpeta del archivo Compose, no desde el directorio interno del contenedor. En este proyecto el Compose está en `docker/docker-compose.yml`, por lo que `../notebooks:/home/jovyan/work` monta la carpeta `notebooks/` de la raíz del repositorio. En cambio, `./notebooks:...` apuntaría a `docker/notebooks`.

## `./app:/app` frente a `./shared:/shared`

Ambas formas son **bind mounts**: conectan una ruta concreta del host a una ruta dentro del contenedor. La diferencia es qué parte del repositorio se comparte y para qué:

| Ejemplo | Qué ve el contenedor | Cuándo conviene |
|---|---|---|
| `../:/app` | Todo el repositorio dentro de `/app` | Desarrollo interactivo cuando el contenedor necesita el código y los archivos del proyecto. Los cambios del host se reflejan inmediatamente. |
| `../src:/app/src` | Solo el código fuente dentro de `/app/src` | Compartir una parte concreta, limitando lo expuesto y evitando montar datos o archivos innecesarios. |
| `../shared:/shared` | Solo la carpeta común en `/shared` | Compartir un conjunto deliberado de scripts o archivos entre varios servicios sin montar todo el repositorio. |
| `../notebooks:/home/jovyan/work` | Los notebooks en la ruta de trabajo de Jupyter | Usar herramientas con código del host y persistir los cambios fuera del contenedor. |

`shared` no es una palabra especial de Docker ni un tipo de volumen. Es un nombre de carpeta elegido por el proyecto. El nombre del lado del contenedor también puede ser cualquiera, siempre que los comandos y la configuración del servicio usen esa ruta. Por ejemplo, `/shared` es diferente de `/app`; montar una carpeta en una ruta no hace que aparezca automáticamente en la otra.

Un bind mount también puede **ocultar** los archivos que la imagen ya tuviera en el destino. Si se monta una carpeta vacía del host sobre `/app`, el contenido de `/app` de la imagen deja de verse mientras esté montada. Por eso es importante seleccionar una carpeta del host con el contenido esperado.

## Bind mount frente a volumen nombrado

No hay que confundir `../shared:/shared` con `shared:/shared`:

```yaml
services:
  app:
    volumes:
      - ../shared:/shared
      - app_data:/data

volumes:
  app_data:
```

- `../shared:/shared` es un **bind mount**: el origen es una ruta del repositorio. Es útil para editar archivos en el host, compartir código y acceder directamente a esos archivos.
- `app_data:/data` es un **volumen nombrado**: Docker administra el almacenamiento, que persiste aunque se reemplace el contenedor. Es adecuado para datos de servicios, como bases de datos u objetos, que no deben depender de una carpeta de código.

En el Compose de este repositorio, `minio_data` y `airflow_logs` son volúmenes nombrados; `../dags`, `../spark`, `../notebooks`, `../shared` y `../plugins` son bind mounts. Los dos tipos persisten de forma diferente y se respaldan/inspeccionan desde lugares distintos.

## Contexto de build y Dockerfile

`build.context` decide qué archivos puede usar Docker durante el build (por ejemplo, los que se referencian con `COPY`). `build.dockerfile` indica cuál receta usar dentro de ese contexto. No son rutas intercambiables.

Como el Compose vive en `docker/`, este repositorio usa la raíz como contexto:

```yaml
build:
  context: ..
  dockerfile: docker/Dockerfile.spark
```

Así se localiza el Dockerfile real `docker/Dockerfile.spark` y el build puede acceder a `requirements.txt` en la raíz. Con `context: .`, el contexto sería la carpeta `docker/`: el Dockerfile y los archivos de `COPY` tendrían que resolverse respecto a esa carpeta, y no se podría copiar `../requirements.txt` desde fuera del contexto.

## Qué elegir

- **Desarrollo local:** bind mount del repositorio completo o de las carpetas activas para ver cambios sin reconstruir la imagen.
- **Servicios que comparten solo algunos archivos:** bind mount de una carpeta común como `shared/`, siempre que exista y su contenido tenga un propósito definido.
- **Datos que deben sobrevivir al reemplazo del contenedor:** volúmenes nombrados.
- **Ejecución más reproducible o despliegue:** incluir el código y dependencias en la imagen durante el build, reducir los bind mounts y conservar únicamente el almacenamiento persistente necesario.

Una configuración no es mejor solo por usar `/app` o `/shared`: importa que la ruta de origen exista, que el contenedor consuma el destino correcto y que el tipo de almacenamiento corresponda al ciclo de vida de esos archivos.
