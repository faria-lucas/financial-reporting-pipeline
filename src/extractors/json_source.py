# JSON Extractor (E-commerce)
import json
from datetime import datetime
from typing import List

from src.extractors.base import DataSource
from src.models.sale import Sale


class JsonSource(DataSource):
    def extract(self) -> List[Sale]:
        with open(self.file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        sales: List[Sale] = []

        for record in data:
            sale = Sale(
                sale_id=str(record["id"]),
                sale_date=datetime.strptime(record["date"], "%Y-%m-%d").date(),
                channel="ecommerce",
                source_type="json",
                status=record["status"],
                product=record["product"],
                quantity=int(record["quantity"]),
                sale_value=float(record["value"]),
                currency=record.get("currency", "EUR"),
            )
            sales.append(sale)

        return sales