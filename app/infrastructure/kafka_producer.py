import json
import logging

from confluent_kafka import Producer

from app.config import settings

logger = logging.getLogger(__name__)


class KafkaProducer:
    def __init__(self):
        self.producer = Producer({"bootstrap.servers": settings.KAFKA_BOOTSTRAP_SERVERS})

    def _delivery_report(self, err, msg) -> None:
        if err is not None:
            logger.error("Falha na entrega no Kafka [topic=%s]: %s", msg.topic(), err)
        else:
            logger.info("Mensagem entregue no Kafka [topic=%s, partition=%d]", msg.topic(), msg.partition())

    def publish_event(self, message: dict) -> None:
        self.producer.produce(
            settings.KAFKA_TOPIC,
            json.dumps(message, default=str).encode("utf-8"),
            callback=self._delivery_report,
        )
        self.producer.flush()
