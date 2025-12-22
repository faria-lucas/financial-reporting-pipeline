# Excel Extractor (Physical Stores)
import pandas as pd
from datetime import datetime
from typing import List

from src.extractors.base import DataSource
from src.models.sale import Sale


class ExcelSource(DataSource):
    def extract(self) -> List[Sale]:
        df = pd.read_excel(self.file_path)

        sales: List[Sale] = []

        for _, row in df.iterrows():
            sale = Sale(
                sale_id=str(row["sale_id"]),
                sale_date=pd.to_datetime(row["sale_date"]).date(),
                channel="store",
                source_type="excel",
                status=row["status"],
                product=row["product"],
                quantity=int(row["quantity"]),
                sale_value=float(row["sale_value"]),
            )
            sales.append(sale)
        return sales
