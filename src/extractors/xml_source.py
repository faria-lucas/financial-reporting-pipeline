# XML Extractor (Legacy System)
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import List

from src.extractors.base import DataSource
from src.models.sale import Sale


class XmlSource(DataSource):
    def extract(self) -> List[Sale]:
        tree = ET.parse(self.file_path)
        root = tree.getroot()

        sales: List[Sale] = []

        for node in root.findall("sale"):
            sale = Sale(
                sale_id=node.findtext("sale_id"),
                sale_date=datetime.strptime(
                    node.findtext("sale_date"), "%Y-%m-%d"
                ).date(),
                channel="legacy",
                source_type="xml",
                status=node.findtext("status"),
                product=node.findtext("product"),
                quantity=int(node.findtext("quantity")),
                sale_value=float(node.findtext("sale_value")),
            )
            sales.append(sale)

        return sales