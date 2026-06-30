import pytest
from fastapi import status


ORDER_PAYLOAD = {
    "customer_name": "João Silva",
    "customer_email": "joao.silva@example.com",
    "products": [
        {"product_id": "p1", "name": "Teclado", "quantity": 1, "unit_price": 150.0},
        {"product_id": "p2", "name": "Mouse", "quantity": 2, "unit_price": 50.0},
    ],
}


@pytest.mark.asyncio
async def test_create_order_returns_201(client):
    response = await client.post("/api/v1/orders/", json=ORDER_PAYLOAD)
    assert response.status_code == status.HTTP_201_CREATED


@pytest.mark.asyncio
async def test_create_order_status_inicial_pendente(client):
    response = await client.post("/api/v1/orders/", json=ORDER_PAYLOAD)
    assert response.json()["status"] == "PENDENTE"


@pytest.mark.asyncio
async def test_create_order_total_calculado_automaticamente(client):
    response = await client.post("/api/v1/orders/", json=ORDER_PAYLOAD)
    assert response.json()["total_amount"] == 250.0


@pytest.mark.asyncio
async def test_create_order_uuid_gerado_automaticamente(client):
    response = await client.post("/api/v1/orders/", json=ORDER_PAYLOAD)
    data = response.json()
    assert "id" in data
    assert len(data["id"]) == 36


@pytest.mark.asyncio
async def test_create_order_ativo_true(client):
    response = await client.post("/api/v1/orders/", json=ORDER_PAYLOAD)
    assert response.json()["ativo"] is True


@pytest.mark.asyncio
async def test_create_order_timestamps_presentes(client):
    response = await client.post("/api/v1/orders/", json=ORDER_PAYLOAD)
    data = response.json()
    assert "created_at" in data
    assert "updated_at" in data
    assert data["created_at"] is not None
    assert data["updated_at"] is not None


@pytest.mark.asyncio
async def test_create_order_email_invalido_retorna_422(client):
    payload = {**ORDER_PAYLOAD, "customer_email": "email-invalido"}
    response = await client.post("/api/v1/orders/", json=payload)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


@pytest.mark.asyncio
async def test_create_order_nome_vazio_retorna_422(client):
    payload = {**ORDER_PAYLOAD, "customer_name": ""}
    response = await client.post("/api/v1/orders/", json=payload)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


@pytest.mark.asyncio
async def test_create_order_sem_produtos_retorna_422(client):
    payload = {**ORDER_PAYLOAD, "products": []}
    response = await client.post("/api/v1/orders/", json=payload)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


@pytest.mark.asyncio
async def test_create_order_quantidade_zero_retorna_422(client):
    payload = {
        **ORDER_PAYLOAD,
        "products": [{"product_id": "p1", "name": "P1", "quantity": 0, "unit_price": 10.0}],
    }
    response = await client.post("/api/v1/orders/", json=payload)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


@pytest.mark.asyncio
async def test_create_order_preco_unitario_zero_retorna_422(client):
    payload = {
        **ORDER_PAYLOAD,
        "products": [{"product_id": "p1", "name": "P1", "quantity": 1, "unit_price": 0.0}],
    }
    response = await client.post("/api/v1/orders/", json=payload)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


@pytest.mark.asyncio
async def test_create_order_preco_unitario_negativo_retorna_422(client):
    payload = {
        **ORDER_PAYLOAD,
        "products": [{"product_id": "p1", "name": "P1", "quantity": 1, "unit_price": -5.0}],
    }
    response = await client.post("/api/v1/orders/", json=payload)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


@pytest.mark.asyncio
async def test_create_order_evento_publicado(client, mock_event_publisher):
    await client.post("/api/v1/orders/", json=ORDER_PAYLOAD)
    mock_event_publisher.publish_order_event.assert_called_once()
    call_args = mock_event_publisher.publish_order_event.call_args
    assert call_args[0][0] == "criado"
