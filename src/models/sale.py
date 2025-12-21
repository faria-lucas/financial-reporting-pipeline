# Domain Model (Sale)
from dataclasses import dataclass
from datetime import date


@dataclass
class Sale:
    sale_id: str
    sale_date: date
    channel: str
    product: str
    quantity: int
    sale_value: float
    currency: str = "EUR"