from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID, uuid4

from fastapi import HTTPException, status

from app.core.enums import OrderStatus
from app.infrastructure.mongodb_repository import MongoDBRepository
from app.models.order_model import OrderModel
from app.schemas.order_schemas import OrderCreate, OrderUpdateStatus
from app.schemas.product_schemas import ProductInDB
from app.services.event_publisher_service import EventPublisherService

ALLOWED_TRANSITIONS: dict[OrderStatus, list[OrderStatus]] = {
    OrderStatus.PENDENTE: [OrderStatus.PAGO, OrderStatus.CANCELADO],
    OrderStatus.PAGO: [OrderStatus.EM_SEPARACAO, OrderStatus.CANCELADO],
    OrderStatus.EM_SEPARACAO: [OrderStatus.ENVIADO],
    OrderStatus.ENVIADO: [OrderStatus.ENTREGUE],
}


class OrderService:
    def __init__(self):
        self.repository = MongoDBRepository()
        self.event_publisher = EventPublisherService()

    async def create_order(self, order_in: OrderCreate) -> OrderModel:
        products_in_db = []
        total_amount = 0.0
        for p in order_in.products:
            item_total = round(p.quantity * p.unit_price, 2)
            total_amount += item_total
            products_in_db.append(
                ProductInDB(
                    product_id=p.product_id,
                    name=p.name,
                    quantity=p.quantity,
                    unit_price=p.unit_price,
                    total_item_price=item_total,
                )
            )

        now = datetime.now(timezone.utc)
        order = OrderModel(
            id=str(uuid4()),
            customer_name=order_in.customer_name,
            customer_email=order_in.customer_email,
            products=products_in_db,
            total_amount=round(total_amount, 2),
            status=OrderStatus.PENDENTE,
            created_at=now,
            updated_at=now,
            ativo=True,
        )

        saved_order = await self.repository.create_order(order)
        self.event_publisher.publish_order_event("criado", saved_order.model_dump(by_alias=True))
        return saved_order

    async def get_order(self, order_id: str) -> OrderModel:
        order = await self.repository.get_order_by_id(str(order_id))
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Pedido não encontrado.",
            )
        return order

    async def list_orders(self, status_filter: Optional[OrderStatus] = None) -> List[OrderModel]:
        return await self.repository.list_active_orders(status=status_filter)

    async def update_status(self, order_id: str, status_update: OrderUpdateStatus) -> OrderModel:
        order = await self.get_order(str(order_id))
        new_status = status_update.status

        if (
            order.status not in ALLOWED_TRANSITIONS
            or new_status not in ALLOWED_TRANSITIONS[order.status]
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"Transição de status inválida: é proibido alterar de "
                    f"'{order.status}' para '{new_status}'."
                ),
            )

        order.status = new_status
        order.updated_at = datetime.now(timezone.utc)

        updated_order = await self.repository.update_order(order)
        tipo_evento = "cancelado" if new_status == OrderStatus.CANCELADO else "atualizado"
        self.event_publisher.publish_order_event(tipo_evento, updated_order.model_dump(by_alias=True))
        return updated_order

    async def cancel_order(self, order_id: str) -> OrderModel:
        return await self.update_status(
            order_id, OrderUpdateStatus(status=OrderStatus.CANCELADO)
        )

    async def soft_delete_order(self, order_id: str) -> OrderModel:
        order = await self.get_order(order_id)
        order.ativo = False
        order.updated_at = datetime.now(timezone.utc)

        updated_order = await self.repository.update_order(order)
        self.event_publisher.publish_order_event("excluido", updated_order.model_dump(by_alias=True))
        return updated_order
