from typing import List, Optional
from uuid import UUID

from motor.motor_asyncio import AsyncIOMotorClient

from app.config import settings
from app.core.enums import OrderStatus
from app.models.order_model import OrderModel


class MongoDBRepository:
    def __init__(self):
        self._client: AsyncIOMotorClient | None = None
        self._db = None
        self._collection = None

    @property
    def client(self) -> AsyncIOMotorClient:
        if self._client is None:
            self._client = AsyncIOMotorClient(settings.MONGODB_URL)
        return self._client

    @property
    def db(self):
        if self._db is None:
            self._db = self.client[settings.DATABASE_NAME]
        return self._db

    @db.setter
    def db(self, value):
        self._db = value

    @property
    def collection(self):
        if self._collection is None:
            self._collection = self.db["orders"]
        return self._collection

    @collection.setter
    def collection(self, value):
        self._collection = value

    async def create_order(self, order: OrderModel) -> OrderModel:
        order_dict = order.model_dump(by_alias=True)
        await self.collection.insert_one(order_dict)
        return order

    async def get_order_by_id(self, order_id: str) -> Optional[OrderModel]:
        doc = await self.collection.find_one({"_id": str(order_id), "ativo": True})
        if doc:
            return OrderModel(**doc)
        return None

    async def list_active_orders(self, status: Optional[OrderStatus] = None) -> List[OrderModel]:
        query: dict = {"ativo": True}
        if status:
            query["status"] = status
        cursor = self.collection.find(query)
        return [OrderModel(**doc) async for doc in cursor]

    async def update_order(self, order: OrderModel) -> OrderModel:
        order_dict = order.model_dump(by_alias=True)
        await self.collection.replace_one({"_id": order.id}, order_dict)
        return order
