from datetime import datetime, timezone
from typing import List
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, EmailStr, ConfigDict

from app.core.enums import OrderStatus
from app.schemas.product_schemas import ProductInDB


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class OrderModel(BaseModel):
    id: str = Field(alias="_id", default_factory=lambda: str(uuid4()), description="ID do pedido")
    customer_name: str
    customer_email: EmailStr
    products: List[ProductInDB]
    total_amount: float
    status: OrderStatus = OrderStatus.PENDENTE
    created_at: datetime = Field(default_factory=_utcnow)
    updated_at: datetime = Field(default_factory=_utcnow)
    ativo: bool = True

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
        json_schema_extra={
            "example": {
                "_id": "a1b2c3d4-e5f6-7890-1234-567890abcdef",
                "customer_name": "João Silva",
                "customer_email": "joao.silva@example.com",
                "products": [
                    {
                        "product_id": "prod-001",
                        "name": "Notebook",
                        "quantity": 1,
                        "unit_price": 3500.00,
                        "total_item_price": 3500.00,
                    }
                ],
                "total_amount": 3500.00,
                "status": "PENDENTE",
                "created_at": "2024-01-15T10:00:00Z",
                "updated_at": "2024-01-15T10:00:00Z",
                "ativo": True,
            }
        },
    )
