import pytest
from fastapi import status


ORDER_PAYLOAD = {
    "customer_name": "Cliente Teste",
    "customer_email": "cliente@teste.com",
    "products": [{"product_id": "p1", "name": "Produto", "quantity": 1, "unit_price": 10.0}],
}


async def _create_order(client) -> str:
    resp = await client.post("/api/v1/orders/", json=ORDER_PAYLOAD)
    return resp.json()["id"]


@pytest.mark.asyncio
async def test_soft_delete_retorna_200(client):
    order_id = await _create_order(client)
    response = await client.delete(f"/api/v1/orders/{order_id}")
    assert response.status_code == status.HTTP_200_OK


@pytest.mark.asyncio
async def test_soft_delete_marca_ativo_false(client):
    order_id = await _create_order(client)
    response = await client.delete(f"/api/v1/orders/{order_id}")
    assert response.json()["ativo"] is False


@pytest.mark.asyncio
async def test_pedido_deletado_nao_aparece_na_listagem(client):
    order_id = await _create_order(client)
    list_before = await client.get("/api/v1/orders/")
    assert len(list_before.json()) == 1

    await client.delete(f"/api/v1/orders/{order_id}")

    list_after = await client.get("/api/v1/orders/")
    assert len(list_after.json()) == 0


@pytest.mark.asyncio
async def test_pedido_deletado_retorna_404_na_busca_por_id(client):
    order_id = await _create_order(client)
    await client.delete(f"/api/v1/orders/{order_id}")
    response = await client.get(f"/api/v1/orders/{order_id}")
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_delete_pedido_inexistente_retorna_404(client):
    from uuid import uuid4
    response = await client.delete(f"/api/v1/orders/{str(uuid4())}")
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_soft_delete_publica_evento_excluido(client, mock_event_publisher):
    order_id = await _create_order(client)
    mock_event_publisher.publish_order_event.reset_mock()
    await client.delete(f"/api/v1/orders/{order_id}")
    mock_event_publisher.publish_order_event.assert_called_once()
    call_args = mock_event_publisher.publish_order_event.call_args
    assert call_args[0][0] == "excluido"
