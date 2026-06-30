from datetime import datetime
from typing import List
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, EmailStr

from app.core.enums import OrderStatus
from app.schemas.product_schemas import ProductCreate, ProductInDB


class OrderCreate(BaseModel):
    customer_name: str = Field(
        ...,
        min_length=1,
        description="Nome do cliente, obrigatório",
        json_schema_extra={"example": "João Silva"},
    )
    customer_email: EmailStr = Field(
        ...,
        description="E-mail válido do cliente",
        json_schema_extra={"example": "joao.silva@example.com"},
    )
    products: List[ProductCreate] = Field(
        ...,
        min_length=1,
        description="Lista de produtos; deve conter pelo menos um item",
    )


class OrderUpdateStatus(BaseModel):
    status: OrderStatus = Field(..., description="Novo status do pedido")


class OrderResponse(BaseModel):
    id: str = Field(..., description="ID do pedido")
    customer_name: str = Field(..., description="Nome do cliente")
    customer_email: EmailStr = Field(..., description="E-mail do cliente")
    products: List[ProductInDB] = Field(..., description="Lista de produtos no pedido")
    total_amount: float = Field(..., description="Valor total do pedido")
    status: OrderStatus = Field(..., description="Status atual do pedido")
    created_at: datetime = Field(..., description="Data e hora de criação")
    updated_at: datetime = Field(..., description="Data e hora da última atualização")
    ativo: bool = Field(..., description="Indica se o pedido está ativo (não excluído logicamente)")

    model_config = ConfigDict(from_attributes=True)
