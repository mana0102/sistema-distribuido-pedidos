import pytest
from pydantic import ValidationError

from app.core.enums import OrderStatus
from app.schemas.order_schemas import OrderCreate
from app.schemas.product_schemas import ProductCreate


VALID_PRODUCT = {"product_id": "p1", "name": "Produto", "quantity": 1, "unit_price": 10.0}


def test_order_create_valido():
    order = OrderCreate(
        customer_name="Teste",
        customer_email="teste@exemplo.com",
        products=[VALID_PRODUCT],
    )
    assert order.customer_name == "Teste"
    assert len(order.products) == 1


def test_order_create_email_invalido_lanca_excecao():
    with pytest.raises(ValidationError):
        OrderCreate(
            customer_name="Teste",
            customer_email="email-invalido",
            products=[VALID_PRODUCT],
        )


def test_order_create_nome_vazio_lanca_excecao():
    with pytest.raises(ValidationError):
        OrderCreate(
            customer_name="",
            customer_email="teste@exemplo.com",
            products=[VALID_PRODUCT],
        )


def test_order_create_sem_produtos_lanca_excecao():
    with pytest.raises(ValidationError):
        OrderCreate(
            customer_name="Teste",
            customer_email="teste@exemplo.com",
            products=[],
        )


def test_product_create_quantidade_zero_lanca_excecao():
    with pytest.raises(ValidationError):
        ProductCreate(product_id="p1", name="Produto", quantity=0, unit_price=10.0)


def test_product_create_quantidade_negativa_lanca_excecao():
    with pytest.raises(ValidationError):
        ProductCreate(product_id="p1", name="Produto", quantity=-1, unit_price=10.0)


def test_product_create_preco_zero_lanca_excecao():
    with pytest.raises(ValidationError):
        ProductCreate(product_id="p1", name="Produto", quantity=1, unit_price=0.0)


def test_product_create_preco_negativo_lanca_excecao():
    with pytest.raises(ValidationError):
        ProductCreate(product_id="p1", name="Produto", quantity=1, unit_price=-1.0)


def test_product_create_nome_vazio_lanca_excecao():
    with pytest.raises(ValidationError):
        ProductCreate(product_id="p1", name="", quantity=1, unit_price=10.0)


def test_order_status_enum_valores():
    assert OrderStatus.PENDENTE == "PENDENTE"
    assert OrderStatus.PAGO == "PAGO"
    assert OrderStatus.EM_SEPARACAO == "EM_SEPARACAO"
    assert OrderStatus.ENVIADO == "ENVIADO"
    assert OrderStatus.ENTREGUE == "ENTREGUE"
    assert OrderStatus.CANCELADO == "CANCELADO"


def test_order_create_multiplos_produtos():
    order = OrderCreate(
        customer_name="Teste",
        customer_email="teste@exemplo.com",
        products=[
            {"product_id": "p1", "name": "Produto 1", "quantity": 2, "unit_price": 10.0},
            {"product_id": "p2", "name": "Produto 2", "quantity": 3, "unit_price": 5.0},
        ],
    )
    assert len(order.products) == 2
    assert order.products[0].quantity == 2
    assert order.products[1].unit_price == 5.0
