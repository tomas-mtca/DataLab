from pyspark.sql.types import StructType, StructField, StringType, IntegerType, LongType, DoubleType

class BaseSchema:
    
    schema_definition = {
        
        'CVE_ENT': (StringType(), False),
        'CVE_MUN': (StringType(), False),
        'CVE_LOC': (StringType(), False),
        'CVE_AGEB': (StringType(), False),
        'CVEGEO': (StringType(), False),
        'geometry_wkt': (StringType(), False),
    }

    @classmethod
    def get_struct_schema(cls) -> StructType:

        fields = [
            StructField(name=col_name, dataType=data_type, nullable=is_nullable)
            for col_name, (data_type, is_nullable) in cls.schema_definition.items()
        ]

        return StructType(fields)
