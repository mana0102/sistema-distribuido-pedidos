import pytest
from fastapi import status


ORDER_PAYLOAD = {
    "customer_name": "Cliente Teste",
    "customer_email": "cliente@teste.com",
    "products": [{"product_id": "p1", "name": "Produto", "quantity": 1, "unit_price": 10.0}],
}


@pytest.mark.asyncio
async def test_listar_pedidos_retorna_lista_vazia_inicialmente(client):
    response = await client.get("/api/v1/orders/")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []


@pytest.mark.asyncio
async def test_listar_pedidos_retorna_todos_ativos(client):
    await client.post("/api/v1/orders/", json={**ORDER_PAYLOAD, "customer_email": "c1@e.com"})
    await client.post("/api/v1/orders/", json={**ORDER_PAYLOAD, "customer_email": "c2@e.com"})
    response = await client.get("/api/v1/orders/")
    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 2


@pytest.mark.asyncio
async def test_buscar_pedido_por_id_existente(client):
    create_resp = await client.post("/api/v1/orders/", json=ORDER_PAYLOAD)
    order_id = create_resp.json()["id"]
    response = await client.get(f"/api/v1/orders/{order_id}")
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["id"] == order_id


@pytest.mark.asyncio
async def test_buscar_pedido_por_id_inexistente_retorna_404(client):
    from uuid import uuid4
    response = await client.get(f"/api/v1/orders/{str(uuid4())}")
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_filtrar_pedidos_por_status_pendente(client):
    await client.post("/api/v1/orders/", json=ORDER_PAYLOAD)
    response = await client.get("/api/v1/orders/?status=PENDENTE")
    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 1
    assert response.json()[0]["status"] == "PENDENTE"


@pytest.mark.asyncio
async def test_filtrar_pedidos_por_status_pago(client):
    create_resp = await client.post("/api/v1/orders/", json=ORDER_PAYLOAD)
    order_id = create_resp.json()["id"]
    await client.patch(f"/api/v1/orders/{order_id}/status", json={"status": "PAGO"})

    response = await client.get("/api/v1/orders/?status=PAGO")
    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 1
    assert response.json()[0]["status"] == "PAGO"


@pytest.mark.asyncio
async def test_filtrar_por_status_sem_resultados_retorna_lista_vazia(client):
    await client.post("/api/v1/orders/", json=ORDER_PAYLOAD)
    response = await client.get("/api/v1/orders/?status=ENTREGUE")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []


@pytest.mark.asyncio
async def test_listagem_nao_retorna_pedidos_deletados(client):
    create_resp = await client.post("/api/v1/orders/", json=ORDER_PAYLOAD)
    order_id = create_resp.json()["id"]
    await client.delete(f"/api/v1/orders/{order_id}")
    response = await client.get("/api/v1/orders/")
    assert len(response.json()) == 0
