from pydantic import BaseModel, Field, ConfigDict

class ProductBase(BaseModel):
    product_id: str = Field(..., min_length=1, description="ID do produto")
    name: str = Field(..., min_length=1, description="Nome do produto")
    quantity: int = Field(..., gt=0, description="Quantidade do produto, deve ser maior que zero")
    unit_price: float = Field(..., gt=0, description="Preço unitário do produto, deve ser maior que zero")

class ProductCreate(ProductBase):
    pass

class ProductInDB(ProductBase):
    total_item_price: float = Field(..., description="Preço total do item (quantidade * preço unitário)")

    model_config = ConfigDict(from_attributes=True)
