# API de Gestão de Pedidos

Esta é uma API RESTful desenvolvida com **FastAPI** para gerenciar o ciclo de vida de pedidos, persistindo os dados no **MongoDB**, e integrando mensageria via **RabbitMQ** e **Apache Kafka** para comunicação assíncrona de eventos.

## Tecnologias Utilizadas

- **FastAPI**: Framework web moderno e rápido para construção de APIs com Python 3.11+.
- **MongoDB**: Banco de dados NoSQL para persistência dos pedidos.
- **Motor**: Driver assíncrono para o MongoDB.
- **RabbitMQ**: Message broker para eventos de pedidos.
- **Apache Kafka**: Plataforma de streaming distribuída para publicação de eventos de alta vazão.
- **Zookeeper**: Serviço centralizado para manter informações de configuração do Kafka.
- **Docker & Docker Compose**: Ferramentas para conteinerização e orquestração dos serviços.
- **Pytest**: Framework de testes automatizados.

## Arquitetura e Regras de Negócio

### Status do Pedido
Um pedido passa pelos seguintes status, seguindo esta ordem estrita:
1. `PENDENTE` (Status inicial)
2. `PAGO`
3. `EM_SEPARACAO`
4. `ENVIADO`
5. `ENTREGUE`

O status `CANCELADO` só pode ser aplicado se o pedido estiver em `PENDENTE` ou `PAGO`.

### Eventos Publicados
Sempre que um pedido é criado, atualizado, cancelado ou excluído logicamente, um evento é publicado simultaneamente no RabbitMQ e no Kafka.

#### RabbitMQ (Exchange: `order_events`)
O payload enviado ao RabbitMQ contém apenas os campos essenciais:
```json
{
  "id": "UUID-DO-PEDIDO",
  "cliente": "NOME-DO-CLIENTE",
  "valor_total": 100.0,
  "status": "PENDENTE"
}
```
Routing Key: `order.{tipo_evento}` (ex: `order.criado`, `order.atualizado`, `order.cancelado`, `order.excluido`).

#### Kafka (Tópico: `order_stream`)
O payload enviado ao Kafka segue o formato exato:
```json
{
  "tipo_evento": "criado",
  "timestamp": "2024-01-15T10:00:00Z",
  "payload": { "dados": "completos", "do": "pedido" }
}
```

### Exclusão Lógica (Soft Delete)
Ao deletar um pedido, ele não é removido do banco de dados. Apenas o campo `ativo` é alterado para `false`. Pedidos com `ativo = false` não são retornados nas listagens e buscas padrão da API.

## Requisitos

- [Docker](https://docs.docker.com/get-docker/)
- [Docker Compose](https://docs.docker.com/compose/install/)

## Como Executar o Projeto

1. Clone o repositório ou extraia o arquivo ZIP.
2. Navegue até o diretório raiz do projeto.
3. Suba os containers utilizando o Docker Compose:

```bash
docker-compose up --build -d
```

Este comando irá baixar as imagens, construir a imagem da API e subir todos os serviços:
- **api**: A aplicação FastAPI (Porta 8000)
- **mongodb**: Banco de dados MongoDB (Porta 27017)
- **mongo-express**: Interface web para o MongoDB (Porta 8081)
- **rabbitmq**: Message broker RabbitMQ (Porta 5672)
- **rabbitmq-management**: Interface web do RabbitMQ (Porta 15672)
- **zookeeper**: Serviço de coordenação para o Kafka (Porta 2181)
- **kafka**: Plataforma de streaming de eventos (Porta 9092)

## Acessando a Aplicação e Serviços

- **Swagger UI (Documentação da API)**: http://localhost:8000/docs
- **Mongo Express**: http://localhost:8081 (Login: `admin`, Senha: `password`)
- **RabbitMQ Management**: http://localhost:15672 (Login: `guest`, Senha: `guest`)

## Como Executar os Testes Automatizados

Para rodar os testes dentro do container da API:

```bash
docker-compose exec api pytest -v
```

Ou localmente:

```bash
python3 -m pytest tests/ -v
```

## Estrutura do Projeto

```text
projeto_pedidos/
├── app/
│   ├── api/v1/endpoints/ # Rotas da API (Controllers)
│   ├── core/             # Configurações centrais e Enums
│   ├── infrastructure/   # Integrações externas (MongoDB, RabbitMQ, Kafka)
│   ├── models/           # Modelos de dados (MongoDB)
│   ├── schemas/          # Schemas Pydantic para validação (Input/Output)
│   ├── services/         # Lógica de negócio e casos de uso
│   ├── config.py         # Configurações via variáveis de ambiente
│   └── main.py           # Ponto de entrada da aplicação FastAPI
├── tests/                # Suíte de testes automatizados (unitários e integração)
├── docker-compose.yml    # Orquestração dos containers
├── Dockerfile            # Configuração da imagem Docker da API
├── requirements.txt      # Dependências do projeto Python
└── README.md             # Documentação do projeto
```
