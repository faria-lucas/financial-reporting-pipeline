# import pandera as pa
import pandera.pandas as pa
import pandas as pd


# Definimos o "contrato" dos dados
sales_schema = pa.DataFrameSchema({
    # Expectations de schema
    "sale_id": pa.Column(str, nullable=False),
    "sale_date": pa.Column(pa.DateTime, nullable=False), # pa.DateTime
    "channel": pa.Column(str, nullable=False),
    # "customer_name": pa.Column(str),

    # Expectations de negócio
    "channel": pa.Column(str, pa.Check.isin(["legacy", "ecommerce", "store"])),
    "quantity": pa.Column(int, pa.Check.greater_than(0), nullable=False),
    "sale_value": pa.Column(float, pa.Check.greater_than(0), nullable=False),
    # "status": pa.Column(str, pa.Check.isin(["completed", "pending", "cancelled"])),
    # "source_type": pa.Column(str, pa.Check.isin(["json", "excel", "xml"]))

})

def validate_sales(df: pd.DataFrame) -> pd.DataFrame:
    """
    Validate Sales DataFrame. 
    if error, o Pandera performs detailed SchemaError.
    """
    try:
        # For automatic cast (coerce=True)
        validated_df = sales_schema.validate(df)
        print("Data Quality Approved (Pandera)!")
        return validated_df
    except pa.errors.SchemaError as e:
        print(f"Data Validation Failed:\n{e}")
        raise ValueError(f"Data Quality Error: {e}")