import logging

from app.infrastructure.kafka_producer import KafkaProducer
from app.infrastructure.rabbitmq_producer import RabbitMQProducer

logger = logging.getLogger(__name__)


class EventPublisherService:
    def __init__(self):
        self._rabbitmq: RabbitMQProducer | None = None
        self._kafka: KafkaProducer | None = None

    @property
    def rabbitmq(self) -> RabbitMQProducer:
        if self._rabbitmq is None:
            self._rabbitmq = RabbitMQProducer()
        return self._rabbitmq

    @property
    def kafka(self) -> KafkaProducer:
        if self._kafka is None:
            self._kafka = KafkaProducer()
        return self._kafka

    def publish_order_event(self, tipo_evento: str, order_data: dict) -> None:
        from datetime import datetime, timezone

        # RabbitMQ payload: id, cliente, valor_total, status
        rabbitmq_payload = {
            "id": str(order_data.get("_id") or order_data.get("id")),
            "cliente": order_data.get("customer_name"),
            "valor_total": order_data.get("total_amount"),
            "status": order_data.get("status"),
        }

        # Kafka payload: tipo_evento, timestamp, payload (completo)
        kafka_payload = {
            "tipo_evento": tipo_evento,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "payload": order_data,
        }

        routing_key = f"order.{tipo_evento}"

        try:
            self.rabbitmq.publish_event(routing_key, rabbitmq_payload)
        except Exception as exc:
            logger.warning("Falha ao publicar no RabbitMQ [%s]: %s", routing_key, exc)

        try:
            self.kafka.publish_event(kafka_payload)
        except Exception as exc:
            logger.warning("Falha ao publicar no Kafka: %s", exc)
