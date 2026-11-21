from pyspark.sql.types import StructType, StructField, StringType, IntegerType, LongType, DoubleType

class BaseSchema:
    
    schema_definition = {
        
        'id': (IntegerType(), False),
        'clee': (StringType(), True),
        'nom_estab': (StringType(), True),
        'raz_social': (StringType(), True),
        'codigo_act': (StringType(), False),
        'nombre_act': (StringType(), True),
        'per_ocu': (StringType(), True),
        'tipo_vial': (StringType(), True),
        'nom_vial': (StringType(), True),
        'tipo_v_e_1': (StringType(), True),
        'nom_v_e_1': (StringType(), True),
        'tipo_v_e_2': (StringType(), True),
        'nom_v_e_2': (StringType(), True),
        'tipo_v_e_3': (StringType(), True),
        'nom_v_e_3': (StringType(), True),
        'numero_ext': (StringType(), True),
        'letra_ext': (StringType(), True),
        'edificio': (StringType(), True),
        'edificio_e': (StringType(), True),
        'numero_int': (StringType(), True),
        'letra_int': (StringType(), True),
        'tipo_asent': (StringType(), True),
        'nomb_asent': (StringType(), True),
        'tipoCenCom': (StringType(), True),
        'nom_CenCom': (StringType(), True),
        'num_local': (StringType(), True),
        'cod_postal': (StringType(), True),
        'cve_ent': (IntegerType(), True),
        'entidad': (StringType(), True),
        'cve_mun': (IntegerType(), True),
        'municipio': (StringType(), True),
        'cve_loc': (IntegerType(), True),
        'localidad': (StringType(), True),
        'ageb': (StringType(), True),
        'manzana': (StringType(), True),
        'telefono': (StringType(), True),
        'correoelec': (StringType(), True),
        'www': (StringType(), True),
        'tipoUniEco': (StringType(), True),
        'latitud': (DoubleType(), True),
        'longitud': (DoubleType(), True),
        'fecha_alta': (StringType(), True)
    }

    @classmethod
    def get_struct_schema(cls) -> StructType:

        fields = [
            StructField(name=col_name, dataType=data_type, nullable=is_nullable)
            for col_name, (data_type, is_nullable) in cls.schema_definition.items()
        ]

        return StructType(fields)
