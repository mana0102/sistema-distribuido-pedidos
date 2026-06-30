from fastapi import FastAPI

from app.api.v1.endpoints import order_endpoints
from app.config import settings

app = FastAPI(
    title=settings.PROJECT_NAME,
    description=(
        "API RESTful para Gestão de Pedidos com persistência no MongoDB, "
        "mensageria via RabbitMQ e streaming de eventos via Apache Kafka."
    ),
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.include_router(
    order_endpoints.router,
    prefix=f"{settings.API_V1_STR}/orders",
    tags=["Pedidos"],
)


@app.get("/", tags=["Health Check"])
async def root():
    return {"status": "online", "docs": "/docs", "redoc": "/redoc"}
