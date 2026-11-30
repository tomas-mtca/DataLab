import logging
from datetime import datetime
from zoneinfo import ZoneInfo
from pyspark.sql import functions as F

TZ_CONFIG = ZoneInfo("America/Mexico_City")
LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"


class MexicoCityFormatter(logging.Formatter):
    def formatTime(self, record, datefmt=None):
        timestamp = datetime.fromtimestamp(record.created, TZ_CONFIG)
        return timestamp.strftime(datefmt) if datefmt else timestamp.isoformat()


def configure_logging(level=logging.INFO):
    """Configura logging una sola vez y devuelve el logger raíz del proceso."""
    logging.basicConfig(
        level=level,
        format=LOG_FORMAT,
        datefmt="%Y-%m-%d %H:%M:%S %Z",
        handlers=[logging.StreamHandler()],
        force=True,
    )
    for handler in logging.getLogger().handlers:
        handler.setFormatter(MexicoCityFormatter(LOG_FORMAT, "%Y-%m-%d %H:%M:%S %Z"))
    return logging.getLogger()


def get_logger(name=None):
    """Devuelve un logger de módulo; la configuración se realiza en main_process."""
    return logging.getLogger(name)

def enforce_schema(df, target_schema, logger=None):
    logger = logger or get_logger(__name__)
    exprs = []

    current_schema = df.schema
    target_fields = {field.name: field.dataType for field in target_schema.fields}

    for current_field in current_schema.fields:
        col_name = current_field.name
        col_type = current_field.dataType

        if col_name in target_fields:
            if col_type != target_fields[col_name]:
                logger.info("%s tiene tipo %s; se convertirá a %s", col_name, col_type, target_fields[col_name])

            exprs.append(F.col(col_name).cast(target_fields[col_name]).alias(col_name))
        else:
            raise ValueError(f"La columna {col_name} no existe en el esquema objetivo")

    return df.select(*exprs)


MAPEO_ENTIDADES = {
    '01':'aguascalientes',
    '02':'bajacalifornia',
    '03':'bajacaliforniasur',
    '04':'campeche',
    '05':'coahuiladezaragoza',
    '06':'colima',
    '07':'chiapas',
    '08':'chihuahua',
    '09':'ciudaddemexico',
    '10':'durango',
    '11':'guanajuato',
    '12':'guerrero',
    '13':'hidalgo',
    '14':'jalisco',
    '15':'mexico',
    '16':'michoacandeocampo',
    '17':'morelos',
    '18':'nayarit',
    '19':'nuevoleon',
    '20':'oaxaca',
    '21':'puebla',
    '22':'queretaro',
    '23':'quintanaroo',
    '24':'sanluispotosi',
    '25':'sinaloa',
    '26':'sonora',
    '27':'tabasco',
    '28':'tamaulipas',
    '29':'tlaxcala',
    '30':'veracruzignaciodelallave',
    '31':'yucatan',
    '32':'zacatecas',
}


def resolve_estado(estado:str):
    codigo_estado_norm = estado.lower().strip().replace("_", "")
    for codigo, nombre in MAPEO_ENTIDADES.items():
        if codigo_estado_norm in (codigo, nombre.replace("_", "")):
            return codigo, nombre
    raise ValueError(f"Estado no soportado: {estado}")