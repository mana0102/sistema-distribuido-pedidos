from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from app.core.enums import OrderStatus
from app.schemas.order_schemas import OrderCreate, OrderResponse, OrderUpdateStatus
from app.services.order_service import OrderService

router = APIRouter()


def get_order_service() -> OrderService:
    return OrderService()


@router.post(
    "/",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Cadastrar novo pedido",
    description=(
        "Cria um novo pedido com UUID gerado automaticamente, calcula o valor total, "
        "define o status inicial como PENDENTE e publica eventos no RabbitMQ e no Kafka."
    ),
    responses={
        201: {"description": "Pedido criado com sucesso"},
        422: {"description": "Dados inválidos na requisição"},
    },
)
async def create_order(
    order_in: OrderCreate,
    service: OrderService = Depends(get_order_service),
):
    return await service.create_order(order_in)


@router.get(
    "/",
    response_model=List[OrderResponse],
    summary="Listar pedidos ativos",
    description=(
        "Retorna todos os pedidos que não foram excluídos logicamente (ativo=true). "
        "Permite filtrar por status via parâmetro de query."
    ),
    responses={
        200: {"description": "Lista de pedidos ativos"},
    },
)
async def list_orders(
    status: Optional[OrderStatus] = Query(None, description="Filtrar por status do pedido"),
    service: OrderService = Depends(get_order_service),
):
    return await service.list_orders(status_filter=status)


@router.get(
    "/{order_id}",
    response_model=OrderResponse,
    summary="Buscar pedido por ID",
    description="Retorna os detalhes de um pedido ativo específico pelo seu UUID.",
    responses={
        200: {"description": "Pedido encontrado"},
        404: {"description": "Pedido não encontrado ou excluído logicamente"},
    },
)
async def get_order(
    order_id: str,
    service: OrderService = Depends(get_order_service),
):
    return await service.get_order(order_id)


@router.patch(
    "/{order_id}/status",
    response_model=OrderResponse,
    summary="Atualizar status do pedido",
    description=(
        "Atualiza o status do pedido respeitando as transições permitidas: "
        "PENDENTE → PAGO, PAGO → EM_SEPARACAO, EM_SEPARACAO → ENVIADO, ENVIADO → ENTREGUE. "
        "Publica evento no RabbitMQ e no Kafka após a atualização."
    ),
    responses={
        200: {"description": "Status atualizado com sucesso"},
        400: {"description": "Transição de status inválida"},
        404: {"description": "Pedido não encontrado"},
    },
)
async def update_order_status(
    order_id: str,
    status_update: OrderUpdateStatus,
    service: OrderService = Depends(get_order_service),
):
    return await service.update_status(order_id, status_update)


@router.patch(
    "/{order_id}/cancel",
    response_model=OrderResponse,
    summary="Cancelar pedido",
    description=(
        "Cancela o pedido alterando seu status para CANCELADO. "
        "Só é permitido quando o pedido está em PENDENTE ou PAGO. "
        "Publica evento 'order.cancelled' no RabbitMQ e no Kafka."
    ),
    responses={
        200: {"description": "Pedido cancelado com sucesso"},
        400: {"description": "Cancelamento não permitido no status atual"},
        404: {"description": "Pedido não encontrado"},
    },
)
async def cancel_order(
    order_id: str,
    service: OrderService = Depends(get_order_service),
):
    return await service.cancel_order(order_id)


@router.delete(
    "/{order_id}",
    response_model=OrderResponse,
    summary="Exclusão lógica do pedido",
    description=(
        "Realiza exclusão lógica do pedido marcando ativo=false. "
        "O documento permanece no MongoDB e não aparece nas consultas padrão. "
        "Publica evento 'order.deleted' no RabbitMQ e no Kafka."
    ),
    responses={
        200: {"description": "Pedido excluído logicamente com sucesso"},
        404: {"description": "Pedido não encontrado"},
    },
)
async def delete_order(
    order_id: str,
    service: OrderService = Depends(get_order_service),
):
    return await service.soft_delete_order(order_id)
