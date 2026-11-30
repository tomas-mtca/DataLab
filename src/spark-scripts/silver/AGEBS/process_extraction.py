import requests
from io import BytesIO
import zipfile
from utils import MAPEO_ENTIDADES, get_logger


def extraccion(estado_codigo: str, shared_dir="/shared", logger=None):
    logger = logger or get_logger(__name__)
    estado_nombre = MAPEO_ENTIDADES[estado_codigo]

    url = f"https://www.inegi.org.mx/contenidos/productos/prod_serv/contenidos/espanol/bvinegi/productos/geografia/marcogeo/794551163061/{estado_codigo}_{estado_nombre}.zip"

    logger.info("Procesando %s", url)

    response = requests.get(url, timeout=120)
    response.raise_for_status()
    content = response.content
    zip_bytes = BytesIO(content)

    logger.info("[extraccion] zip_bytes configurados")

    with zipfile.ZipFile(zip_bytes) as z:

        file_list = z.namelist()
        valid_files = [file_name for file_name in file_list if f"{estado_codigo}a" in file_name and any(file_name.endswith(extension) for extension in (".cpg", ".dbf", ".prj", ".shp", ".shx"))]
        logger.info("[extraccion] Archivos válidos para %s: %s", estado_codigo, valid_files)

        if not valid_files:
            raise FileNotFoundError(f"[extraccion] No se encontraron archivos para {estado_codigo}.")

        for f in valid_files:
            extracted_path = z.extract(f, path=shared_dir)
            
        logger.info("[extraccion] Archivos extraídos en: %s", shared_dir)

        return next(path for path in (f"{shared_dir}/{file_name}" for file_name in valid_files) if path.endswith(".shp"))