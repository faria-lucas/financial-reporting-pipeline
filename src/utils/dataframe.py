import pandas as pd
from typing import List
from src.models.sale import Sale


def sales_to_dataframe(sales: List[Sale]) -> pd.DataFrame:
    df = pd.DataFrame([sale.__dict__ for sale in sales])
    df["sale_date"] = pd.to_datetime(df["sale_date"])
    return df
