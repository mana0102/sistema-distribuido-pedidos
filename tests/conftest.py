import pytest
from httpx import ASGITransport, AsyncClient
from unittest.mock import MagicMock

from app.api.v1.endpoints.order_endpoints import get_order_service
from app.infrastructure.mongodb_repository import MongoDBRepository
from app.main import app
from app.services.event_publisher_service import EventPublisherService
from app.services.order_service import OrderService


@pytest.fixture
def mock_repository():
    mock = MagicMock(spec=MongoDBRepository)
    storage: dict = {}

    async def create_order(order):
        storage[str(order.id)] = order
        return order

    async def get_order_by_id(order_id):
        order = storage.get(str(order_id))
        if order and order.ativo:
            return order
        return None

    async def list_active_orders(status=None):
        orders = [o for o in storage.values() if o.ativo]
        if status:
            orders = [o for o in orders if o.status == status]
        return orders

    async def update_order(order):
        storage[str(order.id)] = order
        return order

    mock.create_order.side_effect = create_order
    mock.get_order_by_id.side_effect = get_order_by_id
    mock.list_active_orders.side_effect = list_active_orders
    mock.update_order.side_effect = update_order
    return mock


@pytest.fixture
def mock_event_publisher():
    return MagicMock(spec=EventPublisherService)


@pytest.fixture
async def client(mock_repository, mock_event_publisher):
    def override_get_order_service():
        service = OrderService()
        service.repository = mock_repository
        service.event_publisher = mock_event_publisher
        return service

    app.dependency_overrides[get_order_service] = override_get_order_service
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()
