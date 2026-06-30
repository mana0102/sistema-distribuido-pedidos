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
async def test_transicao_valida_pendente_para_pago(client):
    order_id = await _create_order(client)
    response = await client.patch(f"/api/v1/orders/{order_id}/status", json={"status": "PAGO"})
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["status"] == "PAGO"


@pytest.mark.asyncio
async def test_transicao_valida_pago_para_em_separacao(client):
    order_id = await _create_order(client)
    await client.patch(f"/api/v1/orders/{order_id}/status", json={"status": "PAGO"})
    response = await client.patch(f"/api/v1/orders/{order_id}/status", json={"status": "EM_SEPARACAO"})
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["status"] == "EM_SEPARACAO"


@pytest.mark.asyncio
async def test_transicao_valida_em_separacao_para_enviado(client):
    order_id = await _create_order(client)
    await client.patch(f"/api/v1/orders/{order_id}/status", json={"status": "PAGO"})
    await client.patch(f"/api/v1/orders/{order_id}/status", json={"status": "EM_SEPARACAO"})
    response = await client.patch(f"/api/v1/orders/{order_id}/status", json={"status": "ENVIADO"})
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["status"] == "ENVIADO"


@pytest.mark.asyncio
async def test_transicao_valida_enviado_para_entregue(client):
    order_id = await _create_order(client)
    await client.patch(f"/api/v1/orders/{order_id}/status", json={"status": "PAGO"})
    await client.patch(f"/api/v1/orders/{order_id}/status", json={"status": "EM_SEPARACAO"})
    await client.patch(f"/api/v1/orders/{order_id}/status", json={"status": "ENVIADO"})
    response = await client.patch(f"/api/v1/orders/{order_id}/status", json={"status": "ENTREGUE"})
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["status"] == "ENTREGUE"


@pytest.mark.asyncio
async def test_fluxo_completo_ate_entregue(client):
    order_id = await _create_order(client)
    for s in ["PAGO", "EM_SEPARACAO", "ENVIADO", "ENTREGUE"]:
        resp = await client.patch(f"/api/v1/orders/{order_id}/status", json={"status": s})
        assert resp.status_code == status.HTTP_200_OK
    assert resp.json()["status"] == "ENTREGUE"


@pytest.mark.asyncio
async def test_transicao_invalida_pendente_para_entregue_retorna_400(client):
    order_id = await _create_order(client)
    response = await client.patch(f"/api/v1/orders/{order_id}/status", json={"status": "ENTREGUE"})
    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.asyncio
async def test_transicao_invalida_pendente_para_em_separacao_retorna_400(client):
    order_id = await _create_order(client)
    response = await client.patch(f"/api/v1/orders/{order_id}/status", json={"status": "EM_SEPARACAO"})
    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.asyncio
async def test_transicao_invalida_pendente_para_enviado_retorna_400(client):
    order_id = await _create_order(client)
    response = await client.patch(f"/api/v1/orders/{order_id}/status", json={"status": "ENVIADO"})
    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.asyncio
async def test_transicao_invalida_retorna_mensagem_de_erro(client):
    order_id = await _create_order(client)
    response = await client.patch(f"/api/v1/orders/{order_id}/status", json={"status": "ENTREGUE"})
    detail = response.json()["detail"].lower()
    assert "inválida" in detail or "invalida" in detail or "proibido" in detail


@pytest.mark.asyncio
async def test_atualizacao_status_pedido_inexistente_retorna_404(client):
    from uuid import uuid4
    response = await client.patch(f"/api/v1/orders/{str(uuid4())}/status", json={"status": "PAGO"})
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_atualizacao_status_publica_evento(client, mock_event_publisher):
    order_id = await _create_order(client)
    mock_event_publisher.publish_order_event.reset_mock()
    await client.patch(f"/api/v1/orders/{order_id}/status", json={"status": "PAGO"})
    mock_event_publisher.publish_order_event.assert_called_once()
    call_args = mock_event_publisher.publish_order_event.call_args
    assert call_args[0][0] == "atualizado"
